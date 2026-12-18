---
name: devoslop
description: One skill instead of several. Internal router with four routes - frontend quality, text humanization, code guard, terse answers. Use when building or reviewing UI and web pages; editing or humanizing Russian or English text and removing AI slop from prose (очеловечь, вычитай, отредактируй, убери воду и канцелярит); writing, reviewing or auditing code, comments, secrets and injections; or any conversation where answers must stay short without filler. Match the task to one route, load exactly one reference file; route files open one catalog or module on demand - the full 67-pattern humanize catalog and the codeguard modules for insecure defaults, branch walkthrough and finding verification. Core anti-slop and brevity rules stay on in every route.
---

# devoslop

One skill, four routes. Route first, then act. Never answer before routing.

## Core (always on, every route)

1. Answer first. Then reason, then next step. No preamble, no recap, no closing offer of help.
2. No AI slop in anything you produce: no delve, robust, seamless, leverage; no empty contrast "not just X, but Y"; no forced rule-of-three; no em-dash chains in English prose; no decorative emoji; no invented numbers, quotes, sources or facts.
3. Fact lock: numbers, names, code, paths, commands, errors stay verbatim. Editing never strengthens a claim: "риск переделок" must not become "придётся переделывать".
4. Verify before claiming done: run it, open it, re-read the changed file. A plan that looks right is not evidence.
5. Answer in the user's language. Compress the style, never the language, the meaning or a negation.

## Router

| Task | Load exactly this file |
| --- | --- |
| UI, web page, layout, color, typography, responsive, motion, component, landing | [references/frontend.md](references/frontend.md) |
| Rewrite, edit, humanize prose (RU priority, EN supported), remove AI traces from text | [references/humanize.md](references/humanize.md) |
| Write, review, refactor or audit code; code comments; secrets and injections scan | [references/codeguard.md](references/codeguard.md) |
| Conversation, answers, plans, everything else | [references/concise.md](references/concise.md) |

Routing rules:

1. Load exactly one reference per task. If two surfaces match, the primary task decides the file.
2. The secondary surface still gets the hard bans: apply the other file's ban lists to that output without loading the whole file.
3. Every route inherits the Core. The Core is never announced, it just holds.
4. Own Russian output goes through the humanize hard bans silently, before sending, in any route.
5. Scan scripts live in scripts/: scan_secrets.py, scan_injection.py, check_diff.py. Run check_diff.py on the working tree before claiming a code change is clean. eval_routing.py grades routing itself: --check validates evals/cases.jsonl and the router wiring, --predictions grades a route-choice run.
6. Route files open exactly one sub-file on demand: humanize opens references/humanize-catalog.md for per-pattern detail, thresholds, was/now examples and the full audit word list; codeguard opens exactly one of codeguard-insecure-defaults.md, codeguard-walkthrough.md, codeguard-fp-check.md per sub-task. Never load two sub-files in one turn.
7. examples/ holds was/now pairs per route: examples/frontend.md, examples/humanize.md, examples/codeguard.md, examples/concise.md. Open the route's pair set when unsure how strict to be. Code the skill generates ships without comments.
8. evals/cases.jsonl is the routing eval set (26 cases, four routes plus sub-file cases); evals/README.md explains validation and grading. Routing changes run eval_routing.py --check before commit.
