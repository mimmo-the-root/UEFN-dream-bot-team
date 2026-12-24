<!-- i18n: lang=es-419 source=docs/manual/the-console.md version=1.124.130 reviewed=no srcsha=24c4365efb60 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/the-console.md">docs/manual/the-console.md</a>.</em></p>

# La consola

Una página web local que muestra qué está haciendo tu equipo, qué ha aprendido el kit y qué ha cambiado.

La consola se ejecuta en tu propio ordenador. Arranca sola cuando abres una sesión en un proyecto, en `http://127.0.0.1:8765/`. No se envía nada de lo que contiene a ningún sitio. Siete páginas comparten un menú arriba.

> **Consejo** Ábrela con esa dirección web, no como un archivo de tu disco, y recarga la página después de una actualización del kit.

## Consola

La vista en vivo, dibujada como un pequeño sistema solar. El jefe de gabinete, que es tu sesión principal de Claude, es el sol. Seis **planetas** orbitan alrededor, uno por grupo: BUILD (coder), CONTROL (intent-reviewer), RELEASE (release-gate), MEMORY (el Obsidian Vault), UEFN MCP (el servidor MCP) y UEFN AREAS (los diez agentes que poseen cada uno un área de las herramientas del editor, ver [Tu equipo](ch:your-team)). Los demás agentes son los **satélites** de su planeta: giran a su alrededor en sentido contrario y más despacio. Un agente se ilumina mientras trabaja, y un pulso viaja de uno a otro en un traspaso. Tú eres la pequeña tarjeta roja cerca del sol. El servidor MCP pulsa en cada llamada al editor, venga de una sesión o de un script que pasa por el envoltorio del laboratorio (el pulso lleva el nombre de quien llama: el jefe de gabinete, `cod`, o un agente de área), y las líneas entre el agente que trabaja, su planeta y el sol se mueven mientras trabaja. Un agente que espera por ti tiene una insignia amarilla.

- **Sesión en marcha desde** y **tokens de esta sesión** en una fila compacta arriba, para que todo el sistema siga visible sin desplazarse. El recuento de tokens es una aproximación, sumada desde la transcripción de la sesión; sus detalles (entrada, salida, caché) están junto al total. Cuando un proveedor de modelos no envía los recuentos de caché, el detalle de caché dice "no informado por este proveedor" en lugar de mostrar un cero engañoso.
- **Línea de resumen** (1.114): una línea bajo el menú dice en qué punto está el trabajo (tareas hechas, qué está construyendo Claude, qué está construido y espera tu prueba de juego, errores abiertos) y, cuando solo tú puedes seguir, la frase ámbar "Tu turno: juega una ronda y cuéntale a Claude lo que viste". Se lee de la hoja de ruta y de la lista de errores del proyecto, nunca se escribe a mano.
- **Aspecto y tamaño de pantalla.** El aspecto por defecto es índigo profundo con un acento violeta; los cubos Aura siguen ofreciendo los otros cinco colores. Cada página cabe en un teléfono (390px) y en una tableta (820px): el encabezado se ajusta, la barra de pestañas se desplaza dentro de sí misma y las tablas se desplazan dentro de su propio recuadro.
- **Los números del kit** (1.114): en la tarjeta junto a los tokens, insignias de **agentes de IA**, **skills**, **lecciones de género** y **recetas probadas en un UEFN anterior**, con el estado de los agentes (inactivo, trabajando, roto, esperando) debajo. Bajo las tarjetas, una franja de insignias muestra las **herramientas de UEFN MCP mapeadas** y las insignias públicas del kit (licencia, versión, descargas, estrellas, UEFN, Verse, Claude Code, mapas de Fortnite). Los números se leen del kit, no se escriben a mano: si falta la franja, recarga la página después de reiniciar el servidor de la consola. Una insignia con icono de cerebro muestra el [segundo cerebro](ch:the-second-brain): `off` en gris, o su número de páginas del wiki, en ámbar con cuántas fuentes en bruto esperan todavía a ser ingeridas.
- El **riel de cinco etapas** sigue la tarea actual desde intent-gate hasta planner-docs.
- El **registro de actividad** a la derecha enumera lo que empezó y terminó cada agente.
- Un arco de color alrededor de todo el sistema, uno por grupo, de la longitud de los tokens que usó ese grupo (últimos 30 días). Los números de los arcos son esos tokens.
- Una pequeña luz en cada tarjeta: gris cuando está inactiva, verde mientras trabaja, amarilla mientras espera a un ayudante, roja cuando lleva funcionando un tiempo sospechosamente largo.

Bajo las tarjetas, **Tokens por agente (últimos 30 días)** abre una tabla con, para cada agente, cuántas veces se ejecutó y cuántos tokens usó (entrada, salida, lectura de caché, escritura de caché, total) y con qué modelo. Se lee de las transcripciones que Claude Code guarda para cada ayudante, así que muestra solo lo que existe en este ordenador: si no encuentra nada, dice "no disponible" en lugar de cero. Cuenta tokens, no dinero, porque los precios cambian, y deja fuera tu sesión principal, que el cuadro de arriba ya muestra. La primera apertura puede tardar unos segundos mientras se leen las ejecuciones antiguas.

