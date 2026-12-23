<!-- i18n: lang=es-419 source=docs/manual/commands.md version=1.124.130 reviewed=no srcsha=ac2551dad030 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/commands.md">docs/manual/commands.md</a>.</em></p>

# Todos los comandos

Escribe un comando en el chat de Claude Code. Un comando nunca se ejecuta por sí solo: lo escribes tú, y cada cambio sigue esperando tu aprobación. Esta lista se escribe a partir de los archivos de comandos, así que siempre es la real.

## De la idea al juego, en orden

| Comando | Qué hace | Cuándo |
|---|---|---|
| `/spec [idea or material] [--new-idea] [--improve N] [--jam] [--days N] [--theme "..."]` | Empieza un juego desde una idea, o itera su especificación: género, idea puntuada, bucle de 5 líneas, spec v0, riesgos técnicos, una aprobación | Tienes una idea, o ninguna: empieza aquí. |
| `/mechanic find WORDS | show ID | check ID ID ...` | Busca una mecánica de juego (qué necesita, sus parámetros, casos límite, errores, cómo lo hace UEFN) o comprueba un conjunto de mecánicas antes de construirlas | Estás eligiendo qué hace el juego: busca una mecánica, o comprueba un conjunto antes de construir. |
| `/game-plan [--jam]` | Convierte la especificación aprobada en los principios (CONSTITUTION.md) y el plan técnico (PLAN.md), con una aprobación | La especificación está aprobada. |
| `/task-list` | Divide el plan aprobado en tareas (T-xxx) con criterios verificables, historias, dependencias y marcas de paralelismo, listas para el coder | El plan está aprobado. |
| `/consistency` | Comprobación de coherencia de solo lectura entre especificación, plan y tareas, con una gravedad por hallazgo, antes de construir o después de un cambio | Antes de construir: ¿concuerdan la especificación, el plan y las tareas? |
| `/environment [--playtest]` | Comprueba el entorno del juego planeado (solo lectura), corrige lo seguro, lista lo que solo puede hacer el propietario y después la lista de comprobación del playtest | Antes de construir y antes del playtest. |
| `/audit [fix]` | Audita el juego terminado en busca de errores: corrige por sí solo los menores dentro de los límites y lista los graves para el propietario | Una build está lista: compruébala según las reglas, Fab y el cumplimiento de la isla. |
| `/delivery` | Antes de la entrega: la lista de lo que solo puede hacer el propietario, la release privada, la comprobación de memoria con las marcas del propietario y después el playtest | Antes de la release privada. |

## Ver trabajar al kit

| Comando | Qué hace | Cuándo |
|---|---|---|
| `/demo [--auto]` | Todo el flujo del kit sobre un juego piloto, de la idea al playtest, con cronómetro: /demo contigo, /demo --auto sin una sola pregunta | Quieres ver el flujo completo sobre un juego piloto, en un proyecto de prueba nuevo y vacío. |

## Fab y jam

| Comando | Qué hace | Cuándo |
|---|---|---|
| `/fab-check` | Ejecuta todas las comprobaciones de Fab sobre este producto, propone una corrección para cada problema y aplica las que elija el propietario |  |
| `/concept-card` | Puntúa una idea de juego según los siete criterios de jam de Epic más viabilidad y alcance (sobre 100) y escribe la tarjeta de concepto |  |
| `/jam-check` | Comprueba una entrada de jam antes de entregarla (cabeceras de Verse, nombres de assets y longitud de ruta, diario de desarrollo, tarjeta de concepto) más la lista del manual |  |
| `/devlog` | Escribe el diario de desarrollo de la jam (qué se construyó, día a día, y cómo se usó la IA) a partir de los registros del kit |  |
| `/text-scan` | Escanea los textos de publicación en busca de emoji, Unicode decorativo y caracteres invisibles |  |
| `/ui-kit-check` | Comprueba que el Verse UI Kit de Epic y su AGENTS.md estén instalados, y si Epic cambió la guía |  |

## Verse y el editor

| Comando | Qué hace | Cuándo |
|---|---|---|
| `/verse-check` | Pide a la UEFN abierta que compile el proyecto Verse y detalla limpio / errores / no analizado |  |
| `/verse-map` | Construye o actualiza el mapa de Verse (índice, fichas de componentes, símbolos, cableado) para no tener que releer nada |  |
| `/editor-changes` | Lo que los agentes cambiaron en el editor abierto, sesión a sesión, y un plan para deshacer la sesión más reciente |  |
| `/mcp-snapshot` | Mapea ahora el MCP de UEFN (el kit también lo hace solo) y muestra lo nuevo |  |
| `/learn-map` | Aprende ahora del código Verse, los documentos del proyecto y los dispositivos del nivel, una porción cada vez con un agente nuevo por porción; encola propuestas de skills; informa dónde los documentos no coinciden con el código |  |
| `/performance [memory | spatial | trace]` | Mide el mapa abierto con el profiler durante una sesión de juego y escribe Claude/docs/PERFORMANCE.md (métricas frente al presupuesto, peores zonas, correcciones); nunca cambia el mapa | El mapa va lento o pesa: mídelo en una sesión de juego (nuevo, todavía no probado en un mapa real). |

## Seguridad y continuidad

| Comando | Qué hace | Cuándo |
|---|---|---|
| `/restore-point` | Puntos de restauración para el código Verse y los documentos: crear uno, ver qué cambió desde entonces, o deshacer |  |
| `/handoff` | Escribe un HANDOFF.md breve para que una sesión nueva (u otro modelo) continúe sin releer todo |  |

## El propio kit

| Comando | Qué hace | Cuándo |
|---|---|---|
| `/kit-update` | Actualiza este proyecto a la versión más reciente del kit ahora; con --fetch descarga primero la última release de GitHub |  |
| `/kit-doctor` | Comprueba la salud del kit de este proyecto y repara problemas comunes (versiones, hooks, copias de seguridad .verse, ruta del segundo cerebro) |  |
| `/riavvia-server` | Reinicia el servidor de la Agent Console de este proyecto (después de una actualización del kit, o cuando una página dice que el servidor aún no tiene ruta) |  |

## Otros

| Comando | Qué hace |
|---|---|
| `/learn-slice` | Una porción del aprendizaje (género, un lote de código, un lote de documentos, los dispositivos o el blueprint); lo ejecuta /learn-map, con un agente nuevo por porción |
| `/pieces` | Divide una tarea grande en piezas pequeñas, cada una en una sesión corta nueva; los fallos se dividen de nuevo o se reintentan con otros modelos, nunca se detiene |
| `/relay` | Sé el worker del buzón: consulta Claude/relay/inbox, ejecuta hasta 5 comandos en paralelo (relay_plan.py), responde en outbox (o muestra el estado con `status`) |
| `/release-run` | Ejecuta una release de principio a fin desde las filas de ROADMAP: crea los paquetes del relay, el bucle pm_routine/integrate/gate/task_status, se detiene con un resumen |
| `/verse-test` | Flujo de pruebas de Verse dentro del juego: escribe las pruebas, ejecútalas en una sesión, lee los resultados |

## Dos formas de ver funcionar el flujo

- `/demo`: la ronda completa sobre un juego piloto (idea, especificación, plan, tareas, entorno, build, auditoría, entrega), preguntándote en cada aprobación.
- `/demo --auto`: la misma ronda, sin preguntas: la IA aprueba por ti y lo anota. La página Docs muestra el reloj.
