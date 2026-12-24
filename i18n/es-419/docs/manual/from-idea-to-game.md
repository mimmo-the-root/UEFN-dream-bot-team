<!-- i18n: lang=es-419 source=docs/manual/from-idea-to-game.md version=1.124.130 reviewed=no srcsha=fff83aa9cc5f -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/from-idea-to-game.md">docs/manual/from-idea-to-game.md</a>.</em></p>

# De una idea a un juego jugable

El camino completo de un juego nuevo en el kit, paso a paso: lo que escribes, lo que escribe Claude, lo que decides y lo que ves en la página Docs. Es el mismo camino en un proyecto normal y en una game jam.

## El camino de un vistazo

| Paso | Escribes | Claude escribe | Decides tú | La página Docs muestra |
|---|---|---|---|---|
| 1. Idea y género | `/spec "a farm game: round up the chickens"` | la tarjeta de la idea, tres variantes con una puntuación | el género, la variante | pestaña **Idea**, con la puntuación y la insignia del género |
| 2. Especificación | (el mismo comando) | `GAME-SPEC.md`: bucle en cinco líneas, historias, criterios de éxito, riesgos | una aprobación para la especificación y la puntuación juntas | pestaña **Spec**, con las historias y los niveles de riesgo |
| 3. Principios y plan | `/game-plan` | `CONSTITUTION.md` y `PLAN.md` | una aprobación del plan | pestaña **Plan**, un bloque por historia |
| 4. Tareas | `/task-list` | la tabla Tasks de `ROADMAP.md` | nada, salvo que quieras reordenar | pestaña **Roadmap**, la siguiente tarea arriba |
| 5. Comprobación | `/consistency` | un informe de solo lectura, de CRITICAL a LOW | qué corregir primero | la banda de la siguiente acción |
| 6. Entorno | `/environment` | una lectura de solo lectura, luego las correcciones seguras | cerrar o reabrir UEFN, los pasos que solo tú puedes hacer | pestaña **Status** |
| 7. Build y playtest | `/environment --playtest`, luego el coder | `PLAYTEST.md`, tareas de regresión | qué es un error, qué está bien | pestañas **Bugs** y **Roadmap** |
| 8. Auditoría | `/audit` | `AUDIT.md`: errores menores corregidos solos, el resto listado | cada hallazgo grave | pestaña **Bugs** |
| 9. Entrega | `/delivery` | `DELIVERY-GATE.md` | marcas cada casilla, escribes el % de memoria, publicas en privado | pestaña **Status** |

Puedes parar después de cualquier paso. Cada archivo es texto plano en `Claude/docs/`, así que puedes leerlo o editarlo con cualquier editor.

## Pasos 1 y 2: `/spec`

`/spec` parte de una idea: la tuya, o tres que Claude propone a partir de las skills de género y, en una jam, del tema. **Antes de proponer nada estudia**: el segundo cerebro, las lecciones de género que el kit ha aprendido, las skills de retención y de competidores, las skills de viabilidad (trampas de dispositivos, dispositivos de nivel, contratos MCP) y las recetas probadas. Lo que encuentra se escribe bajo *Sources consulted* en la especificación; "none found" es una respuesta honesta y la comprobación avisa cuando la sección está vacía.

Después pide lo mínimo (la idea, **cuántos jugadores**, la duración de la ronda, el tema, los días que quedan), te pide confirmar el género, puntúa tres variantes (los 70 puntos del jurado más 30 de construibilidad) y escribe el bucle: **Action, Rule, Reward, End, Replay**. La especificación dice qué y por qué, nunca cómo. La lista de calidad, `spec_check.py`, es su prueba: una primera historia que sea todo el bucle con una prueba que puedes hacer jugando, criterios de éxito medibles, una tabla de riesgos, ninguna pregunta abierta. Por debajo de 60 puntos puedes seguir: lo fuerzas, y queda anotado.

![Pestaña Idea](images/shot-docs-idea.png)

