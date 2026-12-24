<!-- i18n: lang=es-419 source=docs/manual/fab-product-project.md version=1.124.130 reviewed=no srcsha=a26631848833 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/fab-product-project.md">docs/manual/fab-product-project.md</a>.</em></p>

# Un proyecto de producto Fab

Un **producto Fab** es un pequeño proyecto de UEFN cuyos componentes el cliente añade a su propio proyecto. Eso cambia lo que el kit puede poner dentro.

## La regla: el kit no instala nada

Los archivos propios del kit (`Claude/`, `.claude/`, `CLAUDE.md`) nunca deben estar dentro de un producto Fab. Las reglas de Epic para una subida de "UEFN Source" no permiten scripts de Python (`.py`) en el archivo, y los hooks del kit son de Python. Aunque no existiera esa regla, el cliente debe recibir tus componentes, no nuestras herramientas.

Así que, en un proyecto nuevo, responde **Fab product** cuando el kit lo pregunte. No instala nada y recuerda tu respuesta en tu ordenador (fuera del proyecto), así que solo pregunta una vez.

## Lo que sigue funcionando, y lo que no

Funciona: los agentes, las skills y la conexión con el editor abierto, porque viven en tu perfil de usuario, no en el proyecto.

También funciona: el **aprendizaje**. Una carpeta cuyo nombre tiene FAB como palabra (por ejemplo `root_FAB_rainbow`) es un producto Fab por sí sola, sin preguntar. Pulsa *Learn from this product* en la página Knowledge: el agente propone lecciones (sobre todo cómo se hacen las cosas, no solo errores) y prepara las recetas de tus dispositivos y mecánicas, y tú las apruebas en *To approve*. Las recetas de Fab cuentan como confirmadas de inmediato, porque las compruebas en el editor. El kit no instala nada en el proyecto, así que anota tu trabajo en el editor en tu perfil (`~/.claude/fab-lab/<Product>/`): cada llamada MCP, la que funcionó y la que falló, como en un mapa. `fab_lab.py status <project>` muestra lo registrado, `fab_lab.py card <project>` escribe un borrador de ficha de cierre para un material o mecánica terminados (qué cambió, qué falló, TODO para la receta final y los assets de terceros), y `fab_lab.py console <project> --foreground` abre la Agent Console con esos datos (puerto 8766, para que no choque con la consola de un mapa; ejecútalo en tu propia ventana de PowerShell y déjala abierta, ciérrala para parar la consola). La consola también muestra a los agentes (por ejemplo `materials-expert`) trabajando mientras se ejecutan. Una ficha solo se convierte en skill o receta con tu sí. En la página Knowledge de la consola de Fab, la sección **FAB LAB** tiene un botón "Learn from this product": reúne candidatos de las llamadas fallidas y pide al agente (al final de su siguiente respuesta) lecciones; allí las editas, apruebas o rechazas, y las aprobadas las lee cada producto Fab al empezar. Las recetas guardadas desde un producto Fab cuentan como confirmadas de inmediato. Además de los materiales hay un tipo de receta **mechanics** para dispositivos sueltos, mecánicas de juego y plantillas de mapa completas: `fab_lab.py draft-recipe <project> "<name>"` la redacta a partir del producto (archivos Verse con su código, las llamadas al editor que funcionaron), el agente completa los dispositivos, ajustes, cableado, assets y cómo verificar, y la guarda con `skills_lib.py recipe-add mechanics`. Para reconstruir una, pídela por su nombre o ejecuta `skills_lib.py recipes mechanics <keyword>`. El kit prepara estas recetas por sí solo a partir del código Verse (para un producto Fab cuando la consola lo lee, para un mapa en cada inicio de sesión). En la página Knowledge, cada receta aprendida tiene **Share in the kit** o **Keep private**: solo las que compartes las recoge `publish.ps1` (`tools/collect_recipes.py`, con control de privacidad) en las recetas oficiales del kit, así que cada usuario las recibe con la siguiente actualización. Una receta compartida es pública, con su código Verse, bajo la licencia MIT del kit. Las recetas también viajan por la comunidad como las lecciones: **Send to the community** abre una propuesta en GitHub que terminas tú; lo que otros compartieron llega con una actualización del kit a una bandeja de la página Knowledge, se vuelve a comprobar, y solo se usa después de que lo apruebes. Necesita la actualización del perfil (`update-my-profile.cmd`) y una sesión nueva.

No funciona: los comandos que vienen con la estructura del proyecto (`/verse-check`, `/handoff`, `/devlog`, `/jam-check`, `/concept-card`) y la memoria `Claude/docs/` entre sesiones. Eso pertenece a un mapa.

## Nombres dentro de los assets

