# Module: branch walkthrough

Full module of the codeguard route for reviewing a branch or PR as a structured walkthrough. Load when the user asks to walk through a change, review a branch, or produce a review artifact; the one-line rule lives in [codeguard.md](codeguard.md).

## Base selection

Respect a user-specified base. Otherwise use the current open PR's base when PR metadata is available. Without a PR, discover the repository default branch from git (`git symbolic-ref --quiet --short refs/remotes/origin/HEAD` or the configured remote's equivalent). Never assume it is `main`. If the selected base is missing or ambiguous, ask for it instead of silently choosing another branch.

## Capture the diff

Resolve base and HEAD to commit IDs with `git rev-parse --verify --end-of-options "${ref}^{commit}"`, then compute their merge base with `git merge-base`. Capture the complete patch:

```bash
git diff --no-ext-diff --no-textconv --no-color --src-prefix=a/ --dst-prefix=b/ "$merge_base" "$head_sha" --
```

Save the patch to a temporary file outside the checkout and retain its actual path. Stop on a git error or an empty patch and explain the result.

The scope includes committed changes through the captured HEAD; mention any uncommitted work excluded from it. Keep the review read-only: do not change branches, reset the checkout or alter source files to prepare the review. Generated review artifacts never belong in the captured patch.

For a GitHub PR, collect `owner`, `repo`, `pr_number` and `head_sha` from its metadata. Include them only when the PR head matches the captured HEAD and the chosen base matches the PR base; otherwise report why export is unavailable. A failed authentication or network request is not evidence that no PR exists: report the failure and ask for the base if it cannot be determined. GitHub access is optional when the user supplies the base or confirms there is no PR.

## Shape the review

Read the changed files and the surrounding source, tests, configuration and dependency metadata needed to judge them. Do not run the project's tests or install its dependencies merely to build the walkthrough.

Group related files into steps covering one concept each. Definitions before their consumers, wiring after the components it connects, tests after or beside their subjects. Copy each complete per-file diff from the captured patch verbatim into exactly one step. Reordering files between steps is allowed; splitting, rewriting, omitting or inventing patches is not. Preserve rename, binary and mode-change entries even when they have no text hunks; binary summaries identify changed files, their payloads stay outside the review.

Write one explanation per step, usually 50-150 words, covering the change's purpose, design choices, trade-offs and connections to other steps. Refer to actual identifiers. Write one review list per step covering bugs, security, validation, API design or performance issues supported by the code. Findings carry severity (high, medium, low); use an empty list for a step with no findings.

Anchor each finding to a file in the same step and a line in that file's displayed diff. Additions and new-file context anchor to the new side; deletions and old-file context anchor to the old side; a range stays within one hunk on one side. A finding spanning multiple steps belongs with the file it addresses, or remains unanchored. An unanchored finding is still reported, but cannot become an inline PR comment.

## Integrity

Whatever the output form (markdown report or self-contained HTML page), the union of per-step patches must equal the captured patch: every file appears exactly once, byte for byte, no hunks added or dropped. Verify before presenting; on mismatch, recapture rather than patching fragments. Fix reported inconsistencies instead of bypassing the check.

## Report

The artifact is written down, not explained verbally: no artifact means findings lost. End with a review summary: findings by severity across steps, the excluded uncommitted work, and open questions that need the author. Comment export to a PR, when requested, ships the user a command to copy, never posts anything by itself.
