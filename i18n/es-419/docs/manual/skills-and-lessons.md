<!-- i18n: lang=es-419 source=docs/manual/skills-and-lessons.md version=1.124.130 reviewed=no srcsha=ddc6b9267594 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/skills-and-lessons.md">docs/manual/skills-and-lessons.md</a>.</em></p>

# Skills y lecciones

Cada mapa en el que trabajas le enseña algo al kit. Tú apruebas lo que se queda.

Una **skill de género** es la memoria del kit sobre un tipo de juego: supervivencia, juegos de fiesta, roguelike y demás, usando los géneros oficiales de Discover de Epic. Guarda patrones que funcionaron, y el coder los lee antes de escribir código. Antes, las skills se quedaban vacías hasta que escribías las lecciones a mano. Ahora se llenan a partir de tus mapas reales.

## Qué lee

Al primer mensaje de una sesión, antes de responderlo, el kit lee tres cosas, y solo lo que cambió desde la última vez:

1. Tu **código Verse**, mediante un mapa del proyecto construido por un script sin coste de IA.
2. Tus **documentos del proyecto**, comparados con el código. Cuando no coinciden, el kit corrige el documento, con una copia de seguridad, nunca en silencio.
3. Los **dispositivos colocados en el nivel**, su cableado y sus ajustes, y la configuración de la isla, mediante la conexión con UEFN. Esto necesita UEFN abierto; si no, espera a la próxima vez.

Nunca te entrevista sobre tu mapa. Si una sesión se detiene a mitad, la siguiente continúa donde se quedó. El aprendizaje se hace por porciones (1.122): `/learn-map` solo coordina y un `learn-slicer` nuevo hace cada porción (género, un lote de código, un lote de documentos, los dispositivos, el blueprint), así que un mapa grande ya no hace que un agente relea todo su historial en cada reanudación; el progreso está en los archivos, no en la memoria de nadie. Puedes forzarlo con `/learn-map`, y reconstruir solo el mapa de Verse con `/verse-map`.

## Comprobar que el código compila

`/verse-check` pide a tu UEFN abierto que compile todo el proyecto Verse, la misma compilación que "Build Verse Code" en Visual Studio Code, y responde con uno de tres estados: **clean** (compilado, sin errores), **errors** (con el registro de compilación: archivo, línea, mensaje) o **not analyzed** (UEFN no es accesible, así que no se comprobó nada). El coder lo ejecuta antes de dar una tarea por Done y la puerta de release lo ejecuta antes de dar un veredicto; "not analyzed" nunca se informa como "compiles". No cambia nada en tu proyecto.

Cuando una compilación termina con errores, el kit lo anota en `Claude/logs/verse-errors.jsonl` (hora, códigos de error, un extracto corto sin rutas de archivo). Si el mismo error aparece en dos compilaciones distintas, el coder te dice en una línea qué era y qué lo arregló, y pregunta si añadirlo a las lecciones de Verse. Escribe la lección solo después de que digas que sí. Los cambios en archivos Verse se registran de la misma forma en `Claude/logs/verse-changes.jsonl` (archivo, hora, resumen, motivo, resultado) en lugar de en la cabecera del archivo; `python Claude/hooks/verse_changes.py list` muestra los más recientes.

## Crear pantallas con el Verse UI Kit de Epic

