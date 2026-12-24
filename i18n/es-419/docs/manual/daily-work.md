<!-- i18n: lang=es-419 source=docs/manual/daily-work.md version=1.124.130 reviewed=no srcsha=bb9195e5483f -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/daily-work.md">docs/manual/daily-work.md</a>.</em></p>

# Un día de trabajo

Cómo hablar con el equipo, cómo pasa una tarea de la idea a terminada, y qué se ejecuta solo después de un playtest.

## Llamar a un agente

Dentro de una sesión abierta en la carpeta `Content/` del proyecto puedes:

- pedirlo con palabras sencillas: *usa el agente coder para implementar el punto de control de reaparición*;
- nombrar al agente para estar seguro de que es el que responde: `@"coder (agent)" implementa el punto de control de reaparición`;
- o simplemente describir la tarea y dejar que Claude elija el agente según la descripción de cada uno.

## Empezar un juego nuevo: desde la idea

¿Quieres ver primero el camino completo? Ejecuta `/demo` (contigo) o `/demo --auto` (sin preguntas) en un proyecto de prueba nuevo y vacío (nunca en tu mapa real): construye un ejemplo terminado, Chicken Roundup, y lo cronometra. Los detalles están en *De una idea a un juego jugable*.

Un juego nuevo empieza con una idea, tuya o de Claude. No necesitas un documento de diseño: bastan unas pocas frases.

1. **Crea un proyecto de UEFN nuevo y vacío.** Abre una sesión desde su carpeta `Content`. El kit pregunta si es un mapa o un producto Fab; responde **mapa**, da tu sí y espera a que termine la configuración.
2. **Dale a Claude la idea.** Hay dos formas, y puedes mezclarlas.
   - *Tienes una idea.* Dila con palabras sencillas: qué hace el jugador, dónde y por qué es divertida. Por ejemplo: "una carrera de 4 jugadores por un templo que se derrumba, gana el último en pie, rondas de tres minutos".
   - *Todavía no tienes ninguna.* Pide algunas: "dame 5 ideas de juego para UEFN que dos personas puedan terminar en 4 días", y añade lo que te importa (un género, un tema, en solitario o en equipo, móvil o no). Claude usa las skills de género y lo que el kit sabe sobre retención y sobre lo que UEFN puede hacer de verdad. No te quedes con la primera respuesta: pide variaciones, una versión más pequeña, o una mezcla de dos.
3. **Ejecuta `/spec`.** Parte de tu idea (o propone tres), pide lo mínimo (idea, jugadores, duración de la ronda, tema, días que quedan), y te da el género para confirmar: el género es tu decisión, y en una jam se propone a partir del tema. Después puntúa tres variantes sobre 100 con la tarjeta de concepto (siete criterios de calidad, más si UEFN puede hacerlo y si encaja en el tiempo que tienes). Por debajo de 60 te dice cómo subir la puntuación; puedes seguir igualmente, y esa decisión es tuya.
4. **Escribe el bucle y aprueba la especificación.** Con la variante ganadora, `/spec` escribe el bucle jugable en cinco líneas (acción, regla, recompensa, fin, por qué vuelves a jugar), y luego `Claude/docs/GAME-SPEC.md`: una primera historia que es todo el bucle, de tres a cinco criterios de éxito medibles, cada elección que hizo por ti (supuestos), lo que queda fuera, y una tabla de riesgos técnicos (lo que la API no puede hacer, pasos que debes hacer a mano como las referencias `@editable`, los assets, el rendimiento). `python Claude/hooks/spec_check.py` es la lista de pruebas de la especificación: debe decir *Spec is ready*. Apruebas una vez, especificación y puntuación juntas. Una mecánica nueva más adelante es una historia nueva, y un cambio en una especificación aprobada te vuelve a preguntar.
5. **Ejecuta `/game-plan`.** Solo con una especificación aprobada. Escribe `CONSTITUTION.md` (las reglas que nunca cambian: nombres, presupuesto, lo que está prohibido, qué errores pequeños puede corregir el kit por sí solo) y `PLAN.md`: una sección por historia con los dispositivos (una receta probada, una skill documentada, o algo que probar primero en un proyecto de prueba), los assets que de verdad existen, los pasos que solo puedes dar tú, y el orden de construcción en dos pasadas. Apruebas una vez.
6. **Ejecuta `/task-list`.** Divide el plan en tareas en `ROADMAP.md`, cada una con una prueba que puedes hacer jugando, la historia a la que pertenece, aquello de lo que depende y lo que puede ir en paralelo. Las tres primeras tareas reducen las partes más arriesgadas. `/consistency` es la comprobación de solo lectura de especificación, plan y tareas en cualquier momento; una tarea o un plan que va contra la constitución es un hallazgo CRITICAL y nunca se discute.
7. **Ejecuta `/environment` antes de construir.** Lee el plan y te dice, sin cambiar nada, qué assets faltan por importar o crear, cuáles pasos manuales son tuyos, y qué solo puedes hacer tú (Beta Access, Python scripting, el toolset MCP). Las correcciones seguras se hacen de inmediato; cerrar o reabrir UEFN se pregunta primero, y se guarda un punto de control de Lore antes del primer playtest.
8. **Construye la primera versión jugable y haz playtest.** Pide al coder la primera tarea del plan, y deja que se ejecuten las comprobaciones (`/verse-check`). `/environment --playtest` escribe `PLAYTEST.md` a partir de la especificación: por historia lo que esperas y lo que observas, y por criterio de éxito una casilla. Una fila fallida se convierte en una tarea de regresión; los errores menores siguen el bloque de Autorreparación de la constitución. Después, el flujo normal de abajo toma el relevo.

