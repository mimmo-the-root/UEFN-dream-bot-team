<!-- i18n: lang=es-419 source=docs/manual/quick-start.md version=1.124.130 reviewed=no srcsha=82b66ac950d3 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/quick-start.md">docs/manual/quick-start.md</a>.</em></p>

# Inicio rápido

De cero a una primera sesión de trabajo. Haz la parte A una vez por ordenador y la parte B una vez por proyecto.

Esta página es el camino corto. [La instalación completa](ch:install) tiene la versión larga, con cada paso opcional.

## Parte A: una vez por ordenador

1. **Descarga el kit** desde el [repositorio de GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team) (botón verde Code, luego Download ZIP) y descomprímelo en un lugar que recuerdes.
2. **Haz que UEFN hable con Claude.** En la carpeta de instalación de UEFN (en Windows suele ser `C:\Program Files\Epic Games\Fortnite`), crea un archivo llamado `.mcp.json` con este contenido y luego inicia UEFN.

```
{
  "mcpServers": {
    "unreal-mcp": { "type": "http", "url": "http://127.0.0.1:8000/mcp" }
  }
}
```

3. **Enciende el servidor** en UEFN: Edit, Editor Preferences, Model Context Protocol, y activa *Auto Start Server*.
4. **Instala los agentes y las skills.** Copia todo lo que hay dentro de la carpeta `user-level-agents/` del kit en `~/.claude/agents/` (en Windows `%USERPROFILE%\.claude\agents\`). Copia cada carpeta dentro de `user-level-skills/` en `~/.claude/skills/`. Copia `user-level-memory/CLAUDE.md` en `~/.claude/CLAUDE.md`, o pégalo al final del tuyo si ya tienes uno.
5. **Guarda una copia para las actualizaciones automáticas.** Copia la carpeta entera `project-template/` en `~/.claude/kit-template/`. Desde ese momento, cada sesión nueva actualiza los archivos del kit del proyecto en el que estás.
6. **Registra el servidor de UEFN una sola vez** ejecutando esto en una terminal:

```
claude mcp add --transport http unreal-mcp --scope user http://127.0.0.1:8000/mcp
```

> **Punto de control** `claude mcp list` muestra `unreal-mcp` con scope user.

## Parte B: una vez por proyecto

> **Atajo** Si el proyecto todavía no tiene el kit, abre una sesión desde su carpeta `Content/`: el kit pregunta si es un mapa o un producto Fab y, para un mapa, se ofrece a hacer los pasos 2 a 4 por ti (consulta *Un proyecto de mapa de UEFN* y *Un proyecto de producto Fab*). Los pasos de abajo son la forma manual.

1. En UEFN, abre **Project Settings** y activa *Python Editor Scripting* y *UEFN MCP Toolsets* para este proyecto.
2. Copia el **contenido** de la carpeta `project-template/` del kit dentro de la carpeta `Content/` del proyecto.
3. Abre una terminal **dentro de esa carpeta `Content/`** e inicia `claude`.
4. Dile: *Lee Claude/SETUP-INSTRUCTIONS.md y configura este proyecto.* Comprueba la conexión, pregunta qué es el proyecto y configura lo demás.
5. En la primera sesión, pide **project-bootstrap**. Si ya hay código, mapea el proyecto y escribe una primera especificación y una lista de errores. Con un proyecto vacío, te hace preguntas en lugar de inventar nada.

> **Punto de control** Abre `http://127.0.0.1:8765/` en tu navegador. La consola está en marcha y muestra 35 agentes, todos en reposo.

> **Consejo** Abre la consola con esa dirección web, no como archivo de tu disco, o no podrá hablar con el servidor local.

## Tu primera idea

Un juego nuevo empieza con una idea. Dile a Claude qué quieres crear, o pídele ideas ("dame 5 ideas de juego que pueda terminar en unos días"), luego puntúalas con `/concept-card` y pide **project-bootstrap** para convertir la mejor en un plan. Los pasos están en [Un día de trabajo](ch:daily-work), sección "Empezar un juego nuevo: desde la idea"; para el concurso, consulta [el capítulo de la jam](ch:epic-ai-megajam).

## Y después

Trabaja como de costumbre. Pide al agente coder una funcionalidad, deja que se ejecuten las comprobaciones y pide al planner que actualice `STATUS.md` antes de cerrar. El siguiente capítulo, [Tu equipo](ch:your-team), explica quién hace qué.
