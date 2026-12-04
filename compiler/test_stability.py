"""Check generated integer cases, reproducible images and parser failures."""

import argparse
import hashlib
import json
from pathlib import Path
import random
import tempfile

from bootstrap import invoke, run

MINIMUM = -(1 << 63)
MAXIMUM = (1 << 63) - 1
MODES = ("compact", "balanced", "fast", "debug")


def literal(number):
    return "(-9223372036854775807-1)" if number == MINIMUM else str(number)


def arithmetic(left, operation, right):
    if operation == "+":
        value = left + right
    elif operation == "-":
        value = left - right
    elif operation == "*":
        value = left * right
    else:
        if not right or (left, right) == (MINIMUM, -1):
            return "caught 10"
        quotient = abs(left) // abs(right)
        if (left < 0) != (right < 0):
            quotient = -quotient
        value = quotient if operation == "/" else left - quotient * right
    return str(value) if MINIMUM <= value <= MAXIMUM else "caught 10"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    options = parser.parse_args()
    compiler = options.compiler.resolve()
    rng = random.Random(0x3106)
    boundaries = [MINIMUM, MINIMUM + 1, -4294967296, -1, 0, 1, 2, 127, 128, 2147483648, MAXIMUM]
    operands = boundaries + [rng.randrange(MINIMUM, MAXIMUM + 1) for _ in range(32)]
    source = []
    expected = []
    for index in range(400):
        left, right = rng.choices(operands, k=2)
        operation = "+-*/%"[index % 5]
        a, b = literal(left), literal(right)
        if index % 2:
            source.extend((f"a={a}", f"b={b}"))
            a, b = "a", "b"
        source.append(f'try {{show {a} {operation} {b}}} catch code {{show "caught",code}}')
        expected.append(arithmetic(left, operation, right))

    with tempfile.TemporaryDirectory(prefix="tripol-stability-") as work:
        directory = Path(work)
        file = directory / "generated.tri"
        file.write_text("\n".join(source) + "\n", encoding="utf-8")
        hashes = {}
        for mode in MODES:
            outputs = [directory / f"{mode}-{i}.exe" for i in range(2)]
            for binary in outputs:
                run([compiler, "build", file, "--profile", mode, "-o", binary], cwd=directory, isolated=True)
            assert outputs[0].read_bytes() == outputs[1].read_bytes(), mode
            assert run([outputs[0]], cwd=directory, isolated=True).splitlines() == expected, mode
            hashes[mode] = hashlib.sha256(outputs[0].read_bytes()).hexdigest()

        malformed = [b'show "\\xZZ"\n', b"show 9223372036854775808\n", b"show \xff\n"]
        for _ in range(64):
            offset = rng.randrange(1, 1400)
            prefix = "// " + "ñ" * offset + "\n"
            invalid = rng.choice(("show )", "if ) {}", "show (1+)", "func broken( {return 0}"))
            malformed.append((prefix + invalid + "\n").encode())
        for case in malformed:
            file.write_bytes(case)
            output = directory / "rejected.exe"
            outcome = invoke([compiler, "build", file, "-o", output], cwd=directory, isolated=True)
            assert outcome.returncode == 101, (case[-60:], outcome.stdout)
            assert "generated.tri:" in outcome.stdout and not output.exists(), outcome.stdout
        print(json.dumps({"checked_arithmetic_cases": len(expected), "malformed_programs": len(malformed),
                          "profiles": hashes, "reproducible": True}))


if __name__ == "__main__":
    main()
