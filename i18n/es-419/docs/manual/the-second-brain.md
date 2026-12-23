<!-- i18n: lang=es-419 source=docs/manual/the-second-brain.md version=1.124.130 reviewed=no srcsha=c57e00169212 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/the-second-brain.md">docs/manual/the-second-brain.md</a>.</em></p>

# El segundo cerebro

Una carpeta de archivos de texto plano que todos los proyectos leen y que los ayudantes mantienen al día. La siguiente sesión empieza donde terminó la anterior.

![El segundo cerebro](images/13-the-second-brain.png)

Cada chat nuevo empieza en blanco. Los planes, las decisiones y lo que funcionó la semana pasada se pierden, salvo que estén en un lugar que los ayudantes puedan leer. El segundo cerebro es ese lugar. Está **fuera de cualquier proyecto**, así que lo que enseña un mapa, el siguiente mapa lo parte de ahí. Está desactivado hasta que le das una carpeta, y el kit funciona sin él. Con él, cada mapa empieza desde lo que el kit ya sabe.

## Qué contiene

| Parte | Qué hay dentro | Quién la escribe |
| --- | --- | --- |
| `raw/` | Fuentes: la especificación y los errores de un proyecto, un fragmento de Verse, notas. Se lee, nunca se edita | Tú, o un proyecto terminado |
| `wiki/` | Páginas que se enlazan entre sí: una página por mecánica, dispositivo, lección o capítulo del kit | Un solo ayudante, el bibliotecario (`second-brain-librarian`) |
| `wiki/hot.md` | Una docena de líneas: en qué trabajas, qué cambió por último, qué sigue abierto | El bibliotecario, después de cada compilación |
| `wiki/kit/` | Este manual, escrito como páginas de wiki, para que el kit pueda responder "¿cómo hace esto el kit?" | Lo construye el kit en cada release |
| `output/` | Respuestas y borradores que se pueden tirar | Cualquier ayudante |
| `CLAUDE.md` | Las reglas de la bóveda: formato de página, regla de actualizar en su sitio, los flujos de trabajo | Tú, una vez (el kit te da la plantilla) |

Lo primero que contiene son **mecánicas** que funcionaron (un objeto recogible, un temporizador de ronda, un panel de puntuación en Verse), lo que **no** funcionó (guardado como contraevidencia), las **lecciones** de cada mapa y el **conocimiento propio del kit**. Una mecánica tiene una sola página, no una página por proyecto: cuando se construye algo mejor, la versión antigua pasa a un historial con fecha, y un enfoque distinto pero válido se queda como variante.

## Activarlo

Cinco pasos, una vez. También están en [Instalar](ch:install).

1. Crea una carpeta en cualquier lugar fuera de tus proyectos de UEFN, por ejemplo `C:\MiCarpeta\second-brain`, con `raw`, `wiki` y `output` dentro.
2. Copia `second-brain-template/CLAUDE.md` del kit en la raíz de esa carpeta. Comprueba el nombre real del archivo en una terminal (`dir CLAUDE*`): debe ser exactamente `CLAUDE.md`.
3. Copia `second-brain-template/wiki/kit/` en la carpeta `wiki/` de la bóveda, y crea `wiki/index.md` con una línea para ella.
4. Ejecuta `update-my-profile.cmd` del kit y luego pon la ruta completa de la bóveda en la regla 11 ("Second brain path") de `~/.claude/CLAUDE.md`. La actualización también añade la regla 15, la regla corta que indica a cada sesión cómo usarlo.
5. Reinicia tu sesión de Claude y después ejecuta `/kit-doctor`. Te dice si la bóveda se encuentra y qué falta (normalmente solo `wiki/hot.md`, que el bibliotecario escribe tras su primera compilación).

> **Consejo** Puedes pedirle a Cod que haga todo esto: el comando de relay "activa el segundo cerebro" realiza los cinco pasos y demuestra cada uno con salida real.

## Qué pasa en una sesión