El editor recuerda de dónde se importó un archivo, así que una textura puede llevar un nombre de usuario de Windows o el nombre de otro de tus proyectos. Antes de cada `check` y `zip`, el kit sustituye esos nombres por asteriscos de la misma longitud (el tamaño del archivo no cambia), guarda el original en tu perfil fuera del proyecto, y dice qué limpió; en sus propios informes el nombre se escribe `***anonymized***`. Nada más de un asset se toca.

**Regla de privacidad (RGPD).** El Reglamento (UE) 2016/679 (el RGPD, vigente en la Unión Europea) pide tratar solo los datos personales necesarios (minimización de datos, artículo 5, apartado 1, letra c); un nombre de usuario de Windows, una dirección de email o una ruta de carpeta personal en un archivo que compartes son datos personales. En cada texto que escribe el kit (informes, listados, documentos, registros, mensajes de commit) un identificador personal se escribe `***anonymized***`. En tus propios assets binarios, donde la longitud del texto no puede cambiar, el nombre se sobrescribe con asteriscos de la misma longitud (el archivo mantiene su tamaño). La regla se aplica SOLO a tus propios archivos: los assets creados por Epic (bibliotecas, plantillas, contenido de Fortnite y del Engine) nunca se tocan, para evitar problemas con el editor y con la validación de Epic. Los datos anonimizados quedan fuera del ámbito del RGPD (considerando 26). Esto no es asesoramiento jurídico.

## Lo que pide Epic para una subida a Fab

De la documentación de Fab de Epic: sin scripts de Python en el archivo; nombres de assets y carpetas solo con letras, dígitos y guion bajo; rutas de no más de 140 caracteres, contando la carpeta superior del proyecto; sin carpetas `Saved` ni `Intermediate`; prueba el paquete en un proyecto limpio; software y assets de terceros declarados en la ficha; un título de unos 30 caracteres o menos. Epic no da tamaños de imagen para la ficha, así que comprueba las páginas actuales de Fab antes de hacer imágenes.

## Estructura de carpetas que debe seguir el agente

Dentro de `Content/<Product>/` cada tipo de asset tiene su propia carpeta, y el kit lo comprueba por sí solo (estación 1, sin marcar nada a mano). Ejemplo de un producto terminado:

```
CurrencySystem/
  Documentation/  FabListing/
  Material/  (CustomizableMaterial, Glint, MaterialInstance, UI_C, ui_Font)
  Texture/  Widget_ui/  Player_ui/  Verse_device/  custom_popups/  Custom_mat/
```

- **Ningún asset queda suelto** en la carpeta del producto, y **ninguna carpeta mezcla tipos** (un widget entre materiales). El tipo se lee del prefijo de Epic: `M_`, `MI_`, `MF_` materiales, `WBP_` widgets, `T_` texturas, `SM_` mallas, `BP_` blueprints. Los nombres sin prefijo conocido no se juzgan.
- **Cada mover o renombrar deja un redirector.** El agente ejecuta *Fix Up Redirectors* sobre la carpeta del producto justo después. El kit encuentra los restos en los archivos y falla "No redirectors left in the folders", nombrando cada uno.
- Ambas reglas también están en el texto de inicio de sesión del agente y en la skill `fab-product` (reglas 12 y 13).

## Documentos: mapa y Fab lado a lado

| | Proyecto de mapa | Producto Fab |
|---|---|---|
| Kit instalado en el proyecto | Sí | **No, nunca** |
| Documentos del proyecto | `Claude/docs/` (especificación, estado, hoja de ruta, errores, mapa, traspaso, diario de desarrollo) | `Documentation/` y `FabListing/` (creados por `fab_pack.py docs`) |
| Para quién son los documentos | Para ti y los agentes | Para el cliente y la ficha de Fab |
| Cabeceras de Verse | Resumen, fecha, versión; los cambios en el registro | La misma regla para el código que escribes |
| Python y archivos del kit en el paquete | Inofensivos | **Prohibidos** |

## La página Status de un producto Fab (1.123)

En un producto Fab la página Docs no muestra el recorrido de un mapa. Sus flechas son las ocho estaciones de la lista de comprobación de abajo, cada una con cuántas comprobaciones están en verde; la barra debajo es el veredicto (porcentaje, aprobadas, fallidas, pendientes, tus comprobaciones); un clic en una estación lista sus comprobaciones con el estado, quién la hace, la evidencia y qué hacer. Una comprobación fallida pone su estación en rojo. Para marcar una comprobación tuya o pegar la validación de UEFN, usa la página Checklist.

## La página Checklist

En la consola de un producto Fab aparece una pestaña **Checklist** (los demás proyectos no la tienen). Agrupa cada comprobación en ocho estaciones: Project, Content, Build (compilación de Verse, validación de UEFN, y el rendimiento medido con `/performance` en una sesión de juego), Listing, Docs (README, AUTHOR, SETTINGS, la declaración de la ficha y de terceros, cada una con su número de TODO), Extra (cálculo de memoria y una release privada, una ronda más de validación), Zip y Submit. El kit lee las texturas del editor abierto; las comprobaciones que no aplican (audio sin sonido, dispositivos y bucle de juego sin código Verse) se omiten solas. Cada línea dice qué miró el kit y qué hacer; la etiqueta indica quién la comprueba: el kit, el editor (un registro de UEFN), tú, o "extra" (una comprobación añadida tras un rechazo). El veredicto muestra NOT READY mientras algo bloquee la subida, con una barra y el porcentaje de comprobaciones superadas.