Debajo del mapa hay una fila de seis interruptores redondos. Cada uno muestra u oculta una cosa, y la elección se recuerda en este navegador:

- **Token**: los arcos de color alrededor del sistema.
- **Queue**: una etiqueta roja `⏳ n` en un grupo cuando algunos de sus agentes esperan a un ayudante.
- **Chain**: números 1, 2, 3 en las líneas de los agentes que trabajan, en el orden en que empezaron.
- **Detail**: haz clic en cualquier tarjeta para ver qué está haciendo, cuántas veces se ejecutó en esta sesión y sus tokens, en una tarjeta bajo el mapa.
- **Pins**: pulsa Pin en esa tarjeta y el agente se queda en una fila de tarjetas pequeñas bajo el mapa.
- **Needs you**: una línea roja bajo el mapa cuando un agente espera tu aprobación.

La explicación larga de cada animación está plegada bajo **Cómo leer esta página**.

**Por qué está ahí.** Para responder a una pregunta sin leer un registro: ¿está trabajando mi equipo, en qué, y hay algo atascado? El anillo muestra quién está ocupado, el riel muestra hasta dónde ha llegado la tarea, y la luz roja avisa de un agente que lleva funcionando un tiempo sospechosamente largo.

![La página Consola mientras una tarea se ejecuta (datos de demostración)](images/shot-console.png)
- **Profundidad de la cola** (1.124.60): las tarjetas de Cod y de OpenCode muestran cada una cuántos comandos esperan, cuántos se ejecutan, cuántos están listos para empezar y cuántos terminaron hoy. Cuando hay comandos esperando y nada se ejecuta, la tarjeta también dice desde cuándo, así que una cola atascada se ve de un vistazo.
- **Pendientes en la línea de resumen** (1.124.60): cuando el resumen cuenta todo el plan, las tareas ya terminadas que están en el Backlog se cuentan como `+N in Backlog` en lugar de perderse del total.

## Estadísticas

Números reales de los datos públicos de Epic sobre tu isla: partidas, jugadores únicos, minutos jugados, minutos por jugador, favoritos, recomendaciones, pico de jugadores y retención del día 1 y del día 7, en los últimos 7 días. Cada mosaico tiene una pequeña etiqueta con el cambio respecto al día anterior (`+26.3%`, verde si sube, rojo si baja). Haz clic en un mosaico para ver su gráfico: una barra gruesa con degradado por día, y el mejor día más claro. Un día sin datos de Epic es un punto, nunca una barra inventada.

Epic suele mostrar los números solo después de que el mapa se publica y tiene visitantes, así que un mapa nuevo muestra un mensaje en lugar de mosaicos vacíos. La página necesita que el código de la isla esté guardado en el proyecto.

**Por qué está ahí.** Los números de Epic te dicen si la gente llega, se queda y vuelve. La retención del día 1 y del día 7 son las que hay que vigilar: muestran si funcionan los primeros minutos y si el mapa merece volver. El analista de analítica trabaja con los mismos números cuando propone cambios.

![La página Estadísticas (datos de demostración)](images/shot-stats.png)

## Docs

Los documentos propios del proyecto, leídos de `Claude/docs/`: la idea del juego, la especificación y el plan, la hoja de ruta, los errores, el estado y la preparación para publicar. Es una vista de solo lectura de lo que los agentes mantienen al día. El camino completo de un juego está en el capítulo *De una idea a un juego jugable*.

**Lo que ves**

