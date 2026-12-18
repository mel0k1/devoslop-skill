import argparse
import os
import re
import sys

PATTERNS = [
    ("py_eval", re.compile(r"\beval\s*\(")),
    ("py_exec", re.compile(r"(?<!\.)\bexec\s*\(")),
    ("py_os_system", re.compile(r"\bos\.system\s*\(")),
    ("py_os_popen", re.compile(r"\bos\.popen\s*\(")),
    ("py_pickle_loads", re.compile(r"\bpickle\.loads?\s*\(")),
    ("py_marshal_loads", re.compile(r"\bmarshal\.loads\s*\(")),
    ("py_yaml_unsafe", re.compile(r"\byaml\.load\s*\((?![^)]*Loader)")),
    ("py_shell_true", re.compile(r"shell\s*=\s*True")),
    ("js_new_function", re.compile(r"new\s+Function\s*\(")),
    ("js_innerhtml", re.compile(r"\.innerHTML\s*=")),
    ("js_document_write", re.compile(r"document\.write\s*\(")),
    ("js_dangerously_set", re.compile(r"dangerouslySetInnerHTML")),
    ("js_child_exec", re.compile(r"child_process|\bexecSync\s*\(")),
    ("sql_fstring", re.compile(r"(?i)\b(?:execute|query)\s*\(\s*f[\"']")),
    ("sql_concat", re.compile(r"(?i)\b(?:execute|query)\s*\(\s*[\"'][^\n\"']{0,200}[\"']\s*\+")),
    ("sql_percent", re.compile(r"(?i)\b(?:execute|query)\s*\(\s*[\"'][^\n]*%s[\"']\s*%")),
    ("sh_pipe_to_shell", re.compile(r"(?i)curl[^|\n]*\|\s*(?:ba)?sh\b")),
    ("java_runtime_exec", re.compile(r"Runtime\.getRuntime\(\)\.exec")),
    ("php_eval", re.compile(r"\beval\s*\(\s*\$")),
    ("php_shell_exec", re.compile(r"\bshell_exec\s*\(")),
    ("php_unserialize", re.compile(r"\bunserialize\s*\(")),
]


def scan_line(line):
    findings = []
    if "re.compile" in line:
        return findings
    for name, pattern in PATTERNS:
        if pattern.search(line):
            findings.append((name, line.strip()[:80]))
    return findings


def is_binary(path):
    try:
        with open(path, "rb") as handle:
            return b"\x00" in handle.read(1024)
    except OSError:
        return True


def is_code(path):
    code_ext = {
        ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".php", ".java",
        ".rb", ".go", ".c", ".h", ".cpp", ".hpp", ".cs", ".sh", ".bash",
        ".zsh", ".sql", ".vue", ".svelte", ".kt", ".swift", ".scala", ".pl",
    }
    return os.path.splitext(path)[1].lower() in code_ext


def iter_files(paths, all_files=False):
    skip = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next"}
    for path in paths:
        if os.path.isfile(path):
            if all_files or is_code(path):
                yield path
        elif os.path.isdir(path):
            for root, dirs, files in os.walk(path):
                dirs[:] = [d for d in dirs if d not in skip]
                for name in files:
                    full = os.path.join(root, name)
                    if all_files or is_code(full):
                        yield full


def main():
    parser = argparse.ArgumentParser(description="scan files or stdin for injection-prone patterns, code files only by default")
    parser.add_argument("paths", nargs="*", default=["-"])
    parser.add_argument("--all", action="store_true", help="scan every file, not only code files")
    args = parser.parse_args()
    targets = args.paths if args.paths else ["-"]
    found = False
    for target in targets:
        if target == "-":
            for number, line in enumerate(sys.stdin.read().splitlines(), 1):
                for name, snippet in scan_line(line):
                    print(f"<stdin>:{number}: {name}: {snippet}")
                    found = True
            continue
        for path in iter_files([target], all_files=args.all):
            if is_binary(path):
                continue
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as handle:
                    lines = handle.read().splitlines()
            except OSError:
                continue
            for number, line in enumerate(lines, 1):
                for name, snippet in scan_line(line):
                    print(f"{path}:{number}: {name}: {snippet}")
                    found = True
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
