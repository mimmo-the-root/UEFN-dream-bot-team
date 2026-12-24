<!-- i18n: lang=es-419 source=docs/manual/your-team.md version=1.124.130 reviewed=no srcsha=68ea7e0f12a8 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/your-team.md">docs/manual/your-team.md</a>.</em></p>

# Tu equipo

Treinta y cinco agentes, cada uno con un trabajo concreto, para que quien escribe nunca sea quien aprueba.

No necesitas recordarlos a todos. En el trabajo diario hablas con Claude, y él llama al agente adecuado. También puedes pedir uno por su nombre.

## Cómo llamar a un agente

- Con palabras sencillas: *usa el agente coder para añadir el punto de control de reaparición*.
- Por nombre, lo que garantiza el relevo: `@"coder (agent)" añade el punto de control de reaparición`.
- O simplemente describe la tarea. Claude puede elegir el agente según la descripción de cada uno.

## El recorrido de una tarea

Cada cambio sigue las mismas cinco etapas, que se ven en directo en la consola:

1. **planner-docs** abre una tarea en la hoja de ruta con sus criterios de aceptación.
2. **intent-gate** comprueba que la tarea es lo bastante concreta para construirla sin adivinar.
3. **coder** escribe el código y lo compila.
4. **intent-reviewer** comprueba, línea por línea, que el resultado coincide con los criterios de aceptación.
5. **compliance-reviewer** comprueba las reglas mecánicas del kit: registros, nombres, autoridad multijugador y demás. Solo entonces **planner-docs** marca la tarea como Done.

> **Nota** El coder nunca cierra su propia tarea. Antes deben aprobarla dos revisores independientes.

## Los agentes y sus modelos

El coste importa. El kit pone el modelo más barato en el trabajo que es sobre todo comprobación o contabilidad, y el más potente donde hacen falta juicio y código.

| Agente | Modelo | Qué hace |
|---|---|---|
| project-bootstrap | Sonnet | Úsalo una vez, al inicio de un proyecto: mapea el código existente o hace las preguntas para uno nuevo. |
| planner-docs | Haiku | Es dueño de la hoja de ruta y del estado. Abre y cierra tareas. |
| intent-gate | Haiku | Comprueba que la tarea está clara antes de escribir código. |
| coder | Sonnet | Escribe y corrige código, en un bucle de compilar y corregir. |
| coder-prep | Sonnet | Ayudante interno: escribe en paralelo un área independiente de código. |
| intent-reviewer | Sonnet | Primera puerta de revisión: ¿hace lo que pidió la tarea? |
| compliance-reviewer | Haiku | Segunda puerta de revisión: ¿sigue las reglas del kit? |
| qa-regression | Sonnet | Encuentra regresiones y errores no vistos después de los cambios y los playtests. |
| release-gate | Sonnet | Sí o no antes de una release, según los documentos del propio proyecto. |
| codebase-auditor | Sonnet | Auditoría independiente de todo el código, a petición. |
| skill-reflector | Haiku | Propone lecciones para tu género después de un playtest real. |
| piece-orchestrator | Sonnet | Divide una tarea grande en piezas pequeñas y ejecuta cada una en una sesión nueva y corta (`/pieces`); una pieza fallida se vuelve a dividir (hasta 3 niveles), luego se prueba en al menos otros 10 modelos gratuitos, y después se omite: la ejecución nunca se detiene por un fallo. |
| learn-slicer | Sonnet | Interno: ejecuta UNA porción del aprendizaje del mapa (un lote de código, un lote de documentos, los dispositivos, el blueprint) con un contexto nuevo; solo lo inicia `/learn-map`. |
| growth-manager | Sonnet | Todo lo relacionado con que el mapa se encuentre y se juegue: títulos, miniaturas, tráileres, planes de lanzamiento. |
| materials-expert | Sonnet | Audita y reutiliza materiales del proyecto. |
| template-reader | Sonnet | Lee una plantilla de Epic, solo lectura. |
| second-brain-librarian | Sonnet | Opcional: mantiene una bóveda compartida de Obsidian con mecánicas reutilizables. |
| second-brain-trainer | Sonnet | Opcional: un barrido deliberado del proyecto para llenar esa bóveda. |
| Explore | Haiku | Búsqueda y lectura de solo lectura: encuentra archivos, lee registros, lista lo que contiene una carpeta, resume documentos largos. Úsalo en lugar de un agente de propósito general (que funciona con el modelo de la sesión y cuesta unas diez veces más para la misma lectura). Nunca edita ni decide. |
| second-brain-scout | Haiku | Ayudante interno del trainer: analiza un área, solo lectura. |

Haiku es el modelo ligero y barato; Sonnet es el más potente. Ningún agente usa Opus.

> **Consejo** Los agentes que solo comprueban mantienen sus informes breves a propósito: su informe llega a tu sesión principal, el lugar más caro donde gastar palabras.

## Los cinco subagentes de MCP

Cinco de los treinta y cinco son subagentes (los tres marcados como "Laboratorio de exploración" no se instalan en tu perfil) que hacen el trabajo práctico a través del MCP de UEFN. No los llamas tú: el `coder` los llama, con una tarea concreta cada uno (unas 15 llamadas MCP, una respuesta de 10 líneas como máximo), y ensambla el resultado. Solo uno escribe a la vez, porque el editor es una única instancia compartida.

