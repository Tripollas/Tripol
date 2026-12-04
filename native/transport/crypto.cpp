#include "crypto.hpp"

#include <nlohmann/json.hpp>
#include <argon2.h>
#include <openssl/evp.h>
#include <openssl/hmac.h>
#include <openssl/kdf.h>
#include <openssl/rand.h>

#include <array>
#include <charconv>
#include <memory>
#include <stdexcept>
#include <vector>

namespace tripol {
namespace {
using Json = nlohmann::json;
using Bytes = std::vector<unsigned char>;
struct Secret {
    Bytes data;
    Secret(Bytes value) : data(std::move(value)) {}
    Secret(Secret const&) = delete;
    Secret& operator=(Secret const&) = delete;
    ~Secret() { if (!data.empty()) OPENSSL_cleanse(data.data(), data.size()); }
};
using KeyContext = std::unique_ptr<EVP_PKEY_CTX, decltype(&EVP_PKEY_CTX_free)>;
using Cipher = std::unique_ptr<EVP_CIPHER_CTX, decltype(&EVP_CIPHER_CTX_free)>;
using Digest = std::unique_ptr<EVP_MD_CTX, decltype(&EVP_MD_CTX_free)>;
using Key = std::unique_ptr<EVP_PKEY, decltype(&EVP_PKEY_free)>;

Bytes bytes(Json const& request, char const* name, size_t limit = 16384) {
    auto const& value = request.at(name).get_ref<std::string const&>();
    if (value.size() % 2 || value.size() / 2 > limit) throw std::invalid_argument("invalid_hex");
    auto nibble = [](unsigned char c) -> unsigned {
        if (c >= '0' && c <= '9') return c - '0';
        if (c >= 'a' && c <= 'f') return c - 'a' + 10;
        if (c >= 'A' && c <= 'F') return c - 'A' + 10;
        throw std::invalid_argument("invalid_hex");
    };
    Bytes out(value.size() / 2);
    for (size_t i = 0; i < out.size(); ++i) out[i] = static_cast<unsigned char>(nibble(value[2 * i]) * 16 + nibble(value[2 * i + 1]));
    return out;
}

template <class Buffer>
std::string hex(Buffer const& value, size_t size) {
    const char digits[] = "0123456789abcdef";
    std::string out(size * 2, '\0');
    for (size_t i = 0; i < size; ++i) {
        out[2 * i] = digits[value[i] >> 4];
        out[2 * i + 1] = digits[value[i] & 15];
    }
    return out;
}

Json ok(std::string value) { return {{"ok", true}, {"data", std::move(value)}}; }
Json error(char const* message) { return {{"ok", false}, {"error", message}}; }

Bytes random_bytes(int count) {
    if (count < 1 || count > 4096) throw std::invalid_argument("random_size");
    Bytes value(count);
    if (RAND_bytes(value.data(), count) != 1) throw std::runtime_error("crypto_provider");
    return value;
}

Json digest(Json const& request, std::string_view operation) {
    const auto data = bytes(request, "data");
    auto algorithm = EVP_sha512();
    if (operation == "hmac256") algorithm = EVP_sha256();
    if (operation == "sha3_256") algorithm = EVP_sha3_256();
    if (operation == "sha3_512") algorithm = EVP_sha3_512();
    std::array<unsigned char, EVP_MAX_MD_SIZE> output{};
    unsigned int length = 0;
    if (operation == "sha512" || algorithm == EVP_sha3_256() || algorithm == EVP_sha3_512()) {
        if (EVP_Digest(data.data(), data.size(), output.data(), &length, algorithm, nullptr) != 1)
            return error("crypto_provider");
    } else {
        Secret secret(bytes(request, "key"));
        const auto& key = secret.data;
        const unsigned char dummy = 0;
        if (!HMAC(algorithm, key.empty() ? &dummy : key.data(), int(key.size()), data.data(), data.size(), output.data(), &length))
            return error("crypto_provider");
    }
    return ok(hex(output, length));
}

Json aead(Json const& request, std::string_view operation, bool chacha = false) {
    Secret secret(bytes(request, "key", 32));
    const auto& key = secret.data;
    const auto nonce = operation == "seal" ? random_bytes(12) : bytes(request, "nonce", 12);
    const auto data = bytes(request, "data");
    const auto associated = bytes(request, "aad");
    auto algorithm = key.size() == 16 ? EVP_aes_128_gcm() : key.size() == 24 ? EVP_aes_192_gcm() :
                           key.size() == 32 ? EVP_aes_256_gcm() : nullptr;
    if (chacha) algorithm = key.size() == 32 ? EVP_chacha20_poly1305() : nullptr;
    if (!algorithm || nonce.size() != 12) return error("invalid_key_or_nonce");
    const bool encrypt = operation != "open";
    auto tag = encrypt ? Bytes(16) : bytes(request, "tag", 16);
    if (tag.size() != 16) return error("invalid_tag");
    Cipher ctx(EVP_CIPHER_CTX_new(), EVP_CIPHER_CTX_free);
    if (!ctx || EVP_CipherInit_ex(ctx.get(), algorithm, nullptr, key.data(), nonce.data(), encrypt) != 1)
        return error("crypto_provider");
    int count = 0;
    if (!associated.empty() && EVP_CipherUpdate(ctx.get(), nullptr, &count, associated.data(), int(associated.size())) != 1)
        return error("crypto_provider");
    Bytes output(data.size() + 16);
    if (EVP_CipherUpdate(ctx.get(), output.data(), &count, data.data(), int(data.size())) != 1)
        return error("crypto_provider");
    int size = count;
    if (!encrypt && EVP_CIPHER_CTX_ctrl(ctx.get(), EVP_CTRL_AEAD_SET_TAG, int(tag.size()), tag.data()) != 1)
        return error("crypto_provider");
    if (EVP_CipherFinal_ex(ctx.get(), output.data() + size, &count) != 1) {
        OPENSSL_cleanse(output.data(), output.size());
        return error(encrypt ? "crypto_provider" : "authentication_failed");
    }
    size += count;
    if (!encrypt) {
        auto plain = ok(hex(output, size));
        OPENSSL_cleanse(output.data(), output.size());
        return plain;
    }
    if (EVP_CIPHER_CTX_ctrl(ctx.get(), EVP_CTRL_AEAD_GET_TAG, int(tag.size()), tag.data()) != 1)
        return error("crypto_provider");
    return {{"ok", true}, {"data", hex(output, size)}, {"nonce", hex(nonce, nonce.size())}, {"tag", hex(tag, tag.size())}};
}

Json hkdf(Json const& request) {
    Secret key(bytes(request, "key", 8192));
    const auto salt = bytes(request, "salt", 8192);
    const auto info = bytes(request, "info", 8192);
    auto count = request.at("count").get<int>();
    if (count < 1 || count > 1024 || key.data.empty()) return error("invalid_key_or_length");
    KeyContext ctx(EVP_PKEY_CTX_new_id(EVP_PKEY_HKDF, nullptr), EVP_PKEY_CTX_free);
    Secret output{Bytes(static_cast<size_t>(count))};
    auto size = output.data.size();
    if (!ctx || EVP_PKEY_derive_init(ctx.get()) != 1 ||
        EVP_PKEY_CTX_set_hkdf_md(ctx.get(), EVP_sha256()) != 1 ||
        EVP_PKEY_CTX_set1_hkdf_salt(ctx.get(), salt.data(), static_cast<int>(salt.size())) != 1 ||
        EVP_PKEY_CTX_set1_hkdf_key(ctx.get(), key.data.data(), static_cast<int>(key.data.size())) != 1 ||
        (!info.empty() && EVP_PKEY_CTX_add1_hkdf_info(ctx.get(), info.data(), static_cast<int>(info.size())) != 1) ||
        EVP_PKEY_derive(ctx.get(), output.data.data(), &size) != 1) return error("crypto_provider");
    return ok(hex(output.data, size));
}

Json x25519(Json const& request, bool derive) {
    Secret material(bytes(request, "key", 32));
    if (material.data.size() != 32) return error("invalid_key");
    Key local(EVP_PKEY_new_raw_private_key(EVP_PKEY_X25519, nullptr, material.data.data(), 32), EVP_PKEY_free);
    if (!local) return error("crypto_provider");
    Secret output(Bytes(32));
    size_t size = output.data.size();
    if (!derive) {
        if (EVP_PKEY_get_raw_public_key(local.get(), output.data.data(), &size) != 1) return error("crypto_provider");
    } else {
        const auto public_key = bytes(request, "peer", 32);
        if (public_key.size() != 32) return error("invalid_key");
        Key peer(EVP_PKEY_new_raw_public_key(EVP_PKEY_X25519, nullptr, public_key.data(), 32), EVP_PKEY_free);
        KeyContext context(EVP_PKEY_CTX_new(local.get(), nullptr), EVP_PKEY_CTX_free);
        if (!peer || !context || EVP_PKEY_derive_init(context.get()) != 1 ||
            EVP_PKEY_derive_set_peer(context.get(), peer.get()) != 1 ||
            EVP_PKEY_derive(context.get(), output.data.data(), &size) != 1) return error("invalid_peer");
    }
    return ok(hex(output.data, size));
}

bool password_parameters(unsigned memory, unsigned time, unsigned threads) {
    return memory >= 19456 && memory <= 131072 && time >= 2 && time <= 6 && threads >= 1 && threads <= 4;
}

bool phc_parameters(std::string_view encoded) {
    constexpr std::string_view prefix = "$argon2id$v=19$m=";
    if (encoded.size() > 256 || encoded.substr(0,prefix.size()) != prefix) return false;
    encoded.remove_prefix(prefix.size());
    unsigned costs[3]{};
    constexpr std::string_view marks[] = {",t=", ",p=", "$"};
    for (size_t i = 0; i < 3; ++i) {
        auto stop = encoded.find(marks[i]);
        if (stop == encoded.npos || stop == 0 || stop > 6) return false;
        auto result = std::from_chars(encoded.data(), encoded.data() + stop, costs[i]);
        if (result.ec != std::errc{} || result.ptr != encoded.data() + stop) return false;
        encoded.remove_prefix(stop + marks[i].size());
    }
    return password_parameters(costs[0], costs[1], costs[2]);
}

Json password(Json const& request, bool verify) {
    Secret input(bytes(request, "password", 1024));
    if (input.data.empty()) return error("password_size");
    if (verify) {
        auto const& encoded = request.at("encoded").get_ref<std::string const&>();
        if (!phc_parameters(encoded) || encoded.find('\0') != encoded.npos) return error("password_parameters");
        if (argon2id_verify(encoded.c_str(), input.data.data(), input.data.size()) == ARGON2_OK) return ok("");
        return error("password_mismatch");
    }
    const auto memory = request.at("memory").get<unsigned>();
    const auto time = request.at("time").get<unsigned>();
    const auto lanes = request.at("lanes").get<unsigned>();
    if (!password_parameters(memory, time, lanes)) return error("password_parameters");
    const auto salt = random_bytes(16);
    std::array<char,256> encoded{};
    if (argon2id_hash_encoded(time, memory, lanes, input.data.data(), input.data.size(), salt.data(), salt.size(),
                             32, encoded.data(), encoded.size()) != ARGON2_OK)
        return error("crypto_provider");
    return ok(encoded.data());
}
Json websocket_accept(Json const& request) {
    auto const& key = request.at("key").get_ref<std::string const&>();
    if (key.size() != 24 || key.substr(22) != "==") return error("invalid_key");
    std::array<unsigned char, 25> decoded{}, canonical{};
    if (EVP_DecodeBlock(decoded.data(), reinterpret_cast<const unsigned char*>(key.data()), key.size()) != 18 ||
        EVP_EncodeBlock(canonical.data(), decoded.data(), 16) != 24 ||
        key != std::string(reinterpret_cast<const char*>(canonical.data()), 24)) return error("invalid_key");
    const auto material = key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";
    std::array<unsigned char, EVP_MAX_MD_SIZE> hash{};
    unsigned int size = 0;
    if (EVP_Digest(material.data(), material.size(), hash.data(), &size, EVP_sha1(), nullptr) != 1 || size != 20)
        return error("crypto_provider");
    std::array<unsigned char, 29> response{};
    EVP_EncodeBlock(response.data(), hash.data(), size);
    return ok(std::string(reinterpret_cast<const char*>(response.data()), 28));
}

Json ed25519(Json const& request, std::string_view operation) {
    Secret secret(bytes(request, "key", 32));
    auto const& material = secret.data;
    if (material.size() != 32) return error("invalid_key");
    const bool verify = operation == "verify";
    Key key(verify ? EVP_PKEY_new_raw_public_key(EVP_PKEY_ED25519, nullptr, material.data(), material.size())
                   : EVP_PKEY_new_raw_private_key(EVP_PKEY_ED25519, nullptr, material.data(), material.size()),
            EVP_PKEY_free);
    if (!key) return error("crypto_provider");
    std::array<unsigned char, 64> output{};
    size_t size = output.size();
    if (operation == "public") {
        if (EVP_PKEY_get_raw_public_key(key.get(), output.data(), &size) != 1) return error("crypto_provider");
        return ok(hex(output, size));
    }
    const auto data = bytes(request, "data");
    Digest ctx(EVP_MD_CTX_new(), EVP_MD_CTX_free);
    if (!ctx) return error("crypto_provider");
    if (verify) {
        const auto signature = bytes(request, "signature", 64);
        if (signature.size() != 64) return error("invalid_signature");
        if (EVP_DigestVerifyInit(ctx.get(), nullptr, nullptr, nullptr, key.get()) != 1) return error("crypto_provider");
        return EVP_DigestVerify(ctx.get(), signature.data(), signature.size(), data.data(), data.size()) == 1
            ? ok("") : error("verification_failed");
    }
    if (EVP_DigestSignInit(ctx.get(), nullptr, nullptr, nullptr, key.get()) != 1 ||
        EVP_DigestSign(ctx.get(), output.data(), &size, data.data(), data.size()) != 1) return error("crypto_provider");
    return ok(hex(output, size));
}
}

std::string crypto_request(std::string_view request) {
    try {
        auto fields = Json::parse(request);
        const auto op = fields.at("op").get<std::string>();
        if (op == "random") {
            auto output = random_bytes(fields.at("count").get<int>());
            return ok(hex(output, output.size())).dump();
        }
        if (op == "sha512" || op == "hmac256" || op == "hmac512" || op == "sha3_256" || op == "sha3_512") return digest(fields, op).dump();
        if (op == "seal" || op == "encrypt" || op == "open") return aead(fields, op).dump();
        if (op == "chacha_seal") return aead(fields, "seal", true).dump();
        if (op == "chacha_encrypt") return aead(fields, "encrypt", true).dump();
        if (op == "chacha_open") return aead(fields, "open", true).dump();
        if (op == "hkdf") return hkdf(fields).dump();
        if (op == "x25519_public" || op == "x25519_derive") return x25519(fields, op == "x25519_derive").dump();
        if (op == "password_hash" || op == "password_verify") return password(fields, op == "password_verify").dump();
        if (op == "websocket") return websocket_accept(fields).dump();
        if (op == "utf8") {
            const auto text = bytes(fields, "data");
            // Strict JSON encoding validates the UTF-8 byte sequence, including
            // valid ASCII NULs that the TRIPOL text type cannot represent.
            Json(std::string(text.begin(), text.end())).dump();
            return ok("").dump();
        }
        if (op == "public" || op == "sign" || op == "verify") return ed25519(fields, op).dump();
        return error("unknown_operation").dump();
    } catch (std::invalid_argument const& failure) {
        return error(failure.what()).dump();
    } catch (std::exception const&) {
        return error("crypto_request").dump();
    }
}
}
