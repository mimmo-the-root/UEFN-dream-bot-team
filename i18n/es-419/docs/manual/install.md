<!-- i18n: lang=es-419 source=docs/manual/install.md version=1.124.130 reviewed=no srcsha=4990c5d70826 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/install.md">docs/manual/install.md</a>.</em></p>

# Instalación completa

La [guía rápida](ch:quick-start) es el camino corto. Este capítulo añade todo lo que deja fuera: el plugin de skills de Unreal Engine, la actualización de una instalación antigua, los extras opcionales, lo que hace la primera sesión y cómo actualizar un proyecto sin perder nada.

## Dos fases, dos carpetas

Mezclar las fases es la fuente más común de confusión, así que ten presente esta tabla.

| | Fase 1: entorno | Fase 2: proyecto |
|---|---|---|
| Con qué frecuencia | Una vez por ordenador | Una vez por proyecto de UEFN |
| Desde dónde inicias `claude` | La carpeta de **instalación** de UEFN (en Windows suele ser `C:\Program Files\Epic Games\Fortnite`) | La carpeta `Content/` propia del proyecto |
| Qué hace | Pone en marcha el servidor MCP y lo registra en Claude | Instala la estructura del proyecto y la conecta a ese proyecto |

## La fase 1 en detalle

Los pasos de la [guía rápida](ch:quick-start) (el archivo `.mcp.json`, *Auto Start Server*, copiar agentes y skills, registrar el servidor) son la fase 1. Estas son las partes que no repite.

### Comprueba que el servidor escucha

El puerto por defecto es el 8000. En Windows ejecuta `netstat -ano | findstr :8000`; en macOS o Linux, `lsof -i :8000`. Una línea que muestre el puerto en escucha significa que funcionó. Si no sale nada, no funcionó: comprueba que `.mcp.json` está en la carpeta correcta, que UEFN se reinició **después** de crear el archivo, y que *Auto Start Server* está realmente activado.

### Actualizar desde un kit antiguo: borra los agentes retirados

Copiar `user-level-agents/` en `~/.claude/agents/` solo añade o reemplaza archivos. Deja fuera `mcp-build.md`, `mcp-level.md` y `mcp-material-vfx.md`: son solo para el laboratorio de exploración. Un agente que el kit ha renombrado o retirado sigue en el disco y puede seguir llamándose por costumbre. En la consola aparece como un agente que no está en la lista del equipo. Antes de copiar una versión nueva, compara la lista de archivos con lo que hay en `~/.claude/agents/` y borra todo lo que no sea uno de los 35 agentes listados en [Tu equipo](ch:your-team).

### Instala el plugin de skills de Unreal Engine de Anthropic