- **Al empezar**, un hook imprime `wiki/hot.md`, el orden de lectura y cuántas fuentes raw esperan a ser incorporadas. No cuesta tokens de IA.
- **Antes de hacerte una pregunta**, un ayudante busca la respuesta en la bóveda (y en las lecciones del género). Si la encuentra, la propone y solo pide un sí.
- **El orden de lectura es siempre** `hot.md`, luego `wiki/index.md`, luego el índice del tema, y después la página. Un ayudante nunca lee la bóveda para una pregunta general de programación, lo que la mantiene barata.
- **Cuando un ayudante construye algo reutilizable**, se lo pasa al bibliotecario con un breve encargo. El bibliotecario actualiza la única página de esa mecánica y reescribe `hot.md`.
- **Después de cada página escrita bajo `wiki/`**, un hook ejecuta las comprobaciones gratuitas de abajo. Si un enlace está roto o una cita no está en su fuente, el problema vuelve en el mismo turno y se corrige la página antes de seguir con el trabajo.

## Las comprobaciones gratuitas

Son scripts sencillos (`vault_check.py` en la skill `second-brain-query`). No interviene ninguna IA, así que no cuestan nada y no se les puede convencer de que den por bueno un error.

| Comando | Qué te dice |
| --- | --- |
| `status` | Qué archivos raw son nuevos, han cambiado o se han borrado desde la última incorporación (por contenido, no por fecha), y qué páginas han quedado obsoletas. Ejemplo: `status: 2 pending (1 new, 1 changed, 0 deleted)` |
| `done raw/<file> wiki/<page>...` | Registra que una fuente se incorporó a esas páginas |
| `quotes` | Cada cita `> "texto exacto" - raw/<file>` debe existir palabra por palabra en ese archivo raw. Ejemplo: `quotes: 3 checked, 0 problem(s)` |
| `links` | Enlaces rotos entre páginas. Ejemplo: `links: 22 article file(s), 0 broken link(s)` |
| `stats`, `dups`, `names` | Campos o secciones que faltan, posibles páginas duplicadas, nombres de carpetas (funcionan las bóvedas en inglés y en italiano) |
| `hot` | Imprime `wiki/hot.md` |

## Mantenerlo honesto

El ayudante que escribe una página no debe ser el único que la comprueba: un modelo que revisa su propio trabajo tiende a estar de acuerdo consigo mismo. Por eso las comprobaciones son scripts. Una afirmación fuerte lleva una línea de cita, y el script demuestra que la cita está en la fuente. Una fuente que se editó después de incorporarse queda marcada, junto con las páginas que dependen de ella.

Las comprobaciones demuestran que una página copia su fuente, no que la fuente sea correcta. Una fuente equivocada produce una página fielmente equivocada. Por eso, cuando las fuentes no coinciden, el bibliotecario escribe ambas bajo *Counter-evidence* en lugar de suavizarlo, y el comando `audit` busca contradicciones, páginas huérfanas y páginas obsoletas cuando lo pides.

## Dónde es débil

- **Al principio está vacío.** Con menos de unas cincuenta páginas se comporta como un buen buscador. Compensa a lo largo de muchos mapas.
- **Las páginas se quedan obsoletas.** Ejecuta la auditoría de vez en cuando. Una wiki que solo crece acaba contradiciéndose.
- **Solo vale lo que le das.** Mantén los archivos privados, los códigos de isla y las claves fuera de `raw/`. Lo que leen los ayudantes se envía al modelo.
- **Es tuyo.** Son archivos planos: ábrelos en Obsidian, edítalos, muévelos. Nada queda bloqueado.

## Si algo no funciona

| Lo que ves | Qué significa |
| --- | --- |
| `/kit-doctor`: "second brain: off (placeholder)" | La regla 11 sigue con `<SECOND_BRAIN_PATH>`. Pon la ruta (paso 4) |
| "not a valid vault" | La carpeta necesita `CLAUDE.md` y `wiki/` en su raíz |
| "the kit's own knowledge is not in the vault yet" | Copia `wiki/kit/` (paso 3) |
| No se imprime nada al empezar una sesión | El proyecto todavía no tiene el hook `brain_brief.py`: ejecuta `/kit-update` y reinicia la sesión |
| Una página sigue fallando en `quotes` | La cita no está palabra por palabra en el archivo raw: cópiala exactamente, o quita la línea de cita |
