<!-- i18n: lang=es-419 source=docs/manual/free-models.md version=1.124.130 reviewed=no srcsha=79143896eef6 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/free-models.md">docs/manual/free-models.md</a>.</em></p>

# Modelos gratuitos y 24/7

El Dream Router es un pequeño programa de tu PC que permite a Cod trabajar con modelos de IA gratuitos: todo el tiempo, o solo cuando tu plan de Claude llega a su límite. Se inicia y se detiene con Cod por sí solo, y un guardián lo vuelve a iniciar si alguna vez se para.

## Los cuatro modos

Elige uno en la página **Models** de la consola. Se aplica a la siguiente sesión de Cod, sea como sea que la inicies.

| Modo | Qué pasa | Tu plan de Claude |
|---|---|---|
| **Mixed (plan then free)** (por defecto) | Cod trabaja con tu plan; al llegar al límite cambia a modelos gratuitos en la misma sesión. Las tareas de nivel 3 esperan (aparcadas) | Se usa primero; el router pasa la petición y el inicio de sesión propios de Claude Code a Claude sin tocarlos |
| **Paid (plan)** | Solo tu plan de Claude; ningún modelo gratuito | Se usa siempre |
| **Safe** | Trabajo en modelos gratuitos; solo la comprobación de seguridad usa tu plan, si no, un veredicto local | Solo para la comprobación de seguridad |
| **Free** | Solo modelos gratuitos | Nunca se usa |

**El modo elegido se mantiene (1.124.97).** El router guarda el último modo válido en `last-mode.json`, junto a `routing.json`. Si `routing.json` falta, está vacío, a medio escribir o ocupado un momento, o el router se reinicia, el modo que elegiste se mantiene; solo una instalación completamente nueva empieza con el valor por defecto. Cada cambio de modo y cada vuelta atrás se escribe, una línea por cada uno, en `mode-changes.jsonl` en la carpeta del router (hora, anterior, nuevo, motivo, quién lo pidió; nunca una clave ni un prompt).

El router escribe el modo elegido en el `env` de tus ajustes de Claude Code (`%USERPROFILE%\.claude\settings.json`): solo los valores que necesita, se guarda una copia como `settings.json.dream-router.bak`, y lo que tú hayas configurado se deja como está.

**Mixed (plan then free)** envía el inicio de sesión de tu plan a través de un programa en tu PC. Las condiciones del plan de Claude limitan el uso de sus credenciales fuera de las apps de Anthropic: la decisión es tuya.

## Lo que necesitas

1. Cuentas gratuitas en unos cuantos proveedores. Cada una te da una **clave de API**: una contraseña larga que el router usa para llamar a sus modelos gratuitos. Sin suscripción, sin tarjeta.

| Proveedor | Dónde conseguir la clave | Notas |
|---|---|---|
| Google Gemini | https://aistudio.google.com/apikey | la clave empieza por `AIza`; una cuota diaria |
| Z.ai | https://z.ai/manage-apikey/apikey-list | solo se usan los modelos GLM Flash gratuitos |
| NVIDIA | https://build.nvidia.com/settings/api-keys | la clave empieza por `nvapi-`; el uso gratuito es de evaluación; lento con peticiones grandes |
| OpenRouter | https://openrouter.ai/keys | modelos `:free`, 50 peticiones al día |
| Kilo Gateway | no hace falta clave | modelos gratuitos; los prompts pueden registrarse |
| LLM7.io | https://dash.llm7.io (token gratuito, necesario desde 2026) | |
| DeepSeek (de pago, barato) | https://platform.deepseek.com/api_keys | no es gratuito: unos 0.30 USD por millón de tokens de entrada; no está en la cadena gratuita, así que los modos gratuitos nunca lo usan |
| Groq | https://console.groq.com/keys | solo las peticiones pequeñas caben en su límite gratuito |
| Ollama Cloud | https://ollama.com/settings/keys | el último en el orden: su plan gratuito respondió "add credits" para cada modelo en nuestra prueba |
| Cohere | https://dashboard.cohere.com/api-keys | clave de prueba: unas 20 peticiones por minuto y 1,000 al mes; solo modelos Command |
| Cloudflare Workers AI | https://dash.cloudflare.com/profile/api-tokens | el token basta (la cuenta se encuentra sola); `ACCOUNT_ID:TOKEN` también funciona |
| api.airforce | https://api.airforce/ | solo sus modelos `:free` |
| OrcaRouter | https://www.orcarouter.ai/ | solo `orcarouter/free` |
| ZenMux (de pago) | https://zenmux.ai | pago por token; no está en la cadena gratuita, como DeepSeek |