Si cambias de opinión, dilo en el chat y pide al planner que actualice `ROADMAP.md`: el plan te sigue a ti, no al revés.

## La primera sesión en un proyecto

Pide **project-bootstrap**. Si ya hay código, en unos minutos escribe un mapa del proyecto (`SPEC.md`), una lista de errores con un orden de corrección (`BUGS.md`) e ideas de retención (`RETENTION-NOTES.md`). Con un proyecto vacío te hace preguntas y escribe las respuestas en `ROADMAP.md` y `STATUS.md`. Nunca inventa lo que no dijiste. Úsalo una vez; las sesiones siguientes usan el flujo normal de abajo.

## El flujo normal

1. Abre el proyecto en UEFN y luego inicia `claude` en su carpeta `Content/`.
2. Pide al **coder** lo que necesitas.
3. Deja que **qa-regression** revise los registros, o que se ejecute solo después de un playtest.
4. Antes de cerrar, pide a **planner-docs** que actualice `STATUS.md`.
5. La próxima vez, di *lee el estado del proyecto* y Claude sabe por dónde lo dejaste.

## Primero el plan: ROADMAP y STATUS

Todo el equipo sigue un mismo orden: **petición, tarea abierta, código, revisión, tarea cerrada.** Nadie escribe código antes de que exista una tarea.

La tabla `Tasks` de `ROADMAP.md` es la única fuente de verdad.

| ID | Funcionalidad | Estado | Criterios de aceptación | Prioridad |
|---|---|---|---|---|
| T-014 | Doble salto | Done | El jugador puede saltar una segunda vez en el aire, una vez por caída | MVP |
| T-015 | Storm shrink fase 2 | In progress | El radio de la tormenta es el 50% en el minuto 3 | MVP |
| T-016 | Interfaz de clasificación | To do | Se muestran los 5 mejores jugadores al final de la ronda | Later |

Solo **planner-docs** añade una fila, la edita o la marca como **Done**, y solo después de que el coder tenga dos veredictos PASS. El coder puede mover una fila entre To do, In progress y Blocked, nada más.

Una petición de funcionalidad, paso a paso:

1. Dices *añade un doble salto*. Todavía no hay ninguna tarea que coincida.
2. El coder se detiene y pide una línea de criterios de aceptación en lugar de adivinar.
3. El planner abre la tarea T-014.
4. El coder la marca como In progress y pregunta a **intent-gate** si los criterios son lo bastante concretos. Si no lo son, la pregunta llega a ti, no a la mejor suposición del coder.
5. El coder escribe el código y lo compila.
6. **intent-reviewer** comprueba que el resultado coincide con los criterios, después **compliance-reviewer** comprueba las reglas mecánicas del kit. Cualquiera de los dos puede devolver el trabajo.
7. El planner marca la tarea como Done y actualiza `STATUS.md`. Antes de una release, **release-gate** comprueba que cada tarea MVP esté Done.

> **Nota** `growth-manager`, `second-brain-librarian` y las correcciones pequeñas que viven en `BUGS.md` no necesitan una tarea. La regla 13 de `~/.claude/CLAUDE.md` marca la línea exacta.

