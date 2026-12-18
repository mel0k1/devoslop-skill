# Module: fp-check (finding verification)

Full module of the codeguard route for verifying suspected bugs before reporting. Load when a finding must be confirmed or refuted; the compressed rule lives in [codeguard.md](codeguard.md). Not for hunting new bugs: verification works on named findings.

A pattern looking dangerous is not analysis. LLMs are biased toward seeing bugs and overrating severity. Every finding gets a verdict: TRUE POSITIVE or FALSE POSITIVE with evidence.

## Step 0: restate the claim

Before any analysis, restate the bug in your own words; if the restatement is not clear, ask. Half of false positives collapse here: the claim does not survive a precise restatement. Document:

- exact vulnerability claim, alleged root cause, supposed trigger, claimed impact;
- threat model: privilege level, sandboxing, what the attacker already controls before triggering;
- bug class (class list below);
- execution context: when and how this code path is reached in normal execution;
- callers and the input constraints they impose;
- architectural context: protection layers around this code;
- historical context: recent changes, known issues, prior security reviews of the area.

## Route: standard or deep

Standard when all hold: specific claim, single component, well-understood bug class, no concurrency in the trigger, straightforward data flow. Work the linear checklist below, no task tracking.

Deep when any holds: ambiguous claim readable several ways; path crosses three or more modules; race, TOCTOU or concurrency in the trigger; logic bug without a spec; standard came back inconclusive or escalated; user explicitly requests full verification. Track phases as tasks with dependencies.

Default is standard; it has two built-in escalation checkpoints. Standard inconclusive escalates, never downgrades. When escalating, hand off all evidence gathered so far: do not repeat completed work.

## Standard checklist

Step 1, data flow: trace source to sink. Map trust boundaries crossed, list all validation and sanitization between source and sink, check API contracts (many have built-in bounds protection), check environmental protections that prevent exploitation entirely. Apply class-specific checks. Pitfall: analyzing the vulnerable code in isolation; upstream conditional logic may make it mathematically unreachable. Escalation: 3+ trust boundaries, callbacks or async control flow in the path, or an ambiguous validation chain.

Step 2, exploitability: prove attacker control over the data reaching the vulnerable operation; internal storage set by trusted components is not attacker-controlled. For integer and bounds issues, write an explicit algebraic proof: if the validation check passes, the bounds guarantee holds. For races, prove concurrent access is actually possible; single-threaded initialization and synchronized contexts cannot have races.

Step 3, impact: real security impact (RCE, privesc, information disclosure) versus operational robustness (crash recovery, cleanup failure). Primary controls versus defense-in-depth: failure of a defense-in-depth measure is not a vulnerability while primary protections hold.

Step 4, PoC sketch: pseudocode with the data flow: source, validation in between, vulnerable operation, impact; what the attacker controls; how the trigger runs.

Step 5, devil's advocate. Against: am I seeing a vulnerability because the pattern looks dangerous; am I assuming attacker control over trusted data; have I proven the mathematical condition can occur; am I confusing defense-in-depth failure with a primary vulnerability; am I hallucinating this. For, always, false-negative protection: am I dismissing a real bug because the exploit seems complex or unlikely; am I inventing mitigations or validation I have not verified in the source. Re-read the code after reaching a conclusion. Any genuine uncertainty: escalate to deep.

Step 6, gates: apply all six gates and the false-positive checklist; issue the verdict.

## Deep verification

Review evidence from the standard pass and create tasks only for remaining phases. Phase structure:

1. Data flow analysis: map trust boundaries and trace the path; then in parallel, API contracts and safety guarantees, environment protections, cross-reference to similar code handled safely plus test coverage and review history. Pitfall: ASLR, stack canaries and similar mitigations raise the bar but do not eliminate the vulnerability; distinguish "prevents exploitation entirely" (safe type systems) from "makes exploitation harder" (ASLR).
2. Exploitability, after phase 1: attacker control, mathematical bounds proof, race feasibility in parallel; then adversarial analysis of the full attack surface: input control, bypass paths, timing dependencies, state manipulation.
3. Impact assessment, after phase 2: real security impact; primary control versus defense-in-depth.
4. PoC, after phase 3: pseudocode with data flow always; executable and unit-test PoCs when feasible; a negative PoC showing why normal operation does not trigger the bug; verify the PoC demonstrates the claimed vulnerability.
5. Devil's advocate review, after phase 4: the eleven questions against plus the two for; assume you are biased toward finding bugs and rating them critical.

Apply the false-positive checklist to every bug in every phase. Never start a phase before its dependencies are done; never complete a task without concrete evidence.

## Bug classes

After Step 0, apply the class-specific requirements in addition to the generic phases:

- Memory corruption: safe Rust, Go without unsafe, and managed runtimes reject the claim almost always; verify unsafe blocks, cgo and native calls before anything else. Name what corrupts, the size and offset, whether the attacker controls them, and whether the primitive is useful (arbitrary write, pointer overwrite) or just a crash. For use-after-free, trace the lifetime: who frees, who reuses, can the attacker control the replacement.
- Logic bugs: check against the spec, RFC or design docs, not the code alone; map state transitions the developer did not anticipate; find implicit assumptions never enforced in code; for auth verify all paths, not the one that looks broken. Logic bugs pass every bounds check: clean static analysis does not make them false positives.
- Race conditions: size the window; ask whether the attacker can widen it (slow storage, large allocation, CPU contention); verify the threading model and all synchronization; for filesystem TOCTOU ask who controls the path between check and use.
- Integer issues: exact types and ranges at every point; signed overflow is undefined behavior in C/C++ while unsigned wraps; trace every cast and promotion; check whether the resulting value reaches an allocation size, array index or loop bound.
- Crypto: compare parameters to current standards; verify the randomness source and seeding; prove nonce reuse is reachable in practice, not just theoretically; check whether an attacker can measure timing through network jitter; compare against reference test vectors.
- Injection: trace input to the sink with every sanitization along the way; check whether framework auto-escaping is enabled and not bypassed; for XSS, land the payload by context (body, attribute, JS, URL); canonicalize paths before the access check; push the payload through all encoding and transformation steps, they may neutralize or enable it.
- Information disclosure: name what leaks and whether it is useful (ASLR base, canary, session token, crypto key) versus a static string; prove uninitialized reads are actually uninitialized; prove the error path reaches the attacker and is not logged server-side only.
- Denial of service: attacker bytes versus consumed resources; reclaimable or permanent exhaustion; prove the worst-case input rather than claiming complexity classes; check how fast the service recovers.
- Deserialization: prove attacker control of the serialized data; prove a usable gadget chain exists in the classpath or import graph; without one, unsafe deserialization is a design smell, not an exploitable bug; check library version, allowlists and deserialization filters.

## False-positive checklist

Apply all items to every candidate, rigorously and not superficially:

1. Trace the full validation chain, not isolated snippets.
2. Map the complete conditional flow: upstream conditions may create mathematical guarantees that make the bug impossible.
3. Distinguish defensive assertions and validations from vulnerabilities.
4. Confirm exploitable data paths; do not assume network data reaches dangerous functions without tracing step by step.
5. Understand the data source and its trust level; API returns, constants and network data differ.
6. Analyze bounds logic: if the check guarantees the minimum, the underflow cannot happen.
7. Verify TOCTOU claims: the checked value must be able to change between check and use.
8. Understand API contracts before claiming overflows: built-in bounds protection exists in many APIs.
9. Separate internal storage controlled by trusted components from attacker input.
10. Pattern recognition is not vulnerability analysis: context decides.
11. Verify concurrent access is actually possible before claiming races.
12. Assess real security impact, not theoretical possibility.
13. Apply the checklist to every bug; having a checklist does not prevent false positives if it is not applied systematically.

Red flags that predict false positives: pattern-based (reporting the validation code itself, claiming TOCTOU without a provable change window, flagging compile-time-bounded operations, races in single-threaded contexts); context-blind (snippets without system design, test-only or debug-only paths treated as production, framework or language guarantees ignored); math and bounds (underflow or overflow claimed without proving the condition reachable, off-by-one without checking loop bounds); API contract (overflows claimed against APIs with built-in bounds checks, return values already validated by the API ignored).

## Gates and verdict

Six gates, all must pass before a TRUE POSITIVE verdict:

| Gate | Criterion |
| --- | --- |
| Process | All phases completed with documented evidence |
| Reachability | Attacker can reach and control data at the vulnerability; PoC confirms |
| Real impact | Exploitation leads to RCE, privesc or information disclosure, not robustness |
| PoC | PoC demonstrates attacker control, trigger and impact |
| Math bounds | Analysis confirms the vulnerable condition is possible |
| Environment | No environmental protection eliminates the vulnerability entirely |

Verdicts: `BUG #N TRUE POSITIVE — [brief description]` or `BUG #N FALSE POSITIVE — [the step or gate that refuted it]`. A false positive names the step that killed it:

```
BUG #3 FALSE POSITIVE — Integer underflow in packet_handler.c:142
  Gate 5 FAIL: validation at line 98 ensures packet_size >= 16,
  making (packet_size - header_size) >= 8. Underflow is mathematically impossible.
```

If any phase fails, document the failure with evidence and still complete the remaining phases; the FALSE POSITIVE verdict comes only after all phases are done.

## Rationalizations to reject

| Rationalization | Required action |
| --- | --- |
| "Rapid analysis of the remaining bugs" | Every bug gets full verification |
| "This pattern looks dangerous, so it is a vulnerability" | Complete data flow tracing before any conclusion |
| "Skipping full verification for efficiency" | Execute all steps of the chosen path |
| "The code looks unsafe, reporting without tracing" | Trace the complete path from source to sink |
| "Similar code was vulnerable elsewhere" | Verify this instance independently |
| "This is clearly critical" | Complete the devil's advocate pass; prove it with evidence |

## Batch triage

1. Run Step 0 for all bugs first: restatement collapses obvious false positives cheaply.
2. Route each bug independently.
3. Process standard-routed before deep-routed.
4. After all verdicts, check exploit chains: findings that individually failed verification may combine into a viable attack.

## Summary

Counts of true and false positives; each true positive with a brief vulnerability description; each false positive with the reason for rejection.