Es un plugin aparte, mantenido por Anthropic, y complementa este kit. Necesita Git en tu ordenador ([Git for Windows](https://gitforwindows.org/) en Windows).

> **Aviso** Si Claude Code ya estaba ejecutándose en PowerShell cuando instalaste Git, esa ventana no ve el nuevo comando `git`. Cierra la ventana y abre una nueva antes de seguir, o la instalación del plugin falla con "Git is missing".

Después ejecuta esto dentro de Claude Code:

```
/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official
```

### Opcional: un segundo cerebro en Obsidian

Una wiki aparte, fuera de cualquier proyecto, mantenida por el agente `second-brain-librarian`. Las mecánicas reutilizables, las lecciones y el conocimiento propio del kit se escriben ahí una vez y se encuentran de nuevo en cada proyecto. Está desactivado hasta que le das una carpeta: si omites este paso, el kit funciona, pero cada mapa empieza de cero. [Cómo piensa el kit](ch:how-the-kit-thinks) explica lo que contiene y cómo lo usan los ayudantes.

1. Crea una bóveda en cualquier lugar de tu ordenador (no dentro de un proyecto de UEFN) con las carpetas `raw/`, `wiki/` y `output/`, y copia `second-brain-template/CLAUDE.md` en la raíz de la bóveda.
2. Comprueba el nombre del archivo desde una terminal (`dir CLAUDE*` en Windows, `ls CLAUDE*` en los demás). Debe ser exactamente `CLAUDE.md`.
3. Copia `second-brain-template/wiki/kit/` en la carpeta `wiki/` de la bóveda y añade una línea para ella en `wiki/index.md`. Contiene el manual del kit como páginas de wiki, para que los ayudantes puedan responder "¿cómo hace esto el kit?" desde el segundo cerebro.
4. Abre `~/.claude/CLAUDE.md` y pon la ruta completa de la bóveda como "Second brain path" en la regla 11. Desde la siguiente sesión, un hook imprime `wiki/hot.md` y el número de fuentes raw que aún quedan por incorporar, y otro ejecuta las comprobaciones gratuitas (enlaces rotos, citas que no aparecen en `raw/`) después de cada página que escribe el bibliotecario.

> **Aviso** El Explorador de archivos oculta las extensiones conocidas, así que un archivo puede guardarse como `CLAUDE.MD.md` y parecer idéntico al nombre correcto. Solo la terminal dice la verdad.

### Opcional: respuestas más breves

El plugin de terceros `caveman` hace las respuestas de Claude mucho más cortas y ahorra tokens de salida. No forma parte del kit y no es obligatorio. Las propias reglas de coste del kit (modelos baratos, dimensionado de tareas pequeñas, medianas y grandes, recorte del historial) ya ahorran la mayor parte.

## La fase 2 en detalle

Antes de la primera sesión, en UEFN, abre **Project Settings** de este proyecto y activa *Python Editor Scripting* y *UEFN MCP Toolsets*. Es por proyecto y no se puede saltar.

Copia el **contenido** de `project-template/` en la carpeta `Content/` del proyecto, abre una terminal allí, inicia `claude` y di: *Lee Claude/SETUP-INSTRUCTIONS.md y configura este proyecto.* El agente entonces:

1. lee el nombre real del proyecto de la carpeta situada encima de `Content/` y lo escribe en `CLAUDE.md`;
2. comprueba que la conexión MCP responde de verdad desde esta carpeta;
3. te pregunta qué es el proyecto, su tipo y las convenciones que tenga;
4. lista las herramientas MCP disponibles y configura el hook posterior al playtest;
5. comprueba que el proyecto abierto en UEFN es el correcto;
6. solo entonces ejecuta `project-bootstrap` para el primer análisis.

Puedes dejar `SETUP-INSTRUCTIONS.md` en su sitio después; no hace daño.

> **Nota** El servidor MCP sirve siempre el proyecto que está **abierto en UEFN**, no la carpeta desde la que iniciaste Claude. Abre primero el proyecto en UEFN y luego inicia la sesión. Cada agente que usa el servidor lo comprueba antes de tocar nada.

## Actualizar un proyecto

> **Nota** Si instalaste el kit **antes de la v1.108.3**, actualízalo a mano una vez: ejecuta `/kit-update --fetch` en una sesión (o `update-my-profile.cmd` desde la carpeta del repositorio), luego abre una sesión nueva. Los kits antiguos nunca miran GitHub, así que no pueden encontrar la nueva versión por sí solos. Desde la v1.108.3, una comprobación en segundo plano al empezar la sesión (como máximo cada 6 horas) descarga las releases nuevas por sí sola, y cada proyecto se actualiza en su siguiente sesión. Para desactivarlo, crea un archivo vacío `~/.claude/kit-auto-update.off`.

La forma fácil se describe en [Solución de problemas](ch:troubleshooting): con `~/.claude/kit-template/` en su sitio, cada sesión actualiza los archivos del kit del proyecto que abres. Si prefieres hacerlo a mano, esta es la regla.

**Seguro de sobrescribir en cualquier momento:** `Claude/hooks/` (la consola, su servidor y cada hook), `Claude/reference/`, `Claude/community/`, `Claude/SETUP-INSTRUCTIONS.md`, y `.claude/settings.json` (compáralo antes si editaste un matcher de hook).

**No copies nunca encima:** `Claude/docs/` (SPEC, STATUS, ROADMAP, BUGS: toda la historia del proyecto), tu `CLAUDE.md` y `Claude/logs/`. Son los datos propios del proyecto. La memoria por proyecto de los agentes vive fuera de la carpeta por completo y tampoco se toca de ninguna forma.

Después de una actualización, recarga la pestaña de la consola sin caché. La página antigua puede seguir en el navegador.

### La actualización añade reglas de protección

Desde la v1.124.157, la actualización del kit también añade reglas de protección al `.claude/settings.json` del proyecto, en `permissions.deny`. Una regla deny es algo que Claude no tiene permitido hacer. La lista está en el archivo del kit `Claude/config/protection-rules.json` de la plantilla, y hoy contiene una sola regla: `Edit(tests/acceptance/**)`, así que Claude no puede editar los archivos de `tests/acceptance/` (las comprobaciones que dicen si el trabajo está terminado). Una instalación nueva recibe la misma regla.

- Solo se añaden reglas deny. La actualización nunca añade una regla allow o ask, y nunca quita ni reordena las tuyas.
- El archivo anterior se guarda primero en `Claude/logs/kit-backup/`.
- El mensaje de inicio de sesión nombra cada regla que se añadió.
- Si quitas una regla, no se vuelve a añadir. El proyecto lo recuerda en `Claude/config/kit-protection-state.json`; conserva ese archivo.

## Un proyecto en un segundo ordenador

El registro del servidor MCP se guarda por ordenador, así que un proyecto que configuraste en el ordenador A no muestra herramientas MCP la primera vez que lo abres en el ordenador B. Eso no significa que necesite una configuración nueva. Haz la fase 1 en el ordenador B una vez; los agentes registran el servidor por sí solos cuando notan que falta.

## Dos archivos llamados settings.json

Tu ordenador tiene dos carpetas llamadas `.claude`, cada una con su propio `settings.json`, y nunca se fusionan a mano.

| | `~/.claude/settings.json` | `<project>/.claude/settings.json` |
|---|---|---|
| Dónde | En tu carpeta de usuario, uno por ordenador | En cada proyecto, uno por proyecto |
| Lo crea | Claude Code en sí | El kit, copiado de `project-template/` |
| Contiene | Tus preferencias personales (tema, canal de actualización) | El hook posterior al playtest de ese proyecto y sus permisos |
| Qué hacer | No lo toques | Cópialo junto con el resto de `project-template/` |

Claude Code lee los dos y superpone el del proyecto sobre el tuyo.