![Pestaña Spec](images/shot-docs-spec.png)

## Paso 3: `/game-plan`

Solo con una especificación aprobada (`python spec_check.py --gate`). Escribe la **constitución** (principios con su motivo y fuente, palabras prohibidas, nombres y presupuesto, y el bloque de **Autorreparación**: qué errores pequeños puede corregir el kit por sí solo, con 3 intentos por error y 10 correcciones por sesión) y el **plan**: por historia, los dispositivos (una receta probada, una skill documentada, o "explore": pruébalo primero), los archivos Verse, los assets (presentes, importar, crear), los pasos manuales que solo puedes hacer tú, el orden de construcción en dos pasadas con una muestra probada primero sola, y la primera tarea que reduce cada riesgo. El estudio también va primero aquí.

![Pestaña Plan](images/shot-docs-plan.png)

## Pasos 4 y 5: `/task-list` y `/consistency`

`/task-list` convierte el plan en tareas, cada una con una prueba que puedes hacer jugando, la historia a la que sirve, aquello de lo que depende y lo que puede ejecutarse en paralelo. Las tres primeras tareas cubren los riesgos altos. `/consistency` se puede ejecutar en cualquier momento: nunca cambia un archivo, y lista lo que no encaja (una historia sin tarea, una tarea sin prueba, una palabra que la constitución prohíbe). Un conflicto con la constitución es siempre CRITICAL.

![Pestaña Roadmap](images/shot-docs-road.png)

## Pasos 6 y 7: `/environment` y el playtest

`/environment` lee el plan y te dice, sin tocar nada, qué assets faltan por importar o crear y qué solo puedes hacer tú (Beta Access, Python scripting, el toolset MCP). La escenografía del mapa (la tabla `## Environment` del plan: suelo, cielo y luz, props, sonido, límite) forma parte del juego: después de la lectura se construye en el mapa fila a fila y cada fila se marca `built` solo después de releerla. Se guarda un punto de control de Lore antes del primer playtest. `/environment --playtest` escribe `PLAYTEST.md` a partir de la especificación: por historia, lo que esperas y lo que observas; por criterio de éxito, una casilla. Una fila fallida se convierte en una tarea de regresión; un error pequeño sigue el bloque de Autorreparación.

## Jugadores y ajustes de la isla

El número de jugadores se pregunta en el paso 1 y se escribe en la especificación (`Players:`, `Teams:`): un juego multijugador no se puede arreglar después. `/game-plan` escribe luego una tabla de **Island settings** (máximo de jugadores, mínimo de jugadores para empezar, equipos, ronda, reaparición, unirse en curso). La mayoría se configuran a mano en UEFN Island Settings: `/environment` te los lee uno por uno, y la lista de comprobación del playtest tiene los casos con 1 jugador y con todos ellos. La comprobación bloquea un plan cuyo máximo de jugadores es menor que el de la especificación.

## Revisión después de cada paso

Cada paso lo comprueba su script y después lo lee con ojos nuevos un segundo agente (`intent-reviewer`, `qa-regression`) antes de que decidas. Lo que necesita una decisión llega a ti como pregunta. Si cambias la especificación, el plan y las tareas se marcan como pendientes de rehacer.

## Pasos 8 y 9: `/audit` y `/delivery`

Cuando la build está terminada, `/audit` busca errores. Los pequeños de la lista de la constitución los corrige el kit (3 intentos por error, 10 por auditoría, con un punto de restauración); un error que rompe un criterio de éxito o toca la especificación **nunca** se corrige solo: llega a ti con una recomendación. `/delivery` escribe `DELIVERY-GATE.md`: lo que Claude no puede hacer (Beta Access, Python scripting, Island settings, los pasos manuales), la release privada, y la memoria que lees en UEFN: `Memory used: NNN MB` (UEFN 43.00 la comprueba en cada cook, límite 300 MB) o el porcentaje más antiguo. **Solo tú marcas las casillas.** Al llegar al límite bloquea, al 85% del límite avisa. La puerta tiene una sexta sección de diez comprobaciones de accesibilidad en lenguaje sencillo (texto legible, nada solo por color, sin parpadeos rápidos, ninguna acción solo con pulsación larga, tiempo suficiente, un inicio indulgente, y demás). `/performance` mide antes el mapa abierto con el profiler, y escribe `PERFORMANCE.md`. Tras un buen playtest el juego se entrega y el ciclo vuelve a empezar: nuevas ideas, `/spec`, `/game-plan`, `/task-list`.

