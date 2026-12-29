<!-- i18n: lang=es-419 source=docs/manual/troubleshooting.md version=1.124.130 reviewed=no srcsha=f2946edc0e91 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/troubleshooting.md">docs/manual/troubleshooting.md</a>.</em></p>

# Solución de problemas

Actualizaciones, el doctor y los problemas que más se encuentran.

## Mantén el kit al día

Cada vez que inicias `claude` en un proyecto, el kit compara los archivos de ese proyecto con la copia de `~/.claude/kit-template/` y actualiza lo que está viejo o falta. La versión anterior de un archivo reemplazado se guarda en `Claude/logs/kit-backup/`. Tus datos propios nunca se tocan: `Claude/docs/`, `Claude/logs/` y tu `CLAUDE.md` fuera de los bloques del kit.

> **Nota** Los kits anteriores a la v1.108.3 no se actualizan solos: ejecuta `/kit-update --fetch` una vez (consulta [Instalar](ch:install)).

La copia en `~/.claude/` también se actualiza sola: como máximo una vez cada 6 horas, al empezar la sesión se comprueba GitHub en segundo plano y, si existe una release más nueva, se descarga sin frenar la sesión. El proyecto se actualiza entonces al empezar su siguiente sesión. La actualización descarga el archivo de release `kit.zip`; GitHub cuenta esas descargas, y así el autor sabe aproximadamente cuántas máquinas usan cada versión (desde tu ordenador no se envía nada). La comprobación escribe una línea en `~/.claude/kit-auto-update.log`. Para desactivarla, crea un archivo vacío `~/.claude/kit-auto-update.off`. Tanto el hook del proyecto como el hook global inician la comprobación. La primera vez, ejecuta `/kit-update --fetch` (o `update-my-profile.cmd`) una vez, para que los archivos nuevos queden en su sitio.

- `/kit-update` actualiza el proyecto actual ahora.
- `/kit-update --fetch` descarga primero la última release de GitHub en `~/.claude/kit-template/` y después actualiza el proyecto.
- Después de una actualización, **abre una sesión nueva** (las reglas, los agentes y los hooks se leen al empezar) y recarga la página de la consola.
- Al primer inicio tras una actualización, el kit te dice qué cambió, en cifras: por ejemplo "Updated to v1.119.0. Got 8 features, 4 fixes and 1 other change", contado sobre todas las releases desde la que tenías, con hasta tres puntos destacados. Las cifras salen de las notas de release (`CHANGELOG.md`); una nota que empieza por `[feature]`, `[fix]` o `[other]` se cuenta como ese tipo, y las demás se clasifican por su redacción.

## El doctor

`/kit-doctor` comprueba la salud del proyecto: versiones, hooks, copias de seguridad y las **cinco necesidades** de un proyecto, cada una marcada como crítica o recomendada, con la solución en palabras sencillas: instrucciones (las reglas del proyecto están en su sitio), estado (una lista de tareas y una página de estado de no más de 14 días), verificación (una lista de playtest o de auditoría en cuanto algo está Done), alcance (cada tarea dice cómo sabemos que funciona) y traspaso (ningún comando quedó a medias, y hay una nota de traspaso). Te dice en pocas líneas qué está bien, qué está mal y qué hacer. `/kit-doctor --fix` repara los problemas comunes.

## Comprobar el propio kit

La comprobación oficial es `python tests/run_all.py`, ejecutada desde la raíz del repositorio del kit. Ejecuta cada archivo de prueba en su propio proceso, después las comprobaciones de privacidad, de skills y de tokens, y termina con una línea como `247/247 steps passed`. Usa ese número para decir si un cambio es seguro. Un paso que se supera no deja archivos temporales y una ejecución en verde conserva solo su resumen; después de un fallo, el registro en `_private/test-runs/` dice qué carpeta temporal se conservó.

No uses `pytest tests` a secas como comprobación de todo el kit. Varios archivos de prueba antiguos llaman a `sys.exit()` mientras se importan, así que pytest se detiene durante la recolección con `INTERNALERROR`. Ejecutar un único archivo de prueba con pytest sigue siendo válido mientras trabajas en ese archivo; la comprobación de release es siempre `python tests/run_all.py`.

## La consola no se mueve

Windows tiene un ajuste, Animation effects (Settings, Accessibility, Visual effects). Cuando está desactivado, el navegador indica a la página que reduzca el movimiento y la consola detiene las cosas que se mueven: la luz de la parte superior, el levantamiento de los paneles, el brillo de las barras. La respiración de los paneles, los puntos que pulsan y la ola de píxeles siguen. Pulsa **Motion** en la cabecera para verlo todo de todos modos. Para desactivar solo la ola de cubos, ejecuta `localStorage.setItem("kit-pixel-wave","off")` en la consola del navegador de la página.

