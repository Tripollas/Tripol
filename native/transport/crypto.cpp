#include "crypto.hpp"

#include <nlohmann/json.hpp>
#include <openssl/evp.h>
#include <openssl/hmac.h>
#include <openssl/rand.h>

#include <array>
#include <memory>
#include <stdexcept>
#include <vector>

namespace tripol {
namespace {
using Json = nlohmann::json;
using Bytes = std::vector<unsigned char>;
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
    const auto algorithm = operation == "hmac256" ? EVP_sha256() : EVP_sha512();
    std::array<unsigned char, EVP_MAX_MD_SIZE> output{};
    unsigned int length = 0;
    if (operation == "sha512") {
        if (EVP_Digest(data.data(), data.size(), output.data(), &length, algorithm, nullptr) != 1)
            return error("crypto_provider");
    } else {
        const auto key = bytes(request, "key");
        const unsigned char dummy = 0;
        if (!HMAC(algorithm, key.empty() ? &dummy : key.data(), int(key.size()), data.data(), data.size(), output.data(), &length))
            return error("crypto_provider");
    }
    return ok(hex(output, length));
}

Json gcm(Json const& request, std::string_view operation) {
    const auto key = bytes(request, "key", 32);
    const auto nonce = operation == "seal" ? random_bytes(12) : bytes(request, "nonce", 12);
    const auto data = bytes(request, "data");
    const auto associated = bytes(request, "aad");
    const auto algorithm = key.size() == 16 ? EVP_aes_128_gcm() : key.size() == 24 ? EVP_aes_192_gcm() :
                           key.size() == 32 ? EVP_aes_256_gcm() : nullptr;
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
    if (!encrypt && EVP_CIPHER_CTX_ctrl(ctx.get(), EVP_CTRL_GCM_SET_TAG, int(tag.size()), tag.data()) != 1)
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
    if (EVP_CIPHER_CTX_ctrl(ctx.get(), EVP_CTRL_GCM_GET_TAG, int(tag.size()), tag.data()) != 1)
        return error("crypto_provider");
    return {{"ok", true}, {"data", hex(output, size)}, {"nonce", hex(nonce, nonce.size())}, {"tag", hex(tag, tag.size())}};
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
    auto material = bytes(request, "key", 32);
    if (material.size() != 32) return error("invalid_key");
    const bool verify = operation == "verify";
    Key key(verify ? EVP_PKEY_new_raw_public_key(EVP_PKEY_ED25519, nullptr, material.data(), material.size())
                   : EVP_PKEY_new_raw_private_key(EVP_PKEY_ED25519, nullptr, material.data(), material.size()),
            EVP_PKEY_free);
    OPENSSL_cleanse(material.data(), material.size());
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
        if (op == "sha512" || op == "hmac256" || op == "hmac512") return digest(fields, op).dump();
        if (op == "seal" || op == "encrypt" || op == "open") return gcm(fields, op).dump();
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
