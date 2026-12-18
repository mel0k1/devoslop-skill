# Roadmap

- [x] v0.1 - каркас: SKILL.md-роутер, core-правила, 4 роута (frontend, humanize, codeguard, concise)
- [x] v0.1 - сканеры: scan_secrets.py, scan_injection.py, check_diff.py
- [x] v0.1 - README (EN основной + RU второй), ROADMAP, LICENSE
- [x] v0.2 - frontend: разложен по antislop-ui, antislop-human, antislop-layoutmobile и impeccable (modes, craft-floor, audit, layout): direction перед layout, контраст с формулой и ловушкой порога, a11y floor, mobile reflow по всему диапазону ширин, dashboard slop, motion и производительность
- [x] v0.2 - examples: examples/ с парами было/стало для frontend, humanize, codeguard, concise; набор подключен в SKILL.md
- [x] v0.3 - humanize: полный каталог humanizer-ru в references/humanize-catalog.md - все 67 паттернов A-P с разбором, примерами «до/после», порогами, подтипами и ложными срабатываниями; в роут-файле жанровая матрица (8 регистров), жёсткие запреты с жанровыми исключениями, артефакты копипасты, не-маркеры (замерено), швы правки, полный список слов-маркеров, факт-замок
- [x] v0.3 - codeguard: три модуля по trailofbits/skills - codeguard-insecure-defaults.md (6 категорий с условиями отчёта и пропуска, примеры уязвимо/безопасно, configurable vs unconditional, опровергающий трейс из 5 шагов, покрытие по стеку), codeguard-walkthrough.md (выбор базы, capture, шаги по концептам, вербатим-патчи, объяснения 50-150 слов, находки с severity и якорями, проверка целостности), codeguard-fp-check.md (restate, standard/deep маршрут с эскалациями, 9 классов багов, 13 проверок на ложные срабатывания, 6 гейтов, вердикты, exploit chains)
- [x] v0.3 - examples: новые пары было/стало - неодушевлённый субъект, триада-отрицание, жанр научного текста; fail-open, опровергнутый и подтверждённый вердикт находки
- [x] v0.3 - роутер: SKILL.md заводит правило подфайлов (ровно один каталог или модуль за раз), README/README.ru обновлены
- [ ] v0.4 - concise: тюнинг lite-режима по фидбеку
- [ ] v0.4 - evals: маленький набор проверок качества роутинга
- [ ] v1.0 - публикация, фиксация формата роутов, обратная совместимость