2. Ejecuta `update-my-profile.cmd` una vez (y después de cada actualización del kit), para que el router esté en tu perfil.

## Ponerlo en marcha

No hay nada que iniciar a mano: cuando arranca Cod, el kit inicia el **guardián** del router, que lo arranca, lo vuelve a arrancar si se para y sustituye una versión antigua tras una actualización. Cuando cierras la última sesión de Cod, el router también se detiene. `dream-router.cmd` (en `%USERPROFILE%\.claude\hooks`) lo reinicia a mano si alguna vez lo necesitas.

Abre la consola, página **Models**, pega cada clave en su casilla y pulsa **Save** (las claves se guardan solo en este PC, en `%USERPROFILE%\.dream-router\keys.env`, y se muestran con los 4 últimos caracteres). El router prueba cada clave al iniciarse, cada 30 minutos y después de guardar una; **Test keys** las prueba ahora mismo. Un proveedor está en verde cuando su clave funciona, en gris mientras se comprueba, y en rojo con el motivo cuando no.

## La página Models

- **Free models**: activa o desactiva el router. **How Cod works**: los cuatro modos de arriba.
- **Providers and keys**: qué proveedores están listos, en pausa (y cuándo vuelven) o no funcionan, el modelo que usa cada uno, y las casillas de las claves. **Kilo Gateway siempre es la primera tarjeta** (los recuentos de modelos de cada tarjeta se calculan sobre los modelos que el proveedor lista ahora: funcionando, sin funcionar y sin probar suman el total listado; un modelo que salió de la lista no se cuenta), con borde cian y la etiqueta "No key needed - start here": funciona sin clave y sus modelos gratuitos se encuentran solos; mientras ningún otro proveedor tenga clave, la tarjeta también dice "Add a provider key to unlock more models."
- **Models used in the last 72 hours** (8 por página): cada modelo aparece mientras funciona, con una barra de sus tokens, los más usados primero. Tu plan aparece como `claude-plan`. Si la lista sigue vacía aunque Cod se ejecutó, el archivo `usage-72h.json` del router puede estar dañado (tras un corte de luz): desde la 1.124.85 el router lo aparta como `usage-72h.json.bad-<time>` y empieza uno nuevo por sí solo (reinicia el router una vez para cargarlo).
- **Where the tokens go**: para cada petición de Claude Code, cuánto son instrucciones, herramientas y conversación, y para la última petición cuántas herramientas de UEFN se enviaron y cuáles cargó la búsqueda de herramientas.
- **Last errors**: qué proveedor y modelo fallaron, el mensaje del propio proveedor y el tamaño de la petición.
- **Model health** (1.124.60): una tabla con una fila por modelo gratuito: funcionando, fallando o sin probar todavía, por qué falló (límite alcanzado, no gratuito, desaparecido, problemas del servidor, demasiado lento), cuándo se prueba después y con qué frecuencia responde bien. **Test keys** registra también sus resultados aquí. Un modelo que resultó ser de pago se marca como permanente y nunca se vuelve a probar.
- **The totals** (1.124.120): las fichas encima de la tabla suman el número de modelos ofrecidos en la línea superior: funcionando + fallando + de pago + necesita clave + sin probar. Solo se cuenta lo que los proveedores mostrados listan hoy (los registros antiguos siguen en disco); un modelo listado que nunca se probó cuenta como sin probar. **Tests overdue** indica cuántos esperan al custodio, que hace un número limitado de llamadas al día.

Un pequeño ayudante, el **custodio de modelos**, comprueba los modelos gratuitos despacio en segundo plano, uno a la vez, con pausas entre proveedores. Rechaza un modelo de pago o de precio desconocido antes de hacer cualquier petición, así que la comprobación nunca cuesta dinero. La lista de proveedores gratuitos permitidos (direcciones y precios) vive en un archivo de catálogo. Cuando el equipo envía trabajo a un modelo gratuito, elige uno que esté sano y reparte los trabajos paralelos entre proveedores distintos para que no todos golpeen el mismo límite.

### El custodio funciona por sí solo (1.124.77)

El interruptor **Keeper** arriba de *Providers and keys* activa o desactiva el custodio de modelos. Está **activado por defecto**, en todos los modos del router (free, mixed y paid), y usa solo modelos gratuitos. Cuando está activado, un pequeño proceso separado (`python tools/model_keeper.py loop --lab <Claude folder>`) comprueba un modelo gratuito cada 10 minutos, sin nada más: ni paquete, ni pipeline, ni trabajo, así que sigue funcionando aunque la pipeline esté parada. La línea junto al interruptor indica si está en marcha, cuándo se ejecutó por última vez, cuándo se ejecuta la siguiente y cuántas llamadas hizo hoy de 100.

