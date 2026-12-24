<!-- i18n: lang=es-419 source=docs/manual/how-the-kit-thinks.md version=1.124.130 reviewed=no srcsha=8ed073c6872a -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/how-the-kit-thinks.md">docs/manual/how-the-kit-thinks.md</a>.</em></p>

# Cómo piensa el kit

**No mejores la pregunta. Mejora el entorno que la rodea.**

![Cuéntale tu sueño](images/01-tell-it-your-dream.png)

*Hackear*, en su primer y mejor sentido, es mejorar un sistema, una y otra vez, hasta que, sin hacer ruido, queda perfecto. Encuentras el pequeño cambio ingenioso que hace desaparecer toda una familia de problemas. Dream Bot Team es eso, apuntado a una sola pregunta:

**¿Cómo puede una IA construir un mapa real de Fortnite, y que se pueda confiar en ella?**

Esta página es la respuesta completa. Puedes leerla en cinco minutos.

---

## 1. Cuatro pasos, de un deseo a un taller que aprende

La mayoría de las configuraciones de IA "autónomas" esconden un secreto: **tú eres el bucle.** Ella escribe, tú lees. Dice "terminado", tú compruebas. Rompe algo, tú lo explicas. Y vuelves a escribir.

El kit traslada ese trabajo, paso a paso, de ti al sistema. Hay cuatro pasos, y cada uno existe porque el anterior se rompe de una forma predecible.

| Paso | Qué aporta | Qué se rompe, y por eso necesitas el siguiente paso |
|---|---|---|
| 1. Prompt | Un intento: preguntas, responde. Tú eres el programa completo | Tú eres el cuello de botella: lees, compruebas, explicas |
| 2. Bucle | Intentar, comprobar, reintentar. Una prueba que puede fallar, escrita antes del trabajo; y una retroalimentación que dice "esperaba esto, vi aquello, esto ya se intentó" | Cada comprobación es correcta, pero el ayudante no tiene un lugar seguro donde trabajar ni nada que recordar |
| 3. Arnés | El sistema alrededor del ayudante. **Manos** (cada herramienta del editor), **memoria** (el plan, las notas y las decisiones son archivos, además de un **segundo cerebro**: una wiki compartida por todos los proyectos, con lo que funcionó, las lecciones y el conocimiento propio del kit), **muros** (límites que se mantienen aunque el ayudante se equivoque), **forma** (el trabajo como un camino con piezas en paralelo) y **puertas** (el trabajo aprobado se congela; tú intervienes solo donde deshacer es imposible) | La misma equivocación vuelve la semana siguiente |
| 4. Aprende | Un error se convierte en una regla, en el paso correcto. Lo que funcionó se escribe una vez en el segundo cerebro. La misma equivocación nunca vuelve | Nada: este es el paso que mantiene honestos a los otros tres |

Por debajo, una persona hace en silencio tres trabajos que el sistema debería hacer: *darle un lugar donde trabajar* (el arnés), *decirle si acertó* (el bucle) y *decidir qué pasa después* (el grafo). En la imagen, el tercer paso tiene el lugar de trabajo y lo que viene después.

Un deseo es "por favor, no toques ese archivo". Un **muro** es un permiso que el ayudante no tiene. Nosotros construimos muros.

La comprobación es la idea más fuerte del paso Bucle. Ordena cada prueba según lo difícil que es falsificarla: una build que pasa y un valor releído desde el editor son fuertes; "estoy seguro" es lo más débil. Y una comprobación que ya pasa antes de hacer el trabajo no demuestra nada: tienes que verla fallar al menos una vez. Si no puedes decir qué significa "verde", escribirlo *es* la especificación.

![Cuatro pasos hasta la magia](images/06-four-steps-to-magic.png)

### Dónde se encuentra Dream Bot Team, con honestidad

