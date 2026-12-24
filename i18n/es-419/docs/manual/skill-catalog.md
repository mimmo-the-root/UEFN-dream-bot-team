<!-- i18n: lang=es-419 source=docs/manual/skill-catalog.md version=1.124.130 reviewed=no srcsha=9ed598475138 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/skill-catalog.md">docs/manual/skill-catalog.md</a>.</em></p>

# Catálogo de skills

Las skills son carpetas pequeñas de conocimiento que Claude lee solo cuando la tarea las necesita. Cada una tiene una descripción corta (así Claude sabe cuándo es relevante sin cargarla), un cuerpo denso y una carpeta `references/` con el detalle que se carga bajo demanda. Así tus sesiones siguen siendo baratas. Para las skills que aprenden de tus propios mapas, lee [Skills y lecciones](ch:skills-and-lessons).

## Construir el mapa

| Skill | Lo que te da |
|---|---|
| `verse-patterns` | Modismos reutilizables de Verse: máquinas de estados, autoridad multijugador, registro central y temporizadores, pools de objetos, progresión de rondas. El coder lee el archivo correspondiente antes de escribir un patrón común desde cero. |
| `uefn-device-gotchas` | Peculiaridades de cada tipo de dispositivo: tamaño y orientación de DemoDisplay, tiempos de Elimination Manager e Item Granter, colocación de Storm Controller y Player Spawner. |
| `uefn-lessons` | Errores de Verse, UEFN y MCP vistos en todos tus proyectos. Léela antes de escribir o depurar Verse, y se amplía cuando aparece algo no obvio. |
| `mcp-tool-contracts` | Una tabla con "lo que quiero hacer a través del servidor MCP" y "la herramienta exacta que funciona para eso". El coder, QA y los agentes de arranque la usan en lugar de describir cada comprobación con sus propias palabras. |
| `performance-uefn-checklist` | La lista corta que el arranque ejecuta en su revisión estática y que QA usa cuando observa la tasa de fotogramas. |
| `brand-collections-uefn` | Reconoce qué colección oficial de Fortnite (TMNT, LEGO, Fall Guys y otras) está usando un proyecto, y cómo registrar marcas para una nueva. |
| `game-ui-designer` | Una guía de estilo para pantallas dentro del juego, como tiendas, misiones o teletransportadores. Sigue siendo un borrador que crece al añadir ejemplos de referencia. |
| `ui-motion-decisions` | Decide si un momento de la interfaz del juego debe animarse y luego fija su propósito, frecuencia, propiedades, curva y duración antes de construir cualquier movimiento. |
| `motion-review` | Revisa el movimiento de interfaz existente y devuelve hallazgos ordenados por prioridad, correcciones concretas y un veredicto BLOCK, APPROVE WITH CHANGES o APPROVE. |
| `motion-performance` | Diagnostica el movimiento de interfaz de UEFN que da tirones nombrando la causa, la corrección más pequeña y la medición que lo demuestra en hardware real. |
| `motion-audit-plan` | Audita el movimiento de interfaz en todo un proyecto de UEFN y escribe planes de corrección priorizados y autocontenidos sin tocar los archivos de código. |
| `ui-stress-test` | Introduce datos realistas de peor caso en una pantalla de UEFN, expone un interruptor demo/peor caso solo para desarrollo e informa de lo que se rompe antes de corregirlo. |
| `motion-vocabulary` | Convierte una descripción vaga de un efecto de movimiento en el término preciso, alternativas cercanas y la superficie probable de implementación en UEFN. |
| `verse-ui-kit` | Cómo construir y conectar pantallas con el Verse UI Kit gratuito de Epic: foco, mando, Atrás, eventos de clic compartidos, y qué hacer cuando Epic actualiza su guía. Sigue siendo un borrador. |
| `console-ui` | Cómo construir o cambiar cualquier página de la consola con los colores y piezas compartidos del kit, para que todas se vean y se muevan igual. `Claude/hooks/ui_lint.py` lo comprueba. |
| `dream-illustration` | El estilo de dibujo a mano del README, el manifiesto y la filosofía, con el script que los dibuja, para que las nuevas imágenes coincidan con las antiguas. |
| `project-scoring` | Cómo la página Score de la consola mide el proyecto frente a su plan: qué cuenta cada criterio, cómo se vinculan las tareas a los criterios, y cómo se propone y aprueba un criterio nuevo. |
| `fab-product` | Prepara un producto de Fab: comprueba el paquete frente a las reglas de Epic, crea los textos de Documentation y FabListing a partir del código, y escribe un zip limpio. |
| `economy-sim` | Planifica una economía de tycoon o arena con números: cuánto tarda cada hito, qué generador nunca vale la pena comprar. Solo aritmética, sin necesidad del editor. |
| `genre` | Tus skills de género, rellenadas con tus mapas reales. Consulta [Skills y lecciones](ch:skills-and-lessons). |
| `uefn-disciplines` | Un índice: nombras un concepto (feedback, diseño de niveles, cámara, enemigos, oleadas, tienda, misiones) o un género, y te dice qué skill o receta leer. |
| `game-feel-uefn` | Retroalimentación por capas con sonido, efectos y texto en pantalla, en proporción a la importancia de cada evento. |
| `uefn-pcg` | Esparce props, árboles y rocas sobre un área con un grafo PCG creado mediante el MCP: el orden, la trampa de la colocación, qué preguntarle al dueño. |
| `uefn-profiling` | Mide el rendimiento mediante el MCP: métricas y puntos calientes del Spatial Profiler, trazas de Insights e instantáneas de memoria, y qué informar. |
| `uefn-asset-budget` | La puerta de control para un prop generado o importado: banda de triángulos, un solo material, colisión simple, tamaño de textura, escala en centímetros, una prueba en el editor y un registro. |
| `uefn-quests` | Misiones personalizadas con la API de Progression de Verse que UEFN 43.00 permite publicar: piezas, flujo de trabajo, errores de compilación y sus correcciones, un ejemplo mínimo. |
| `uefn-version-upgrade` | La rutina para cada nueva versión de UEFN (cada 15 días aproximadamente): compara la API de Verse y las herramientas, actualiza los pocos lugares del kit que guardan datos de versión, y comprueba un proyecto antes de publicarlo. Notas por versión, 43.00 primero. |
| `uefn-epic-skills` | Cuándo leer las skills de editor propias de Epic servidas por el MCP (PCG, Sequencer, MetaSound, iluminación, medios generados) y qué skill gana cuando se aplican las de Epic y las del kit. |
| `level-design-uefn` | Blockout primero, tamaños medidos con el personaje real, un ritmo de tensión y descanso, puertas que enseñan antes de poner a prueba, sin callejones sin salida. |
| `camera-audio-uefn` | Cuándo cambiar la cámara y cómo devolverla al jugador, y una mezcla de audio que siga siendo legible. |
| `game-ai-uefn` | Roles, cantidades y presión para enemigos y criaturas, y cómo mantener el mapa rápido. |