- Tres barras de progreso arriba: **Progreso de la hoja de ruta**, **Progreso de corrección de errores** y **Estado de la publicación**.
- **Próxima acción** (1.114): la tarjeta tiene un orden fijo: **Encontrado** (dónde estamos), **Consejo** (qué hace Claude), **Después**, y al final, en una caja ámbar, la **Pregunta para ti**. Tiene un botón **Copiar texto**: nada se ejecuta por sí solo, pegas el texto en Claude Code y cada cambio sigue esperando tu aprobación. Una tarea que está construida y solo espera tu prueba de juego se muestra como "Tu turno", nunca como "Claude está construyendo". El nombre del proyecto aparece junto a ella y en la línea de conexión (en un proyecto de UEFN, el nombre de la carpeta que está encima de `Content`).
- **La barra del bucle** (1.117): bajo los pasos Tareas a Probar y confirmar, una barra muestra las tareas de la publicación en curso (por ejemplo `P1-R1: 6/11 tareas`). Esos pasos se repiten en cada publicación, así que tienen su propio color. Cuando confirmas la publicación en *Probar y confirmar*, la barra pasa a la siguiente publicación de la columna Release de `ROADMAP.md`; *Later* es el backlog y no se cuenta. El mismo paso muestra un contador de tareas hechas.
- **Ejecutándose significa En curso** (1.124.117): en cuanto un trabajador toma un paquete, cada tarea que cubre muestra **En curso**; si el paquete se devuelve, cada tarea recupera su estado anterior.
- **Un interruptor por tarea, una publicación o sección completa, y Arreglar todo** (1.124.116): cada publicación, y las secciones Tareas, Errores, Auditoría y Rendimiento, tienen **Poner en la cola** y **Quitar**. Funcionan como el interruptor, una vez por tarea, después de una lista de lo que se pondrá en cola y de lo que se omite (hecho, esperando a ti, ya en cola, en ejecución). **Arreglar todo** además mueve las tareas que activa a la publicación activa de `ROADMAP.md` (la publicación más baja con una tarea en curso), guardando una copia del archivo en `Claude/backup`. Cada fila de tarea abierta tiene un interruptor, *en la cola* o *apagado*. Pregunta primero, y luego pone en cola solo esa tarea: su paquete en espera vuelve a la cola, o se crea un comando a partir de un texto fijo. Apagado saca una tarea de la cola solo mientras no ha empezado: el paquete vuelve a esperar y las rutinas del planificador lo dejan ahí, o un comando creado por el interruptor se aparca en `Claude/relay/withdrawn`. Una tarea en ejecución, o una puesta en cola dentro de un comando compartido con otras tareas, tiene el interruptor bloqueado encendido con el motivo. El banner y la columna de estado muestran **Programada**, luego **En curso**, y luego **Hecha**. La pestaña Auditoría muestra, para cada hallazgo, la tarea y la publicación que lo llevan (la columna Source de `ROADMAP.md`: `AUDIT #4`). Si ninguna sesión de Claude Code consulta el buzón, el banner dice **Nadie escucha**; desde la 1.121.6 una sesión nueva arranca `/relay` por sí sola (apágalo con un archivo vacío `Claude/relay/NO-AUTOSTART`).
- **La columna Pipeline** (1.124.119): en las tablas de tareas el interruptor está en su propia columna justo después del ID. La palabra a su lado es el estado real: **en ejecución** (un trabajador está trabajando en la tarea ahora), **bloqueada**, **sin trabajador** (su paquete está reclamado pero ningún trabajador está activo en él), **comando compartido**, **en la cola** (en espera) o **apagado**.
- **La pestaña Hoja de ruta** (1.122): las publicaciones en curso o en cola se colocan en una cuadrícula de como máximo cuatro por fila, y las terminadas son una línea fina cada una debajo: sin barra de desplazamiento horizontal. Cada trabajo es una tarea con un *Kind* (funcionalidad, error, auditoría, rendimiento) y un *Source* (`B-033`, `AUDIT #7`, `PERF #2`).
- **Pestañas Auditoría y Rendimiento** (1.117): en la segunda fila de pestañas, junto a Errores, Estado y Documentos, *Auditoría* muestra la última auditoría (errores por gravedad, qué se verificó y qué no) y *Rendimiento* muestra `PERFORMANCE.md` (métricas frente al presupuesto, memoria en MB, las zonas peores). La segunda fila tiene el mismo aspecto que el menú superior.
- **El flujo como flechas** (1.114): Idea, Spec, Plan, Tareas, Entorno, Construcción, Auditoría, Entrega. La flecha del paso en curso está iluminada y pulsa; un paso terminado se vuelve verde del todo; los que no han empezado están en gris. Cuando un paso termina, la página abre el siguiente por sí sola, así que mientras Claude Code trabaja no tienes que hacer clic: Construcción muestra cada fila de tarea iluminarse al cambiar, Entorno cada fila de escenario. Después de Entrega viene un noveno paso, **Tu turno**: todo lo que queda para ti (tareas bloqueadas por ti, hallazgos de auditoría, lo que Claude no puede hacer). Una tarea bloqueada por algo que solo tú puedes hacer pone la flecha de Construcción en rojo y el flujo se detiene ahí hasta que actúes. Errores, Estado y Documentos son las pestañas pequeñas de abajo. Cada paso muestra su página incluso antes de que haya datos (en gris, con el comando que la llena), así que ves lo que viene.
- **Tu turno y Probar y confirmar** (1.115): dos pasos en los que solo actúas tú. El paso 8 "Tu turno" lista lo que espera la construcción (un campo de dispositivo que las herramientas no pueden rellenar, una elección), cada uno con un botón **Hecho**; el agente espera y continúa por sí solo cuando todo está hecho. El último paso lista las principales cosas que hace el jugador (del bucle de juego); tú juegas, y pulsas **El juego funciona: confirmar** solo si lo viste funcionar. Lo que el agente comprobó por sí solo durante la construcción se muestra en el panel de Construcción, y no se te vuelve a preguntar.
- **Ideas** (paso Idea): una pestaña por idea, hasta 5, cada una con su puntuación, veredicto, puntos débiles e historial de puntuaciones, y una pestaña **Comparar**. Con `/spec --improve N` retrabajas una idea para subir su puntuación; `/spec --new-idea` añade otra. Si tienes material propio (notas, una especificación a medio escribir) dáselo a `/spec`: es el punto de partida; sin nada, Claude Code propone tres ideas y trabaja contigo.
- **Un mapa nuevo** muestra otra cosa a propósito: las tres tarjetas superiores pasan a ser el recorrido (0 de 8 pasos), errores 0 y la publicación sin empezar, y la pestaña Estado ofrece solo dos caminos: tu propio juego (`/spec`) o la demo (`/demo`, `/demo --auto`), cada uno con un botón de copiar.
- **El reloj de la demo** es un cuadro siempre visible junto a la próxima acción: horas, minutos y segundos en casillas, en 00:00:00 hasta que empieza una demo. Mientras se ejecuta muestra la fase en curso; cuando ha terminado dice "La última demo terminó en ..." con la fecha, así que una ejecución antigua nunca se confunde con una actual.
- **El mismo encabezado en cada página**: la franja de la isla (con una nota mientras el mapa no esté publicado), y luego el detalle de la página. Las tarjetas de sesión, tokens y proyecto se quedan solo en la página Consola, así que las demás páginas conservan su espacio para datos. Bajo la franja una línea muestra los comandos útiles en esa página, y el pie de cada página enlaza a **Todos los comandos**, la lista de cada comando del kit (capítulo `/commands`, escrito a partir de los archivos de comandos, así que siempre es el real).
- **Demo piloto** (pestaña Documentos): los dos botones **Copiar /demo** (interactivo) y **Copiar /demo --auto** (sin preguntas) ejecutan el ejemplo completo Chicken Roundup en un proyecto de prueba; el **Temporizador de la demo** muestra el tiempo total arriba y, más pequeña debajo, la fase en curso con su propio tiempo; se detiene cuando todo está listo.
- **Archivos aparcados para limpiar** (página Novedades): el kit nunca borra tus archivos; los reemplazados o viejos esperan en la carpeta `_to_delete` del proyecto. **Abrir la carpeta para revisar** la muestra en el gestor de archivos; **Borrar todo** o **Borrar esta** (una carpeta aparcada cada vez, con un segundo clic para confirmar) la limpia cuando decides. Los proyectos antiguos se migran automáticamente con `/kit-update`: la antigua carpeta de copia de la demo se mueve allí.
- **Hoja de ruta, tareas abiertas por publicación**: lo que aún falta por hacer, agrupado por la publicación a la que pertenece.
- **Errores abiertos, ordenados por gravedad**: los peores primero, con su estado.
- **Estado reciente**: las prioridades y las acciones que esperan por ti, tomadas de `STATUS.md`.
- **Documentación**: una tarjeta por documento (`GAME-SPEC`, `CONSTITUTION`, `PLAN`, `STATUS`, `ROADMAP`, `SPEC`, `BUGS`, `RETENTION-NOTES`, `RELEASE-READINESS`; los tres primeros llevan una insignia NUEVO). Haz clic en uno para leerlo, renderizado o como texto plano. Un documento que todavía no existe dice "aún no creado" en lugar de fallar al abrirse.
- **En vivo, quién trabaja ahora**: los agentes activos en este momento.

