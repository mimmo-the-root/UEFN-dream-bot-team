<!-- i18n: lang=es-419 source=docs/manual/welcome.md version=1.124.130 reviewed=no srcsha=1dab45037533 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/welcome.md">docs/manual/welcome.md</a>.</em></p>

# Qué es este kit

Un equipo de 35 agentes de IA para tus mapas de UEFN, una consola para verlos trabajar y un kit que aprende de cada mapa que construyes.

Dream Bot Team es una configuración para [Claude Code](https://claude.com/claude-code) pensada para UEFN (Unreal Editor for Fortnite). En lugar de un único asistente que lo hace todo, tienes especialistas con un trabajo concreto cada uno: uno escribe el código Verse, otros lo revisan, uno mantiene tu plan y tus documentos honestos, y otro da luz verde o roja antes de una release. Lo creó un creador que lleva unas 50 islas, para que no se mezclen.

## Qué hace por ti

- **Escribe y corrige código Verse en un bucle seguro.** El agente coder sigue un ciclo de compilar y corregir, y dos revisores independientes comprueban cada tarea antes de darla por terminada.
- **Mantiene un plan.** Cada cambio parte de una tarea en `Claude/docs/ROADMAP.md`. El agente que escribe código nunca abre ni cierra tareas por su propia cuenta.
- **Encuentra regresiones después de cada playtest,** automáticamente, y actualiza tus documentos.
- **Aprende de tus mapas.** Lee tu código Verse, tus documentos y tus dispositivos, y propone lecciones para tu género. Tú las apruebas. Consulta [Skills y lecciones](ch:skills-and-lessons).
- **Te muestra lo que pasa.** Una consola local ilumina a cada agente mientras trabaja. Consulta [La consola](ch:the-console).
- **Ayuda a que el mapa se encuentre,** con ocho skills de crecimiento para títulos, miniaturas, tráileres, planes de lanzamiento y notas de parche.

## Lo que no hace

- No sustituye a UEFN ni a Claude Code. Funciona dentro de Claude Code, en una terminal abierta en la carpeta `Content/` de tu proyecto.
- No envía nada a nadie por sí solo. Compartir lecciones con la comunidad está activado por defecto, pero no sale nada hasta que pulsas un botón: solo lecciones, y solo después de pulsar ese botón. Consulta [Comunidad](ch:community).
- Cada cambio real pasa igualmente por ti. La consola lo dice claramente: *cada cambio real sigue esperando a ti*.

> **Nota** El kit es gratuito y de código abierto bajo la licencia MIT. No está afiliado a Epic Games.

## Lo que necesitas

- UEFN instalado, con el proyecto en el que quieres trabajar.
- Claude Code, con sesión iniciada.
- Python 3, usado por el servidor de la consola y los scripts de aprendizaje. Windows es la plataforma principal; existen versiones `.sh` de los hooks para macOS y Linux.

¿Listo? Ve a la [guía rápida](ch:quick-start).