## Reducir el uso de tokens

| Skill | Lo que te da |
|---|---|
| `token-aware-coding` | Hábitos para cualquier agente: búsqueda dirigida en lugar de leer un archivo entero, menciones precisas de archivos, no releer lo que ya está en el contexto. |
| `docs-librarian` | Regla de una sola pasada para cambios de documentación: clasifica lo que cambió, actualiza cada archivo tocado (consola, manual, CHANGELOG, textos de publicación), reconstruye y comprueba una vez, y luego informa en cinco líneas. |
| `second-brain-query` | Reglas para preguntar al segundo cerebro de forma acotada, para que la respuesta sea corta, y sus comprobaciones gratuitas (`status`, `done`, `quotes`, `links`, `hot`) que no cuestan tokens. |
| `discover-retention` | Los datos sobre las señales que usa Discover (tasa de rebote, QPTR y otras) más un registro de ideas de retención probadas y lo que pasó. |

## Hacer crecer el mapa

Estas ocho skills tratan de lo que pasa cuando el mapa ya existe: que lo encuentren, que hagan clic, que lo jueguen más tiempo y que vuelvan. No necesitas saber sus nombres. Háblale a **growth-manager** con palabras sencillas (*ayúdame a planear el lanzamiento*, *¿por qué mi CTR es bajo?*, *escribe una miniatura para este mapa*) y elegirá una skill o encadenará varias en un orden razonable. También puedes nombrar tú una skill: *usa la skill fortnite-thumbnail-pro para esto*.

