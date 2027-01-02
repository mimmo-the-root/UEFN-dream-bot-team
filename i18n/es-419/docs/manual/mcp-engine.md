<!-- i18n: lang=es-419 source=docs/manual/mcp-engine.md version=1.124.130 reviewed=no srcsha=59ec5c500414 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/mcp-engine.md">docs/manual/mcp-engine.md</a>.</em></p>

# El motor MCP

El servidor MCP de UEFN es la forma en que los agentes leen y cambian lo que hay dentro de UEFN: dispositivos en el nivel, widgets, archivos Verse, assets e incluso una sesión en marcha. Es el motor bajo casi todo lo que hace el kit, y crece rápido.

## Por qué el kit lo mapea

Epic añade herramientas al MCP más rápido de lo que las anuncia. Una herramienta que nadie conoce es una herramienta que nadie usa. En el primer mapa completo, hecho con UEFN 42.40, el servidor ofrecía **28 toolsets y 388 herramientas**, mientras que los contratos de herramientas propios del kit documentaban **6**. Eso es menos del 2 %.

Así que el kit hace dos cosas: toma un mapa completo del MCP y, desde entonces, te dice qué ha cambiado.

## Qué contiene hoy

Estas familias se vieron en el primer mapa. El uso de solo lectura siempre está bien; todo lo que escribe, guarda, compila o inicia una sesión te pide permiso antes.

| Familia | Qué puede hacer |
|---|---|
| Dispositivos | Leer y ajustar propiedades, cableado y eventos de dispositivos; colocar dispositivos. |
| Widgets (UMG, campos de Verse, enlaces de vista, animaciones) | Leer árboles y campos de widgets, crear y editar widget blueprints. |
| Verse | Listar y escribir archivos Verse, compilar el proyecto. |
| Sesiones | Iniciar una sesión, enviar cambios, leer registros de cliente. |
| Scene graph | Entidades y sus componentes. |
| Editor | Capturar el viewport, leer registros, ejecutar lotes de llamadas. |
| Assets | Materiales, Niagara, física, tablas de datos y curvas, texturas, mallas. |

La mayor parte de esto **todavía no lo usa el kit**. Leer árboles de widgets funcionó en la primera prueba; escribir está expuesto pero aún por probar. Iniciar una sesión, leer registros de cliente y capturar el viewport parecen el camino hacia pruebas de juego y capturas automáticas, pero eso es una suposición basada en los nombres de las herramientas, no algo demostrado.

## El kit lo mapea por sí mismo

Tú no haces nada. En cada inicio de sesión el kit mira, en una fracción de segundo, si el MCP de UEFN está respondiendo. Si lo está, y el último mapa completo tiene más de seis horas, mapea todo el MCP en segundo plano y prueba las herramientas seguras. Entre mapas completos hace una revisión más barata (solo la lista de herramientas, como máximo cada diez minutos) y compara una huella de todo el catálogo con la guardada: si Epic cambió algo sin una versión ni un lanzamiento, el mapa completo se ejecuta de inmediato. No gasta tokens de IA y nunca retrasa la sesión. Si UEFN está cerrado, se queda en silencio y lo vuelve a intentar la próxima vez.

**Lo que muestra la página Knowledge (herramientas del Editor).** Un cuadro de Autodiscovery cuenta lo encontrado desde el primer mapa: recién descubiertas (7 y 30 días), reformuladas, y las últimas herramientas nuevas con el día en que se vieron por primera vez. Una herramienta que solo cambió de nombre no es nueva: se empareja con la antigua (misma descripción, mismos argumentos, o la tabla de nombres de 43.00 enviada) y conserva su día de primera aparición.

**¿Siguen siendo válidas las herramientas renombradas?** Una herramienta renombrada con la misma descripción y los mismos argumentos es la misma: sus recetas siguen válidas. Una actualización no pide volver a probar todo. Solo una receta que envía un argumento que ya no existe, o cuya herramienta desapareció, aparece como **no funciona**. Las herramientas nuevas empiezan como **aún no probadas** y las herramientas que escriben nunca se llaman en masa.

El kit guarda:

- el **mapa**, un catálogo legible agrupado por toolset, con una suposición de lectura o escritura para cada herramienta, si fue probada, y una marca en las que el kit ya usa;
- las **novedades**: las herramientas añadidas, eliminadas o cambiadas desde el último mapa, con una línea sobre lo que hace cada herramienta nueva;
- el **historial**: el mapa anterior, y una línea en un registro de cambios por cada cambio, con la fecha y la versión de UEFN.

