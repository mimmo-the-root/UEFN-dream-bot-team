<!-- i18n: lang=ru source=README.md reviewed=no srcsha=91131a391a61 -->
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../it/README.md) &#183; [Espa&#241;ol](../es-419/README.md) &#183; [Portugu&#234;s (BR)](../pt-BR/README.md) &#183; [Fran&#231;ais](../fr/README.md) &#183; [Deutsch](../de/README.md) &#183; [&#26085;&#26412;&#35486;](../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../ko/README.md)
<!-- /langs -->

<p><em>Машинный перевод (machine translated, corrections welcome): исправления приветствуются. Эталонный текст на английском: <a href="../../README.md">README.md</a>.</em></p>

<p align="center"><img src="docs/images/logo.jpg" alt="Dream Bot Team for UEFN: AI agents for Fortnite maps" width="640"></p>

# UEFN Dream Bot Team: ИИ-агенты и инструменты MCP для карт Fortnite

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases) [![Tests](https://img.shields.io/github/actions/workflow/status/mimmo-the-root/UEFN-dream-bot-team/tests.yml?branch=main&label=tests&style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/actions/workflows/tests.yml) [![GitHub stars](https://img.shields.io/github/stars/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/stargazers)
![UEFN: Unreal Editor for Fortnite](https://img.shields.io/badge/UEFN-Unreal_Editor_for_Fortnite-blueviolet?style=flat-square&logo=fortnite&logoColor=white) ![Verse code](https://img.shields.io/badge/Verse-code-informational?style=flat-square) ![format: Agent Skills](https://img.shields.io/badge/format-Agent_Skills-0A7BBF?style=flat-square) ![last commit](https://img.shields.io/github/last-commit/mimmo-the-root/UEFN-dream-bot-team?style=flat-square) ![Claude Code kit](https://img.shields.io/badge/Claude_Code-kit-orange?style=flat-square) ![Fortnite maps](https://img.shields.io/badge/Fortnite-maps-blue?style=flat-square) [![Sitemap](https://img.shields.io/badge/sitemap-xml-lightgrey?style=flat-square)](https://mimmo-the-root.github.io/UEFN-dream-bot-team/sitemap.xml) [![Downloads](https://img.shields.io/github/downloads/mimmo-the-root/UEFN-dream-bot-team/total?style=flat-square&label=kit%20downloads&color=success)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases)
![UEFN MCP tools mapped](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.mcp_tools&label=UEFN%20MCP%20tools%20known%20%2843.00%20list%29&color=informational&style=flat-square) ![proven UEFN MCP recipes](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.recipes_earlier_uefn&label=MCP%20recipes%20proven%20on%20an%20earlier%20UEFN&color=informational&style=flat-square) ![AI agents](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.agents&label=AI%20agents&color=success&style=flat-square) ![skills](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.skills&label=skills&color=informational&style=flat-square) ![lessons](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.lessons&label=genre%20lessons&color=success&style=flat-square)


**Dream Bot Team** — это бесплатный kit с открытым исходным кодом для Claude Code, который собирает, тестирует и улучшает карты **UEFN** (Unreal Editor for Fortnite) силами команды ИИ-агентов. Вы описываете игру; команда планирует её, собирает через **UEFN MCP**, пишет код на **Verse**, проверяет собственную работу двумя независимыми рецензентами и останавливается, чтобы спросить вас, когда очередной шаг — ваш. Ничего не удаляется у вас за спиной и ничего не публикуется, пока вы этого не скажете.

**[Идея, стоящая за этим](docs/PHILOSOPHY.md)** (пять минут) | **[История](docs/MANIFESTO.md)** | **[Руководство](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**

v1.114 — это **первая веха**, а не конец: весь путь от идеи до играбельного MVP и основа, которую можно дальше улучшать. Мы здесь не останавливаемся.

## Что вы получаете

- **Тридцать пять агентов, у каждого одна задача** (двадцать агентов команды, пять субагентов UEFN MCP для лаборатории и десять агентов областей, каждый из которых отвечает за свою часть инструментов редактора). Тот, кто пишет код, никогда его не рецензирует.
- **Цикл, где сначала план.** Идея, спецификация, план, задачи, окружение, сборка, аудит, поставка. Задача выполнена только тогда, когда два независимых рецензента согласны, а шаг, который принадлежит вам, отмечается как «ваш ход», никогда как зелёный.
- **Весь UEFN MCP нанесён на карту и отслеживается.** 109 toolset и 1676 инструментов на UEFN 6.0.0 (668 на чтение, 905 на запись, 103 на выполнение, как их объявляет сервер; 807 на 43.00, 388 на 42.40), которые находятся и сравниваются сами, так что тихое обновление или переименованный инструмент будут замечены; каждый инструмент находится в одном из пяти состояний (доказан на этом UEFN, доказан на более раннем UEFN и подлежит повтору здесь, получен ответ, не пробовался, подлежит повтору), а известные инструменты, роняющие редактор, отклоняются.
- **Смотритель бесплатных моделей, включён по умолчанию.** Небольшой фоновый помощник проверяет только бесплатные модели (один обход каждые 10 минут, не более 100 вызовов в день, никогда платную модель, в любом режиме роутера). Чтобы выключить его, используйте переключатель Keeper на странице Models консоли или создайте файл `Claude/KEEPER-STOP`; он ничего не стоит.
- **Каталог из 223 игровых механик** (`/mechanic`): что нужно каждой, её пограничные случаи и типичные баги и как это делает UEFN.
- **Agent Console.** Локальная панель: кто работает, на каком этапе игра, что требует вас, сколько это стоило, и страница Score, которая сравнивает игру с её собственным планом.
- **Он учится на ваших картах** и хранит ваши данные на вашем компьютере. Делиться уроками необязательно, и по умолчанию они приватны.
- **Режим Fab** для продуктов, которые вы продаёте: kit проверяет пакет по правилам Epic, пишет листинг и руководство пользователя и ничего не устанавливает в сам продукт.
- **Бесплатно, лицензия MIT**, для одного острова или для пятидесяти.

## Что доказано, а что нет

Мы отделяем то, что запускалось на настоящем редакторе, от того, что проверялось только офлайн. Каждый релиз повторяет эту таблицу.

| Часть | Статус |
|---|---|
| Рецепты UEFN MCP (599 из 614) | Каждый запускался и был прочитан обратно на работающем редакторе более раннего UEFN (43.00 и раньше). Ни один пока не доказан на текущей сборке UEFN (6.0.0): доказательство засчитывается только тогда, когда вместе с ним записана сборка UEFN, поэтому они показаны как доказанные на более раннем UEFN, подлежащие повтору здесь |
| Пилотная карта Chicken Roundup (собрана через MCP, Verse компилируется, ссылки прочитаны обратно) | Собрана и прочитана обратно из настоящего редактора; полный раунд с игроками проходит проверку, и эта строка изменится, когда он будет сыгран |
| Страницы консоли, правила дизайна, тесты kit | Проверены офлайн тестами и `ui_lint.py`; `tools/shoot_consoles.py` открывает каждую страницу в настоящем браузере |
| Проверки Fab, симулятор экономики, проверки для джема, статическая проверка Verse | Проверены офлайн на тестовых проектах |

## Когда этот kit вам НЕ нужен

- Вы меняете одно устройство или одну строку Verse. Спросите Claude Code напрямую; план, ревью и документы kit — это лишние расходы ради десятиминутной правки.
- Вы уже свободно пишете на Verse, и одного помощника достаточно. Kit окупается, когда вы жонглируете многими картами или хотите журнал для аудита.
- Ваш проект не на UEFN. Рецепты, карта MCP и агенты — всё про Unreal Editor for Fortnite.
- Вы не пользуетесь Claude Code или не хотите лишних файлов в проекте. Проект карты получает папку `Claude/` и правила проекта (продукт Fab не получает ничего).
- Вам нужен самый дешёвый расход токенов. Два рецензента и живые документы намеренно стоят токенов.

## От идеи к играбельной игре

| Шаг | Вы вводите | Claude пишет | Решаете вы |
|---|---|---|---|
| Идея, жанр, спецификация | `/spec "your idea"` | `GAME-SPEC.md` (цикл в 5 строк, истории, критерии успеха, риски, источники) | жанр, одно одобрение |
| Принципы и план | `/game-plan` | `CONSTITUTION.md`, `PLAN.md` | одно одобрение |
| Задачи | `/task-list` | таблицу Tasks в `ROADMAP.md` | ничего |
| Проверка | `/consistency` | отчёт только для чтения | что исправить первым |
| Окружение и плейтест | `/environment`, `/environment --playtest` | сводку по окружению, `PLAYTEST.md` | шаги, которые можете сделать только вы |
| Аудит | `/audit` | `AUDIT.md`: мелкие баги исправлены, серьёзные перечислены | что делать с каждым серьёзным |
| Поставка | `/delivery` | `DELIVERY-GATE.md` | отметить каждый пункт самому, сделать приватный релиз |

### Попробуйте пилотную демонстрацию

Kit поставляется с Chicken Roundup: спецификация, план, задачи и чек-лист плейтеста. **Не используйте вашу настоящую карту.** Создайте новый пустой проект UEFN, откройте Claude Code в его папке `Content`, выполните `/kit-update`, затем `/demo` (вместе с вами) или `/demo --auto` (ИИ одобряет каждый шаг). Секундомер на странице Docs засекает время прогона. Если он остановился на красном, сделайте только то, что там сказано, и продолжайте.

## Agent Console

Одна система дизайна для всех страниц: цвет означает статус (зелёный — готово, янтарный — ваш ход, красный — заблокировано, циан — выполняется, серый — не начато), только лёгкая анимация, читаемый контраст, простые слова. Смотрите [дизайн консоли](docs/console/DESIGN.md) и [продукт консоли](docs/console/PRODUCT.md).

**Console**, команда за работой (демонстрационные данные):

![Agent Console](docs/images/agent-console.png)

**Docs**, от идеи до поставки, со следующим действием и тем, что является вашим ходом:

![Docs page, Plan tab](docs/images/agent-console-docs-plan.png)

**Skills**, что ждёт вас и чему научился kit:

![Knowledge page](docs/images/agent-console-skills.png)

**Flow**, конвейер в виде доски, с токенами по агентам:

![Flow page](docs/images/agent-console-flow-of-flows.png)

Также: **Stats** (время и токены), **Score** (игра в сравнении с планом, критерий за критерием), **News** (что изменилось в kit), **Models** (бесплатная маршрутизация и ключи) и **Fab** (готов ли пакет продукта).

## Что нового (v1.108 - v1.124.141)

- **с v1.124.108 по v1.124.141**: у автоматического конвейера есть один общий выключатель и по переключателю на задачу или релиз, он сам убирает за собой и ротирует логи; страница Problems показывает только то, что всё ещё не в порядке; страница Flow всегда показывает, что делает конвейер; консоль и руководство доступны на большем числе языков (`i18n/`).
- **v1.124.107**: тесты watchdog проходят на машине, где не установлены ни Claude Code, ни OpenCode (раннеры GitHub).
- **v1.124.95**: kit действует только на проектах UEFN и останавливает только ту консоль, которую запустил сам, и никогда программу, которая просто занимает порт.
- **v1.124.94**: автоматический конвейер запускает собственного работника (Claude Code headless или OpenCode — что установлено; настройка `pipeline.worker`) и прямо говорит, когда программы-работника нет.
- **v1.124.92**: Cod захватывает каждый пакет relay скриптом (папка running, активная аренда, HEARTBEAT, задача roadmap), поэтому страница Tasks верна во время работы.
- **v1.124.68**: со страницы What's new убрана карточка игрового джема, а список отложенных файлов повторяет попытку сам.
- **v1.124.67**: `exit` закрывает сервер консоли и стража конвейера, а ошибка хука Stop после обновления kit исчезла.
- **v1.124.66**: релизные проверки проходят на GitHub: зависший тест больше не роняет раннер, тест reset-lab, работающий только в Windows, в других системах пропускается.

- **v1.124.61**: исправления безопасности в роутере: значения заголовков больше не могут разорвать ответ, сокращение транскрипта читает текст за один проход, проверка Origin отклоняет завершающий перевод строки.

- **v1.124.60**: три режима стоимости (paid/mixed/free), проверка прогресса сохраняет начатые пакеты, смотритель моделей без ограничения, горячий кэш на каждого работника, страж и watchdog исправлены, единый маршрут выбора модели.

- **v1.119, по агенту на область.** Десять агентов, каждый отвечает за свою часть из 807 инструментов редактора (чтение, уровень и PCG, ассеты, устройства, Scene Graph, Verse и сессии, UI, эффекты и звук, профилирование, Sequencer); страж удерживает каждого в своей области.
- **v1.118, механики.** Каталог из 223 механик с `/mechanic find`, `show` и `check`; 90 справочных уроков по девяти жанрам; проверки доступности в гейте поставки; «Одобрить всё» для пакетов уроков; цифры на странице Knowledge следуют за лабораторией.
- **v1.117, UEFN 43.00.** Новые имена инструментов, автообнаружение новых, переименованных и удалённых инструментов, навыки Epic, `uefn-version-upgrade` для каждого релиза, навыки квестов, профилирования и PCG, полоса цикла каждого релиза на странице Docs, и консоль видит скрипты работника.
- **v1.116, честные проверки.** Проверка, которая не смогла посмотреть, отмечается как не оценённая и никогда как пройденная (гейт поставки, Score, `/kit-doctor`), а документ больше 40 КБ читается по частям, а не целиком.
- **v1.115, жанровые гиды и правила дизайна.** Стартовые гиды по стратегии (tower defense), шутеру, deathrun и платформеру, приключению и RPG, симулятору и tycoon, а также survival и roguelike; семь рецептов механик (loot box, волны, магазин, уровни, потребности, упорядоченные шаги, чекпойнты); краткие правила дизайна для ощущений, планировки, камеры и звука и врагов; кнопка Motion и световая полоса вверху снова работают.
- **v1.114, изучение и дизайн.** `/spec` и `/game-plan` начинают со знаний kit и записывают свои источники; `/environment` перечисляет, что можете сделать только вы; одна система дизайна для всех страниц консоли (навык `console-ui` и `ui_lint.py`), более лёгкие пульсации, выровненные числа, без боковых полос; идея и философия в словах и картинках.
- **v1.113, от спецификации к задачам.** `/game-plan`, `/task-list`, `/consistency`.
- **v1.112, начните с идеи.** `/spec` с жанром, тремя вариантами и измеримыми критериями.
- **v1.111, один рабочий процесс для всего, чем вы делитесь.** Уроки, рецепты, навыки и доказательства MCP имеют общие состояния и кнопки.
- **v1.110, страница Knowledge по вкладкам, LEARN, Fab Checklist.**
- **v1.109, продукты Fab, симулятор экономики, безопасное редактирование** (блокировка редактора, план отмены, статическая проверка Verse).
- **v1.108, готов к джему и страница Score**; kit сам обновляется с GitHub.

Все версии — в [CHANGELOG.md](CHANGELOG.md).

## С чего начать

Прочитайте **[руководство](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**: 15-минутный быстрый старт, полная настройка (один раз на компьютер, затем один раз на проект), команда, консоль страница за страницей и устранение неполадок. То же руководство работает внутри kit по адресу `http://127.0.0.1:8765/manual/`, пока запущен сервер консоли. В настройке намеренно есть несколько ручных шагов, чтобы вы видели, что устанавливается.

## Структура репозитория

```
project-template/       Files copied into each map project's Content/ folder (hooks, document
                         templates, the Agent Console, the project rules)
user-level-agents/       The 35 agent definitions, installed once into ~/.claude/agents/
user-level-memory/       Base rules loaded in every session
user-level-skills/       Shared skills, installed once into ~/.claude/skills/
second-brain-template/   Optional Obsidian vault for reusable mechanics
docs/                    The manual, the console design, the philosophy and manifesto, decisions
CHANGELOG.md             Version history
```

## Участие в разработке

Issues и pull request приветствуются, смотрите [`CONTRIBUTING.md`](CONTRIBUTING.md). Если вы нашли баг в самом kit, откройте issue и укажите задействованного агента или хук, а также что вы ожидали и что произошло. Соблюдайте [Кодекс поведения](CODE_OF_CONDUCT.md); о проблемах безопасности сообщайте приватно, как описано в [`SECURITY.md`](.github/SECURITY.md). Идеи дизайна для механик Skills адаптированы из стороннего проекта (MIT, смотрите `THIRD-PARTY-NOTICES.md`).

## Лицензия

MIT, смотрите [`LICENSE`](LICENSE). Используйте, делайте форк, поставляйте в настройке своей команды.