| Skill | Cuándo se usa |
|---|---|
| `fortnite-analytics-coach` | Pegas cifras del Creator Portal (CTR, tiempo de juego, retención del día 1 y del día 7, CCU) o pides una lectura de rendimiento. Devuelve un plan priorizado. |
| `fortnite-competitor-analyzer` | Preguntas qué funciona en tu género. Estudia mapas top de rastreadores públicos y encuentra dónde puedes destacar. |
| `fortnite-marketing-launch` | Estás a punto de lanzar, o quieres impulsar un mapa en vivo. Un plan previo, de lanzamiento y posterior con un calendario de contenidos. |
| `fortnite-retention-gamedesign` | Los jugadores se van demasiado pronto. Correcciones de diseño para la incorporación, el bucle central, la progresión y el ritmo. |
| `fortnite-social-trailer` | Guiones de tráiler, ganchos de vídeo corto y subtítulos construidos alrededor de un primer segundo fuerte. |
| `fortnite-thumbnail-pro` | Conceptos de miniatura y prompts de generación que respetan las reglas de Epic (1920x1080, sin clickbait). |
| `fortnite-title-description` | El paquete completo de publicación: título, descripción, género, cuatro etiquetas y tres líneas de cómo jugar, con los recuentos de caracteres comprobados, más un texto de blog para la comunidad. |
| `fortnite-update-writer` | Notas de parche, versiones cortas para Discord y anuncios que hacen que los jugadores quieran volver. |
| `fortnite-growth-lessons` | El registro compartido de lo que de verdad funcionó o fracasó en el trabajo de crecimiento. Léelo antes de las ocho anteriores, y se amplía cuando se conoce un resultado real. |

> **Nota** `growth-manager` no toca Verse ni los dispositivos y nunca escribe `STATUS.md`, `ROADMAP.md` ni `BUGS.md`.

## Skills del MCP de UEFN

Catorce skills construidas a partir de las 388 herramientas del MCP de Epic, probadas en un proyecto de laboratorio. El detalle por área, las recetas (cada una con un estado `verified` o `unverified`) y el informe de cobertura viven en las referencias de `mcp-tool-contracts`.

