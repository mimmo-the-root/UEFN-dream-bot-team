# Revisar (es-419)

Esta lista dice qué frases de la traducción al español (es-419) necesitan una persona que las lea. Se escribió tras la pasada de retrotraducción del texto a inglés. Los hallazgos se comprobaron frente al original en inglés.

**Limitación de este método.** La retrotraducción la hizo el mismo modelo (Haiku), en línea, sin un segundo modelo independiente, porque el paquete no usa agentes en segundo plano. Una segunda opinión de otro modelo o de una persona sigue siendo necesaria antes de marcar `reviewed=yes`.

## Qué se comparó

Frases sobre claves de API, privacidad, borrado y pagos, en estos archivos:

- `docs/manual/free-models.md` (claves, modelos de pago, cadena gratuita, entrenamiento)
- `docs/manual/faq.md` (si hace falta Obsidian, clave o Discord)
- `docs/manual/daily-work.md` (archivos que no se pueden borrar)
- `docs/manual/from-idea-to-game.md` (la demo nunca borra nada)
- `docs/manual/how-the-kit-thinks.md` (precio de deshacer; borrar nunca ocurre)
- `docs/manual/the-console.md` (archivos aparcados; limpieza; subagentes)

## Resultado

| Archivo | Frase (es-419) | Retrotraducción | Diferencia con el original | Veredicto |
|---|---|---|---|---|
| free-models.md | Sin suscripción, sin tarjeta. | No subscription, no card. | Ninguna | OK |
| free-models.md | las claves se guardan solo en este PC ... se muestran con los 4 últimos caracteres | keys are saved only on this PC ... shown with the last 4 characters | Ninguna | OK |
| free-models.md | Un modelo que resultó ser de pago se marca como permanente y nunca se vuelve a probar. | A model that turned out to be paid is marked permanent and is never tried again. | Ninguna | OK |
| free-models.md | Los proveedores gratuitos pueden usar lo que envías para entrenar sus modelos. | Free providers may use what you send to train their models. | Ninguna | OK |
| free-models.md | DeepSeek ... no es gratuito: unos 0,30 USD por millón de tokens de entrada | DeepSeek ... not free: about 0.30 USD per million input tokens | Ninguna en el texto; ver "Formato de números" | Revisar formato |
| free-models.md | La cadena son ahora los doce proveedores gratuitos. | The chain is now the twelve free providers. | Ninguna | OK |
| free-models.md | Cohere: clave de prueba: unas 20 peticiones por minuto y 1,000 al mes | (no encontrado en el original de la pasada) | Cifra de límite sin comprobar contra la fuente del proveedor | Revisar la cifra |
| faq.md | el clasificador ... necesita una clave de API opcional y el kit funciona sin ella | the classifier needs an optional API key and the kit works without it | Ninguna | OK |
| daily-work.md | Vacías esa carpeta cuando estés seguro. | You empty that folder when you are sure. | Ninguna | OK |
| from-idea-to-game.md | Nunca lanza UEFN y nunca borra nada. | It never launches UEFN and never deletes anything. | Ninguna | OK |
| how-the-kit-thinks.md | Borrar nunca ocurre: las cosas se aparcan en una carpeta segura, y decides tú. | Deleting never happens: things are parked in a safe folder, and you decide. | Ninguna | OK |
| the-console.md | No se borra nada tuyo. | Nothing of yours is deleted. | Ninguna | OK |
| README.md | No se borra nada a tus espaldas y no se publica nada hasta que tú lo digas. | (frase de cabecera; no retrotraducida en esta pasada) | Pendiente | Revisar en la siguiente pasada |
| README.md | ... crea el archivo `Claude/KEEPER-STOP`; no cuesta nada. | (no retrotraducida en esta pasada) | Pendiente | Revisar en la siguiente pasada |

## Puntos a decidir