- **1. Prompt:** donde empieza cada mapa, nunca donde se detiene. `/spec` convierte un deseo sencillo en una especificación, y nada de lo que viene después depende de que vuelvas a escribir.
- **2. Bucle:** fuerte en comprobaciones (build, releer desde el editor, escaneos, dos revisores). En crecimiento en retroalimentación: un fallo debe decir qué se esperaba, qué se vio y qué ya se intentó, y el mismo fallo dos veces significa detenerse y preguntarte. Los dos revisores leen `REVIEW.md` cuando el proyecto lo tiene, y `tools/learn_from_runs.py` (en el repositorio propio del kit) redacta propuestas a partir de fallos que se repiten, sin cambiar ninguna regla.
- **3. Arnés:** fuerte. Cada herramienta del editor está mapeada; el plan, las notas y las decisiones son archivos; nunca se borra nada; un buzón separa al planner del worker; el camino de la idea a la entrega ya es un grafo con una puerta humana. Lo siguiente: más trabajo en paralelo, y puertas dimensionadas según el precio de deshacer (ver abajo).
- **4. Aprende:** las lecciones se proponen, las apruebas tú y se conservan. Lo siguiente: cada lección dice qué paso corrige.

**Una pregunta nueva cambia un intento. Un taller mejor cambia cada intento.**

---

## 2. De dónde viene: el bucle de las startups Lean UX

Las startups tienen un problema que conocemos bien: nadie sabe todavía lo que la gente quiere de verdad. Con los años se apilaron cuatro ideas para lidiar con eso. Cada una responde a una pregunta, y juntas forman un bucle.

- **Entender (Design Thinking).** Empieza por una persona real y un dolor real, antes de cualquier solución. Pregunta, observa, anota lo que duele. *¿Para quién es? ¿Qué le molesta?*
- **Probar en pequeño (Lean UX y Lean Startup).** Trata cada idea como una suposición. Construye lo más pequeño que pueda demostrar si está bien o mal (el *producto mínimo viable*, el MVP), ponlo delante de personas reales y mira lo que hacen, no lo que dicen. Eric Ries lo llamó *build, measure, learn*; Jeff Gothelf y Josh Seiden lo llaman *think, make, check*. Si la respuesta es "no", cambia de dirección (un *pivot*) en lugar de defender la idea.
- **Pasos cortos (Agile).** Trabajar en rondas cortas, para que siempre exista algo utilizable y cada ronda sea un poco mejor que la anterior.
- **Crecer (Growth hacking).** Cuando funciona, observa cómo la gente lo encuentra, lo prueba, vuelve, lo apoya y se lo cuenta a sus amigos (las "pirate metrics", AARRR), y mejora esos números uno a uno.

![El bucle que tomamos prestado](images/11-the-loop-we-borrowed.png)

Ese es el bucle. No es una línea recta: da la vuelta otra vez, cada vez con algo aprendido.

### Lo que hicimos con él

No copiamos un método. Durante cuatro meses leímos, estudiamos y comparamos otros proyectos y métodos, probamos las ideas en mapas reales, medimos lo que pasó, descartamos lo que no funcionó y adaptamos lo que sí. Muchas piezas vienen del buen trabajo de otras personas; cuando adaptamos algo directamente, los avisos de terceros lo dicen. Lo nuestro es la adaptación: el bucle de arriba, reconstruido para un trabajo muy concreto, **construir un mapa de Fortnite con IA y poder confiar en él**. Cada paso del bucle tiene una herramienta, una comprobación y un lugar donde tú dices que sí. Que sepamos, nada más reúne el bucle completo en un solo sitio para los mapas de UEFN.

---

## 3. Lo que el kit te da, desde la idea hasta el MVP y más allá

![Lo que te da el kit](images/12-from-idea-to-mvp-and-beyond.png)