Esto funciona por su cuenta, haya o no una nueva versión del kit publicada: lee tu UEFN, no el repositorio del kit.

El MCP pertenece a UEFN, no a un proyecto, así que hay **un solo mapa para todos tus proyectos**. Vive en `.claude\skills\mcp-tool-contracts\references\map\` en tu carpeta de usuario. Las descripciones que contiene son el texto de Epic, así que esta carpeta se queda en tu ordenador y nunca se publica ni se copia en un proyecto.

## Las pruebas

El kit también prueba el MCP, de forma segura. Solo llama a herramientas de solo lectura (lo dice el servidor, o el nombre empieza por get, list, find, describe, query, search, count, is o has) y que no necesitan argumentos. Las herramientas de escritura nunca se llaman. Cada resultado queda registrado, y una herramienta que funcionaba la última vez y ahora falla se informa como **dejó de funcionar**: así te enteras de una actualización de UEFN que rompió algo antes de que rompa tu sesión.

Puedes ver los números en la página **Knowledge** de la consola, en la sección UEFN MCP: cuántas herramientas tienen una receta sobre el total, y cuántas de ellas están probadas (recalculado en cada mapa, así que las ves crecer a medida que se añaden recetas), qué encontraron las pruebas y las últimas novedades.

## Cómo lo usan los agentes

Al coder, al agente de QA y al agente de arranque se les dice: antes de hacer algo a través de UEFN, busca en el mapa (`mcp_map.py --find` seguido de algunas palabras) y prefiere una herramienta hecha para ese fin antes que un atajo. Nunca adivinan un nombre de herramienta. Cuando el mapa encuentra novedades al inicio de una sesión, el agente te dice en dos líneas qué hay de nuevo y qué podría hacer por tus mapas, y solo propone.

## Notar lo que cambió

El mapa se actualiza solo, así que las novedades llegan la próxima vez que abras una sesión después de tener UEFN abierto. `/mcp-snapshot` hace lo mismo al momento si no quieres esperar. `/kit-doctor` añade una nota cuando todavía no hay mapa, o cuando UEFN no ha estado abierto durante un mes. Es una nota, nunca un problema.

## Recetas después de una nueva versión de UEFN

Cuando UEFN cambia una herramienta, las recetas que la usan se quedan como están hasta que una llamada real diga lo contrario. `python Claude/hooks/recipes_status.py --stale` sigue listando las recetas cuya herramienta cambió o se eliminó, a partir del historial de mapas guardado, para quien quiera repetirlas con el guardián del laboratorio.

## Qué pasa con las novedades

1. El agente te dice qué hay de nuevo y para qué podría servir. Nada cambia por ello sin tu sí.
2. Cuando una herramienta resulta útil, entra en los contratos de herramientas del kit, para que todos los agentes usen la misma y de la misma manera.
3. Las herramientas de las que depende el kit están listadas en `Claude/reference/mcp-known-tools.json`; de ahí sale el recuento de "lo que usa el kit".

> **Aviso** Las herramientas de escritura cambian tu proyecto. Guarda solo las rutas que cambiaste: una lista vacía guarda todos los assets sin guardar del proyecto, incluido trabajo que no pretendías guardar. A los agentes se les dice esto, y conviene que lo sepas tú también.

> **Nota** Si UEFN está cerrado o el MCP no es alcanzable, el mapa no se hace y no se adivina nada. Un mapa antiguo es mejor que uno inventado.

## El laboratorio de exploración

Para saber qué hace realmente una herramienta, el kit tiene un módulo de laboratorio (`Claude/hooks/mcp_lab.py`). Un agente lo usa para llamar a cualquier herramienta del MCP; cada llamada se escribe en `Claude/logs/explore-ledger.jsonl`, y las reglas de seguridad viven en el código, no en una petición.

- **En un proyecto real** el laboratorio solo escribe dentro de una carpeta `KitTest`, necesita un interruptor para las herramientas de nivel y de sesión de juego, y nunca borra.
- **En un proyecto de laboratorio** (un proyecto limpio que puedes tirar) activas `LAB_AGGRESSIVE=1` y `LAB_ROOT=/<nombre del proyecto>` y creas el archivo `Claude/LAB-PROJECT.txt`. El laboratorio solo arranca si ese archivo existe y el nivel abierto está realmente dentro de ese proyecto. Entonces puede borrar, colocar dispositivos, ejecutar sesiones de juego, editar Verse y ejecutar Python. Nunca cierra ni reinicia el editor y nunca toca una ruta de disco fuera del proyecto.

Lo que encuentra una exploración se escribe una vez, por área, en el kit (`mcp-tool-contracts/references/areas/`), para que nadie repita el trabajo. La misión que se da al explorador está en `mcp-tool-contracts/references/exploration-mission.md`.

## Llamadas que el kit rechaza

Hay dos lecturas que se sabe que son enormes: `find_assets` sin filtro (unos 120 MB, la conexión con el editor se cierra) y `GetLogEntries` con `maxEntries` 0 y sin patrón (unos 2,4 MB). Un hook (`mcp_heavy_guard.py`) las rechaza antes de que lleguen al editor y dice qué pasar en su lugar: una `folder_path` más un `name`, un `asset_type` o `tags`, o un `pattern`. No cuesta nada y no se puede negociar; el dueño puede desactivarlo con `UEFN_KIT_GUARD=0`.

## Baterías largas

En un proyecto de laboratorio el kit puede probar todo el toolset sin que nadie escriba una prueba por herramienta. `Claude/hooks/mcp_cover.py` lee el esquema de entrada y salida de cada herramienta, detecta qué herramientas producen qué tipo de objeto (una herramienta que devuelve un widget blueprint puede crear el accesorio que necesita otra herramienta), construye esos accesorios y llama a cada herramienta, en varias pasadas. Las herramientas destructivas van al final, y las herramientas de listado se limitan a una carpeta de prueba para que no devuelvan todo el motor. El resultado es `Claude/docs/mcp/COVERAGE.md`: cuántas herramientas respondieron, cuántas están vivas pero aún necesitan una receta, y qué tipos de objeto todavía no sabemos crear.

Tres suites más repiten cosas para encontrar lo que una sola llamada oculta: `soak` repite crear, editar, compilar, guardar y borrar muchas veces y avisa si el editor se vuelve más lento; `session` ejecuta el bucle de sesión de juego varias veces con tiempos y siempre detiene la sesión; `mapcheck` confirma que el mapa guardado sigue coincidiendo con el servidor.

`Claude/hooks/mcp_queue.py` las ejecuta una tras otra. Arráncalo en una segunda terminal y espera, sin gastar tokens, a que termine la exploración; después ejecuta las cuatro suites y escribe `QUEUE-REPORT.md`.

## ¿Qué tan segura es una receta?

Cada herramienta y cada receta está en uno de tres estados: **funciona**, **no funciona** o **aún no probada**. Una receta funciona cuando ese tipo exacto de llamada (misma herramienta, mismos nombres de argumentos, mismos interruptores; el texto y los números no importan) tuvo éxito durante trabajo real. Las llamadas de exploración en el laboratorio o de las pruebas largas no cuentan.

**¿Caduca una prueba?** No. Una herramienta o receta está en uno de tres estados: **funciona**, **no funciona** o **aún no probada**. Una actualización de UEFN o del kit no cambia el estado y no pide volver a probar. Una llamada real posterior que falle la pasa a *no funciona*; un éxito real posterior la devuelve. La versión de UEFN de cada llamada se sigue escribiendo en el registro de trabajo, solo como dato.

No tienes que hacer nada. Cada llamada de tus agentes a UEFN durante el trabajo real la anota un pequeño hook (`Claude/hooks/mcp_work_log.py`) en `Claude/logs/explore-ledger.jsonl`, solo en tu computadora. La prueba también se guarda en tu perfil (`~/.claude/mcp-evidence.json`, solo los nombres de los campos), así que borrar un proyecto no la pierde. `python Claude/hooks/recipes_status.py --report` muestra cómo vas y no escribe nada. La pestaña Knowledge muestra lo mismo en la tarjeta de herramientas UEFN MCP. Una prueba hecha en un proyecto también cuenta en todos los demás proyectos de la misma computadora, siempre que la versión de UEFN sea la misma.

Para compartir lo que probaste, abre la pestaña Knowledge (Contribute to the community está activado por defecto) y pulsa **Contribute** junto a *UEFN MCP evidence* en *To share*. El cuadro *Recetas nuevas por publicar*, en *Editor tools*, lista las recetas que tu trabajo probó, con su estado y los botones **Keep private** / **Promote all**. Ves el JSON exacto, y terminas en GitHub con tu propia cuenta; el kit no envía nada por su cuenta. (Desde una terminal, `recipes_status.py --export out.json` genera el mismo archivo.) El archivo contiene solo un recuento por receta (cuántas veces funcionó, cuántas fallaron, el último error breve). No tiene argumentos, ni rutas, ni nombres de proyectos, así que no puede revelar tus islas. El mantenedor combina los recuentos de muchas personas y, con `--apply --write`, marca las recetas como probadas en la siguiente versión. La siguiente batería omite las recetas que ya están probadas, y una receta que vuelve a ejecutar con sus propios argumentos y que funciona también queda probada.

También puedes saltarte por completo las baterías largas: si suficientes personas comparten lo que probaron, las recetas se vuelven probadas versión tras versión. Las baterías solo lo hacen más rápido. En cada versión solo una ejecución de validación hecha a través del envoltorio protegido (`mcp_lab.py`) en la versión de UEFN que el kit mapea en ese momento puede convertir una receta en probada para todos; una llamada hecha durante el trabajo normal nunca lo hace.

## Cómo se hace una llamada y qué pasa cuando falla

**Los argumentos vienen del servidor.** Antes de una llamada, el kit compara los nombres de los argumentos con el esquema que publica el servidor. Un nombre que falta o está mal se responde en tu computadora con una línea que dice cómo corregirlo, así que no se envía nada ni vuelve un error largo.

**Una llamada fallida no se repite tal cual.** Tras un rechazo, la misma llamada con los mismos argumentos queda retenida 24 horas (freno de reintentos): cambia los argumentos o corrige la causa. Compilar nunca se retiene (el resultado depende de tus archivos, no de los argumentos), y volver a intentar una llamada retenida no reinicia las 24 horas.

**Una cosa se arregla sola.** En el laboratorio, si una lectura se rechaza porque antes hay que abrir algo (una secuencia, por ejemplo), el envoltorio lo abre, repite la lectura una vez y recuerda el paso. Las escrituras nunca se repiten solas.

**Qué queda anotado.** Una llamada del trabajo real que llega al editor va a un registro local como respondida o rechazada. El envoltorio del laboratorio anota además las llamadas que rechaza y las que no tienen respuesta, con el motivo. Una llamada que la protección detiene antes de salir no se envía: el motivo aparece al momento. `Claude/hooks/mcp_lessons.py` lista los errores que se repiten.

**Última prueba real (UEFN 6.0.0, 28 de diciembre de 2026).** En la última pasada por las herramientas aún no probadas, 41 quedaron sin una llamada exitosa. Las causas: un objeto que UEFN no permite, un objeto que el editor no ve cuando se pasa por nombre, un riesgo conocido de cierre, o un paso que debe hacer una persona en el editor.

| Toolset | Herramientas sin una llamada exitosa |
|---|---|
| ControlRigSequencerEditorLibrary | 10 |
| SequencerAnimToolsEditorLibrary | 6 |
| MovieSceneSectionExtensions | 4 |
| MovieSceneSequenceExtensions | 3 |
| WidgetBlueprintEditorSubsystem | 3 |
| LevelSequenceEditorSubsystem | 3 |
| SessionToolset | 2 |
| PCGToolset | 2 |
| PCGEditorSubsystem | 2 |
| MetaSoundAuthoringToolset | 1 |
| MovieScenePropertyTrackExtensions | 1 |
| VerseFieldsToolset | 1 |
| ProfilerToolset | 1 |
| CanvasToolset | 1 |
| MVVMToolset | 1 |

## Cuando UEFN se cierra o se bloquea

`Claude/hooks/uefn_session.py` dice qué está haciendo UEFN y, solo después de un fallo, puede volver a arrancarlo. Sigue la idea de un puente de editor de código abierto; el crédito de licencia está en los avisos de terceros del kit.

- `python Claude/hooks/uefn_session.py status` solo mira, nunca cambia nada. Lee el registro del editor, los programas en ejecución y los dos puertos, y responde uno de estos: not running, starting, hub (la pantalla de inicio), opening, project open, closing, another project open, open failed, crash dialog.
- `python Claude/hooks/uefn_session.py recover` vuelve a abrir el proyecto. Se niega salvo que se cumpla todo esto: ningún editor en ejecución, la última ejecución terminó en un fallo, tú lo activaste (`auto-recover: yes` en `Claude/LAB-PROJECT.txt`, o `UEFN_AUTO_RECOVER=1`; está desactivado por defecto), es el mismo proyecto, y no ha intentado ya dos veces en los últimos 30 minutos. `--wait 180` espera a que el proyecto vuelva a estar abierto (en la práctica, un minuto aproximadamente).
- Un cierre normal no es un fallo. Un editor terminado a la fuerza sí es un fallo. La ventana de fallo del reportador de Epic junto a un editor sano tampoco es un fallo.
- **Un editor en ejecución nunca lo cierra ni lo termina a la fuerza un agente.** Si UEFN se detiene en la pantalla de inicio, el agente te lo dice y tú abres el proyecto. Para evitarlo, configura UEFN para que abra el último proyecto al iniciarse: `python Claude/hooks/uefn_session.py set-load-on-startup LastProject` (solo mientras UEFN está cerrado; guarda una copia de seguridad).

## UEFN 43.00: 807 herramientas, nombradas una a una

Antes de que exista el primer mapa (una instalación nueva), la tarjeta de herramientas del Editor lo dice: la lista de herramientas que viene con el kit es la línea base de 43.00, y la lista de tu propia UEFN se lee del gateway en la primera conexión.

Hoy el servidor de UEFN 6.0.0 ofrece **109 toolsets y 1676 herramientas** (668 de lectura, 905 de escritura y 103 de ejecución según el accessMode del propio servidor). Esta sección es la historia de la 43.00.

En la 43.00 el servidor ofrece **807 herramientas en 24 toolsets**. Cada herramienta tiene su propio nombre para Claude Code (`mcp__unreal-mcp__<Toolset>_<Tool>`) en lugar de un único `call_tool` genérico; los scripts son asíncronos (`async def run()` con `await execute_tool(...)`); los nombres de argumentos van en camelCase y el filtro de `FindAssets` está anidado. Los guardianes del kit, la consola y las recetas leen ambas formas, la antigua y la nueva, y una tabla incluida (`mcp-names-43.json`) une los nombres antiguos de herramientas con los nuevos, así que una receta o una prueba no se pierde cuando una herramienta solo se renombra. UEFN también es el contenedor de otras herramientas del editor de Unreal (MetaSound, Niagara, PCG, Sequencer, MetaHuman y más): aparecen como toolsets del mismo servidor y se cubren igual que el resto.

**Una actualización silenciosa se detecta.** El servidor de la 43.00 no informa ninguna versión, así que el kit compara una huella de todo el catálogo y encuentra renombrados (misma descripción, o el mismo nombre con otras mayúsculas o guiones bajos), herramientas nuevas con su fecha de primera aparición, herramientas reformuladas y herramientas eliminadas, incluso entre dos versiones de UEFN. Una revisión barata de la lista de herramientas se ejecuta como mucho cada diez minutos; el mapa completo y las pruebas solo cuando cambia la huella.

**¿Vuelvo a probar todo después de un renombrado?** No. Una herramienta solo renombrada, con la misma descripción y los mismos nombres de argumentos, conserva su prueba. Una receta aparece como **no funciona** solo cuando ya no existe un nombre de argumento que envía, o cuando su herramienta desapareció.

**Herramientas que detienen el editor.** Una herramienta que cerró la conexión o hizo caer el editor pasa a una lista de evitación (`mcp-avoid.json`, más una lista que el mapa aprende en tu ordenador). El guardián la rechaza, las pruebas seguras la saltan, y solo tú puedes quitarla después de probarla en un proyecto desechable. Las herramientas que esperan a que actúes en el viewport (como el dibujo de splines de PCG) también están en la lista. `tests/test_guard_names.py` comprueba sin conexión, contra el mapa guardado, que cada nombre de herramienta de la lista de evitación, las pistas de rechazo y las recetas todavía existe; un nombre que ya no existe se borra de los archivos del guardián, o se lista con un motivo en `guard-names-allowlist.json`. `kit_doctor` muestra el resultado en una línea.

**Los argumentos obligatorios vienen del servidor (1.124.86).** Antes de una llamada el kit comprueba los argumentos que el propio esquema de entrada del servidor marca como obligatorios, para los nombres de herramienta actuales (UEFN 6.0.0: 1676 herramientas, 1427 con argumentos obligatorios; `python tools/build_required_args.py <schemas.json>` reconstruye la tabla). Si falta uno, la llamada se rechaza con una línea que dice qué añadir. Una herramienta cuyo esquema el kit no conoce pasa y se anota una vez al día en `Claude/logs/mcp-preflight-ledger.jsonl`. La lista de evitación también tiene los nombres de la 6.0.0: cuando la herramienta antigua ya no existe, sus herramientas más parecidas de la 6.0.0 se bloquean hasta que las pruebes en un proyecto desechable.

**Un agente por área.** Diez agentes cada uno es dueño de una porción del toolset (lecturas del editor, nivel y PCG, assets, dispositivos, entidades de Scene Graph, Verse y sesiones, UI, efectos y audio, perfilado, Sequencer), así que dos de ellos no escriben en el editor a la vez. `python Claude/hooks/mcp_owner.py Toolset/Tool` dice quién es dueño de una herramienta; una herramienta que Epic añada mañana pertenece a la sesión principal hasta que una regla nombre a su dueño.

**Las skills propias de Epic.** El servidor lista unas treinta skills propias. El kit no las copia: `uefn-epic-skills` dice cuándo leer una primero y qué añade el kit (qué decidir y qué probar).

## Trampas conocidas de UEFN 43.00

- Una secuencia de nivel hecha a través del MCP no se guarda sola; reiniciar el editor la pierde. Guárdala, o reconstrúyela.
- Algunas herramientas detienen el editor cuando se las llama con argumentos inventados, y los argumentos de ejemplo de un mapa son inventados. Llama a una herramienta con argumentos reales, sacados de una lectura, o en un accesorio hecho para ella.
- Las posiciones se muestran en LUF, pero las herramientas usan XYZ del motor.
- El filtro de clases del proyecto rechaza algunas clases (un actor de malla estática simple, por ejemplo); usa un actor simple con un componente.
- Un preset o un constructor que lee un asset fuera del proyecto lo rechaza el guardián del laboratorio: copia primero el asset al laboratorio.
- Las funciones experimentales (el pipeline de salud y daño, los NPC de modelo, `timer`, `playable`, el splat gaussiano) hacen una isla que no se puede publicar.

## Trampas conocidas de UEFN 42.20

Estas también están escritas en las skills, para que los agentes las eviten.

- **Lectores de mallas estáticas que hacen caer el editor:** `get_lod_count`, `get_number_verts`, `get_num_triangles`, `get_num_sections` y `agg_geom.export_text()`. No los llames.
- **Esquema de entrada dinámico:** `GetDynamicInputSchema` hizo caer el editor una vez con una entrada que no era dinámica. Úsalo solo en una entrada dinámica verificada.
- **Componentes de UI:** `AddUIComponent` acepta solo las clases que el proyecto permite; cualquier otra clase responde "is not permitted in this project".
- **"Overwrite Existing Object":** crear un asset con un nombre que ya existe abre una ventana que espera un clic y bloquea el MCP. Elige un nombre nuevo, o comprueba antes que no existe.
- **Herramientas marcadas `[experimental]`:** pregunta al dueño antes de usarlas; el mapa las muestra como "pregunta primero al dueño".
- **Editor en segundo plano:** algunas llamadas esperan a que la ventana de UEFN esté en primer plano. Si una llamada se queda colgada, dilo en lugar de reintentar en un bucle.
- **Control de revisión desconectado:** `StartSession` falla con "Validation failed" y el MCP puede quedarse colgado. Vuelve a conectarlo primero.
- **Una llamada que cambia algo y agota el tiempo:** puede haber funcionado. El agente lee el estado del editor antes de cualquier reintento, así que no crea un segundo dispositivo, entidad, archivo o sesión.
- **`save_assets` sin lista de assets** guardaría todos los assets sin guardar del proyecto. El guardián del kit lo rechaza; el agente nombra los assets que cambió.
- **Números de mallas sin que falle:** lee la etiqueta del registro de assets `Triangles`, `static_materials`, la caja delimitadora o los ajustes de Nanite en lugar de los lectores que fallan.
- **Más llamadas que hacen caer el editor:** el comando de consola `EDIT COPY` sin contexto de mundo, y abrir un editor de assets desde Python.
- **Llamadas que necesitan un panel:** una llamada como `SelectAssets` puede agotar el tiempo cuando el panel que necesita (el Content Browser) no está abierto o no está listo. Otras herramientas culpan al ajuste 'Use Less CPU when in Background'; en nuestra prueba la llamada respondió en 1.4 s con otra aplicación encima, así que comprueba antes el panel.
- **Rotaciones:** pasa un rotador por nombre (roll, pitch, yaw), nunca por posición; el orden (roll, pitch, yaw) gira un actor en la dirección equivocada.
- **UEFN 42.40 hace dos preguntas nuevas** que bloquean el editor hasta que respondes: un aviso de confianza cuando se abre un proyecto y un aviso para activar Python Editor Scripting.

## Descubrimiento y la batería de pruebas (R17)

El kit no solo mapea las herramientas; también las prueba. El primer mapa completo del servidor en vivo tenía **807 herramientas en 24 toolsets**, y un segundo mapa encontró después las mismas 807 herramientas, así que ese día no hubo nada que reparar.

- **Batería de solo lectura.** Las 358 herramientas de solo lectura se llamaron una vez con argumentos vacíos: 69 respondieron, 253 pidieron argumentos, 10 fallaron sin una secuencia abierta ni una sesión, 20 se saltaron a propósito y 6 no estaban en la lista en vivo. La comprobación que ejecuta las 30 llamadas estándar del kit dio el mismo resultado antes y después (21 de 30 pasan).
- **Los scripts ahorran lectura.** El mismo trabajo hecho en 5 scripts en lugar de 52 llamadas directas devolvió 9,658 caracteres en lugar de 185,086 (-94.8 %).
- **Las recetas se reparan solas.** Cuando una herramienta cambia un nombre de argumento, la herramienta de reparación asigna la receta antigua al nuevo nombre, pone en cola una nueva comprobación en vivo y marca como no funcionando una receta que no se puede recuperar, para que nunca vuelva a enviarse. Con recetas reales esto todavía no se ha ejecutado: no medido.
- **Aún sin probar.** Las 411 herramientas de escritura (necesitan un nivel de pruebas y assets de prueba) y las 253 herramientas que necesitan argumentos reales. Las 38 herramientas peligrosas se quedan sin tocar. La lista con el motivo de cada una está en `docs/R17-REPORT.md` y `docs/MCP-OPEN-TESTS.md`.

## La forma gateway (MCP-1A)

Algunas versiones de UEFN muestran solo cuatro herramientas (`call_tool`, `describe_tools`, `describe_toolsets`, `list_toolsets`) y guardan las herramientas reales dentro de toolsets: medido, 109 toolsets y 1676 herramientas. El mapa las lee con `list_toolsets` y `describe_toolsets` (en plural, una lista de nombres, 12 por petición) y guarda cada herramienta con su nombre de toolset y su nombre de herramienta por separado, porque `call_tool` recibe `toolset_name` y `tool_name` por separado y responde "not found" a un nombre precedido por su toolset. Solo se hacen lecturas.

Leer, escribir y ejecutar salen del `accessMode` del servidor; el nombre de la herramienta se usa solo cuando el servidor no da ninguno. Si el nombre y el servidor no coinciden, la herramienta cuenta como escritura y el kit nunca la llama. `python Claude/hooks/mcp_map.py --contrasts` lista esas herramientas (toolset, herramienta, lo que dice el nombre, lo que dice el servidor) en `Claude/logs/mcp-access-contrasts.md`. La página de herramientas del Editor muestra leer, escribir y ejecutar por separado.

## Recetas y el gateway (MCP-1B)

`python Claude/hooks/recipes_map.py --report` comprueba cada receta contra el mapa guardado sin ejecutar nada: herramienta presente, accessMode declarado, nombres de argumentos iguales. Si solo cambió el nombre del toolset, la receta es *renamed*; si ya no coincide, se lista en `Claude/logs/recipes-to-replay.md` y aparece como **no funciona**. `--apply` primero copia las recetas y el registro de llamadas probadas en `Claude/logs/recipes-backup-<time>/` y luego renombra. Nunca marca una receta como probada. Si no se puede leer un esquema, no escribe nada. El kit también ejecuta `--apply` por sí solo cuando cambia la lista de herramientas, en la actualización en segundo plano al iniciar una sesión.