1. **Formato de números.** Resuelto: punto decimal (`0.30`) y coma de miles (`1,000`) en free-models.md y mcp-engine.md.
2. **Cifra de Cohere** (`free-models.md`): coincide con el original en inglés (20 por minuto, 1,000 al mes). Falta comprobarla contra la página del proveedor antes de publicar.
3. **Cabecera del README**: la frase "no se borra nada a tus espaldas" es la misma idea del original; la revisión de esa frase queda para una persona.
4. **Términos de interfaz en inglés** (Copy text, Put in pipeline, Play and confirm, Your turn): se mantienen en inglés y en negrita, igual que en el piloto italiano. El glosario `i18n/glossary.json` no tiene términos oficiales para es-419.
5. **Páginas largas** (`the-console.md`, `mcp-tool-reference.md`): la retrotraducción de `the-console.md` se hizo solo en las frases de borrado y limpieza. `mcp-tool-reference.md` es una tabla de nombres de herramientas generada; los nombres se dejaron tal cual y solo se tradujeron el texto y las cabeceras de columna.

## Qué no cambia

Los nombres de herramientas, archivos, comandos y URLs se dejan en inglés en todo el texto. Los prefijos de claves (`AIza`, `nvapi-`) aparecen como en el original; no se escribió ningún valor de clave.

## What was really compared (pkg-982, 2026-12-24)

A second model (Claude Sonnet, read only) compared with the English, by sample: README.md and the manual pages quick-start, faq, community, free-models, troubleshooting, the-second-brain; all of console.json and messages.json (console.review.json not read).

Rewritten after the review: the router modes and provider table in free-models, and the Roadmap, Flow and Knowledge parts of the-console (older English page).

Every other page was NOT read. It was only checked by script: i18n_check (placeholders, code blocks, links, headings, keys), i18n_fresh and a search for code spans and numbers lost against the English.

Not checked: the console layout at three widths (postponed by the owner), the fonts on screen, a native speaker. Known open: in README.md some relative links (LICENSE, docs/...) do not resolve from this folder.

## Second pass (pkg-951, T-887, 2026-12-24)

Four read-only Claude Sonnet sub-agents (a different model from the translator) back-translated README.md, the 26 manual pages, console.json, console.review.json and messages.json and compared them with the current English. This replaces the "was NOT read" note above. `mcp-tool-reference.md` (generated table) was compared by eye, the rows were not recounted.

Fixed (wrong or missing meaning): README "What's new" (v1.125.0 bullet and range); install.md (new subsection on protection rules, which the sub-agent missed and `i18n_check` caught); console.review.json one counter label; daily-work (digest files); free-models (mode names); from-idea-to-game (install step); fab-product-project; how-the-kit-thinks (two sentences); glossary (two entries); mcp-engine (page name, one verb); mcp-toolsets (column name); skill-catalog (three rows); skills-and-lessons; mcp-tool-reference (count sentence left in English); the-console (two picture descriptions, one missing label).

Checked after the fixes: `python tools/i18n_check.py --all` reports no error for es-419.

Still open:
- messages.json: apart from the two `parse_nofit` lines the values are the English text (tool messages that tests or tools may parse, i18n/README.md rule 4; the Italian catalog does the same).
- `i18n_fresh` still calls README.md, messages.json and install.md stale: the source stamp in their headers was not rewritten (the package forbids --stamp and --restamp).
- A native speaker, the console layout at three widths, the fonts on screen, the unresolved README links noted above.
- The Cohere limit figure against the provider's page.

## Update to the current English (13 stale files)

Checked: the passages changed in this update were compared back into English by the same model that wrote them (not an independent review).

Fixed: README (badge label, tool states, recipe row, "What's new": v1.128.17 added and the v1.125.0 bullet, absent from the English, removed); epic-ai-megajam, fab-product-project and how-the-kit-thinks (dropped the "earlier UEFN" claims); mcp-engine (state names in Spanish, the "no long error" and "lab wrapper" meanings, the incomplete sentence about a removed tool); messages.json (translated; program prefixes, key=value log lines and command tokens stay in English, which supersedes the earlier note on messages.json).

The other changed passages already matched and were only restamped. Not checked: a native speaker; files and passages outside this update.
