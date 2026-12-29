<!-- i18n: lang=es-419 source=docs/manual/community.md version=1.124.130 reviewed=no srcsha=598b2c152be1 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/community.md">docs/manual/community.md</a>.</em></p>

# Comunidad

Comparte lo que te enseñaron tus mapas, y recibe lo que enseñaron los mapas de todos. Es voluntario y está activado por defecto (no se envía nada hasta que pulsas un botón), y solo se comparten lecciones.

## Qué se comparte y qué nunca

Se comparte, una lección cada vez y solo después de pulsar **Contribute**: el género, el tipo de mapa, la sección y las tres líneas de la lección (enunciado, condición, acción). Tu nombre de GitHub aparece en el pull request.

Nunca se comparte: nombres de mapas, código Verse, dispositivos, blueprints, códigos de isla, notas, evidencias ni ids de tareas. Todo eso se queda en tu ordenador. El kit no envía nada por sí solo.

## Solo lecciones de un mapa publicado

Una lección solo se puede compartir si se aprendió en un mapa **publicado**. El kit comprueba que el proyecto tiene un código de isla y que Epic tiene datos públicos sobre él. Una lección de un mapa que no está publicado se queda en tu ordenador, y el botón Contribute indica el motivo. Cuando el mapa se publica, sus lecciones pasan a poder compartirse. La comprobación se guarda en caché durante un día y se ejecuta al empezar una sesión; la página Knowledge y la página Novedades muestran la respuesta y el motivo.

## Cómo contribuir

1. En la página Knowledge, pestaña **Community**, comprueba que *Contribute to the community* esté activado y guarda tu nombre de GitHub una vez (va en el nombre del archivo, así que nunca tienes que renombrar nada).
2. Abre la pestaña **To share** y pulsa **Contribute** junto a una lección o una receta que esté *Ready*. Ves el JSON exacto que saldría de tu ordenador, y GitHub se abre con el nombre del archivo, el título y la descripción ya rellenados: tú solo haces clic. Cada elemento pasa por los mismos estados: *Collected* (en espera, se muestra el motivo) → *Ready* → *Shared*. **Keep private** lo saca en cualquier momento antes de compartirlo (**Make shareable** lo devuelve).
3. Pulsa **Open GitHub**. Se abre la página de nuevo archivo con la lección ya rellenada. En GitHub, pulsa *Propose new file*. GitHub abre un pull request desde tu propia cuenta.

> **Nota** Al proponer el archivo aceptas que la lección anonimizada pase a formar parte del kit bajo la licencia del repositorio, y que tu usuario quede acreditado.

## Qué pasa después

Una comprobación automática lee el pull request: solo tu archivo de lección, un formato válido y un control contra cualquier cosa que intente dar instrucciones a un asistente. No se borra nada. Una lección pasa por cuatro niveles: screened, hypothesis, confirmed, archived. Una lección sola se publica como hipótesis, marcada "to verify". Dos creadores distintos que envían la misma lección, o la decisión del mantenedor, la convierten en confirmed. Un agente curador prepara una propuesta semanal, y el mantenedor la valida antes de una release.

Recibes las lecciones y recetas de la comunidad con las actualizaciones del kit. Esperan en la pestaña **To approve** de tu página Knowledge, igual que las tuyas: no se usa nada hasta que lo apruebes, y un elemento aprobado sale de la lista. Una receta contiene código Verse escrito por otras personas, así que léela antes de aprobarla.

## Recetas

Una **receta** es cómo reconstruir algo (un dispositivo, una mecánica, una plantilla de mapa, un material), paso a paso, con su código Verse. El kit prepara tus recetas por sí solo a partir del código Verse de tus mapas y productos Fab. Una receta entra en el kit por sí sola (pública, con su código, bajo la licencia del repositorio) salvo que pulses **Keep private** en **To share**. Una receta que compartiste puede enviarse a la comunidad igual que una lección, y una que llega de la comunidad se revisa en busca de enlaces, secretos y cualquier cosa que dé instrucciones a un asistente.

## Para el mantenedor

El mantenedor no envía sus propias lecciones y recetas por GitHub. `publish.ps1` las toma directamente de su perfil: las recetas que no mantuvo privadas se suman a las recetas oficiales, y las lecciones que no mantuvo privadas pasan a ser paquetes de la comunidad del repositorio (`genre/<skill>/community/`). Ambas pasan el control de privacidad, y un archivo con hallazgos se omite y se informa. Una skill tuya que todavía no está en el kit entra completa en la release (la pestaña Knowledge la marca *new*); una que ya está allí recibe solo sus lecciones. Tras la release, los usuarios las reciben en **To approve**. En la pestaña Lessons, la columna *In the kit* y el filtro *Not in the kit yet* muestran lo que ya ha salido.

## Reputación

Tu usuario aparece en tus lecciones. La puntuación sube cuando tus lecciones se confirman (3 puntos, y 1 más por cada otro creador que envió la misma lección) y baja cuando una se revoca (5 puntos). Los usuarios nuevos empiezan en cero y reciben los controles más estrictos. No hay niveles ni insignias, solo la puntuación.

## Cómo informar de una lección equivocada

Usa **Submit an issue** en la página Novedades, o el formulario *Wrong community lesson* en GitHub. Una lección equivocada o insegura se revoca y sale de las skills de todos en la siguiente actualización.

## Corregir una traducción

En la página Skills, sección **Community**, **Corrige un texto** propone una mejor redacción para una etiqueta de la interfaz o un texto del manual, en cualquier idioma del kit. Ves exactamente lo que se envía y luego abres GitHub con tu cuenta; nada sale solo y el responsable lo aprueba antes de publicarlo.