| Etapa | Lo que hace el kit | Lo que haces tú |
|---|---|---|
| **1. Idea** (entender) | `/spec` propone tres ideas (o parte de la tuya), las puntúa, pide lo mínimo, escribe el bucle del juego en cinco líneas y los criterios medibles. Las lecciones de género de mapas anteriores, y tu segundo cerebro si lo mantienes, dan forma a las preguntas. | Elegir la idea, confirmar el género, una aprobación |
| **2. Plan** (probar en pequeño, sobre el papel) | `/game-plan` escribe los principios y el plan, `/task-list` lo corta en tareas pequeñas que cada una lleva una comprobación, `/consistency` encuentra contradicciones antes de que exista código. | Una aprobación |
| **3. Construir** (probar en pequeño, de verdad) | Un ayudante escribe el código, dos intentan romperlo. Cada herramienta del editor está mapeada y las recetas se probaron en un editor en vivo de un UEFN anterior; ninguna está todavía probada en la build actual, así que se repiten aquí. `/environment` construye la escenografía y lista lo que solo puede hacer una persona. | Conectar las pocas cosas que las herramientas no alcanzan |
| **4. Jugar: el MVP** (comprobar) | `/demo` ejecuta todo el camino sobre un juego piloto. La lista de comprobación del playtest sale de tu propia especificación, con una parte "Break the game" (nadie en la ronda, un jugador que se va, un empate, el último segundo). `/delivery` es la última puerta. | Jugar una ronda, decir lo que viste, marcar tú la puerta |
| **5. Mejorar** (pasos cortos, una y otra vez) | `/audit` corrige por sí solo los errores pequeños y te trae los graves. La página Score compara el juego con su propio plan y termina en un número honesto, Readiness. `/kit-doctor` comprueba las cinco necesidades del proyecto. Cada error se convierte en una lección que apruebas, y lo que funcionó va al segundo cerebro. | Decidir sobre los hallazgos graves, aprobar las lecciones |
| **6. Crecer** | Skills para lo que viene después del lanzamiento: analítica, retención y diseño de juego, competidores, títulos y descripciones, miniaturas, notas de actualización, tráileres, un plan de lanzamiento. La página Stats lee datos públicos una vez publicado el mapa. Un modo Fab comprueba y documenta los productos que vendes. | Publicar y decidir qué cambiar después |

Los pasos 1 a 4 son el camino hasta el MVP. Los pasos 5 y 6 son el bucle dando otra vuelta, tantas veces como el juego merezca.

> **Este es el primer hito, no el final.** Hoy el kit lleva una idea hasta un MVP jugable y te da lo que necesitas para seguir mejorándolo. No nos detenemos aquí: cada mapa le enseña algo al kit, cada release dice qué se ejecutó de verdad en un editor en vivo y qué solo se comprobó sin conexión, y seguimos mejorándolo.

---

## 4. La idea completa en una imagen

1. **Tú** aportas el sueño, las decisiones y lo que solo una persona puede hacer.
2. **El plan** dice qué significa "terminado", escrito primero.
3. **El equipo** de 35 ayudantes hace el trabajo, cada uno con un solo trabajo.
4. **El editor** es el lugar donde se conoce cada herramienta y cada truco se probó de verdad.
5. **La prueba** viene del editor: construido, releído, comprobado, jugado.
6. **Tu sí**: solo tú marcas la casilla.
7. **Las lecciones** se guardan para el siguiente mapa, y el siguiente plan parte de ellas.

En una frase: **tú dices lo que significa "terminado", el equipo construye, el editor lo demuestra, tú dices que sí, y el kit recuerda.**

![Conoce a tu equipo soñado](images/02-meet-your-dream-team.png)

---

## 5. Las decisiones, y por qué cada una es sencilla

Cada decisión de abajo elimina un problema. No se limita a gestionarlo.

### "Terminado" tiene que mostrarse, no decirse

Un ayudante puede decir "terminado" y equivocarse. Así que nada cuenta como terminado hasta que el propio editor lo muestra: el código compila, el valor se relee, la comprobación no encuentra nada malo. El equipo propone. El editor decide.

![Terminado no es prueba](images/08-done-is-not-proof.png)

### Quien construye nunca comprueba

El ayudante que escribe el trabajo nunca lo revisa. Otros dos intentan encontrar lo que tiene mal. Comprobar es un intento honesto de romper el trabajo, no una segunda mirada amistosa.