La página sigue a los archivos: cuando un agente guarda un documento, la página se redibuja en unos cinco segundos, así que puedes dejar la pestaña abierta.

**Por qué está ahí.** Para ver en qué punto está el proyecto sin abrir archivos, y comprobar lo que escribieron los agentes. `planner-docs` es el único que edita la hoja de ruta y el estado; tú lees, y apruebas lo que pide tu decisión.

![La página Docs, pestaña Hoja de ruta (datos de demostración)](images/shot-docs-road.png)

![La página Docs, pestaña Idea](images/shot-docs-idea.png)

## Flujo

El proceso como un tablero en forma de U: cada estación por la que pasa una tarea, en orden. La admisión baja por el lado izquierdo, construcción y control van por abajo, la entrega sube por el lado derecho.

**Lo que ves**

- **Doce estaciones**, cada una con una tarjeta: su número, su nombre, su estado (hecho, trabajando, esperando o inactivo), el agente que la ejecuta, dos cifras y dos barras. El icono propio del agente está sobre la pista en su estación, así que ves quién está dónde. La estación que trabaja lleva una etiqueta con el ID de la tarea.
- **Las dos cifras** son los tokens del agente y, mientras trabaja, cuánto tiempo lleva en ello; cuando no trabaja, su último veredicto. Las barras muestran la parte del agente en todos los tokens de subagentes (**tok**) y la parte de sus veredictos que pasaron (**pass**).
- **Cuatro barras arriba**, una por zona (admisión, construcción, control, entrega), se llenan a medida que se completan las estaciones.
- **En el centro**, la **Torre de control** (el jefe de gabinete y el medidor de tokens, el mismo recuento que la página Consola) con los **resultados de los controles** (pasa, rechaza, detenido y te preguntó), y debajo el **Pulso del proceso**: seis anillos para la tasa de aprobación de controles, tokens de la sesión, veces que el equipo te preguntó, el nivel de modelo más usado, ejecuciones de agentes y decisiones.
- **Bajo el tablero**: el registro de decisiones, los niveles de modelo, el coste de preguntarte, la lista de agentes y la actividad reciente.

Algunos pasos (admisión de tareas, lectura de contexto, coincidencia de skills, comprobación previa, colocación MCP, sellado) no son agentes y no escriben eventos. Muestran "hecho" solo cuando una estación posterior está trabajando, y no llevan cifras. Una cifra que el kit no puede leer se muestra como un guion, nunca inventada.

