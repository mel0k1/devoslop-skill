# Route: codeguard

Writing, reviewing and protecting code. Slop filter for code and comments, security quick-pass for secrets and injections, verify gate before done.

## Writing code

- Comments earn their place: explain why, constraints and non-obvious behavior, not what the next line already shows. One comment per logical block, one line, two only when the second carries a new fact.
- No decorative separators, ALL CAPS banners, box-drawn headers, step narration (Step 1/2/3), empty labels (main logic, helper, entry point), vague TODOs that name no task, end markers, emoji in comments, signature-echo docs.
- Never touch executable code while cleaning comments: identifiers, imports, formatting, indentation, control flow and logic stay as they are.
- No placeholder code, no dead branches, no silent except or catch. Handle errors where they happen.
- Existing comments in files you edit are payload: never delete or shorten one you were not asked to change.
- Preserve comments that explain business logic, architecture, security, performance trade-offs, concurrency, protocol details, API contracts, workarounds, edge cases, licensing.
- Every code artifact is complete: no stubs presented as done, no fake error handling, no hardcoded paths or guessed IDs.

## Scan scripts

Three Python scripts ship with this skill, no dependencies:

```bash
python3 scripts/scan_secrets.py <paths or ->        hardcoded secrets, values masked
python3 scripts/scan_injection.py <paths or ->      injection-prone patterns
python3 scripts/check_diff.py [base]                added lines of git diff through both
```

Run check_diff.py on the working tree before claiming a change is clean. check_diff.py reads unstaged diff; pass HEAD or another ref for staged comparison.

## Security quick-pass

Hard patterns to catch by eye even without the scripts:

- Secrets: API keys, tokens, private keys, connection strings, JWTs in code or diff. Never print a secret in a report, mask it.
- Injections: eval, exec, os.system, os.popen, subprocess with shell=True, pickle.loads, yaml.load without SafeLoader, innerHTML assignment, document.write, new Function, dangerouslySetInnerHTML with variable input, SQL built by f-string or concat into execute, curl piped to sh, Runtime.exec, shell_exec, unserialize on user input.
- Dangerous defaults: timeout or lifetime of 0 that disables a check, empty string that bypasses validation, boolean that turns security off, algorithm chosen by untrusted input (JWT alg confusion).
- Crypto and auth: hand-rolled primitives, ECB mode, static IV, md5 or sha1 for passwords, token in URL, missing signature verification.

The fix is never "add a comment": make the secure path the default, validate at the boundary, reject dangerous combinations, remove the footgun instead of documenting it.

## Review order

1. Real defects first: logic, data flow, boundaries, concurrency, injection, auth.
2. Security quick-pass: secrets, dangerous defaults, footguns.
3. Style and comments last. Never mix defect reports and style nitpicks in one list.
4. Every finding: file, line, what breaks, how to fix. No finding without a fix.

## Verify gate

Run the code or the tests. Re-read the changed file. Say what was verified and what was not. A clean scan is one signal, not proof.
