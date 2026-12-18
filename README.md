# devoslop-skill

One skill instead of several. A combined skill with internal routing: frontend quality, text humanization, code guard and terse answers.

## Why

Four or five separate skills stack up in context, overlap and contradict each other. devoslop is one entry point: SKILL.md routes the task to exactly one reference file, while the core anti-slop and brevity rules stay on in every route.

## Install

```bash
npx skills add mel0k1/devoslop-skill
```

## Routes

| Route | File | Absorbs |
| --- | --- | --- |
| frontend | [references/frontend.md](references/frontend.md) | UI slop filter, craft floor, a11y, mobile reflow (anti-slop ui/human/layoutmobile, impeccable) |
| humanize | [references/humanize.md](references/humanize.md) | RU/EN text de-slop (humanizer-ru) |
| codeguard | [references/codeguard.md](references/codeguard.md) | comment hygiene and security quick-pass (antislop-code, trailofbits/skills) |
| concise | [references/concise.md](references/concise.md) | terse answers, caveman lite mode |

Core rules live in [SKILL.md](SKILL.md) and hold in every route. Routing rule: one task, one file, hard bans of the secondary surface still apply.

## Examples

One was/now pair set per route lives in [examples/](examples/): frontend, humanize, codeguard, concise. The router opens a pair set when it is unclear how strict to be.

## Scan scripts

Three dependency-free Python scripts ship with the skill:

```bash
python3 scripts/scan_secrets.py <paths>      hardcoded secrets, values masked
python3 scripts/scan_injection.py <paths>    injection-prone patterns, code files by default
python3 scripts/check_diff.py [base]         git diff added lines through both scanners
```

check_diff.py reads the unstaged diff by default; pass a ref such as HEAD for staged changes.

## Structure

```
devoslop-skill/
├── SKILL.md
├── references/
│   ├── frontend.md
│   ├── humanize.md
│   ├── codeguard.md
│   └── concise.md
├── examples/
│   ├── frontend.md
│   ├── humanize.md
│   ├── codeguard.md
│   └── concise.md
├── scripts/
│   ├── scan_secrets.py
│   ├── scan_injection.py
│   └── check_diff.py
├── README.ru.md
├── ROADMAP.md
└── LICENSE
```

## Sources

- [anti-slop](https://github.com/miqdadbadjuber/anti-slop) - slop filter for UI, copy, people, comments
- [humanizer-ru (ilyautov)](https://github.com/ilyautov/humanizer-ru) - RU text de-slop
- [humanizer-ru (smixs)](https://github.com/smixs/humanizer-ru)
- [impeccable](https://github.com/pbakaus/impeccable) - frontend craft
- [trailofbits/skills](https://github.com/trailofbits/skills) - security review
- [caveman](https://github.com/JuliusBrussee/caveman) - terseness, lite mode
- [vercel-labs/skills](https://github.com/vercel-labs/skills) - skills CLI

## License

MIT
