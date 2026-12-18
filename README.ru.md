# devoslop-skill

Один скилл вместо нескольких. Комбинированный скилл с внутренним роутингом: качество фронтенда, челованизация текста, защита кода и краткие ответы.

## Зачем

Четыре-пять отдельных скиллов копятся в контексте, пересекаются и противоречат друг другу. devoslop это один вход: SKILL.md маршрутизирует задачу ровно в один reference-файл, а базовые анти-слоп и краткость правила держатся в каждом роуте.

## Установка

```bash
npx skills add mel0k1/devoslop-skill
```

## Роуты

| Роут | Файл | Впитывает |
| --- | --- | --- |
| frontend | [references/frontend.md](references/frontend.md) | анти-слоп фильтр UI, планка крафта, a11y, мобильный reflow (anti-slop ui/human/layoutmobile, impeccable) |
| humanize | [references/humanize.md](references/humanize.md) | чистка RU/EN текста от следов нейросети (humanizer-ru): тонкий роут-файл + полный каталог в [references/humanize-catalog.md](references/humanize-catalog.md) - 67 паттернов A-P с примерами «до/после», порогами и ложными срабатываниями, жанровая матрица, артефакты копипасты, швы правки |
| codeguard | [references/codeguard.md](references/codeguard.md) | гигиена комментариев, risk-first diff review плюс три модуля (trailofbits/skills): [insecure defaults](references/codeguard-insecure-defaults.md) (6 категорий, опровергающий трейс), [branch walkthrough](references/codeguard-walkthrough.md), [верификация находок](references/codeguard-fp-check.md) |
| concise | [references/concise.md](references/concise.md) | краткие ответы, lite-режим caveman, тюнинг по фидбеку: планка грамматики против телеграфа, негатив-лок, вопросы и опции полными предложениями, артефакты пишутся нормально |

Базовые правила лежат в [SKILL.md](SKILL.md) и держатся в каждом роуте. Правило роутинга: одна задача, один файл, жёсткие запреты вторичной поверхности всё равно применяются. Роут-файл открывает ровно один подфайл по требованию: каталог humanize или один модуль codeguard.

## Примеры

Для каждого роута в [examples/](examples/) лежит свой набор пар было/стало: frontend, humanize, codeguard, concise. Роутер открывает набор, когда непонятно, насколько строго применять правила.

## Сканеры

Три Python-скрипта без зависимостей идут со скиллом:

```bash
python3 scripts/scan_secrets.py <пути>      хардкод-секреты, значения маскируются
python3 scripts/scan_injection.py <пути>    паттерны инъекций, по умолчанию только кодовые файлы
python3 scripts/check_diff.py [base]        добавленные строки git diff через оба сканера
```

check_diff.py по умолчанию читает нестейдженный диф; передай ref вроде HEAD для нестейдженного сравнения.

## Evals

Маленький набор проверки роутинга лежит в [evals/](evals/): 26 промптов с оценкой по выбору роута и подфайла, [scripts/eval_routing.py](scripts/eval_routing.py) валидирует набор и выставляет оценку:

```bash
python3 scripts/eval_routing.py --check                        схема плюс линт роутера
python3 scripts/eval_routing.py --predictions predictions.jsonl   точность роутов, пары путаницы
```

## Источники

- [anti-slop](https://github.com/miqdadbadjuber/anti-slop) - слоп-фильтр для UI, копирайта, комментариев
- [humanizer-ru (ilyautov)](https://github.com/ilyautov/humanizer-ru) - чистка русского текста
- [humanizer-ru (smixs)](https://github.com/smixs/humanizer-ru)
- [impeccable](https://github.com/pbakaus/impeccable) - крафт фронтенда
- [trailofbits/skills](https://github.com/trailofbits/skills) - ревью безопасности
- [caveman](https://github.com/JuliusBrussee/caveman) - краткость, lite-режим
- [vercel-labs/skills](https://github.com/vercel-labs/skills) - skills CLI

## Лицензия

MIT