## Puntos de restauración

`/restore-point` hace una instantánea de tu código Verse y de tus documentos, muestra qué cambió desde entonces o deshace un cambio. Ejecútalo sin argumentos para ver qué cambió. Una restauración siempre muestra qué cambiaría antes de hacer nada, y nunca borra archivos.

## Lo que los agentes cambiaron en el editor

`/editor-changes` lista lo que los agentes escribieron en el editor abierto, sesión a sesión (creado, asignado, movido, borrado; las llamadas de lectura no aparecen). `/editor-changes undo-plan` imprime los pasos que desharían la sesión más reciente. Nunca toca el editor: una creación se puede deshacer borrando lo que creó, pero un valor cambiado, un movimiento o un renombrado no, porque el valor antiguo no se guardó. Para esos casos dice "manual": usa el propio Undo del editor, o un punto de restauración para el código Verse. Borrar en un proyecto real siempre espera tu sí.

Solo una sesión a la vez puede escribir en el editor. Si una segunda sesión de Claude lo intenta, su escritura se rechaza con un mensaje que nombra a la primera sesión; la lectura nunca se bloquea. El bloqueo caduca tras diez minutos sin escritura. `python Claude/hooks/editor_lock.py status` muestra quién lo tiene, `release` lo elimina, y `UEFN_KIT_LOCK=0` lo desactiva para una sesión.

## Una lectura fue rechazada

Si un agente intenta leer entero un documento de más de 40 KB (un changelog largo, una página grande del manual, un json grande), el kit lo rechaza y responde con los encabezados o las claves y los números de línea. El agente lee entonces una parte. Esto ahorra tokens y no es un error. Para leer un archivo entero a propósito, define `UEFN_KIT_READ_KB` con un número mayor, o `UEFN_KIT_READ_GUARD=0` para desactivar el control.

## Una escritura fue rechazada por el control de rutas

Windows no tiene sandbox para Claude Code, así que un hook (`Claude/hooks/path_guard.py`) mantiene a los agentes dentro del kit y del proyecto. Rechaza, con código de salida 2 y un mensaje que nombra la ruta, un Write, Edit o MultiEdit cuyo destino está fuera de las carpetas permitidas: este proyecto y la carpeta del proyecto de UEFN alrededor de `Content`, el repositorio del kit, la bóveda del segundo cerebro, y los archivos gestionados por el kit en `~/.claude`. También rechaza una carpeta nueva o una copia de un proyecto dentro de la carpeta de proyectos de UEFN, y cualquier archivo en Temp o Downloads. Las carpetas permitidas viven en un solo archivo, `Claude/config/path-roots.json` (tokens, sin rutas de la máquina); para permitir una carpeta más, añádela a `permissions.additionalDirectories` en `.claude/settings.json`. Desactívalo para una sesión con `UEFN_KIT_PATH_GUARD=0`.

**Esto es un esfuerzo de mejor intento para Bash.** Una regla de Bash solo ve el texto del comando. El hook revisa las redirecciones (`>`, `>>`, `2>`), `cp`, `mv`, `copy`, `xcopy`, `robocopy`, `tee`, `touch`, `mkdir`, `sed -i`, `curl -o`, `wget -O`, `unzip -d`, `tar -C`, `git clone` y los comandos de PowerShell `Copy-Item`, `Move-Item`, `Out-File`, `Set-Content`. No puede ver una ruta construida con una variable, un archivo escrito por un script (`python -c`, un archivo `.py`) ni nada que un programa decida escribir, y un destino que no puede deducir del texto pasa. Es una red fuerte contra los errores honestos, no un muro contra alguien decidido. Si el hook se rompe, la llamada pasa (nunca bloquea el trabajo por fallar). El doctor del kit muestra una línea "Path guard is on". La comprobación en sí tarda menos de 1 ms; la mayor parte de los unos 60 ms que una llamada gasta en el hook es el arranque de Python.

## La puerta dice "not assessed"

`Claude/hooks/release_gate.py` termina con una línea `NOT ASSESSED` y el código 2 cuando no pudo mirar una parte del proyecto: el escaneo del paquete nunca se ejecutó, no hay auditoría, o una fila de playtest no se ha observado. No es un fallo ni una aprobación: ejecuta `/audit`, rellena `PLAYTEST.md` jugando y vuelve a comprobar. La misma palabra aparece en la página Score para un criterio que ninguna tarea mide, y en `/kit-doctor` para una comprobación que no pudo ejecutarse.

## Comprobar Verse antes de una build