## Las reglas base

Algunas reglas viven en `~/.claude/CLAUDE.md` y se aplican a todos los proyectos sin repetirse en cada uno:

- **Nombres:** el contenido nuevo en carpetas `custom_*`, carpetas del Outliner con el nombre de las zonas del mapa, dispositivos con el nombre `<DeviceType>_<Function>`.
- **Un solo logger:** un único patrón `DebugLoggingEnabled`. Cuando los registros no bastan, el primer paso es añadir registros, no adivinar.
- **Siempre multijugador:** el coder y el agente de QA razonan sobre la autoridad y varios jugadores, no solo sobre la vista previa en solitario.
- **Rendimiento:** el bootstrap marca el trabajo por tick, los bucles sin límite y las llamadas a API obsoletas; QA marca las caídas de FPS en el playtest.
- **Máquinas de estados** para la lógica por fases.
- **Un comentario de cabecera** en cada archivo Verse con una descripción al día en inglés, la fecha real y la versión. No guarda historial de cambios: cada cambio se escribe como una línea en `Claude/logs/verse-changes.jsonl` (qué cambió, por qué, el resultado), junto a `verse-errors.jsonl`. En la primera sesión tras la actualización, el kit mueve las líneas de historial antiguas de las cabeceras existentes a `Claude/docs/archive/`; el código nunca se toca.
- **Un stand DemoDisplay** para cada dispositivo Verse propio, con sus dispositivos colocados en él. Los dispositivos cuya posición importa para la jugabilidad se quedan donde están.
- **Un archivo que no se puede borrar se aparca, no se fuerza:** cuando un archivo tiene que irse (sustituido en una actualización, obsoleto, un resto de prueba) y el equipo no puede borrarlo, se mueve a una carpeta `_to_delete` en la raíz del proyecto, dentro de una subcarpeta con fecha, y te lo indica. Vacías esa carpeta cuando estés seguro. Lo mismo vale para el kit cuando se actualiza.
- **Los dispositivos de apoyo fuera de la zona de juego,** agrupados en su stand, para que los jugadores nunca los vean ni los alcancen.

## Después de cada playtest

Claude Code tiene hooks: comandos que se ejecutan cuando ocurre un evento. El kit usa uno que se dispara al terminar un playtest. El servidor MCP expone una única herramienta genérica, así que el hook no puede distinguir una parada de cualquier otra llamada por su nombre. Un pequeño script lee la llamada y actúa solo cuando de verdad es una parada del juego. Después, por sí solo:

1. **qa-regression** lee los registros y añade cualquier problema a `BUGS.md`, en "Newly reported";
2. **planner-docs** actualiza `STATUS.md` y ordena los errores nuevos;
3. todo se escribe también en `Claude/logs/`.

Cualquier otra llamada MCP sale de inmediato y no cuesta nada.

> **Consejo** Una vez por proyecto, haz un playtest y comprueba que aparece un registro en `Claude/logs/` solo cuando lo **paras**. Durante las primeras semanas, lee `BUGS.md` y los registros de vez en cuando, para corregir un informe que estuviera mal.

## Sesiones largas y traspasos

Una sesión larga se ralentiza y se encarece porque la conversación se llena. Tres hábitos la mantienen sana:

- **`/handoff`** escribe una nota breve, `Claude/docs/HANDOFF.md` (objetivo, lo hecho y verificado, archivos tocados, lo que falló, los siguientes pasos). Después ejecuta `/clear` (o cambia de modelo con `/model`) e inicia la sesión nueva con "lee Claude/docs/HANDOFF.md y continúa". La sesión nueva lee una página, no toda la conversación antigua.
- **`/compact` con instrucciones**, por ejemplo `/compact keep the plan, the failing builds and the files we changed; drop the exploration`. Sin instrucciones, el resumen conserva lo que adivina que importa.
- **`/rewind`** (o pulsa Esc dos veces) vuelve a un punto anterior, en el código, en la conversación o en ambos. Solo deshace las ediciones que Claude hizo con sus propias herramientas de archivos: los cambios hechos con comandos de shell, por agentes ayudantes, o por ti fuera de Claude Code no se deshacen. Los puntos de restauración del proyecto (`/restore-point`) y Git cubren esos casos.