| Subagente | Modelo | Trabajo |
|---|---|---|
| mcp-build | Haiku | Laboratorio de exploración: escrituras de Verse, `BuildAll`, lotes de scripting, en un proyecto de laboratorio desechable. No se usa para construir tu juego. |
| mcp-session | Sonnet | Prueba de humo en el editor (play-in-editor) y veredicto de los registros. |
| mcp-level | Sonnet | Laboratorio de exploración: actores, dispositivos, enlaces de eventos, entidades, mallas, assets de física, en un proyecto de laboratorio desechable. No se usa para construir tu juego. |
| mcp-ui-assets | Haiku | Widget Blueprints, assets y tablas de datos. |
| mcp-material-vfx | Haiku | Laboratorio de exploración: materiales, instancias de material y Niagara, en un proyecto de laboratorio desechable. No se usa para construir tu juego. |

## Los diez agentes de área

Para tu propio juego, otros diez agentes son dueños cada uno de un área de las herramientas de UEFN. La sesión principal (o Cod como coordinador) pasa un paso al que corresponde; cada uno lee de vuelta lo que cambió y responde en diez líneas. El guardián del kit rechaza una herramienta que pertenece a otro agente y dice quién es su dueño, así que dos agentes nunca pelean por el editor. Las lecturas del núcleo del editor están abiertas a todos.

| Agente | Modelo | Es dueño de |
|---|---|---|
| scene-scout | Haiku | Lecturas de la escena y de los assets; captura de la escena. Nunca cambia nada. |
| env-builder | Sonnet | Actores, componentes, carpetas, capas de datos, cámara, PCG, geometría, assets de física. |
| asset-builder | Sonnet | Materiales, texturas, tablas de datos, colecciones, mallas, importaciones. |
| device-builder | Sonnet | Colocar dispositivos, propiedades, enlaces de eventos, etiquetas de juego. |
| entity-builder | Sonnet | Entidades de Scene Graph, componentes, prefabs. |
| verse-dev | Sonnet | Compilación de Verse, envío, sesiones, registros. |
| ui-builder | Sonnet | Widgets, view models, animaciones de widgets. |
| fx-audio | Sonnet | Niagara y MetaSound. |
| perf-profiler | Sonnet | Mediciones con Spatial Profiler e Insights. |
| cinematics | Sonnet | Secuencias de Sequencer, pistas, keys. |

## Qué te dicen los informes

Los agentes de auditoría (`qa-regression`, `release-gate`, `codebase-auditor`) terminan cada informe con dos líneas: qué **verificaron** y qué **no** verificaron. Una aprobación nunca calla lo que no comprobó.

## Sustituir un agente en un proyecto

Crea un agente con el mismo nombre en la carpeta `.claude/agents/` de ese proyecto. Gana allí y solo allí.

## Gastar menos tokens

La sesión que escribe se queda con un solo modelo (Sonnet 5.5 con esfuerzo medio basta para una programación bien delimitada) y sigue siendo la única que escribe en el editor. El ahorro viene de quién hace la lectura, no de un modelo más grande.

- **La lectura va a `Explore` (Haiku).** Encontrar archivos, leer registros, listar una carpeta o el nivel, resumir documentos largos: pide `Explore`, no un agente de propósito general. Leer con Haiku cuesta alrededor de una décima parte que leer con Sonnet. `coder`, los revisores y el auditor mantienen sus propios modelos.
- **No definas `CLAUDE_CODE_SUBAGENT_MODEL`.** Según la versión de Claude Code, puede forzar a todos los agentes, incluido el coder, al modelo pequeño sin avisar.
- **El aprendizaje se hace por porciones** (`/learn-map`): un `learn-slicer` nuevo por porción. El antiguo agente único, reanudado una y otra vez, releía entre 136k y 425k tokens en cada reanudación y fue el mayor coste individual del proyecto medido.
- **Mantén el primer mensaje de una tarea corto y exacto**, con nombres de archivo, para que ningún agente tenga que recorrer todo el proyecto.

### Medir durante un trabajo real

Antes de cambiar cualquier otra cosa, toma medidas sobre trabajo real (una game jam es un buen ejemplo). Por cada tarea terminada, añade una línea a `Claude/logs/token-notes.md`: fecha, ID de la tarea, modelo y esfuerzo de la sesión, qué subagentes se ejecutaron (tipo y modelo), y los números de `/usage` (y de `/context` al inicio de la sesión). Compara solo tareas del mismo tamaño.

Qué probar después, un cambio cada vez, comparando con esas líneas:
1. Tareas con una comprobación automática (`/verse-check`, las pruebas, la lista de Fab): ejecutar con esfuerzo bajo y repetir con esfuerzo alto solo si la comprobación falla.
2. `learn-slicer` en Haiku en lugar de Sonnet: mantenerlo solo si las propuestas que encola siguen siendo igual de buenas.
3. `CLAUDE_CODE_SUBAGENT_EFFORT` (Claude Code 2.1.316 o posterior) para los subagentes, primero en un proyecto de laboratorio.
4. Pasar las partes situacionales de los dos archivos `CLAUDE.md` a referencias que se leen cuando hacen falta, después de que `/context` muestre cuánto pesa realmente la parte fija.
Un coordinador que lance agentes de escritura se adopta solo si cuesta lo mismo o menos por tarea terminada que el escritor único, con la misma comprobación final.