| Skill | Lo que te da |
|---|---|
| `uefn-mcp-lab-guard` | Cómo un agente prueba herramientas MCP de forma segura en el proyecto de laboratorio: forma de ruta GUID, lo que rechaza el guardián y por qué, nunca esquivar un rechazo. |
| `uefn-validation-failure-diagnosis` | Qué hacer cuando `StartSession` falla con `Validation failed` (por ejemplo, un actor TargetPoint suelto) y cómo leer el registro de validación. |
| `uefn-create-use-remove-one-script` | Crear, usar y eliminar un objeto de prueba en UNA sola llamada de script, para que un fallo nunca deje basura en el nivel. |
| `uefn-mcp-heavy-calls` | Límites de coste para lecturas y escrituras pesadas del MCP: qué llamadas son lentas o grandes, y cómo agruparlas o filtrarlas. Las dos peores también las rechaza un hook. |
| `uefn-ui-widgets` | Widget Blueprints mediante el MCP: árbol de widgets, texto, campos Verse, enlaces MVVM, animaciones. |
| `uefn-assets-data` | Crear, buscar, copiar, mover y eliminar assets y tablas de datos mediante el MCP. |
| `uefn-editor-logs` | Leer solo las líneas NUEVAS del registro del editor tras una acción; filtros de registro y límites del registro del cliente. |
| `uefn-level-devices` | Colocar y editar actores y dispositivos, etiquetas, carpetas, enlaces de eventos, entidades y propiedades de dispositivos. |
| `uefn-editor-dispatch` | Una puerta comprobada para las escrituras en el editor: comprobar la isla, nombrar el recurso tocado, serializar choques y releer. |
| `uefn-plan-verify` | Tareas hoja pequeñas con una comprobación Done.when escrita, y luego Diagnose, Fix, Verify con evidencia independiente. |
| `uefn-private-publish` | Subir una compilación privada de la isla, guardar el código de acceso y verificarla en un cliente antes de declararla publicable. |
| `uefn-safe-verification` | Verificar una compilación o script en un estado desechable; releer el resultado y no dejar rastro en el proyecto del dueño. |
| `uefn-agent-discipline` | Reglas de eficiencia y evidencia: agrupar lecturas, buscar una vez, mantenerse en su carril, usar primero las herramientas mapeadas, demostrar el resultado. |
| `uefn-verse-build` | Leer, escribir, compilar y corregir Verse mediante el MCP: la escritura, BuildAll, leer errores, bucle de corrección. |
| `uefn-session-regression` | Prueba de humo en play-in-editor: StartSession, preparación de StartGame, veredicto del registro, StopGame, StopSession. |
| `uefn-scripting-batch` | Ejecutar cinco o más llamadas MCP en un solo script del lado del servidor, y las trampas (sin reversión, el guardián no ve dentro de los scripts). |
| `uefn-materials` | Materiales e instancias de material: crear, parámetros, padre, indicadores de uso. |
| `uefn-vfx-niagara` | Sistemas y emisores de Niagara: crear, añadir y ajustar módulos, leer y restaurar. |
| `uefn-physics-mesh` | Mallas estáticas y esqueléticas, assets de física y texturas mediante el MCP, con las herramientas que se sabe que se rechazan o fallan. |
| `scenegraph` | Entidades de Scene Graph, componentes y Entity Prefabs desde Verse: crear, consultar, concesiones de inventario, cámaras y lectura de vuelta bajo autoridad del servidor. |
| `virtualpointer` | Entrada de puntero multiplataforma: TouchMapping, PointerSelect/PointerZoom, gestos de toque y deslizamiento, desproyección de pantalla y trazas en el mundo. |
| `localization` | Localización del proyecto, exportación PO, traducción automática y manual revisada, assets L10N y texto de Verse o UMG localizable. |
| `animation` | Importar, redirigir, hornear y reproducir animación esquelética: Mixamo/FBX, IK Rig, AnimSequence, dispositivo Animated Mesh y controlador de animación del jugador. |
| `playtester` | Pruebas de juego breves y observadas con guiones de pasos, evidencia por paso y probadores simultáneos para juzgar lo que los jugadores ven y hacen de verdad. |
| `asset-authoring` | Ruta integrada de creación 3D: modelar, esculpir, UV, PBR, rigging y QA de un asset, luego comprobarlo frente al presupuesto de UEFN y exportarlo. |
| `blender` | Blender mediante MCP: inspeccionar la escena, ejecutar ediciones bpy, limpiar UV, materiales y colisión, exportar con ejes y escala explícitos para UEFN. |
| `asset-optimization` | Puerta de presupuesto previa a la importación: triángulos, un solo material, colisión simple, tamaño de textura, escala en centímetros, LOD y un veredicto del editor. |
| `unreal-export` | Exportación de Blender a UEFN: nomenclatura de colisión UCX, transformaciones aplicadas, sockets y huesos estables, LOD, ranuras de material y comprobaciones posteriores a la importación. |
| `islandsettings` | Configuración del núcleo de sesión: MaxPlayers, clase inicial, equipos y reglas de aparición, con un Player Spawn Pad por cada plaza y una comprobación de lobby lleno. |
| `metahuman` | Flujo de MetaHuman para UEFN: Creator, Mesh to MetaHuman, UEFN Export, conexión de NPC Spawner, animación de rostro y cuerpo, y presupuesto de peinado. |
| `tester` | Pruebas repetibles de UEFN: simulación del grafo de dispositivos, aserciones del arnés de Verse y sondas de sesión con limpieza y veredictos registrados. |
| `game-design-review` | Triaje de diseño multidisciplinar: convierte comentarios planos, lentos o injustos en tres correcciones priorizadas, con la skill responsable de cada una y evidencia. |
| `balance-check` | Encuentra opciones demasiado fuertes, progresiones rotas y estrategias dominantes, y luego devuelve correcciones de un solo parámetro con comprobaciones repetibles. |
| `art-bible` | Contrato visual de una página para una isla: lectura de jugabilidad, lenguaje de formas, paleta, superficies, tono de la interfaz y criterios de aceptación. |
| `asset-audit` | Inventario de assets de todo el proyecto: desviaciones de nombres, duplicados, huérfanos, referencias que faltan y un plan de limpieza ordenado y revisable. |
| `content-audit` | Tabla de brechas entre diseño y isla: funciones prometidas frente a entregadas, parciales, provisionales o sin documentar, ordenadas por impacto en el jugador. |
| `playtest-report` | Evidencia de pruebas de juego estructurada: resultado por paso, gravedad, sistema, una corrección y un paso de prueba para la siguiente ejecución. |
| `soak-test` | Protocolo de sesión larga de UEFN para fugas de memoria, caída de FPS, errores de aparición repetida, jugadores que llegan tarde y fatiga del bucle. |
| `security-audit` | Revisión de rutas de abuso en recompensas, inventarios y estado oculto: confianza en el cliente, disparadores repetidos, autoridad y correcciones de validación. |
| `vertical-slice` | La isla jugable completa más pequeña posible: un bucle, un área, un encuentro, una recompensa y un veredicto claro de seguir, corregir o parar. |
| `review-all-gdds` | Matriz de conflictos entre documentos: reglas opuestas, estrategias dominantes, huecos de dependencia y desviación de los pilares, con decisiones del dueño. |
| `prototype` | Prueba desechable al menor coste de una hipótesis de diseño, con una señal escrita de antemano y un veredicto PROCEED / PIVOT / KILL. |
| `uefn-editor-automation` | Mapa seguro de paquetes de automatización de Python instalados para el editor de UEFN: ediciones masivas, salud del nivel, arenas, puente con Verse y peculiaridades, con el MCP oficial de Epic primero. |

