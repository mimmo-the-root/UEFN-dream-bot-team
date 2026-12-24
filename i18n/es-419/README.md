<!-- i18n: lang=es-419 source=README.md version=1.124.130 reviewed=no srcsha=29957bda1ecc -->
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../it/README.md) &#183; [Espa&#241;ol](README.md) &#183; [Portugu&#234;s (BR)](../pt-BR/README.md) &#183; [Fran&#231;ais](../fr/README.md) &#183; [Deutsch](../de/README.md) &#183; [&#26085;&#26412;&#35486;](../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../README.md">README.md</a>.</em></p>

<p align="center"><img src="../../docs/images/logo.jpg" alt="Dream Bot Team for UEFN: AI agents for Fortnite maps" width="640"></p>

# UEFN Dream Bot Team: agentes de IA y herramientas MCP para mapas de Fortnite

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases) [![Tests](https://img.shields.io/github/actions/workflow/status/mimmo-the-root/UEFN-dream-bot-team/tests.yml?branch=main&label=tests&style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/actions/workflows/tests.yml) [![GitHub stars](https://img.shields.io/github/stars/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/stargazers)
![UEFN: Unreal Editor for Fortnite](https://img.shields.io/badge/UEFN-Unreal_Editor_for_Fortnite-blueviolet?style=flat-square&logo=fortnite&logoColor=white) ![Verse code](https://img.shields.io/badge/Verse-code-informational?style=flat-square) ![format: Agent Skills](https://img.shields.io/badge/format-Agent_Skills-0A7BBF?style=flat-square) ![last commit](https://img.shields.io/github/last-commit/mimmo-the-root/UEFN-dream-bot-team?style=flat-square) ![Claude Code kit](https://img.shields.io/badge/Claude_Code-kit-orange?style=flat-square) ![Fortnite maps](https://img.shields.io/badge/Fortnite-maps-blue?style=flat-square) [![Sitemap](https://img.shields.io/badge/sitemap-xml-lightgrey?style=flat-square)](https://mimmo-the-root.github.io/UEFN-dream-bot-team/sitemap.xml) [![Downloads](https://img.shields.io/github/downloads/mimmo-the-root/UEFN-dream-bot-team/total?style=flat-square&label=kit%20downloads&color=success)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases)
![UEFN MCP tools mapped](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.mcp_tools&label=UEFN%20MCP%20tools%20known%20%2843.00%20list%29&color=informational&style=flat-square) ![proven UEFN MCP recipes](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.recipes_earlier_uefn&label=MCP%20recipes%20proven%20on%20an%20earlier%20UEFN&color=informational&style=flat-square) ![AI agents](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.agents&label=AI%20agents&color=success&style=flat-square) ![skills](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.skills&label=skills&color=informational&style=flat-square) ![lessons](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.lessons&label=genre%20lessons&color=success&style=flat-square)


**Dream Bot Team** es un kit gratuito y de código abierto para Claude Code que construye, prueba y mejora mapas para **UEFN** (Unreal Editor for Fortnite) con un equipo de agentes de IA. Tú describes el juego; el equipo lo planifica, lo construye mediante **UEFN MCP**, escribe el código **Verse**, revisa su propio trabajo con dos revisores independientes y se detiene a preguntarte cada vez que un paso te toca a ti. No se borra nada a tus espaldas y no se publica nada hasta que tú lo digas.

**[La idea detrás](docs/PHILOSOPHY.md)** (cinco minutos) | **[La historia](docs/MANIFESTO.md)** | **[El manual](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**

v1.114 es el **primer hito**, no el final: todo el recorrido desde una idea hasta un MVP jugable, y una base para seguir mejorando. No nos detenemos aquí.

## Qué obtienes

- **Treinta y cinco agentes, cada uno con un solo trabajo** (veinte agentes del equipo, cinco subagentes de UEFN MCP para el laboratorio y diez agentes de área, cada uno responsable de una parte de las herramientas del editor). Quien escribe el código nunca lo revisa.
- **Un flujo que planifica antes de actuar.** Idea, especificación, plan, tareas, entorno, compilación, auditoría, entrega. Una tarea solo está terminada cuando dos revisores independientes están de acuerdo, y un paso que te toca a ti aparece como "tu turno", nunca como verde.
- **Todo UEFN MCP mapeado y seguido.** 109 toolsets y 1676 herramientas en UEFN 6.0.0 (668 de lectura, 905 de escritura, 103 de ejecución, según las declara el servidor; 807 en 43.00, 388 en 42.40), encontradas y comparadas por sí solas, así que una actualización silenciosa o una herramienta renombrada se nota; cada herramienta está en uno de cinco estados (probada en este UEFN, probada en un UEFN anterior y por repetir aquí, respondida, no probada, por repetir) y los conocidos causantes de cierres del editor se rechazan.
- **Un custodio de modelos gratuitos, activo por defecto.** Un pequeño ayudante en segundo plano comprueba solo los modelos gratuitos (una ronda cada 10 minutos, como máximo 100 llamadas al día, nunca un modelo de pago, en todos los modos del router). Para apagarlo, usa el interruptor Custodio en la página Modelos de la consola o crea el archivo `Claude/KEEPER-STOP`; no cuesta nada.
- **Un catálogo de 223 mecánicas de juego** (`/mechanic`): qué necesita cada una, sus casos límite y los errores habituales, y cómo lo resuelve UEFN.
- **Una Agent Console.** Un panel local: quién trabaja, en qué punto está el juego, qué te espera a ti, cuánto costó, y una página Score que compara el juego con su propio plan.
- **Aprende de tus mapas** y guarda tus datos en tu ordenador. Compartir lecciones es opcional y privado por defecto.
- **Un modo Fab** para los productos que vendes: el kit revisa el paquete según las reglas de Epic y escribe la ficha de venta y el manual de usuario, y no instala nada en el producto.
- **Gratis, licencia MIT**, para una isla o para cincuenta.

## Qué está probado y qué no

Separamos lo que se ejecutó en un editor real de lo que solo se comprobó sin conexión. Cada release repite esta tabla.

| Parte | Estado |
|---|---|
| Recetas de UEFN MCP (599 de 614) | Cada una se ejecutó y se volvió a leer en un editor real de un UEFN anterior (43.00 y anteriores). Ninguna está probada todavía en la build actual de UEFN (6.0.0): la prueba solo cuenta cuando la build de UEFN se registra junto con ella, así que se muestran como probadas en un UEFN anterior, para repetir aquí |
| Mapa piloto Chicken Roundup (construido mediante MCP, Verse compila, referencias releídas) | Construido y releído desde un editor real; una partida completa con jugadores está en validación y esta línea cambia cuando se haya jugado |
| Páginas de la consola, reglas de diseño, pruebas del kit | Verificados sin conexión mediante pruebas y `ui_lint.py`; `tools/shoot_consoles.py` abre cada página en un navegador real |
| Controles de Fab, simulador de economía, controles de game jam, control estático de Verse | Verificados sin conexión en proyectos de ejemplo |

## Cuándo NO necesitas este kit

- Estás cambiando un dispositivo o una línea de Verse. Pídeselo directamente a Claude Code; el plan, la revisión y los documentos del kit son un gasto excesivo para una corrección de diez minutos.
- Ya escribes Verse con soltura y un asistente te basta. El kit compensa cuando llevas muchos mapas o quieres un registro de auditoría.
- Tu proyecto no es de UEFN. Las recetas, el mapa de MCP y los agentes tratan todos de Unreal Editor for Fortnite.
- No usas Claude Code, o no quieres archivos extra en tu proyecto. Un proyecto de mapa recibe una carpeta `Claude/` y reglas de proyecto (un producto Fab no recibe nada).
- Quieres el consumo de tokens más bajo posible. Dos revisores y documentos vivos cuestan tokens a propósito.

## De una idea a un juego jugable

| Paso | Escribes | Claude escribe | Decides tú |
|---|---|---|---|
| Idea, género, especificación | `/spec "tu idea"` | `GAME-SPEC.md` (bucle en 5 líneas, historias, criterios de éxito, riesgos, fuentes) | el género, una aprobación |
| Principios y plan | `/game-plan` | `CONSTITUTION.md`, `PLAN.md` | una aprobación |
| Tareas | `/task-list` | la tabla Tasks de `ROADMAP.md` | nada |
| Comprobación | `/consistency` | un informe de solo lectura | qué corregir primero |
| Entorno y playtest | `/environment`, `/environment --playtest` | la lectura del entorno, `PLAYTEST.md` | los pasos que solo tú puedes hacer |
| Auditoría | `/audit` | `AUDIT.md`: errores pequeños corregidos, los graves listados | qué hacer con cada uno de los graves |
| Entrega | `/delivery` | `DELIVERY-GATE.md` | marcar cada casilla tú mismo, hacer la release privada |

### Prueba la demo piloto

El kit incluye Chicken Roundup: especificación, plan, tareas y una lista de comprobación de playtest. **No uses tu mapa real.** Crea un proyecto nuevo y vacío de UEFN, abre Claude Code en su carpeta `Content`, ejecuta `/kit-update` y luego `/demo` (contigo) o `/demo --auto` (la IA aprueba cada paso). Un cronómetro en la página Docs mide la ejecución. Si se detiene en rojo, haz solo lo que indica y continúa.

## La Agent Console

Un único sistema de diseño para todas las páginas: el color indica el estado (verde terminado, ámbar tu turno, rojo bloqueado, cian en curso, gris sin empezar), solo animaciones ligeras, contraste legible, palabras sencillas. Consulta [diseño de la consola](docs/console/DESIGN.md) y [producto de la consola](docs/console/PRODUCT.md).

**Console**, el equipo trabajando (datos de demostración):

![Agent Console](docs/images/agent-console.png)

**Docs**, de la idea a la entrega, con la siguiente acción y lo que te toca a ti:

![Docs page, Plan tab](docs/images/agent-console-docs-plan.png)

**Skills**, lo que te espera y lo que el kit ha aprendido:

![Knowledge page](docs/images/agent-console-skills.png)

**Flow**, la pipeline como tablero, con los tokens por agente:

![Flow page](docs/images/agent-console-flow-of-flows.png)

Además: **Stats** (tiempo y tokens), **Score** (el juego frente a su plan, criterio por criterio), **News** (lo que cambió en el kit), **Models** (enrutamiento gratuito y claves) y **Fab** (¿está listo el paquete del producto?).

## Novedades (v1.108 - v1.125.0)

- **v1.125.0**: una página Ajustes más sencilla, los errores se cierran junto con su tarea, la actualización del kit añade reglas de protección, la pipeline arranca sin la consola, comprobaciones del kit más rápidas y el manual en más idiomas.
- **v1.124.108 a v1.124.162**: la pipeline automática tiene un interruptor de encendido y apagado y otro por cada tarea o release, se limpia sola y rota sus registros; la página Problemas lista solo lo que sigue mal; la página Flujo muestra siempre qué está haciendo la pipeline; la consola y el manual están disponibles en más idiomas (`i18n/`).
- **v1.124.107**: las pruebas del watchdog pasan en una máquina sin Claude Code ni OpenCode instalados (runners de GitHub).
- **v1.124.95**: el kit actúa solo en proyectos de UEFN y detiene solo la consola que inició, nunca un programa que simplemente ocupa el puerto.
- **v1.124.94**: la pipeline automática inicia su propio worker (Claude Code headless u OpenCode, el que esté instalado; ajuste `pipeline.worker`), y dice claramente cuándo falta un programa worker.
- **v1.124.92**: Cod reserva cada paquete del relay mediante script (carpeta running, lease activo, HEARTBEAT, tarea de la roadmap), así la página Tasks es correcta mientras trabaja.
- **v1.124.68**: la página Novedades quita la tarjeta de la game jam y la lista de archivos aparcados se reintenta sola.
- **v1.124.67**: `exit` cierra el servidor de la consola y el guardián de la pipeline, y el error del hook Stop tras una actualización del kit ya no aparece.
- **v1.124.66**: las comprobaciones de release pasan en GitHub: una prueba colgada ya no tumba el runner, la prueba de reset-lab (solo Windows) se omite en otros sistemas.

- **v1.124.61**: correcciones de seguridad en el router: los valores de cabecera ya no pueden partir una respuesta, la reducción del transcript lee el texto en una sola pasada, el control de Origin rechaza un salto de línea final.

- **v1.124.60**: tres modos de coste (paid/mixed/free), la probe de progreso mantiene los paquetes iniciados, custodio de modelos sin límite, caché caliente por worker, guardián/watchdog reparados, una sola ruta de decisión de modelos.

- **v1.119, un agente por área.** Diez agentes son dueños cada uno de una parte de las 807 herramientas del editor (lecturas, niveles y PCG, assets, dispositivos, Scene Graph, Verse y sesiones, UI, efectos y audio, perfilado, Sequencer); el guardián mantiene a cada uno en su área.
- **v1.118, mecánicas.** Un catálogo de 223 mecánicas con `/mechanic find`, `show` y `check`; 90 lecciones de referencia para nueve géneros; controles de accesibilidad en la puerta de entrega; "Aprobar todo" para los paquetes de lecciones; los números de Knowledge siguen al laboratorio.
- **v1.117, UEFN 43.00.** Nuevos nombres de herramientas, detección automática de herramientas nuevas, renombradas y eliminadas, las skills de Epic, `uefn-version-upgrade` para cada release, las skills de quests, perfilado y PCG, la barra del ciclo de cada release en la página Docs, y la consola ve los scripts del worker.
- **v1.116, comprobaciones honestas.** Una comprobación que no pudo mirar se indica como no evaluada y nunca como superada (puerta de entrega, Score, `/kit-doctor`), y un documento de más de 40 KB se lee por partes, no entero.
- **v1.115, guías de género y reglas de diseño.** Guías iniciales para estrategia (tower defense), shooter, deathrun y plataformas, aventura y RPG, simulación y tycoon, además de supervivencia y roguelike; siete recetas de mecánica (loot box, oleadas, tienda, niveles, necesidades, pasos ordenados, puntos de control); reglas breves de diseño para sensación, disposición, cámara y sonido, y enemigos; el botón Motion y la luz de la parte superior vuelven a funcionar.
- **v1.114, estudio y diseño.** `/spec` y `/game-plan` parten del conocimiento del kit y escriben sus fuentes; `/environment` lista lo que solo tú puedes hacer; un único sistema de diseño para todas las páginas de la consola (skill `console-ui` y `ui_lint.py`), pulsos más ligeros, números alineados, sin franjas laterales; la idea y la filosofía en palabras e imágenes.
- **v1.113, de la especificación a las tareas.** `/game-plan`, `/task-list`, `/consistency`.
- **v1.112, parte de una idea.** `/spec` con género, tres variantes y criterios medibles.
- **v1.111, un único flujo para todo lo que compartes.** Lecciones, recetas, skills y pruebas MCP comparten estados y botones.
- **v1.110, página Knowledge por pestañas, LEARN, Checklist Fab.**
- **v1.109, productos Fab, simulador de economía, edición segura** (bloqueo del editor, plan de deshacer, control estático de Verse).
- **v1.108, listo para la jam y página Score**; el kit se actualiza solo desde GitHub.

Cada versión está en [CHANGELOG.md](CHANGELOG.md).

## Primeros pasos

Lee **[el manual](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**: una guía rápida de 15 minutos, la instalación completa (una vez por máquina, luego una vez por proyecto), el equipo, la consola página por página y la solución de problemas. El mismo manual se ejecuta dentro del kit en `http://127.0.0.1:8765/manual/` mientras el servidor de la consola está activo. La instalación tiene algunos pasos manuales a propósito, para que veas qué se instala.

## Estructura del repositorio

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

## Contribuir

Las issues y los pull requests son bienvenidos; consulta [`CONTRIBUTING.md`](CONTRIBUTING.md). Si encuentras un error en el propio kit, abre una issue indicando el agente o hook implicado y qué esperabas frente a lo que pasó. Sigue el [Código de conducta](CODE_OF_CONDUCT.md); informa de los problemas de seguridad en privado como se describe en [`SECURITY.md`](.github/SECURITY.md). Las ideas de diseño para las mecánicas de las Skills están adaptadas de un proyecto de terceros (MIT, ver `THIRD-PARTY-NOTICES.md`).

## Licencia

MIT, ver [`LICENSE`](LICENSE). Úsalo, haz un fork, distribúyelo en la configuración de tu equipo.
