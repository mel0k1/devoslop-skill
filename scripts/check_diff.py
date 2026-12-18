import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import scan_injection
import scan_secrets


def added_chunks(base):
    cmd = ["git", "diff", "--unified=0"]
    if base:
        cmd.append(base)
    diff = subprocess.run(cmd, capture_output=True, text=True).stdout
    current = None
    chunks = []
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            current = line[6:]
        elif line.startswith("+") and not line.startswith("+++"):
            chunks.append((current, line[1:]))
    return chunks


def main():
    parser = argparse.ArgumentParser(description="check git diff added lines for secrets and injection patterns")
    parser.add_argument("base", nargs="?", default=None, help="git ref to diff against, default is unstaged diff")
    args = parser.parse_args()
    chunks = added_chunks(args.base)
    if not chunks:
        print("diff: no added lines")
        return 0
    found = False
    for filename, content in chunks:
        hits = scan_secrets.scan_line(content)
        if scan_injection.is_code(filename):
            hits += scan_injection.scan_line(content)
        for kind, masked in hits:
            print(f"{filename}: {kind}: {masked}")
            found = True
    if not found:
        print("diff: clean")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
