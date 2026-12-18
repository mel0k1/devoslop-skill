import argparse
import os
import re
import sys

PATTERNS = [
    ("aws_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github_token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("github_pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("openai_key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b")),
    ("anthropic_key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b")),
    ("google_key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("private_key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    ("generic_pair", re.compile(r"(?i)\b(?:api[_-]?key|secret|token|password|passwd|access[_-]?key)\b\s*[:=]\s*[\"'][^\"'\n]{8,}[\"']")),
]

PLACEHOLDER = re.compile(r"(?i)(your[_-]?key|your[_-]?token|your[_-]?secret|example|placeholder|dummy|sample|xxxx|changeme|<[^>]+>|\$\{|\bprocess\.env\b|\bos\.environ\b|test[_-]?key|test[_-]?token|test[_-]?secret)")


def scan_line(line):
    findings = []
    if PLACEHOLDER.search(line):
        return findings
    for name, pattern in PATTERNS:
        for match in pattern.finditer(line):
            value = match.group(0)
            findings.append((name, value[:6] + f" (masked len={len(value)})"))
    return findings


def is_binary(path):
    try:
        with open(path, "rb") as handle:
            return b"\x00" in handle.read(1024)
    except OSError:
        return True


def iter_files(paths):
    skip = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next"}
    for path in paths:
        if os.path.isfile(path):
            yield path
        elif os.path.isdir(path):
            for root, dirs, files in os.walk(path):
                dirs[:] = [d for d in dirs if d not in skip]
                for name in files:
                    yield os.path.join(root, name)


def main():
    parser = argparse.ArgumentParser(description="scan files or stdin for hardcoded secrets, values are masked")
    parser.add_argument("paths", nargs="*", default=["-"])
    args = parser.parse_args()
    targets = args.paths if args.paths else ["-"]
    found = False
    for target in targets:
        if target == "-":
            for number, line in enumerate(sys.stdin.read().splitlines(), 1):
                for name, masked in scan_line(line):
                    print(f"<stdin>:{number}: {name}: {masked}")
                    found = True
            continue
        for path in iter_files([target]):
            if is_binary(path):
                continue
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as handle:
                    lines = handle.read().splitlines()
            except OSError:
                continue
            for number, line in enumerate(lines, 1):
                for name, masked in scan_line(line):
                    print(f"{path}:{number}: {name}: {masked}")
                    found = True
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
