<!-- i18n: lang=es-419 source=docs/manual/uefn-map-project.md version=1.124.130 reviewed=no srcsha=ea79b8d67359 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/uefn-map-project.md">docs/manual/uefn-map-project.md</a>.</em></p>

# Un proyecto de mapa de UEFN

Qué pone el kit en un proyecto que es un **mapa** (una isla que jugarás y publicarás), y qué documentos produce.

## Cómo se configura

Abre una sesión desde la carpeta `Content` del proyecto. Si el proyecto todavía no tiene el kit, el kit pregunta si es un mapa o un producto Fab. Responde **mapa** y muestra cuántos archivos copiaría, pide tu confirmación, copia el contenido de `project-template/` en `Content/` (sin sobrescribir nunca un archivo que ya exista) y ejecuta los pasos de configuración. Los hooks empiezan a funcionar desde la sesión siguiente. La forma manual está en el *Inicio rápido*.

## Aprender del mapa

El kit lee el código Verse, los documentos y los dispositivos al comienzo de cada sesión. Para hacerlo ahora mismo, pulsa **Learn from this map** en la página Knowledge: el kit prepara por sí solo las recetas de tus dispositivos y mecánicas, y el agente termina el aprendizaje al final de su siguiente respuesta (lecciones de blueprint y de cómo hacerlo). Apruebas el resultado en la pestaña *To approve*.

## Qué hay en el proyecto

| Dónde | Qué |
|---|---|
| `CLAUDE.md` | La identidad del proyecto y las reglas que siguen los agentes. |
| `.claude/` | Comandos (`/verse-check`, `/handoff`, `/devlog`, `/jam-check`, `/concept-card` y más) y los comandos seguros preaprobados. |
| `Claude/hooks/` | Los scripts y las páginas de la consola. Los actualiza el propio kit. |
| `Claude/docs/` | Los documentos propios del proyecto, listados abajo. Estos son TUS datos: el kit nunca los sobrescribe. |
| `Claude/logs/` | Registros: cambios de Verse, errores de compilación, eventos de la consola. |

## Los documentos que produce el kit

- **`SPEC.md`**: qué es el mapa y cómo funciona.
- **`ROADMAP.md`** y **`STATUS.md`**: el plan y en qué punto estás.
- **`BUGS.md`**: problemas conocidos, con los resueltos condensados.
- **`RETENTION-NOTES.md`**, **`RELEASE-READINESS.md`**, **`TEST-PLAN.md`**, **`DESIGN-SYSTEM.md`**, **`DEPENDENCY-MAP.md`**: se rellenan a medida que el trabajo lo necesita.
- **`map/`**: un mapa de tu código Verse y de tus dispositivos que los agentes leen en lugar de todo el proyecto.
- **`HANDOFF.md`**: lo escribe `/handoff` para la siguiente sesión.
- **`concept-card.md`** y **`devlog.md`**: los escriben `/concept-card` y `/devlog`, sobre todo útiles para una jam.
- **`archive/`**: entradas antiguas de estado y el historial antiguo de cabeceras, movidos fuera de los archivos que leen los agentes.

## Los archivos Verse

Cada archivo Verse empieza con su nombre, un resumen en inglés siempre al día, y la fecha y la versión reales. El historial de cambios no vive en el archivo: cada cambio es una línea en `Claude/logs/verse-changes.jsonl`.

## Por qué el kit vive dentro del proyecto

`Content` es la carpeta que UEFN sincroniza, así que los documentos y los registros viajan con el proyecto cuando cambias de ordenador. Un mapa es tuyo para publicarlo, así que tener los archivos del kit dentro no hace daño. Eso es exactamente lo que NO ocurre con un producto Fab: consulta el siguiente capítulo.
