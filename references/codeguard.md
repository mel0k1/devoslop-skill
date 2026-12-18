# Route: codeguard

Writing, reviewing and protecting code. Slop filter for code and comments, insecure defaults scan, risk-first diff review, finding verification before reporting, verify gate before done.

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

## Modules

| Sub-task | Load exactly this file |
| --- | --- |
| Find insecure defaults in code, config or infrastructure | [codeguard-insecure-defaults.md](codeguard-insecure-defaults.md) |
| Walk through a branch or PR as a structured review | [codeguard-walkthrough.md](codeguard-walkthrough.md) |
| Confirm or refute a finding before reporting | [codeguard-fp-check.md](codeguard-fp-check.md) |

Load exactly one module per sub-task. The six insecure-defaults categories (fallback secrets, default credentials, fail-open switches, weak crypto, permissive access, debug leakage), the configurable versus unconditional split and the five-step refute-trace live in the insecure-defaults module.

## Security quick-pass

Hard patterns to catch by eye even without the scripts:

- Secrets: API keys, tokens, private keys, connection strings, JWTs in code or diff. Never print a secret in a report, mask it.
- Injections: eval, exec, os.system, os.popen, subprocess with shell=True, pickle.loads, yaml.load without SafeLoader, innerHTML assignment, document.write, new Function, dangerouslySetInnerHTML with variable input, SQL built by f-string or concat into execute, curl piped to sh, Runtime.exec, shell_exec, unserialize on user input.
- Algorithm chosen by untrusted input (JWT alg confusion), empty string that bypasses validation, timeout or lifetime of 0 that disables a check, boolean that turns security off.
- Hand-rolled crypto primitives, token in URL, missing signature verification.

## Diff review (risk first)

Classify by risk, not size: Heartbleed was two lines.

| Risk | Triggers |
| --- | --- |
| HIGH | auth, crypto, external calls, value transfer, validation removed |
| MEDIUM | business logic, state changes, new public APIs |
| LOW | comments, tests, UI, logging |

- Codebase size sets depth: under 20 files deep (read dependencies, full blame), 20-200 focused (one-hop dependencies, priority files), 200+ surgical (critical paths only).
- Removed code from a fix, CVE or security commit goes through git blame before anything else. Escalate even in quick triage when an access modifier is removed, validation is removed without replacement, an external call is added without checks, or blast radius is high on a HIGH-risk change.
- Blast radius: count callers quantitatively, transitive ones included. Modified code with no test covering it = elevated risk, flagged in the report, not ignored.
- A refactor is HIGH until proven LOW: refactors break invariants.
- Every finding references file, line and what breaks; no finding without a fix. The report is written down, not explained verbally: no artifact means findings lost.

## Walkthrough of a branch

When the user asks to walk through a change or review a branch, load [codeguard-walkthrough.md](codeguard-walkthrough.md): base selection, diff capture, step grouping by concept, verbatim per-file patches, explanations, findings with severity and anchors, integrity check between the captured patch and the report.

## Verify findings

A pattern looking dangerous is not analysis. Before reporting, load [codeguard-fp-check.md](codeguard-fp-check.md): claim restatement, standard versus deep route, bug-class checks, false-positive checklist, six gates, TRUE/FALSE POSITIVE verdicts with evidence.

## Review order

1. Real defects first: logic, data flow, boundaries, concurrency, injection, auth.
2. Insecure defaults through the module when in scope; security quick-pass always.
3. Walkthrough module for a whole branch; fp-check module over every finding before reporting.
4. Style and comments last. Never mix defect reports and style nitpicks in one list.
5. Every finding: file, line, what breaks, how to fix, TRUE/FALSE POSITIVE verdict with evidence. No finding without a fix.

## Verify gate

Run the code or the tests. Re-read the changed file. Say what was verified and what was not. A clean scan is one signal, not proof; an unverified claim is not a finding.