Lo que nunca hará: llamar a un proveedor de pago o a un modelo que no es gratuito (`is_free` y la lista de proveedores de pago deciden antes de cualquier petición), hacer más de 100 llamadas al día (el número está en el código; el comando solo puede bajarlo), llamar al mismo proveedor dos veces en 2 minutos, o seguir llamando a un proveedor que dejó de responder. No espera a que tus agentes estén inactivos. Funciona en todos los modos del router (paid, mixed, free), porque solo llama a modelos gratuitos, e ignora `Claude/STOP`, que pertenece a la pipeline: solo `Claude/KEEPER-STOP` lo detiene (el interruptor crea y borra ese archivo). Al iniciarse también limpia las entradas de `lockout.json` y `pauses.json` cuyo tiempo ya pasó. Un solo custodio por proyecto se ejecuta a la vez (un archivo de bloqueo en `Claude/logs`).

**Para apagarlo:** pulsa el interruptor Keeper en la página Models, o crea el archivo `Claude/KEEPER-STOP` (detiene el bucle en segundos; borra el archivo y se vuelve a iniciar en el siguiente inicio de sesión). **Lo que cuesta:** nada; hace solo sondeos gratuitos, una ronda cada 10 minutos y como máximo 100 llamadas al día. El custodio está **activado por defecto** (1.124.79): un proyecto sin el ajuste cuenta como activado, y solo un `false` explícito (el interruptor apagado) o `Claude/KEEPER-STOP` lo detienen. El interruptor se guarda como `model_keeper.enabled` en `Claude/config/kit-settings.json`. En cada inicio de sesión, `ensure-keeper.ps1` arranca el bucle. Encuentra el script en `~/.claude/kit-template/tools`, donde `update-my-profile.cmd` coloca `model_keeper.py` y los módulos que necesita; `model_keeper.script` es solo para una ubicación personalizada.

**Encuentra modelos gratuitos por sí solo** (1.124.81): una vez al día, y al iniciarse cuando nada funciona, el custodio lee la lista de modelos de cada proveedor utilizable (Kilo no necesita clave; los demás, una vez que su clave está en `keys.env`, y una clave que añadas se recoge en la siguiente ronda). Lee solo la lista, nunca llama a un modelo para esto, y mantiene el límite de 100 llamadas al día. Un modelo se añade como "never tested" solo si es gratuito (precio cero, un nombre `:free`, o una regla gratuita en el catálogo) y la lista dice que responde solo texto. Si una lista no dice qué produce un modelo, ese modelo se deja fuera. Un modelo cuya lista se contradice (precio cero pero marcado como no gratuito, o al revés) también se deja fuera, salvo que su nombre termine en `:free` o el catálogo tenga una regla gratuita para él. La página Models muestra "Discovering free models: X of Y checked, Z working", y "Add a provider key to find more" cuando todavía no tienes ninguna clave.

**Qué modelo prueba después** (1.124.79): primero los que nunca se probaron, después los que funcionan para refrescarlos (del más antiguo al más nuevo), y después los que fallaron. Un modelo que encontró el barrido se llama en la dirección de su proveedor como cualquier modelo del catálogo. Un modelo que falló espera 1 hora, duplicada con cada fallo seguido, hasta 24 horas. Un modelo que responde "not found" (404 o 410) tres veces seguidas se aparta hasta que el barrido vuelva a listarlo. **Gratuito o de pago** se calcula cada vez a partir del catálogo y del listado propio del proveedor, nunca de una marca guardada; un modelo sin información de precio es desconocido y no se llama.

**La cadena gratuita** (1.124.77): DeepSeek y ZenMux (pago por token) ya no están en la cadena de proveedores gratuitos del router, y los modos gratuitos nunca los usan; siguen definidos para el modo de pago. La cadena son ahora los doce proveedores gratuitos.

## Cómo ahorra tokens el router y mantiene a Cod trabajando