`python Claude/hooks/verse_static.py` lee los archivos Verse sin el editor e informa de los errores que son ciertos según el texto: corchetes sin equilibrar, tabuladores y espacios mezclados, `@editable` sobre un `var`, `OnBegin` sin `<override>`, la misma clase definida en dos archivos, e imports que faltan (un aviso). Un resultado limpio no significa que el código compile: solo `/verse-check` (necesita el editor abierto) lo dice.

## La consola muestra un estado rojo

La página no puede llegar a su servidor local. En este orden:

1. Abre la consola como `http://127.0.0.1:8765/`, no como un archivo de tu disco.
2. Inicia el servidor a mano en una terminal abierta en el proyecto:

```
powershell -ExecutionPolicy Bypass -File Claude\hooks\agent-console-server.ps1
```

o, en cualquier sistema con Python 3:

```
python3 Claude/hooks/agent-console-server.py
```

3. Recarga la página. Si acabas de actualizar el kit mientras el servidor estaba en marcha, reinícialo: no detecta los cambios de archivos por sí solo. Abrir una sesión nueva lo hace por ti.

## La consola está quieta mientras los agentes trabajan

No aparece nada hasta que un agente se ejecuta de verdad. Si los agentes se ejecutan y la página sigue vacía, comprueba que el `.claude/settings.json` del proyecto todavía tiene los hooks del kit, lo que `/kit-doctor` hace por ti. Después de una actualización de Claude Code que renombra su herramienta interna de despacho, la consola se queda quieta de la misma forma hasta que una actualización del kit actualiza los hooks.

## La ronda empieza con 0 participantes después de cambiar referencias

Una referencia (de dispositivo a dispositivo, de widget, de asset) o una lista de referencias se asignó mediante MCP y el gestor de juego perdió el enlace: sus ajustes parecen bien, pero nadie participa. El editor no informa de ningún error. Abre el dispositivo y mira los campos de referencia; restáuralos a mano o desde un punto de restauración (`/restore-point`). A partir de ahora los agentes leen una referencia antes y después de cambiarla, y se detienen si difiere (skill `mcp-tool-contracts`). Si no pediste el cambio, pide al agente que liste cada referencia que escribió (`/editor-changes`).

## Claude pierde UEFN

El servidor de UEFN escucha en `http://127.0.0.1:8000/mcp` por defecto.

**El kit lo recupera por sí solo (v1.124.54).** Cuando una llamada MCP falla porque el servidor ya no está, la sesión espera hasta 8 minutos a que UEFN vuelva a responder y luego sigue; si la propia conexión de Claude Code sigue cerrada, llama a las herramientas mediante `python Claude/hooks/uefn_mcp.py call`, con una conexión nueva cada vez. Una sesión que intenta terminar su turno esperándote por culpa del MCP se devuelve al trabajo (`uefn_mcp.py wait`, y luego las tareas que no necesitan el editor). Lo ocurrido queda en `Claude/logs/mcp-reconnect.log`. `python Claude/hooks/uefn_mcp.py status` te dice al momento si el servidor responde.

Si sigue caído, ve en este orden:

1. **¿Hay algo escuchando en el puerto 8000?** En PowerShell: `Get-NetTCPConnection -LocalPort 8000 -State Listen`. Sin resultado significa que el servidor está apagado.
2. **Lee el Output Log del editor** para las líneas de arranque del servidor. Un conflicto de puertos aparece ahí.
3. **¿Escucha pero no responde?** Ejecuta `npx @modelcontextprotocol/inspector` y conéctate a `http://127.0.0.1:8000/mcp` con el transporte Streamable HTTP. Si se listan las herramientas, el servidor está bien y el problema está en el lado de Claude: reinicia la sesión.
4. **Reinicia el servidor a mano** desde la consola del editor: `ModelContextProtocol.StartServer`, opcionalmente con un puerto, como `ModelContextProtocol.StartServer 8000`.

## Hay dos archivos llamados settings.json