Si dejas una sesión funcionando de noche con UEFN abierto, Claude Code puede esperar a que se resuelvan los errores de "overloaded" en lugar de detenerse. Define `CLAUDE_CODE_RETRY_WATCHDOG=1` (necesita un Claude Code reciente, 2.1.186 o posterior) y, para limitar la espera, `CLAUDE_CODE_RETRY_WATCHDOG_MAX_WAIT_MS=1800000` (30 minutos; 2.1.295 o posterior). El ordenador y UEFN deben seguir despiertos y abiertos, y un error sobre un límite de gasto sigue parando la ejecución.

## Cambios arriesgados: las pruebas de "terminado" van antes que el código

Para un cambio que puede romper algo, pide primero las pruebas de "terminado" antes que el código: se escriben en `tests/acceptance/`, se ejecutan una vez y se ven fallando, y solo entonces empieza el trabajo. El trabajador no puede editarlas después (una regla de denegación), así que no puede hacer que el cambio pase cambiando lo que significa "pasar". Una prueba equivocada la cambia el planner, no quien hace el trabajo.

Para comprobar el resultado ejecutando de verdad el kit, usa la skill `verify`: un clon limpio, una instalación en una carpeta desechable, la consola iniciada, cada página cargada y dos casos que deben fallar.

## Un paquete está terminado solo cuando su archivo está en `relay/done`

Los trabajadores de modelos gratuitos pueden olvidar lo que hicieron. El kit da a cada trabajador las mismas cuatro líneas: escribe paquete, objetivo y pasos que quedan al principio del registro nocturno; marca commit, resultado en `relay/outbox`, mover a `relay/done`, fila de la roadmap Done, en ese orden; escribe `STOPPED AT <step>` antes de parar; al empezar, lee las últimas 20 líneas del registro nocturno y `relay/running` primero. El watchdog refuerza esto: un paquete en ejecución que ya tiene su resultado y un commit se cierra, no se reinicia; con resultado pero sin commit se retiene y se registra hasta que tú o Cod lo revisen.

## Consultar una mecánica antes de construirla

Antes de que el coder escriba una mecánica, `/mechanic find WORDS` y `/mechanic show ID` imprimen su ficha: qué necesita, los rangos habituales de parámetros, los casos límite, los errores que se encuentran, notas de equilibrio y accesibilidad, y la línea sobre cómo lo hace UEFN (un dispositivo, Verse, o ninguna forma directa; cada línea indica si se comprobó en el editor). `/mechanic check ID ID ...` toma el conjunto que elegiste y lista lo que olvidaste (una mecánica que necesita otra), lo que choca, los sistemas que construyes una vez para varias mecánicas, un coste aproximado y la primera porción que construir. El catálogo tiene 223 mecánicas de un conjunto de datos abierto (dominio público) y una columna de UEFN que crece a medida que se comprueban los dispositivos.

## Cuando Epic lanza un UEFN nuevo

Aproximadamente cada 15 días. La skill `uefn-version-upgrade` es la rutina: guarda los archivos digest de Verse antes de actualizar, compáralos después (`digest_diff.py`), lee lo que las herramientas aprendieron por sí solas (Knowledge, *Editor tools*: herramientas nuevas, renombradas, reformuladas y eliminadas, también las de actualizaciones silenciosas), conserva de las notas de la release solo lo que afecta al kit, y escribe un archivo corto por release. Un proyecto hecho con una versión anterior se construye primero, y se lee el primer error, no el último.

## Comandos que se ejecutan sin preguntar

Los proyectos nuevos vienen con una lista corta de comandos preaprobados en `.claude/settings.json`: las comprobaciones de solo lectura del kit (`verse_check`, `verse_map`, `text_scan`, `agent_cost`, y `ui_kit_check` con `--check` o `--diff`, ejecutadas con `py -3`, `python` o `python3`) y los comandos de Git de solo lectura `git status`, `git diff` y `git log`. Todo lo que escribe, borra o publica sigue preguntándote. Los proyectos creados antes de la 1.105.0 mantienen sus propios ajustes sin tocar: para tener la misma comodidad, copia la lista `allow` de `project-template/.claude/settings.json` del kit en el archivo de tu proyecto, o añade las reglas una a una con `/permissions`.

## Muchos proyectos a la vez

El `STATUS.md` de cada proyecto tiene el mismo formato, así que un script corto puede recorrer todas tus carpetas de proyecto y construir una sola tabla con la última actualización, el siguiente paso y los problemas abiertos. El kit no lo incluye porque depende de cómo organices tu disco.