## Revisión de diseño, pruebas, arte y movimiento

| Skill | Lo que te da |
|---|---|
| `art-bible` | Define las reglas visuales de una isla de UEFN o Fortnite antes de producir assets: silueta, paleta, lenguaje de formas, tratamiento de superficies, tono de la interfaz y criterios de aceptación. |
| `asset-audit` | Audita el inventario de assets de un proyecto de UEFN para detectar desviaciones de nombres, contenido duplicado o huérfano, referencias que faltan, carpetas incorrectas y dependencias rotas. |
| `asset-authoring` | Crea y entrega assets 3D con un motor integrado de creación basado en Blender: hard-surface, escultura, retopología, UV, PBR, rigging, animación, QA y exportación a UEFN, UE, Unity, Godot, Roblox o impresión. |
| `asset-optimization` | Comprueba un prop o material frente al presupuesto de UEFN antes de importarlo: banda de triángulos, un solo material, colisión simple, tamaño de textura, escala en centímetros, LOD y una prueba en el editor. |
| `balance-check` | Encuentra fallos de equilibrio en un juego de UEFN o Fortnite (opciones demasiado fuertes o inútiles, progresiones rotas, estrategias dominantes y recompensas injustas) y devuelve una lista corta y ordenada de correcciones con una comprobación repetible. |
| `blender` | Maneja Blender mediante MCP para el trabajo de assets de UEFN: inspecciona la escena, ejecuta operaciones bpy, importa y exporta FBX o glTF, asigna materiales, UV y colisión, y dirige las muchas subskills artísticas que dependen de una escena limpia de Blender. |
| `content-audit` | Compara lo que promete un documento de diseño de juego con lo que contiene realmente un proyecto de UEFN, encontrando modos, niveles, personajes, objetos o mecánicas anunciados que faltan o están solo parcialmente construidos. |
| `game-design-review` | Realiza una revisión multidisciplinar de una idea, prototipo o documento de diseño de un juego de UEFN o Fortnite, y convierte comentarios vagos como plano, lento o injusto en una lista corta y priorizada de correcciones. |
| `islandsettings` | Configura el núcleo de sesión de la isla de UEFN: MaxPlayers, clase inicial, equipos y reglas de aparición, con la pareja obligatoria de un Player Spawn Pad por cada plaza de jugador. |
| `localization` | Localiza islas de UEFN: configuración del proyecto, exportación de archivos PO de Localization, traducción automática y manual, carpetas de assets L10N y texto de Verse o UMG que realmente puede traducirse. |
| `metahuman` | Crea y ensambla personajes MetaHuman para UEFN: MetaHuman Creator, Mesh to MetaHuman, UEFN Export, conexión de NPC Spawner, animación de rostro y cuerpo, y rendimiento del peinado. |
| `motion-audit-plan` | Audita todo el movimiento de interfaz de un proyecto de UEFN y escribe planes de corrección priorizados y autocontenidos sin cambiar los archivos de código. |
| `motion-performance` | Diagnostica el movimiento de interfaz de UEFN con tirones o caídas de fotogramas y devuelve la causa nombrada, una corrección acotada y la medición que lo demuestra. |
| `motion-review` | Revisa el movimiento de interfaz existente en proyectos de UEFN y devuelve hallazgos ordenados, correcciones concretas y un veredicto claro. |
| `motion-vocabulary` | Convierte una descripción vaga de un efecto de movimiento en el término preciso y alternativas cercanas, y luego lo asocia con una superficie de implementación en UEFN. |
| `playtest-report` | Convierte notas, grabaciones u observaciones de pruebas de juego sin procesar en un informe estructurado de UEFN con evidencia por paso, gravedad, principio afectado, corrección concreta y un paso de prueba para la siguiente ejecución. |
| `playtester` | Realiza pruebas de juego reales y observables con uno o más probadores: un guion corto de pasos, una acción cada segundo aproximadamente, y reacciones grabadas de compilaciones de Fortnite, UEFN, UE o Godot. |
| `prototype` | Prueba una idea de juego con la compilación desechable más barata que pueda responder a una sola pregunta de diseño, y luego devuelve un veredicto explícito PROCEED, PIVOT o KILL. |
| `review-all-gdds` | Comprueba varios documentos de diseño de UEFN en busca de contradicciones, reglas en conflicto, estrategias dominantes, huecos de dependencia y desviación de los pilares centrales de la isla. |
| `scenegraph` | Crea y conecta entidades de Scene Graph de UEFN, componentes y Entity Prefabs desde Verse, con comprobaciones de lectura posterior y de autoridad. |
| `security-audit` | Revisa una isla de UEFN en busca de trampas, confianza en el cliente, rutas de explotación, manipulación de guardados o puntuaciones y fugas de información entre jugadores, con correcciones de autoridad del servidor. |
| `soak-test` | Ejecuta una sesión de UEFN más larga para encontrar fallos que una prueba de humo corta no detecta: crecimiento de memoria, caída de FPS, errores de aparición repetida, fatiga en el bucle y casos límite de final de sesión. |
| `tester` | Ejecuta la suite de pruebas de UEFN: simulación del grafo de dispositivos, aserciones del arnés de Verse y sondas de sesión que verifican dispositivos y lógica sin una prueba manual. |
| `uefn-editor-automation` | Mapea un paquete instalado de automatización de Python para UEFN a tareas seguras de creación de juegos (salud del nivel, arenas procedurales, organización de assets, un puente con Verse y peculiaridades documentadas del editor), manteniendo primero el MCP oficial de Epic. |
| `ui-motion-decisions` | Decide si un momento de la interfaz del juego debe animarse en absoluto, y luego fija su propósito, frecuencia, propiedades, curva y duración para pantallas de UEFN. |
| `ui-stress-test` | Somete pantallas de interfaz de UEFN a pruebas de estrés con datos realistas de peor caso e informa de cada rotura antes de corregir nada. |
| `unreal-export` | Exporta assets de Blender a Unreal y UEFN con los detalles de compatibilidad que importan: nomenclatura de colisión UCX, LOD, sockets, mallas esqueléticas, ranuras de material y una comprobación posterior a la importación. |
| `vertical-slice` | Construye la porción jugable completa más pequeña de una isla de UEFN (bucle central, un área, un encuentro, una interfaz mínima y una recompensa) para que el equipo juzgue el juego real antes de ampliar el contenido. |
| `virtualpointer` | Añade entrada de puntero multiplataforma a UEFN con Verse Enhanced Input: TouchMapping, PointerSelect, PointerZoom, gestos de deslizamiento y toque, desproyección de pantalla y trazas en el mundo. |

## Dónde viven

Las skills a nivel de usuario están instaladas en `~/.claude/skills/<name>/`. El kit no borra las skills que tú añadiste. Un proyecto puede sustituir cualquier agente poniendo un agente con el mismo nombre en su propia carpeta `.claude/agents/`; la versión del proyecto gana, solo allí.