- **Cuando todos los modelos gratuitos están ocupados a la vez** (todas las cuotas usadas durante un rato), el router no se rinde: mantiene la petición y vuelve a probar a todos los proveedores cada 3 minutos (antes si termina la pausa de alguno). Si Claude Code se rinde de todos modos tras sus propios reintentos, un hook escribe un "continue" corto en la sesión cada 3 minutos hasta que responda un modelo: Cod nunca se detiene a esperarte.
- **Un modelo fijado es solo la primera opción.** Un trabajo fijado a un modelo (`--model dream:provider/model`) pasa al siguiente modelo gratuito cuando ese está en pausa o falla, y nunca a uno de pago. Para usar el modelo fijado y nada más, define `"pin_strict": true` en `routing.json`.
- **Un trabajo detenido por modelos ocupados se reintenta.** La pipeline espera 2, 4, 8 ... hasta 30 minutos y vuelve a iniciar el mismo trabajo; esos intentos no cuentan en su contra.
- Cuando un proveedor está en su límite, lento o rechaza una petición, el router pasa al siguiente por sí solo. Un modelo que no es gratuito para tu cuenta se aparta durante 6 horas, incluso entre reinicios.
- **Mixed (plan then free)** envía el inicio de sesión de tu plan a través de un programa en tu PC. Las condiciones del plan de Claude limitan el uso de sus credenciales fuera de las apps de Anthropic: la decisión es tuya.
- Las salidas de herramientas que van a un modelo gratuito se reducen siempre de la misma forma: se quitan los colores y las líneas repetidas, y las salidas muy largas se conservan por su principio y su final con una nota. Las peticiones de tu plan se pasan sin tocar, así que la caché de prompts de Claude sigue funcionando.
- **Borrar resultados antiguos de herramientas** (activado por defecto): en una conversación larga, el router sustituye los resultados de herramientas más antiguos que los últimos 5 por una nota de una línea (el nombre de la herramienta y cuánto se recortó), y conserva solo la última copia de un texto largo que aparece dos veces. Lo que escribiste nunca se toca, y el trabajo reciente queda completo. La página Models muestra cuánto se ahorró.
- Las herramientas de UEFN llegan a los modelos gratuitos: el router las carga como lo hace Claude, solo cuando la búsqueda de herramientas las pide, y acorta los nombres de herramientas más largos de lo que aceptan los proveedores gratuitos (64 caracteres), y después devuelve el nombre real.
- **Repartir la carga** (activado por defecto): los proveedores que respondieron en los últimos 30 minutos se turnan, para que ninguna cuota gratuita se agote primero. Con esto desactivado, se prueba primero el proveedor que respondió por última vez. Un proveedor que se cuelga o ha agotado su cuota diaria se deja en paz durante 10 minutos (recordado entre reinicios); un modelo que se cuelga dos veces seguidas se aparta durante 30 minutos.
- El modo de permisos automático funciona con modelos gratuitos: su comprobación de seguridad se envía como una petición normal a través del router. Esa comprobación reenvía toda la sesión en cada acción (unos 45k tokens): con **Safety check on free models: Short** (el valor por defecto) el router envía solo tus mensajes y la parte reciente de la sesión, una fracción de los tokens. Full envía todo, como lo haría Claude.
- **Aceptar ediciones en modelos gratuitos** (desactivado por defecto): con el modo Free, Cod arranca en el modo de permisos accept-edits, así que esa comprobación de seguridad nunca se ejecuta, pero Cod pregunta antes de cada comando que no esté ya permitido. Desactivado, Cod se queda en modo automático y la comprobación de seguridad se envía corta. Tu propio modo de permisos vuelve cuando sales de el modo Free.

## Cuándo se usa tu plan de Claude

Nunca escribes cuánto del plan has usado. El router registra lo que dicen las propias respuestas del plan (`plan-state.json` en la carpeta del router): cuando se alcanza el límite guarda la hora exacta de reinicio, y después de esa hora la siguiente petición real vuelve a probar el plan. No se hacen llamadas de sondeo. Un porcentaje de uso solo se muestra cuando las respuestas del plan lo traen, y se olvida al reiniciarse la ventana o pasado un día. Cuando no se sabe nada, decide el modo.

| Modo | Cuándo se usa el plan |
|---|---|
| Free | Nunca |
| Safe | Solo para la comprobación de seguridad |
| Mixed (plan then free) | Mientras el plan no esté detenido y su uso informado esté por debajo del porcentaje de bloqueo de los ajustes (95% si no se cambió) |
| Paid (plan) | Siempre; el rechazo del propio plan es el alto |

La página Models muestra el modo, el estado y el uso del plan, de dónde vienen, lo antiguos que son y quién sirvió la última petición. Un ajuste antiguo `weekly_used_pct` o un `budget.json` escrito a mano se ignoran.

## Tareas grandes: piezas pequeñas