**Por qué está ahí.** Para ver dónde está una tarea, cuánto cuesta y por qué espera. Si los tokens se acumulan en una estación, ahí está el coste. Un rechazo en un control explica por qué una tarea vuelve al coder. El anillo "te preguntó" cuenta cuántas veces el equipo tuvo que parar y esperarte, que es el número que hay que bajar.

![La página Flujo (datos de demostración)](images/shot-flow.png)

## Skills

Lo que ha aprendido el kit, y lo que espera por ti. Arriba, cuatro tarjetas (lo que espera por ti, lecciones, recetas, los proyectos de los que aprende el kit), cada una con un anillo, y un bloque **APRENDER** con un botón: *Aprender de este mapa* o *Aprender de este producto*. Debajo, las pestañas:

- **Por aprobar**: lecciones de tu trabajo, paquetes de lecciones y recetas que volvieron de la comunidad, y las lecciones de un producto de Fab. Una sola lista, cinco por página, con *Aprobar todo*. Lo que apruebas sale de la lista.
- **Para compartir**: todo lo que puede salir de tu ordenador (lecciones, recetas, la prueba del MCP de UEFN) en una sola lista, con su estado (recogido, listo, compartido, privado) y un botón **Mantener privado**. En el ordenador del mantenedor, los elementos listos salen con la siguiente versión; la pestaña Comunidad tiene un interruptor *Ver* (Mantenedor / Colaborador) para ver lo que ve un usuario.
- **Lecciones**, **Recetas**, **Skills**: todo lo que sabe el kit, con filtros y búsqueda.
- **Mapas y productos**: cada proyecto del que aprende el kit, con una barra de cuánto se ha aprendido.
- **Este mapa** (o **Este producto** en un producto de Fab): el género y el tipo, los pasos del aprendizaje, el plano y las recetas del proyecto en el que estás.
- **Herramientas del editor** (antes de la 43.00: MCP de UEFN): todo el toolset en los mismos cinco estados, tanto para herramientas como para recetas: **probada en este UEFN** (la llamada exacta funcionó mientras se hacía trabajo real, en la versión de UEFN que está abierta ahora), **probada en un UEFN anterior, repetir aquí** (funcionó antes, en la 43.00 o anterior, o no se registró la versión de la compilación (filas anteriores a la 1.124.76): no probada aquí hasta que una llamada de la misma forma funcione en esta versión), **respondió** (la herramienta contestó una vez), **no probada** y **para repetir** (una llamada que falló, o una herramienta que Epic cambió, renombró sus argumentos o eliminó). La línea *Por área* está cerrada por defecto (dice cuántas áreas hay, cuántas tienen una herramienta probada y las tres más grandes); ábrela para ver una barra con los mismos cuatro colores por área, en dos columnas. La página recuerda si la dejaste abierta, y un nombre de área largo se acorta con un tooltip que muestra el nombre completo. Junto a ella, *Descubrimiento automático* muestra lo que se encontró por sí solo (herramientas nuevas, renombradas, reformuladas, eliminadas; fechas de primera aparición; skills de Epic) y una lista compacta *Aún no está en el kit*. Bajo la línea de recetas, *Comprobado contra las herramientas del editor* dice cuántas recetas están sin cambios, renombradas (nuevo nombre), con argumentos cambiados, con su herramienta desaparecida o ambiguas, y cuántas usan una herramienta que el servidor marca como escritura o ejecución. La línea *Validación* cuenta cada herramienta como **ok** (respondió), **fallida** (una llamada que dio error, en rojo, solo cuando hay alguno) o **no probada** (nadie la ha llamado aún, en gris): una herramienta que nunca se llamó nunca se cuenta como fallida. Los números siguen al laboratorio: cada llamada respondida en su registro pasa una herramienta a *respondió*. Se llena sola, ver [El motor MCP](ch:mcp-engine).
- **Comunidad**: el interruptor para compartir, explicado en [Comunidad](ch:community).

En un producto de Fab la consola también tiene una pestaña **Lista de verificación** (ver [Un proyecto de producto de Fab](ch:fab-product-project)).

Las pestañas llevan pequeños contadores con números reales, ocultos en cero: **Skills** muestra las lecciones o actualizaciones de paquetes que esperan tu sí (más un género por confirmar), **Docs** muestra las tareas que esperan por ti (tu prueba de juego o tu decisión). La pestaña actual es una píldora rellena con un degradado suave. Más en [Skills y lecciones](ch:skills-and-lessons).

**Por qué está ahí.** El kit aprende de tus mapas, y tú decides qué conserva. Esta página es donde apruebas o rechazas una lección, ves cuánto del toolset de UEFN usa realmente el kit, y eliges si compartes algo con la comunidad.

![La página Conocimiento (datos de demostración)](images/shot-skills.png)

## Novedades

La última versión en palabras sencillas, las skills que mejoraron, los mayores colaboradores, los agradecimientos y un enlace para enviar un problema en GitHub. Justo debajo de los números, una pequeña tarjeta te pide que pongas una estrella al repositorio y que sigas las novedades en X. También muestra tu propia parte: si compartir está activado, cuántas lecciones compartiste y si tu mapa está publicado.