### Tú mandas, solo donde importa

La puerta depende del **precio de deshacer**, no de lo seguro que se sienta el ayudante. Leer no cuesta nada. Cambiar se te muestra a ti. Publicar necesita tu sí. Borrar nunca ocurre: las cosas se aparcan en una carpeta segura, y decides tú. La tabla es la regla:

| Precio de deshacer | Condición para entregar | Prueba |
|---|---|---|
| Un clic | con las comprobaciones en verde basta | aceptación PASS y releer el archivo cambiado |
| Hace falta limpieza | comprobaciones en verde más rastro y una segunda opinión | esperado / visto / callejones sin salida, hash del artefacto congelado, PASS de un revisor independiente |
| Sin deshacer (publicar, borrar, enviar, dinero) | solo decisión del propietario | un sí explícito registrado en DECISIONS.md o en la bandeja de salida del relay |

Tú eres la parte más lenta y más valiosa del sistema, así que te ponemos solo donde un error no se puede retirar.

![Tú mandas](images/09-you-stay-in-charge.png)

### Todo es un archivo

El plan, las notas, la lista de comprobación y las decisiones son archivos de texto plano. Puedes abrir cada uno. No hay memoria oculta y nada importante vive solo en un chat. Lo que sabe el equipo, puedes leerlo. Lo que tú marcas, el equipo lo lee.

![Todo es un archivo](images/07-everything-is-a-file.png)

### Un buzón entre dos lugares

El planner puede estar lejos. El worker está junto al editor. Entre ambos hay una carpeta, como un buzón: un lado deja una carta, el otro responde. Es lo más sencillo que funciona a través de una red, un portátil y un teléfono.

![Un buzón entre dos mundos](images/10-a-mailbox-between-two-worlds.png)

### El mismo error nunca dos veces

Cuando algo sale mal, el kit propone una lección. Tú la apruebas. Se queda privada por defecto. Una respuesta corregida ayuda en una ejecución. Un sistema corregido ayuda en todas.

![Crece contigo](images/05-it-grows-with-you.png)

### El segundo cerebro: donde el kit guarda lo que sabe

Cada chat nuevo empieza en blanco. La respuesta del kit es un **segundo cerebro**: una carpeta de archivos de texto plano, fuera de cualquier proyecto, que los ayudantes leen y también escriben. La siguiente sesión, y el siguiente mapa, empiezan donde se detuvo el anterior.

![El segundo cerebro](images/13-the-second-brain.png)

Guarda lo que funcionó (un objeto recogible, un temporizador de ronda, un panel de puntuación en Verse), lo que no (guardado como contraevidencia), las lecciones de cada mapa y **el conocimiento propio del kit**, así que el segundo cerebro que lee Cod ya sabe cómo funciona el kit. Un hook pone la caché corta `wiki/hot.md` delante de los ayudantes al empezar una sesión; ellos leen en un orden fijo (hot, índice, tema, página) y nunca para una pregunta de programación sencilla, y unos scripts sencillos que no cuestan tokens comprueban cada página: enlaces rotos, fuentes editadas después de incorporarse, y cada afirmación citada debe existir palabra por palabra en su fuente. Esas comprobaciones demuestran que una página copia su fuente, no que la fuente sea correcta, así que los desacuerdos se escriben en lugar de suavizarse. Está desactivado hasta que le das una carpeta, y el kit funciona sin él. La historia completa, con los cinco pasos para activarlo y las comprobaciones gratuitas, está en [El segundo cerebro](ch:the-second-brain).

### La pantalla está viva

Una pantalla quieta no puede decirte si el sistema funciona o está atascado. Así que las pantallas *pulsan*. Cada ayudante se ilumina mientras trabaja, las flechas respiran, y un paso terminado se pone verde solo. Confías en lo que ves vivo. El pulso es barato y suave: para quien pide menos movimiento, todo lo que se mueve se detiene y solo queda la luz, y un interruptor en la cabecera devuelve el movimiento.