Una sesión larga vuelve a leer toda su conversación en cada petición, y eso es la mayor parte de los tokens (y de los minutos en modelos gratuitos). Para una tarea grande usa `/pieces <task>` (agente `piece-orchestrator`): la tarea se divide en 2 a 6 piezas pequeñas, cada una ejecutada en una sesión nueva y corta que recibe solo su encargo y las notas de las piezas anteriores. Cuando una pieza falla es que era demasiado grande: se vuelve a dividir en piezas más pequeñas (hasta 3 niveles). Una pieza que sigue fallando se prueba en al menos otros 10 modelos gratuitos, uno tras otro, y solo después se omite; las piezas siguientes se avisan y trabajan alrededor de ella. La ejecución nunca se detiene por un fallo y completa tantas piezas como puede (`python Claude/hooks/pieces.py status <task>` muestra el árbol). Las herramientas de UEFN que solo leen el nivel se ejecutan sin pedir permiso, así que una sesión desatendida no se detiene ahí; las herramientas que cambian el mapa siguen preguntando.

## Qué esperar

Los modelos gratuitos son más débiles que Claude en Verse y en las herramientas del editor: espera más rondas de corrección. Los revisores del kit y la regla "el mismo fallo dos veces: detente y pregunta" siguen activos. Los proveedores gratuitos pueden usar lo que envías para entrenar sus modelos. Las cuotas gratuitas se agotan durante el día: con solo unas pocas claves, Cod puede encontrar a todos los proveedores en pausa durante un rato.

## Historial de modelos

El router guarda un historial diario de cada modelo gratuito que usa, y una página de resumen semanal en el segundo cerebro.

### Archivos JSONL diarios

- **Ubicación**: `%USERPROFILE%\.dream-router\history\YYYY-MM.jsonl` (un archivo por mes)
- **Se escribe**: en la primera petición después de medianoche, y al cerrar el router (`/router/quit`)
- **Una línea por modelo y día** — nunca duplicados. Cada línea tiene:
  - `date` (YYYY-MM-DD)
  - `provider` (gemini, openrouter, nvidia, etc.)
  - `model` (por ejemplo `gemini-flash-latest`, `qwen/qwen3-coder:free`)
  - `requests` (peticiones totales ese día)
  - `failures` (peticiones fallidas ese día)
  - `tokens_in`, `tokens_out` (totales de ese día)
  - `median_ms` (mediana del tiempo de respuesta de `perf.json`)
- Los archivos de más de 12 meses no se tocan (no se borran solos).

### Página de resumen semanal en el segundo cerebro

- **Cuándo**: el lunes, en el primer arranque del router de la semana.
- **Dónde**: `<vault>/wiki/kit/modelli-gratuiti.md` (ruta de la bóveda desde la regla 11 de `~/.claude/CLAUDE.md`; se omite cuando es el marcador `C:\SecondBrainOssidian`).
- **Qué contiene**: Markdown con el frontmatter de la bóveda, que indica que lo escribe el router (no second-brain-librarian). Se reemplaza cada semana.
- **Índice**: añade una fila en `wiki/indice.md` si falta.
- **Registro**: una línea en `wiki/log.md`.

### Resumen por línea de comandos

```bash
python %USERPROFILE%\.claude\hooks\model_history.py summary [--weeks 4]
```
Imprime Markdown con:
- Mejores modelos (respondieron / fallaron / tiempo medio)
- Proveedores que funcionaron
- Modelos que dejaron de funcionar (tuvieron peticiones pero 0 en la última semana)

### Enlace de historial en la página Models

Un pequeño enlace **"history"** junto a la ficha **learned** de la página Models abre `GET /router/history` (el mismo resumen como texto seguro para HTML).

## Cuando algo sale mal

| Lo que ves | Qué hacer |
|---|---|
| `cod.cmd --plan` sigue usando modelos gratuitos | Corregido en 1.124.21: actualiza tu perfil (`update-my-profile.cmd`) |
| Cod: "Connection refused" | El router no está en marcha: ejecuta `dream-router.cmd`; el guardián lo mantendrá en marcha a partir de ahí. Mira `%USERPROFILE%\.dream-router\guardian.log` y `router.log` |
| Un proveedor está en rojo | Lee el motivo junto a él: una clave incorrecta, un cortafuegos, un modelo que no es gratuito. Pega una clave nueva o déjalo |
| LLM7 muestra "no key" | LLM7 ahora necesita un token gratuito de dash.llm7.io: pégalo, o deja LLM7 fuera |
| Todos los proveedores en pausa | Las cuotas gratuitas se han agotado; vuelven solas (la página indica cuándo) |
| En Mixed (plan then free), una línea roja dice que tu inicio de sesión del plan no llega al router | Tu plan no puede pasar por el router en este PC: elige Paid (plan) o Free |
