<!-- i18n: lang=es-419 source=docs/manual/epic-ai-megajam.md version=1.124.130 reviewed=no srcsha=38138f06b6ff -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/epic-ai-megajam.md">docs/manual/epic-ai-megajam.md</a>.</em></p>

# 2026 Epic AI MegaJam

Cómo ayuda el kit en [la 2026 Epic AI MegaJam](https://itch.io/jam/2026-epic-ai-megajam), qué añadimos para ella en la versión 1.108, y qué pide de ti el reglamento oficial de Epic. El anuncio de Epic está en [unrealengine.com](https://www.unrealengine.com/news/2026-epic-ai-megajam). Este capítulo resume las Reglas Oficiales publicadas el 22 de octubre de 2026; las reglas mismas siempre prevalecen, así que léelas antes de empezar.

## Las fechas, en tu hora local

El concurso va desde las 12:00 AM hora del Este del 12 de noviembre de 2026 hasta las 8:59 PM hora del Este del 15 de noviembre de 2026. En Roma son del 12 de noviembre a las 6:00 al 16 de noviembre a las 2:59. El tema se anuncia al comienzo, en el directo de Epic y en X. La página **What's new** de la consola tiene una cuenta atrás en directo en tu propia hora local: primero hasta el inicio, luego hasta el plazo. Las fechas son una línea (`JAM`) al principio del script de esa página.

## Qué dicen las reglas sobre la IA, y dónde encaja el kit

La IA está permitida, tanto para construir el juego como dentro de él. La línea importante es la del momento:

- **Permitido antes de la jam:** herramientas de IA, configuraciones de agentes, ajustes de MCP, bibliotecas de prompts y scripts. Eso es exactamente el kit: instálalo, aprende a usarlo y pruébalo en un mapa de prueba antes del 12 de noviembre.
- **Debe hacerse durante la jam:** todo el contenido del juego, es decir, jugabilidad, niveles y arte (los assets de origen externo, que declaras, son la excepción). Epic puede pedir tus materiales de IA preparados o tu historial de versiones para comprobarlo.
- **Una persona envía la entrada.** La entrada debe enviarla un participante, no un agente de IA.
- **El uso de IA no cambia la puntuación.** Cuánta IA usaste se lee solo como contexto.

Así que: empieza el juego cuando empiece la jam. No traigas un mapa existente ni su jugabilidad.

## En qué ayuda el kit

- **Un equipo de agentes** que planifica primero, escribe Verse y pasa dos revisiones antes de que un cambio cuente como terminado. Consulta *Tu equipo*.
- **El UEFN MCP, mapeado, con recetas probadas en un UEFN anterior** (todavía ninguna en la build actual), con un guardián contra llamadas que guardan o borran demasiado. Consulta *El motor UEFN MCP*.
- **`/verse-check`** compila el proyecto e informa de limpio, errores o no analizado.
- **Memoria entre sesiones** en `Claude/docs/`, y `/handoff` para una sesión nueva.
- **Skills** para Verse, dispositivos, UI, Niagara, materiales y retención. Consulta *Catálogo de skills*.

## Lo que añadimos para la jam (versión 1.108)

| Qué | Qué hace por ti |
|---|---|
| Nueva pregunta del proyecto | Un proyecto nuevo pregunta: ¿mapa o producto Fab? Un mapa recibe el kit en unos clics. Consulta *Un proyecto de mapa de UEFN* y *Un proyecto de producto Fab*. |
| Cabeceras de Verse sin historial | Cada cabecera mantiene un resumen en inglés al día, la fecha real y la versión. Los cambios van a un registro. |
| `verse-changes.jsonl` | Una línea por cambio: archivo, resumen, motivo, resultado. Alimenta el diario de desarrollo y es un registro de cómo creció el juego durante la jam. |
| `/concept-card` | Puntúa una idea con los siete criterios de juicio de Epic más viabilidad y alcance. Consulta abajo. |
| `/devlog` | Construye el diario de desarrollo a partir de los registros. Es lo que pide el premio Glass Box. |
| `/jam-check` | Comprueba las cabeceras de Verse, los nombres de assets, la longitud de las rutas, el diario de desarrollo y la tarjeta de concepto, y luego lista lo que solo tú puedes confirmar, tomado de las reglas. |
| Cuenta atrás de la jam | En la página What's new, en tu hora local, con un enlace a la página de la jam. |

## Cómo puntúan los jueces, y cómo lo sigue `/concept-card`

Las entradas clasificadas se puntúan con siete criterios, hasta 5 puntos cada uno: Ambition and Innovation, Use of Contest Theme, Fun Factor, Gameplay, Visuals, Level Design y Audio. Ambition and Innovation se juzga sobre la propia entrada, y la cantidad de IA que declares no la sube ni la baja. En caso de empate, las entradas empatadas se vuelven a puntuar con Fun Factor contando doble.

`/concept-card` usa esos mismos siete, cada uno puntuado de 1 a 5, como **70 de sus 100 puntos**. Puntúa lo que la idea puede alcanzar de forma realista, no un sueño. El tema se anuncia el 12 de noviembre, así que antes de eso lo dejas fuera: la tarjeta escala los otros seis y dice que el tema todavía no está puntuado. Una puntuación de 1 en el tema significa que la idea ignora el tema, cosa que las reglas no permiten, así que el veredicto es "elige otra idea".

Los otros **30 puntos son nuestras dos comprobaciones propias**, 15 cada una: **viabilidad** (¿pueden UEFN y Verse hacerlo de verdad?) y **alcance** (5 significa pequeño, fácil de terminar en los días que quedan). Los jueces no puntúan esto, pero una idea que no se puede terminar no puntúa nada. Un 1 en cualquiera de las dos nunca da un "construyelo" sin más. Veredicto: 75 o más, construyelo; de 55 a 74, construyelo solo con un alcance más pequeño; por debajo de 55, elige otra idea.

## Premios a los que puedes apuntar

Por categoría, un premio principal y un premio modificador por entrada. Los premios principales de UEFN son $7,500, $5,000 y $2,500 para los tres primeros puestos. Los premios modificadores de $2,500 cada uno (Best Team $5,000) incluyen **Solo Driver** (mejor juego de un solo desarrollador), **Best Team** (dos o más), **Render Royalty** (mejores visuales), **Pocket Powerhouse** (mejor juego móvil), **Glass Box** (mejor diario de desarrollo, enviado con la entrada) y **Walkie-Talkie** (mejor juego narrativo de UEFN con personajes impulsados por LLM, hecho con la función de conversaciones de UEFN). Después, a discreción de Epic, pueden ofrecerse subvenciones para continuar el desarrollo de hasta $50,000; no son premios del concurso. Los ganadores serán notificados alrededor del 29 de enero de 2027.

## Qué entregar, según las reglas

- Un **código de versión privada** de tu isla, creado durante el periodo del concurso: la build final que quieres que se juzgue. No se aceptan códigos de isla en vivo ni códigos de playtest, y las actualizaciones posteriores no se juzgan.
- Un **vídeo** de 30 a 60 segundos de jugabilidad grabada, de 1920x1080 o superior.
- Todo en **inglés**: el texto del juego, el audio, el vídeo y la información de la entrada.
- Un juego que **use el tema**, apto para jugadores de 13 años en adelante (Teen), sin marcas registradas ni logotipos salvo el logotipo Developed in Fortnite.
- Un **equipo de 1 a 5** personas, con nombres y emails y un propietario del equipo, y una entrada por equipo. Los participantes deben tener 18 años o más, una cuenta de Epic, y vivir en un país elegible.
- **Assets de origen externo (no originales)** indicados en la entrega, con licencias que tú mismo hayas aclarado. No se puntúan, y el contenido generado por IA no cuenta como de origen externo.

## Tus primeras horas el día del tema

Los pasos son los de *Un día de trabajo*, sección "Empezar un juego nuevo: desde la idea", con las propias reglas de la jam por encima.

1. **Antes del 12 de noviembre**: instala el kit y pruébalo en un mapa de prueba desechable. Si creas el proyecto vacío que usarás para la jam, mantenlo vacío: sin jugabilidad, nivel ni arte, porque todo el contenido del juego debe hacerse durante el concurso. Si tienes dudas, lee las reglas.
2. **Cuando se anuncie el tema**, abre el proyecto vacío desde su carpeta `Content`, responde **mapa** y deja que termine la configuración.
3. **Consigue ideas** y dale a Claude el tema junto con ellas: una propia ("un juego de ritmo dentro de un museo vivo") o "dame 5 ideas que usen el tema '...', lo bastante pequeñas para un equipo de dos en tres días". Pide variaciones hasta que dos o tres te parezcan bien.
4. **Puntúalas** con `/concept-card`. Ahora el tema cuenta. Elige una que puntúe 75 o más, o reduce la mejor hasta que lo haga.
5. **Haz el plan**: pide **project-bootstrap**, responde sus preguntas en unas pocas líneas, luego lee `ROADMAP.md` y quédate solo con lo que necesita la primera versión jugable. Pon los extras en "out of scope".
6. **Construye**, con `/verse-check` a menudo. Dedica una hora como máximo a los pasos 3 a 5: los días que tienes son para el juego.

## Un camino sugerido a lo largo de la jam

1. **Antes del tema** (ahora hasta el 11 de noviembre). Instala el kit, ejecuta `/kit-doctor`, pruébalo en un mapa de prueba desechable para que sepas cómo se comportan los agentes y la consola. No empieces el juego.
2. **Día del tema.** Ejecuta `/concept-card` sobre dos o tres ideas, ahora con el tema puntuado, y elige una que puntúe 75 o más.
3. **Días de construcción.** Planifica en `ROADMAP`, construye, ejecuta `/verse-check` a menudo. Cada cambio llega al registro sin trabajo extra.
4. **Antes de entregar.** Ejecuta `/devlog`, luego `/jam-check`, y repasa tú mismo la lista que imprime.

## Lo que solo tú puedes confirmar

El kit comprueba lo que puede ver en tus archivos. No puede saber el código de versión privada, el vídeo, las licencias ni si tu idea respeta el tema, así que `/jam-check` te los lista a partir de las reglas para que los marques. La parte "How AI was used" del diario de desarrollo es tu propio relato de lo que decidiste: el kit propone un borrador y tú lo corriges.