**Por qué está ahí.** Después de una actualización, para saber qué cambió y si te afecta, y para ver la parte que aporta la comunidad.

![La página Novedades (datos de demostración)](images/shot-news.png)

## Modelos

El enrutamiento gratuito activado o desactivado, cómo trabaja Cod (Free, Paid (plan), Mixed (plan then free), Safe), las claves de tus proveedores con **Test keys**, el Keeper, los modelos usados en las últimas 72 horas y los últimos errores. Necesita el router gratuito en ejecución: ver [Modelos gratuitos y 24/7](ch:free-models).

![La página Models (datos de ejemplo)](images/shot-models.png)

## Puntuación

Qué tan lejos está el proyecto de su propio plan, versión tras versión. Un gráfico muestra el plan, lo construido y lo probado, con una previsión al ritmo actual. Debajo, cada criterio tiene un semáforo (rojo actuar ya, amarillo vigilar, verde bien) y un número que indica por dónde empezar a trabajar. Los criterios principales son los criterios de calidad del concurso o del género (70 puntos); los adicionales son nuestros (viabilidad, alcance, retención, preparación para publicar, documentación; 30 puntos); una pista de bonificación se muestra pero no se cuenta.

Nada se escribe a mano. La página lee ROADMAP, BUGS y el veredicto de preparación para publicar del proyecto, así que cerrar una tarea o un error en los documentos mueve la puntuación por sí solo. Las tareas que la página no puede vincular a un criterio se listan, y el equipo las clasifica. Los criterios nuevos se proponen en la página Conocimiento y necesitan tu aprobación.

**Preparación** (1.114): bajo los cuatro mosaicos, un número honesto sobre 100. Solo cuenta el trabajo probado (los errores abiertos ya lo bajan); un criterio alimentado por una sola tarea cuenta a la mitad, porque una muestra pequeña prueba poco; una tarea marcada como hecha sin prueba escrita después de la palabra cuenta a la mitad, y la página la nombra. El criterio **Alcance** compara el plan con el número de tareas cuando empezó el trabajo: mientras el plan aún se escribe no cuenta como ampliación de alcance.

**Por qué está ahí.** Para ver de un vistazo qué falta en un proyecto avanzado, y para comparar una versión con la anterior.

![La página Puntuación (datos de demostración)](images/shot-score.png)

## El encabezado, en cada página

Logotipo, título y versión, el menú, y luego una fila bajo el título: **Aura** (seis cubos pequeños que cambian el color de acento), **Drift** (el color se desvanece solo de uno al siguiente) y **Motion** (muestra siempre el movimiento, aunque tu sistema tenga los efectos de animación desactivados). Después **♪ Música** y un pequeño deslizador de volumen: música de fondo mientras trabajas (ver más abajo). Bajo el menú, la franja de la isla: el proyecto, el código de la isla (`0000-0000-0000` hasta que el mapa se publique, para que la franja no se mueva) y la etiqueta del género.

## Música de fondo

**♪ Música** en el encabezado reproduce los archivos de audio de `Claude/music` de tu proyecto uno tras otro, en bucle (mp3, m4a, mp4, ogg, wav; orden alfabético, así que empieza los nombres con `01 `, `02 `... para elegir el orden). El deslizador junto a él fija el volumen. El interruptor, el volumen, la pista y la posición los guarda tu navegador, así que otra página de la consola sigue la música; tras cambiar de página, un navegador puede pedir un clic: el botón dice entonces **Reanudar**. El kit trae una pista, `Nocturnal Focus.mp3`, una sola vez: bórrala o añade la tuya, una actualización del kit nunca vuelve a tocar esa carpeta. Las instrucciones están también en `Claude/music/README.md`.

## Cómo se ven y se mueven las páginas (1.114)

Cada página está hecha con las mismas piezas, así que aprendes una página y conoces todas.