![Un sistema que respira](images/03-a-system-that-breathes.png)

---

## 6. La forma en que trabajamos

No escribimos un plan gigante y construimos durante meses. Trabajamos en bucles cortos sobre un mapa real, y dejamos que el mapa le enseñe al kit.

1. **Ejecutarlo sobre un mapa real.** El mapa de la granja es nuestro experimento.
2. **Observar dónde duele.** Si el propietario no sabe cómo jugar, el juego tiene un defecto. Si el propietario lee una palabra que no entiende, el kit tiene un defecto.
3. **Arreglar el taller, no el síntoma.** La corrección se convierte en una regla, una comprobación o una lección, para que no vuelva.
4. **Mantenerlo pequeño.** Lo que ya no se gana su sitio desaparece. El mejor taller es el más pequeño que cierra la brecha entre lo que quisiste decir y lo que se demostró.

Esto es *lean*, un nivel más arriba. Lean Startup construye, mide y aprende sobre el **producto**. Aquí el mismo bucle corre sobre la **fábrica que construye el producto**: cada mapa es un experimento sobre el taller. De la línea de Toyota conservamos el hábito de parar en el primer defecto y construir la calidad dentro, en lugar de comprobar al final. Del mundo hacker conservamos el gusto: una buena corrección es pequeña, clara y elimina toda una familia de problemas.

Una demo es la prueba honesta más pequeña: una ejecución limpia por cada fase, sin nada que tengas que reparar.

---

### Una comprobación que no pudo mirar no es una aprobación

Cada puerta, puntuación y revisión del kit tiene una tercera respuesta junto a "pass" y "fail": **not assessed**. Significa que la comprobación no pudo ejecutarse (no hubo escaneo, no hubo entrada, nada la mide), y cuenta más que una aprobación, porque una parte que nadie miró no se ha demostrado buena. Un paso omitido lo dice en la salida, un valor que falta nunca se convierte en el cómodo, y una afirmación que el kit no puede fundamentar se escribe como un hueco y no se rellena de memoria. La misma idea está detrás de "Terminado no es prueba" y "construido, no jugado".

## 7. Qué somos, y qué no somos

Otros tomaron una porción de esta idea y la profundizaron: una capa que escribe sus propias skills a partir de sesiones reales, un método que mide antes de simplificar un equipo de agentes, una biblioteca de gusto de diseño convertida en skills. Buen trabajo. Aprendimos de todo ello.

Dream Bot Team es **el bucle entero, en un solo lugar, con una persona dentro del bucle**: acordar qué significa terminado, construir, demostrar, preguntarte, aprender. Para mapas de Fortnite.

También somos honestos con los límites. Todavía no se puntúa a sí mismo con un conjunto fijo de pruebas. El aprendizaje necesita tu aprobación. Algunos ajustes del editor no los alcanzan las herramientas, así que una persona los configura a mano. Cada release dice qué se ejecutó de verdad en un editor en vivo y qué solo se comprobó sin conexión.

---

## 8. Dónde seguir

- **Lee la historia:** [el manifiesto](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/MANIFESTO.md).
- **Pruébalo en diez minutos:** [inicio rápido](ch:quick-start).
- **De la idea a un juego jugable:** [el recorrido](ch:from-idea-to-game).
- **Míralo trabajar:** [la consola](ch:the-console).
- **Cómo aprende:** [skills y lecciones](ch:skills-and-lessons).
- **Por qué existe una regla:** [registros de decisiones](https://github.com/mimmo-the-root/UEFN-dream-bot-team/tree/main/docs/adr).

**Este es el primer hito, no el final.** El kit crece con cada mapa, y nosotros también. Seguimos mejorándolo.

El objetivo nunca fue un sistema que no te necesite. Es un sistema que te necesita una vez, en el lugar adecuado.

*El modelo aporta la inteligencia. El taller aporta la estructura. Juntos construyen mapas en los que puedes confiar.*
