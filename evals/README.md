# Evals

A small routing eval set: does the skill send a task to the right route and open the right sub-file? Text quality and code quality are governed by the reference files; these cases only grade routing.

## The set

[cases.jsonl](cases.jsonl) holds 26 prompts, one per line:

```json
{"id": "mx-01", "prompt": "перепиши заголовки на лендинге, звучат как AI", "expected": "humanize", "subfile": null, "note": "text primary, frontend bans secondary"}
```

Coverage: four plain routes (frontend 5, humanize 7, codeguard 6, concise 8, with multi-surface prompts counted by their primary surface), four sub-file cases (one humanize catalog, three codeguard modules), language and artifact edges. The hard cases are the `mx-` ones: two surfaces in one prompt, where the router rule "the primary task decides the file" must win over the louder surface.

## Validate

```bash
python3 scripts/eval_routing.py --check
```

Validates the case schema (unique ids, known routes, sub-files valid for their route, at least four cases per route) and lints the router: every file SKILL.md links to exists, every route has a reference file and an example file, both wired in.

## Grade a run

Ask a model to answer each case with one line `{"id": "...", "route": "...", "subfile": null}` - the route it would load and the sub-file, or `null`. Collect the lines into `predictions.jsonl` and run:

```bash
python3 scripts/eval_routing.py --predictions predictions.jsonl
python3 scripts/eval_routing.py --predictions - --min-accuracy 1.0 < predictions.jsonl
```

Output: route accuracy with per-route hits, sub-file accuracy, confusion pairs (`predicted -> expected`), extra sub-file loads, mismatches with the prompt head. Exit code is 1 below the threshold (default 90%) or on schema errors, so it drops into CI as-is.

Grading is deterministic: it scores the choice, not the prose. A perfect run is 26/26 routes, 4/4 sub-files, no extra loads.
