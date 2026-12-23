<!-- i18n: lang=es-419 source=docs/manual/glossary.md version=1.124.130 reviewed=no srcsha=d761d39a07a4 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/glossary.md">docs/manual/glossary.md</a>.</em></p>

# Glosario

Definiciones breves de las palabras que usa este manual.

## ***anonymized***
La palabra que el kit escribe en lugar de un identificador personal (un nombre de usuario de Windows, un email, una ruta de carpeta personal) en informes, documentos y registros, siguiendo el principio de minimización de datos del RGPD (Reglamento (UE) 2016/679). En los assets binarios, el nombre se sobrescribe con asteriscos de la misma longitud. Se aplica solo a tus archivos, nunca a los assets creados por Epic.

## Agente
Un ayudante con un trabajo concreto y sus propias instrucciones, por ejemplo el coder o el agente de QA. Los agentes son archivos en `~/.claude/agents/`. Consulta [Tu equipo](ch:your-team).

## Aura
El color de acento de la consola (seis opciones, elegidas con pequeños cubos bajo el título). Los colores de estado nunca forman parte de él.

## Blueprint
Lo que el kit aprendió sobre cómo se construye un mapa de tu tipo: disposición, bucle de juego, dispositivos y su cableado, reglas con números observados, orden de construcción. Se guarda dentro de la skill del género y se reescribe cuando cambia tu mapa.

## Consola
La página web local, en `http://127.0.0.1:8765/`, que muestra a los agentes trabajando. Consulta [La consola](ch:the-console).

## Constitución
Las reglas de una página de un juego, escritas por `/game-plan` en `CONSTITUTION.md`: principios con su motivo, palabras prohibidas, nombres y presupuesto, y el bloque de Autorreparación. Un plan o una tarea que la incumple es un hallazgo CRÍTICO. Consulta [De una idea a un juego jugable](ch:from-idea-to-game).

## Carpeta Content
La carpeta `Content/` de un proyecto de UEFN. Claude Code se inicia aquí, y los archivos de proyecto del kit viven dentro.

## Curador
Un paso del pipeline de la comunidad que propone qué lecciones promover. El mantenedor valida cada propuesta antes de una release. Consulta [Comunidad](ch:community).

## Doctor
`/kit-doctor`, un comando que comprueba el estado de los archivos del kit de un proyecto.

## Deriva
El botón de la consola que hace que el Aura se desvanezca solo de un color a otro.

## Cinco necesidades
Lo que `/kit-doctor` comprueba en un proyecto: instrucciones, estado, verificación, alcance y traspaso.

## Especificación del juego
`GAME-SPEC.md`, escrito por `/spec`: la idea, el bucle, las historias, los criterios de éxito y los riesgos. Dice qué es el juego y por qué, nunca cómo se construye. No es lo mismo que `SPEC.md`, que se deduce del código existente.

## Género
Uno de los géneros oficiales de Discover de Epic. El kit te pide que confirmes el género y el tipo de mapa antes de guardar nada.

## Hook
Un comando que Claude Code ejecuta por sí solo cuando ocurre un evento, como el final de un playtest.

## Kit
Todo el paquete: agentes, skills, reglas, la estructura del proyecto y la consola.

## Lección
Una cosa corta y general aprendida de un mapa, con un nivel de confianza. Apruebas, editas o rechazas cada una. Consulta [Skills y lecciones](ch:skills-and-lessons).

## Bucle (MVP)
El juego jugable mínimo en cinco líneas: Acción, Regla, Recompensa, Fin, Repetición (por qué vuelves a jugar). La primera historia de la especificación es el propio bucle.

## Tipo de mapa
Un nombre libre para el tipo de mapa dentro de un género, como pillars o checkpoint-race.

## MCP
Model Context Protocol, la forma en que Claude habla con un editor de UEFN en ejecución. El servidor escucha en el puerto 8000. Consulta [El motor MCP](ch:mcp-engine).

## Demo piloto
Chicken Roundup, un ejemplo completo (especificación, constitución, plan, tareas, lista de comprobación de playtest) que viene con el kit. `/demo` (o `/demo --auto`) lo ejecuta en un proyecto de prueba nuevo y vacío, nunca en tu mapa real.

## Ola de píxeles
Una ola corta de pequeños cubos translúcidos que pasa sobre un panel cuando cambian sus datos.

## Plan
`PLAN.md`, escrito por `/game-plan`: por historia, los dispositivos, los archivos Verse, los assets, los pasos manuales, el orden de construcción y la tarea que reduce cada riesgo.

## Primero el plan
La regla de que no se escribe código antes de que haya una tarea con criterios de aceptación abierta en `ROADMAP.md`.

## Mapa publicado
Un mapa que tiene un código de isla en el lado de Epic. Solo las lecciones de un mapa publicado pueden compartirse con la comunidad.

## Preparación
Un número honesto de 100 en la página Score: solo cuenta el trabajo probado.

## Receta
Cómo reconstruir algo (un dispositivo, una mecánica, una plantilla de mapa, un material), paso a paso, con su código Verse. No es lo mismo que una lección: una lección es una regla corta. Consulta [Comunidad](ch:community).

## Punto de restauración
Una instantánea de tu código Verse y tus documentos, hecha con `/restore-point`.

## Segundo cerebro
Una carpeta de archivos de texto plano (una bóveda de Obsidian) fuera de cualquier proyecto, mantenida por `second-brain-librarian`. Guarda lo que funcionó, lo que no, las lecciones y el conocimiento propio del kit, y todos los proyectos la leen. Está desactivada hasta que le das una carpeta. Consulta [El segundo cerebro](ch:the-second-brain).

## Caché caliente
`wiki/hot.md` en el segundo cerebro: una docena de líneas sobre lo que estás haciendo, lo último que cambió y lo que sigue abierto. Es lo primero que se lee en cada sesión.

## Autorreparación
El kit corrige por sí solo pequeños errores, pero solo los de la lista cerrada de la constitución (3 intentos por error, 10 por sesión, con un punto de restauración y un deshacer). Lo más grande se pregunta primero.

## Skill
Una carpeta de conocimiento que Claude lee solo cuando una tarea la necesita. Consulta [Catálogo de skills](ch:skill-catalog).

## Fuentes consultadas
La sección de la especificación y del plan que enumera lo que usó el paso de estudio (segundo cerebro, lecciones del género, skills, recetas). `"None found"`, escrito así por el kit, es una respuesta honesta.

## UEFN
Unreal Editor for Fortnite.

## Verse
El lenguaje de programación de UEFN.
