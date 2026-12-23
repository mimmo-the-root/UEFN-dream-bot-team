<!-- i18n: lang=es-419 source=docs/manual/faq.md version=1.124.130 reviewed=no srcsha=3b44443c072b -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/faq.md">docs/manual/faq.md</a>.</em></p>

# Preguntas y respuestas

## ¿El kit modifica mi mapa?

Solo cuando pides al coder un cambio, y solo mediante las herramientas propias del editor. El kit también escribe sus propios archivos: documentos en `Claude/docs/`, registros en `Claude/logs/` y los archivos que gestiona en `Claude/hooks/`.

## ¿Cuesta dinero?

El kit es gratuito (licencia MIT). Pagas a Claude en sí, como lo harías normalmente. El kit intenta mantener ese coste bajo: modelos más baratos para las comprobaciones y los ayudantes, tamaños de tarea y recorte del historial. El [capítulo del equipo](ch:your-team) indica qué modelo usa cada agente.

## ¿Necesito Obsidian, una clave de API o una cuenta de Discord?

No, para las tres cosas. El segundo cerebro es opcional, el clasificador del curador de la comunidad necesita una clave de API opcional y el kit funciona sin ella, y Discord es solo el lugar donde se responden las preguntas.

## ¿Puedo usarlo en varios mapas?

Sí, para eso se creó. Haz la fase 1 una vez y la fase 2 para cada proyecto. Lo que el kit aprende sobre géneros se comparte entre tus mapas; las notas privadas de cada mapa se quedan dentro de ese mapa.

## ¿Qué sale de mi ordenador?

Nada, a menos que actives compartir con la comunidad y pulses el botón Contribute en una lección, después de ver el texto exacto. Los nombres de los mapas, el código, los blueprints y las notas nunca salen. Consulta [Comunidad](ch:community).

## ¿Funciona en macOS o Linux?

Los comandos de este manual se dan primero para Windows porque ahí es donde se ejecuta UEFN. Los scripts del kit son Python y shell, y el servidor de la consola existe tanto en Python como en PowerShell.

## Claude dice que no puede ver mi proyecto en UEFN.

El servidor MCP sirve el proyecto que está abierto en UEFN. Abre primero el proyecto correcto y luego consulta [Claude pierde UEFN](ch:troubleshooting#claude-loses-uefn).

## La consola está vacía.

Ábrela como `http://127.0.0.1:8765/`, no como archivo. Si el punto de arriba está en rojo, consulta [La consola muestra un estado rojo](ch:troubleshooting#the-console-shows-a-red-status).

## Novedades está vacía.

Consulta [La página Novedades está vacía](ch:troubleshooting#the-what-s-new-page-is-empty).

## ¿Cómo actualizo?

Ejecuta `/kit-update --fetch` en una sesión y luego abre una sesión nueva. Consulta [Solución de problemas](ch:troubleshooting).

## ¿Puedo cambiar un agente?

Sí. Pon un agente con el mismo nombre en la carpeta `.claude/agents/` del proyecto. Sustituye al del nivel de usuario solo en ese proyecto.

## ¿Dónde informo de un error o pido una función?

Abre una issue en [GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose), o pregunta en [Discord](https://discord.gg/WXF9UgzvRX).

## ¿Es oficial?

No. El kit no está afiliado a Epic Games. Fortnite y UEFN son marcas registradas de Epic Games.