Son distintos y nunca deben fusionarse a mano. `~/.claude/settings.json` es tuyo: las preferencias propias de Claude Code. `<project>/.claude/settings.json` pertenece a ese proyecto: los hooks y permisos del kit. Claude Code lee los dos y los combina. La tabla completa está en [Instalación completa](ch:install#two-files-called-settings-json).

## El modo automático sigue bloqueando los scripts propios del kit

Hay un bloque opcional para el modo automático. Nada lo agrega solo: ejecuta `python tools\auto_mode_block.py apply` si lo quieres. Indica al control de seguridad de Claude Code qué carpeta y qué scripts son tuyos, y que hacer push y publicar siguen bloqueados allí. Primero muestra la diferencia y solo escribe si escribes GO; tus propias entradas no se cambian. Para confiar también en un proyecto de prueba, define `DREAM_KIT_LAB` con su carpeta `Content` antes de ejecutarlo. Puedes ver la diferencia en cualquier momento con `python tools\auto_mode_block.py show`, y quitar el bloque con `python tools\auto_mode_block.py remove`. El bloque confía en scripts que los ayudantes pueden editar, así que léelo antes de escribir GO. `/kit-doctor` también señala las reglas de permiso demasiado amplias, caducadas o que dejan pasar un push.

## La página Knowledge de un producto Fab parece vieja, o no tiene la pestaña Checklist

La consola que ves se inició antes de la última actualización. Ejecuta `update-my-profile.cmd` y luego vuelve a iniciar la consola con `fab_lab.py console <project> --foreground`: ahora sustituye por sí sola a una consola anterior del mismo producto. Pulsa Ctrl+F5 en el navegador.

## La consola se detiene sola

El hook SessionEnd (`Claude/hooks/agent-console-shutdown.ps1`) detiene el servidor de la consola y el guardián de la pipeline solo cuando la sesión que termina es la última interactiva. Un worker sin interfaz (`claude -p`, o una sesión iniciada por un paquete) no detiene nada, y tampoco una sesión interactiva mientras otra sigue abierta. Para ver lo que decidió, crea un archivo vacío `Claude/logs/shutdown-debug.on`, cierra una sesión y luego lee `Claude/logs/shutdown.log`: las líneas dicen `worker session: nothing stopped`, `left running: N other sessions` o qué proceso se detuvo. Si la pipeline está apagada tras un reinicio, `Claude/plan/NIGHT-LOG-<date>.md` tiene una línea que dice que no había ningún guardián activo y que se escribió `Claude/STOP`: activa el interruptor de la pipeline en la página Roadmap.

## Una página de la consola no carga, o termina en una página de error

Desde la v1.124.122 la consola envía cada página en trozos pequeños, porque en algunos PC con Windows un trozo grande enviado a `127.0.0.1` llegaba cortado y el navegador se rendía tras unos 20 segundos. También se niega a iniciar un segundo servidor en un puerto que ya tiene uno, y las páginas muestran siempre la versión de `Claude/KIT-VERSION`. Un servidor iniciado antes de la actualización sigue ejecutando el código viejo: reinícialo con `python Claude/hooks/console_restart.py`, y luego pulsa Ctrl+F5.

## La página Novedades está vacía

Muestra el resumen de la última release, incluido con el kit. Después de una release, ejecuta `/kit-update --fetch` y abre una sesión nueva. Las secciones sobre colaboradores se llenan solo cuando llegan lecciones de otros creadores.

## Mi mapa aparece como "not published"

La página dice por qué. Los motivos habituales: el proyecto no tiene un código de isla guardado, Epic todavía no tiene datos públicos para él, o no se pudo contactar con Epic. Consulta [Comunidad](ch:community).

## Algo va mal con una lección de la comunidad

Usa **Submit an issue** en la página Novedades. Consulta [Comunidad](ch:community).

## La canalización automática se detiene en las herramientas del editor

Una sesión que nadie mira (la canalización inicia `claude -p`) se detiene en la primera llamada al editor que necesita tu permiso, porque nadie puede responder. En las versiones donde el editor ofrece una sola herramienta de acceso, toda llamada, incluidas las lecturas, pasa por `mcp__unreal-mcp__call_tool`.

Para dejarla pasar, agrega esto a `permissions` de un archivo de configuración (agrega la línea a la lista que ya tienes, no reemplaces el archivo):

```json
{ "permissions": { "allow": ["mcp__unreal-mcp__call_tool"] } }
```

- Un solo proyecto: `<project>/Content/.claude/settings.local.json`
- Todos tus proyectos: `~/.claude/settings.json`

Si tu UEFN le da un nombre propio a cada herramienta (43.00), la regla para todo el servidor es `mcp__unreal-mcp`.

En lugar de editar el archivo puedes escribir `/permissions` en Claude Code, elegir Allow, agregar la misma regla y escoger el proyecto o tu configuración de usuario.

**Riesgo:** con esta regla, las llamadas que cambian o borran cosas en el nivel se ejecutan sin preguntar. Las protecciones del kit que rechazan una llamada siguen activas en los proyectos con el kit. Trabaja en un mapa que puedas restaurar.

**Para deshacer:** borra la línea (o quita la regla en `/permissions`) e inicia una sesión nueva.

> **Note** Con Claude Code interactivo no existe este bloqueo: estás presente y respondes la solicitud. Si no quieres agregar la línea, haz de forma interactiva el trabajo que usa el editor.

## ¿Sigues atascado?

Abre una issue en el [repositorio de GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose), o pregunta en el [Discord](https://discord.gg/WXF9UgzvRX) del creador. Indica tu versión del kit (se muestra arriba de cada página de la consola) y lo que dijo `/kit-doctor`.