## Leer la página Docs

La página mantiene su cabecera y los tres anillos de progreso (Roadmap, Bug fixing, Release status). Debajo:

- **Next action**: lo único que hay que hacer ahora, en un orden fijo (Found, Advice, Then, y al final la Question para ti), con un botón **Copy command** (pégalo en el chat). Cuando todo lo que Claude podía construir está construido y solo espera tu playtest, dice "Your turn".
- **Pestañas** Idea, Spec, Plan, después Roadmap, Bugs, Status, Documents. Un punto indica en qué paso está cada una: gris = sin empezar, ámbar = este ahora, verde = hecho. Los proyectos antiguos que ya tienen tareas y no tienen especificación de juego no ven las tres primeras pestañas.
- **Documents** tiene una tarjeta por archivo; los archivos nuevos llevan una insignia NEW, y un archivo que aún no existe dice "not created yet".
- La página sigue a los archivos y se redibuja en unos cinco segundos.

![Pestaña Documents con la tarjeta de la demo piloto](images/shot-docs-docs.png)

## La demo piloto: Chicken Roundup

La demo es el kit entero en funcionamiento, sobre un juego pequeño construido a partir del ejemplo de granja de Epic. Hace la **ronda completa**: idea, especificación (preguntando antes el número de jugadores), plan con los Island settings, tareas, la comprobación del entorno, el mapa construido en UEFN tarea a tarea, la auditoría con el escaneo de cumplimiento de Fab y de la isla, la lista de entrega y la lista de comprobación del playtest. Se detiene antes de la release privada y de la publicación, que son tuyas.

Hay dos formas de ejecutarla y el trabajo es exactamente el mismo: **`/demo`** te pregunta en cada aprobación, **`/demo --auto`** nunca se detiene a preguntar (la IA aprueba cada punto en tu nombre y lo escribe junto a la aprobación). Un cronómetro corre desde el inicio hasta el momento en que todo está listo; la página Docs muestra el total en grande y, más pequeña, la fase que está en marcha con su propio tiempo. Útil para medir un vídeo promocional.

**No la ejecutes en tu mapa real.** La demo necesita un proyecto de prueba:

1. En UEFN crea un **proyecto nuevo y vacío** solo para pruebas (Fortnite > Create).
2. Abre Claude Code en su carpeta `Content` y responde **map** cuando el kit pregunte si debe instalarse.
3. En la página Docs, pestaña **Documents**, pulsa **Copy /demo** o **Copy /demo --auto** y pégalo en el chat. Eso es todo.

La demo se niega cuando el proyecto ya tiene tu propia especificación, un plan o tareas, y nunca sobrescribe un archivo. Para ejecutarla otra vez en el mismo proyecto de prueba, basta con volver a ejecutarla: los archivos de la demo anterior se mueven a `_to_delete`. Nunca lanza UEFN y nunca borra nada.

## Cuando algo no está claro

- La especificación dice "not ready": ejecuta `python spec_check.py` desde `Claude/hooks` y lee las líneas BLOCK.
- `/game-plan` se detiene en la puerta: la especificación no tiene aprobación, o tiene una pregunta abierta. Corrígelo con `/spec`.
- Falta una pestaña: el proyecto tiene tareas y no tiene `GAME-SPEC.md`; ejecuta `/spec` o la demo en un proyecto de prueba.