Las líneas que solo tú puedes juzgar tienen una casilla: márcala cuando hayas hecho la comprobación. Para la validación de UEFN, ejecútala en UEFN con **Skip Fix-up**, copia la salida y pégala en la casilla de la estación 3; el kit cuenta errores y avisos y guarda el registro. Inicia la página con `fab_lab.py console <project>`, igual que para las lecciones. No se escribe nada en el proyecto.

![La página Checklist de un producto Fab (datos de demostración)](images/shot-fab.png)

## El asistente de Fab (versión 1.109)

Pide en el chat la skill **fab-product**, o ejecuta tú el asistente. Vive en tu perfil (`~/.claude/hooks/fab_pack.py`), nunca en el proyecto, y no necesita el kit dentro del proyecto.

| Comando | Qué hace |
|---|---|
| `python fab_pack.py check "<project>"` | Comprueba el paquete según las reglas de Epic y lista lo que bloquea la subida, los avisos y las notas. Las rutas se cuentan como `<ProjectName>/Content/<path>`. |
| `python fab_pack.py docs "<project>"` | Muestra qué documentos crearía. Añade `--apply` para escribirlos. |
| `python fab_pack.py grid "<images folder>" [out.png]` | Pone las imágenes de una carpeta (las capturas para la ficha) en una cuadrícula panorámica sobre un fondo liso. Opciones `--cols`, `--size`, `--bg`. Necesita Pillow. |
| `python fab_pack.py zip "<project>"` | Escribe `<ProjectName>.zip` junto al proyecto, con una sola carpeta superior, sin `.py`, `Saved`, `Intermediate` ni archivos del kit. Se niega mientras los nombres o las rutas estén mal. |

### Estilo de los archivos Verse

En un producto Fab, cada archivo Verse empieza con una cabecera manual (qué hace, por qué es útil, configuración rápida, bueno saber, versión y fecha) y termina la cabecera con tu bloque de firma: autor, arte ASCII y enlaces. Guarda el bloque una vez desde un archivo terminado con `python fab_pack.py signature save <file>` (se guarda en tu perfil, nunca en un proyecto); `python fab_pack.py header <Name>` imprime una cabecera nueva con él, y `check` avisa cuando a una cabecera le falta una parte o la firma. Esto se aplica solo a los productos Fab, no a los mapas.

### Dónde van los archivos

Fab quiere el **proyecto entero comprimido**, así que cada archivo generado vive dentro de `Content`, en la carpeta que contiene los assets del producto (`Content/<Product>/`). El asistente elige la carpeta Content con más archivos (nunca `Collections`, `Developers` ni una biblioteca de terceros como `VerseUIKit`); usa `--product NAME` para elegir otra. Si una versión anterior dejó `Documentation/` o `FabListing/` junto a `Content`, `docs --apply` los mueve dentro (sin sobrescribir nada) y renombra `third-party.md` a `third_party.md`, porque los nombres dentro del archivo no pueden contener guion.

### Las dos carpetas

- **`Documentation/`** (dentro de `Content/<Product>/`, viaja con el producto): `README.md` (instalación y uso, con campos TODO para ti), `SETTINGS.md` (generado a partir de los ajustes `@editable`, sus valores por defecto y la nota `#` de encima de cada uno, además del Summary de cada archivo Verse; se regenera solo mientras conserve la marca de generado, así tus ediciones a mano se mantienen).
- **`FabListing/`** (también dentro de `Content/<Product>/`: Fab toma el proyecto entero, así que los textos de la ficha viajan en el archivo; cópialos al portal): `listing.md` (título, descripción, etiquetas, detalles técnicos), `third_party.md` (assets y bibliotecas que declarar, por ejemplo el Verse UI Kit de Epic). Las imágenes de la ficha se hacen a mano.

Los documentos existentes nunca se sobrescriben. Nada se escribe sin `--apply`.

### Imágenes para la ficha

Haz las capturas en el editor (la skill usa las recetas, probadas en un UEFN anterior, y el guardián del Lab), guárdalas como PNG en `FabListing/images/` y luego ejecuta `grid` para crear la imagen panorámica. Epic no da tamaños de imagen: revisa las páginas actuales de Fab antes de elegir `--size`.

### Fuera del kit

Acortar las rutas demasiado largas y comprobar las licencias de terceros se hacen a mano: `check` lista las rutas que superan el límite y el contenido de terceros, y tú decides qué renombrar o declarar.