- **El color significa estado**: verde es hecho y probado, ámbar es tu turno, rojo es bloqueado, cian es en ejecución ahora, gris es sin empezar. Una forma de punto o una palabra siempre acompaña al color.
- **El movimiento muestra vida, y casi no cuesta nada**: un anillo alrededor de lo que se ejecuta, una lenta respiración en lo que espera, una luz que recorre el paso en curso. Nada se mueve cuando nada se ejecuta. Si tu sistema pide movimiento reducido, todas las animaciones se detienen.
- **Los números se alinean** en tablas y contadores, y las líneas de texto son lo bastante cortas para leerse.
- **Los paneles respiran**, cada uno a su ritmo (de 3 a 6 segundos), y la tarjeta principal de cada página se destaca un poco más. Una luz fina cruza la parte superior de la página cada pocos segundos, los puntos "en vivo" pulsan, y un número que cambia da un pequeño tic.
- **Onda de píxeles**: cuando los datos dentro de un panel cambian de verdad, una onda breve de pequeños cubos translúcidos pasa sobre él, rápida o lenta, en una dirección aleatoria. Como máximo una onda por panel cada 8 segundos. Para desactivarla, ejecuta `localStorage.setItem("kit-pixel-wave","off")` en la consola del navegador de la página.
- **Aura**: seis pequeños cubos bajo el título (Cian, Azul, Violeta, Magenta, Verde azulado, Hielo) cambian el color de acento del brillo, la onda de píxeles y el título. Los colores de estado (verde, ámbar, rojo) nunca cambian de tema. Los cubos pulsan uno tras otro, cada uno a su velocidad. Tu elección se guarda en este navegador.
- **Aura Auto**: el botón `Drift` junto a los cubos deja que el aura se desplace sola, desvaneciendo el degradado de un color al siguiente (de 3 a 8 segundos), y luego descansa un tiempo irregular (uno o dos segundos, o hasta 15). Haz clic en un cubo para volver a tomar el control.
- **Barras y anillos**: una barra de progreso se desliza a su nuevo ancho (y crece desde cero la primera vez), una luz recorre las barras llenas, los anillos se llenan con una curva suave y los porcentajes suben contando.
- **Movimiento**: el botón junto a Drift. Apagado sigue al sistema; encendido (iluminado) muestra siempre el movimiento, aunque Windows tenga "Efectos de animación" desactivados.
- **Al pasar el ratón**: cada recuadro se levanta un poco cuando pasa el ratón y empieza su propia animación: una onda de cubos, barras que vuelven a crecer desde cero, anillos que se vuelven a llenar y porcentajes que vuelven a contar. Funciona igual en cada página, incluida Skills.
- **Movimiento reducido**: si Windows tiene "Efectos de animación" desactivados, la página detiene todo lo que se mueve (la luz de arriba, el tic, el levantamiento al pasar el ratón); la respiración y los puntos, que solo cambian el brillo, siguen.
- **La pestaña seleccionada tiene una línea inferior**, no una barra de color en su lateral.
- **Teclado**: cada botón y campo muestra un contorno claro cuando llegas a él con la tecla Tab.

Las reglas y los motivos están en [el diseño de la consola](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/DESIGN.md) y para qué sirve cada página en [las notas de producto de la consola](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/PRODUCT.md). Si añades o cambias una página, ejecuta `python Claude/hooks/ui_lint.py`: debe imprimir `ui_lint: ok`.

Cuando tu ordenador tiene una versión del kit más nueva que el proyecto en el que estás, la consola lo dice. Ejecuta `/kit-update`, abre una sesión nueva y recarga la página.

## Texto de la página en tu idioma

El texto de página marcado para traducción sigue el idioma de la consola de la página Ajustes. Las páginas en inglés se sirven tal cual, y un texto sin traducción se queda en inglés. Cómo se marca un texto está en `i18n/README.md` del kit. La pantalla de revisión es la primera página cuyo texto completo, incluido el que muestra su script, viene de los archivos de idioma. La comprobación `python tools/i18n_lint.py` lista los textos de las páginas de la consola que todavía están escritos en inglés sin marcador; solo avisa.

## El interruptor de encendido/apagado del proceso automático

Los interruptores están en la página Roadmap, junto a las flechas del flujo de trabajo.

Un interruptor enciende y apaga el proceso automático. Su posición muestra lo que se ejecuta de verdad: **encendido**, **apagado**, o **parando** mientras el ciclo actual termina (haz clic otra vez para cancelar la parada). Apagarlo te pide confirmación.

El interruptor **Bloqueo** junto a él mantiene el bloqueo del proceso a propósito, para que no empiece uno nuevo (uno en marcha sigue funcionando). Apagarlo quita un bloqueo puesto a mano o dejado por un proceso que ya no existe. Para un proceso que no ha terminado un ciclo en más de 30 minutos, pregunta primero, y nunca mata el proceso. La línea de abajo muestra quién tiene el bloqueo, su antigüedad y la carpeta del proyecto que lee la consola.

Encenderlo construye el comando del guardián (`python tools/pipeline_guardian.py supervise --lab <lab>`) desde el Python en uso y la carpeta real del laboratorio. Un `plan/START-KIT-GUARDIAN-LOOP.cmd` escrito a mano se ignora. Si ningún guardián aparece en 8 segundos, el botón muestra el motivo (la última línea del registro del guardián) en lugar de quedarse en rojo. `/kit-doctor` lista un archivo de lanzamiento antiguo que apunta a una carpeta que ya no existe.

Para ejecutar el proceso automático sin abrir la consola, haz doble clic en `Claude/start-pipeline.cmd` (Windows). Inicia en segundo plano el proceso automático y el router de modelos gratuitos: sin página de consola, sin navegador, sin UEFN. Iniciarlo dos veces mantiene un solo proceso por proyecto. Con el interruptor **Bloqueo** activado no inicia ningún proceso y dice cómo desbloquearlo.

## El kit se limpia solo

Tras días o semanas fuera, los restos antiguos no deben bloquear el proceso. En cada arranque del kit, y una vez al día mientras el proceso funciona, el kit ordena el proyecto:

- las concesiones caducadas, y los paquetes cuya tarea ya está Hecha o Fuera de alcance, se apartan;
- un bloqueo cuyo dueño ya no existe se elimina (un bloqueo que pusiste a mano nunca se elimina);
- un freno para un trabajador (`relay/STOP-cod`) que espera una versión que ya publicaste se aparta;
- una tarea dejada **En curso** sin nadie trabajando en ella vuelve a **Por hacer**;
- un `after:` que apunta a una tarea terminada se considera cumplido.

No se borra nada tuyo. Los archivos movidos se quedan en `Claude/relay/archive/self-clean/` durante 30 días (ajuste `pipeline.archive_retention_days`, 0 los guarda para siempre), y después solo se borran los archivos que la limpieza dejó allí. La página Problemas muestra lo que hizo la última limpieza. `Claude/logs/self-clean.log` dice qué pasó. Tus propios archivos `STOP` nunca se tocan. Para ver lo que haría sin cambiar nada: `python tools/cleanup.py --self-clean --lab <lab>`.

Los registros se rotan una vez al día, y al arrancar el kit cuando se perdió un día. Las líneas de días pasados se mueven de cada registro a `logs/archive/` como archivos `.gz` comprimidos, uno por registro y día. Los archivos de los registros de texto (`*.log`) con más de 7 días se borran (ajuste `logs.keep_days`). Los archivos de los registros `.jsonl` nunca se borran: la consola los lee junto con el archivo actual, así que sus números no cambian. Esto cubre `Claude/logs` del proyecto, los registros propios del kit y los del router. Los archivos de datos (libro de tokens, salud de los modelos, recetas, mapa MCP) nunca se tocan. Un registro que otro programa mantiene abierto se reintenta y se deja para la próxima ejecución.

La página Ajustes también tiene el interruptor "Subagentes" (activado por defecto) y el número "Máx. subagentes" (de 1 a 5): los trabajadores de pago pueden iniciar ayudantes en un paquete; los modelos gratuitos nunca lo hacen.

El proceso tampoco termina ya por sí solo: un error en un ciclo se informa y el ciclo siguiente se ejecuta, y tras una actualización del kit arranca su nueva versión por sí solo.

## Ajustes

Settings, el último del menú, abre los ajustes del kit por tema, con un cuadro de búsqueda, **reset** y **undo** para los cambios y **Export debug bundle**. Un ajuste riesgoso pide confirmación.

![La página Ajustes](images/shot-settings.png)

## La página Problemas

La página solo lista lo que todavía está mal. Los mensajes iguales son una sola fila; las filas con más eventos van primero, una página cada vez, con **Anterior** y **Siguiente**.

No hay que marcar nada. En cada ciclo del proceso, un problema que se resuelve desaparece: el paquete está terminado, la rama bloqueada se fusiona, el archivo que faltaba vuelve, el trabajador vuelve a funcionar. Un paquete aparcado se queda hasta que lo dividas, lo arregles o lo descartes. Los mensajes que el kit no puede comprobar se eliminan tras 7 días (`console.problems_retention_days` en los ajustes).

Un paquete que solo espera su turno no se informa como problema.

![La página Problems (datos de ejemplo)](images/shot-problems.png)

## Qué trabajador arranca el proceso automático

El proceso automático arranca un programa trabajador por cada paquete en espera. Hay dos, y ninguno es obligatorio: **Cod** (Claude Code sin interfaz, `claude -p`, a través del mismo router y los mismos modelos gratuitos que el Cod con el que hablas) y **OpenCode**. El ajuste es `pipeline.worker` en `Claude/config/kit-settings.json`:

- `auto` (el valor por defecto) usa lo que esté instalado. Un paquete va al trabajador nombrado en su línea de cabecera `worker:` (sin línea significa Cod). Con solo Claude Code instalado, los paquetes de OpenCode simplemente esperan.
- `cod` u `opencode` fuerza un trabajador.

El kit construye el comando a partir del programa que encuentra, así que no hay ninguna ruta que escribir a mano. Un trabajador que no está instalado nunca es un error de todo el proceso: se dice una vez en `logs/watchdog.log` y en el cuadro del proceso ("opencode: not installed, 0 packages affected", "cod: ready"), y solo sus propios paquetes esperan. Cuando no se encuentra ningún programa, el cuadro dice "No worker program found: install Claude Code or set pipeline.worker". `pipeline.max_parallel` (por defecto 5) limita cuántos paquetes de Cod se ejecutan a la vez. El vigilante trata tu sesión interactiva, el proceso y OpenCode como tres carriles separados (T-838): la actividad reciente de una sesión interactiva ya no impide que el proceso arranque su siguiente paquete; sigue esperando cuando todas las ranuras tienen un paquete en `relay/running`, o tras un límite de uso o un bloqueo reciente.

El kit toca solo proyectos de UEFN y solo su propia consola. Una carpeta con la misma estructura `Claude/` pero sin archivo `.uefnproject` (al lado o encima) y sin marcador del instalador queda intacta por la sincronización. Reiniciar la consola detiene solo el servidor que arrancó este proyecto, comprobado por su proyecto, id del kit, número de proceso y línea de comandos; un programa que solo ocupa el puerto de la consola, o la consola de otro proyecto, nunca se detiene.