El Verse UI Kit de Epic es una descarga gratuita de Fab con widgets listos (botones, interruptores, deslizadores, pestañas, avisos, diálogos, menús) y el código Verse que los controla. Viene en dos partes: el kit en sí, que se incluye en cada proyecto que lo usa, y una descarga aparte en la misma página de Fab, una guía `AGENTS.md` para asistentes de IA. La guía se guarda una vez en tu ordenador para todos los proyectos, en `.claude\skills\verse-ui-kit\references\epic\` dentro de tu carpeta de usuario, así que no la copias en cada proyecto (`py -3 Claude/hooks/ui_kit_check.py --store <el archivo descargado>` la deja ahí).

`/ui-kit-check` te dice dónde estás, en una línea: **ok**, **package missing** (el kit es opcional; el coder construye la pantalla sin él y menciona que el kit gratuito puede ahorrar tiempo), **guide missing** (descarga el `AGENTS.md` de la página de Fab y guárdalo una vez) o **guide changed** (Epic la actualizó). El coder lo ejecuta antes de cualquier trabajo de UI y sigue la skill `verse-ui-kit`, que contiene las reglas de foco, mando, Atrás y el cableado de clics, además de fragmentos de código cortos.

El kit nunca contiene la guía de Epic: la licencia de Fab no permite pasarla a otros, así que solo se guarda una huella de la versión con la que se escribió. Cuando Epic cambia la guía, el kit te lo dice y ofrece analizar qué cambió; nada de la skill cambia hasta que digas que sí. Los fragmentos se marcan "not compiled" hasta que `/verse-check` los haya compilado en un proyecto con el kit.

`/mcp-snapshot` mapea cada herramienta que ofrece el servidor MCP de UEFN y, en las ejecuciones siguientes, muestra lo nuevo. Necesita UEFN abierto. Consulta [El motor MCP](ch:mcp-engine).

## Comprobar los textos de publicación

`/text-scan` revisa los textos que vas a publicar (título de la isla, descripción, etiquetas, notas de actualización, publicaciones en redes) en busca de emojis, letras en negrita falsas, flechas y símbolos de caja, y caracteres invisibles como los espacios de ancho cero. Lee por defecto la carpeta `Claude/docs/publish/`, o los archivos que indiques. Las skills de título y descripción y el redactor de actualizaciones guardan sus textos ahí y lo ejecutan. Funciona sin conexión, solo informa y nunca edita tu texto. Los acentos normales, las comillas curvas y los guiones son correctos.

## Tú confirmas el género y el tipo de mapa

El kit solo **propone** el género y el tipo de mapa (un nombre libre como pillars, red-vs-blue o checkpoint-race). Hasta que los confirmes en la página Knowledge, no se escribe nada en tus skills. Al confirmar, se guarda por sí solo el blueprint en espera y las lecciones.

> **Nota** Un mapa que es el mismo juego base vestido para otra franquicia es un tipo del mismo género. El kit lee la franquicia de tus documentos; la base común es el tipo `base`.

## El blueprint

Lo que aprende se convierte en un blueprint dentro de la skill del género: la disposición con sus cantidades, el bucle de juego, los dispositivos y cómo están cableados, las reglas con los números observados, y el orden de construcción. Se marca como desactualizado cuando cambian el código, los documentos o los dispositivos, y se reescribe en la siguiente ocasión. Lo que no pudo leer se queda marcado como `unknown` y se reintenta, nunca se inventa.

## Lecciones y cuánto confiar en ellas

Cada mapa analizado también encola de tres a cinco lecciones generales. Las apruebas, editas o rechazas en la página Knowledge, o usas **Approve all**. Una lección gana confianza cuantos más de tus mapas la respalden:

| Nivel | Significado |
|---|---|
| Hypothesis | Un mapa. Solo una sugerencia; al coder se le dice que no está probada. |
| Confirmed | Dos mapas. |
| Proven | Tres mapas o más, o dos más una métrica de retención. Una regla a seguir. |
| Reference | Guía escrita que viene con el kit (la documentación de Epic, las guías de diseño propias del kit, y los casos límite y errores del catálogo de mecánicas, diez lecciones para cada uno de nueve géneros). Todavía no probada en tus mapas: es el punto de partida, y tus propias lecciones tienen prioridad sobre ella. |
| Contested | Algo la contradice. |

## Guías de diseño que vienen con el kit

Además de lo que aprendes, el kit trae guías iniciales para que un género nuevo no esté vacío. Aparecen en la página Knowledge como una propuesta por cada género, y nada cambia hasta que la apruebes.

- **Guías de género**: Strategy (tower y wave defense), Shooter, Deathrun y Platformer, Adventure y RPG (misiones y salas de escape), Simulation y Tycoon, más elementos extra para Survival y Roguelike. Cada una da el bucle, los sistemas que necesita el género, los números que hay que ajustar y los errores que aparecen en el juego.
- **Recetas de mecánicas** en la skill `mechanics`: caja de botín ponderada, director de oleadas, moneda y tienda, niveles persistentes, hambre y necesidades, objetivos ordenados, puntos de control de recorrido. Cada una trae los pasos, los dispositivos y el Verse. Una receta que todavía no se ha construido en un editor lo dice, y `BuildAll` debe estar limpio antes de que confíes en ella.
- **Reglas de diseño** para la sensación, la disposición de niveles, la cámara y el sonido, y los enemigos, encontradas mediante el índice `uefn-disciplines`.

## Lo que se queda en tu ordenador

Los nombres de tus mapas, los ids de tareas, las notas y las evidencias se quedan en una capa privada llamada `local/` y nunca salen. Solo pueden compartirse patrones generalizados, tras un control de privacidad, y solo si tú lo eliges. Consulta [Comunidad](ch:community).

## Dónde encontrarlo

En la página **Skills** de la [consola](ch:the-console). La pestaña Knowledge de cada página de la consola muestra un contador cuando hay lecciones o actualizaciones de paquetes esperando tu sí, o una confirmación de género esperando por ti.

![La página Knowledge (datos de demostración)](images/shot-skills.png)

### Cómo está organizada la página

Arriba, cuatro tarjetas: lo que **espera por ti** (dos líneas en las que puedes pulsar), las **lecciones**, las **recetas** y los **proyectos** de los que aprende el kit, cada uno con un anillo que dice cuánto es fiable, decidido o aprendido. Debajo, el bloque **LEARN**, igual para un mapa y para un producto Fab: un botón pide al agente que lea el proyecto y proponga lecciones, y la barra muestra cuánto del aprendizaje está hecho.

Después, las pestañas, por grupos. **Queues**: *To approve* (lecciones de tu trabajo, paquetes de lecciones y recetas que volvieron de la comunidad, lecciones de Fab; una sola lista, cinco por página, con *Approve all*, que incluye los paquetes de lecciones sin conflicto y pregunta una vez; un paquete con conflicto se revisa a mano) y *To share* (cada lección, receta y la prueba UEFN MCP, con su estado). **Knowledge**: *Lessons*, *Recipes* y *Skills*. Cada lista tiene la misma columna *State* y los mismos botones: un elemento está *Collected* (aprendido, esperando algo, se muestra el motivo), *Ready*, *Shared* (enviado a la comunidad, o publicado con el kit) o *Private*. **Keep private** saca un elemento y **Make shareable** lo devuelve; **Promote all** y **Keep all private** actúan sobre la lista en pantalla, y los filtros son los estados. Nadie elige una sección ni decide receta por receta: una receta sale salvo que la mantengas privada. **Sources**: *Maps & products* (cada proyecto del que aprende el kit, con una barra) y *This map* o *This product*. **Engine**: *UEFN MCP*. **Settings**: *Community*. Un elemento que apruebas o envías sale de su cola, y los números de las pestañas siempre coinciden con las listas.

Una **lección** es una regla corta. Una **receta** es cómo reconstruir algo, paso a paso, con su código Verse. Son cosas distintas y tienen pestañas distintas.
