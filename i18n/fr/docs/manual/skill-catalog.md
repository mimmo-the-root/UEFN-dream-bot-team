<!-- i18n: lang=fr source=docs/manual/skill-catalog.md reviewed=no srcsha=9ed598475138 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../../docs/manual/skill-catalog.md">docs/manual/skill-catalog.md</a>.</em></p>

# Catalogue des skills

Les skills sont de petits dossiers de connaissances que Claude ne lit que lorsque la tâche en a besoin. Chacun a une courte description (pour que Claude sache quand il est pertinent sans le charger), un corps dense, et un dossier `references/` pour le détail, chargé à la demande. Cela garde vos sessions peu coûteuses. Pour les skills qui apprennent de vos propres cartes, lisez [Skills et leçons](ch:skills-and-lessons).

## Construire la carte

| Skill | Ce qu'il vous apporte |
|---|---|
| `verse-patterns` | Idiomes Verse réutilisables : machines à états, autorité multijoueur, journalisation centralisée et minuteurs, pools d'objets, progression de manche. Le coder lit le fichier correspondant avant d'écrire à partir de zéro un schéma courant. |
| `uefn-device-gotchas` | Particularités de certains types d'appareils : dimensionnement et orientation de DemoDisplay, timing d'Elimination Manager et d'Item Granter, placement de Storm Controller et de Player Spawner. |
| `uefn-lessons` | Erreurs Verse, UEFN et MCP repérées dans tous vos projets. À lire avant d'écrire ou de déboguer du Verse, et complété quand un point non évident est trouvé. |
| `mcp-tool-contracts` | Un seul tableau « ce que je veux faire via le serveur MCP » et « l'outil exact qui fonctionne pour cela ». Les agents coder, QA et bootstrap l'utilisent tous, au lieu de décrire chacun le contrôle avec ses propres mots. |
| `performance-uefn-checklist` | La courte liste de contrôle que le bootstrap exécute dans sa revue statique et que le QA utilise quand il surveille la fréquence d'images. |
| `brand-collections-uefn` | Reconnaît quelle collection officielle Fortnite (TMNT, LEGO, Fall Guys et d'autres) un projet utilise, et comment enregistrer les marqueurs d'une nouvelle. |
| `game-ui-designer` | Un guide de style pour les écrans en jeu comme les boutiques, les missions ou les téléporteurs. Encore un brouillon qui grandit à mesure que vous ajoutez des exemples de référence. |
| `ui-motion-decisions` | Décide si un moment d'interface en jeu doit s'animer, puis fixe son but, sa fréquence, ses propriétés, sa courbe et sa durée avant de construire le moindre mouvement. |
| `motion-review` | Relit le mouvement d'interface existant et renvoie des constats classés, des corrections concrètes et un verdict BLOCK, APPROVE WITH CHANGES ou APPROVE. |
| `motion-performance` | Diagnostique le mouvement d'interface UEFN saccadé en nommant la cause, la plus petite correction et la mesure qui le prouve sur le matériel cible. |
| `motion-audit-plan` | Audite le mouvement de l'interface à travers un projet UEFN et écrit des plans de correction priorisés et autonomes, sans toucher aux fichiers source. |
| `ui-stress-test` | Injecte des données réalistes du pire cas dans un écran UEFN, expose un interrupteur demo/worst réservé au développement, et signale ce qui casse avant de corriger. |
| `motion-vocabulary` | Transforme une description vague d'un effet de mouvement en terme précis, en alternatives proches et en surface d'implémentation UEFN probable. |
| `verse-ui-kit` | Comment construire et câbler des écrans avec le Verse UI Kit gratuit d'Epic : focus, manette, Back, événements de clic partagés, et que faire quand Epic met à jour son guide. Encore un brouillon. |
| `console-ui` | Comment construire ou modifier une page de la console à partir des couleurs et des éléments partagés du kit, pour que chaque page ait le même aspect et le même rythme. `Claude/hooks/ui_lint.py` le vérifie. |
| `dream-illustration` | Le style d'illustration dessiné à la main du README, du manifeste et de la philosophie, avec le script qui les dessine, pour que les nouvelles images correspondent aux anciennes. |
| `project-scoring` | Comment la page Score de la console mesure le projet par rapport à son plan : ce que compte chaque critère, comment les tâches sont liées aux critères, et comment un nouveau critère est proposé et approuvé. |
| `fab-product` | Prépare un produit Fab : vérifie le paquet selon les règles d'Epic, crée les textes Documentation et FabListing à partir du code, et écrit un zip propre. |
| `economy-sim` | Planifie une économie de tycoon ou d'arène avec des chiffres : combien de temps prend chaque étape, quel générateur ne vaut jamais son achat. Pure arithmétique, aucun éditeur nécessaire. |
| `genre` | Vos skills de genre, remplies à partir de vos vraies cartes. Voir [Skills et leçons](ch:skills-and-lessons). |
| `uefn-disciplines` | Un index : vous nommez un concept (retour, mise en page, caméra, ennemis, vagues, boutique, quêtes) ou un genre, et il indique quelle skill ou recette lire. |
| `game-feel-uefn` | Retour en couches avec le son, les effets et le texte à l'écran, en proportion de l'importance de chaque événement. |
| `uefn-pcg` | Disperse accessoires, arbres et rochers sur une zone avec un graphe PCG construit via le MCP : l'ordre, le piège du placement, ce qu'il faut demander au propriétaire. |
| `uefn-profiling` | Mesure la performance via le MCP : métriques et points chauds du Spatial Profiler, traces Insights et instantanés mémoire, et ce qu'il faut signaler. |
| `uefn-asset-budget` | Le contrôle d'entrée pour un accessoire généré ou importé : fourchette de triangles, un seul matériau, collision simple, taille de texture, échelle en centimètres, un test dans l'éditeur et un enregistrement. |
| `uefn-quests` | Quêtes personnalisées avec l'API Verse Progression que UEFN 43.00 permet de publier : pièces, méthodes de travail, erreurs de compilation et leurs corrections, un exemple minimal. |
| `uefn-version-upgrade` | La routine pour chaque nouvelle version d'UEFN (environ toutes les 15 jours) : comparer l'API Verse et les outils, mettre à jour les quelques endroits du kit qui contiennent des informations de version, et contrôler un projet avant une publication. Notes par version, 43.00 en premier. |
| `uefn-epic-skills` | Quand lire les skills d'éditeur propres à Epic, servies par le MCP (PCG, Sequencer, MetaSound, éclairage, médias générés), et quelle skill l'emporte quand celles d'Epic et du kit s'appliquent toutes deux. |
| `level-design-uefn` | Blockout d'abord, tailles mesurées avec le vrai personnage, un rythme de tension et de repos, des portes qui enseignent avant de tester, pas d'impasses. |
| `camera-audio-uefn` | Quand changer la caméra et comment la rendre, et un mixage audio qui reste lisible. |
| `game-ai-uefn` | Rôles, nombres et pression pour les ennemis et les créatures, et comment garder la carte rapide. |

## Limiter la consommation de jetons

| Skill | Ce qu'il vous apporte |
|---|---|
| `token-aware-coding` | Habitudes pour tout agent : recherche ciblée au lieu de lire un fichier entier, mentions précises des fichiers, pas de relecture de ce qui est déjà dans le contexte. |
| `docs-librarian` | Règle en une passe pour les modifications de documents : classer ce qui a changé, mettre à jour chaque fichier touché (console, manuel, CHANGELOG, textes de version), reconstruire et contrôler une fois, puis rendre compte en cinq lignes. |
| `second-brain-query` | Règles pour interroger le second cerveau de façon étroite, pour qu'une réponse reste courte, et ses contrôles gratuits (`status`, `done`, `quotes`, `links`, `hot`) qui ne coûtent aucun jeton. |
| `discover-retention` | Les faits sur les signaux qu'utilise Discover (taux de rebond, QPTR et d'autres) plus un journal des idées de rétention essayées et de ce qui s'est passé. |

## Faire grandir la carte

Ces huit skills concernent ce qui se passe une fois la carte créée : être trouvée, cliquée, jouée plus longtemps et revisitée. Vous n'avez pas besoin de connaître leurs noms. Parlez à **growth-manager** en mots simples (*help me plan the launch*, *why is my CTR low*, *write a thumbnail for this map*) : il choisit une skill ou en enchaîne plusieurs dans un ordre raisonnable. Vous pouvez aussi nommer une skill vous-même : *use the fortnite-thumbnail-pro skill for this*.

| Skill | Quand elle sert |
|---|---|
| `fortnite-analytics-coach` | Vous collez les chiffres du Creator Portal (CTR, temps de jeu, rétention du jour 1 et du jour 7, CCU) ou demandez une lecture de performance. Elle renvoie un plan priorisé. |
| `fortnite-competitor-analyzer` | Vous demandez ce qui marche dans votre genre. Elle étudie les meilleures cartes des classements publics et trouve où vous pouvez vous démarquer. |
| `fortnite-marketing-launch` | Vous êtes sur le point de lancer, ou voulez relancer une carte en ligne. Un plan avant lancement, lancement et après lancement, avec un calendrier de contenus. |
| `fortnite-retention-gamedesign` | Les joueurs partent trop tôt. Corrections au niveau du design pour l'accueil, la boucle principale, la progression et le rythme. |
| `fortnite-social-trailer` | Scripts de bande-annonce, accroches de vidéos courtes et légendes construites autour d'une première seconde forte. |
| `fortnite-thumbnail-pro` | Concepts de miniatures et prompts de génération qui respectent les règles d'Epic (1920x1080, pas de racolage). |
| `fortnite-title-description` | Tout le paquet de publication : titre, description, genre, quatre tags et trois lignes de mode d'emploi, avec les nombres de caractères contrôlés, plus un texte de blog communautaire. |
| `fortnite-update-writer` | Notes de correctif, versions courtes pour Discord et annonces qui donnent envie aux joueurs de revenir. |
| `fortnite-growth-lessons` | Le registre commun de ce qui a vraiment marché ou échoué dans le travail de croissance. À lire avant les huit ci-dessus, et complété quand un résultat réel est connu. |

> **Note** `growth-manager` ne touche ni à Verse ni aux appareils, et n'écrit jamais `STATUS.md`, `ROADMAP.md` ou `BUGS.md`.

## Skills MCP d'UEFN

Quatorze skills construites à partir des 388 outils du MCP d'Epic, testées dans un projet de laboratoire. Le détail par domaine, les recettes (chacune avec un statut `verified` ou `unverified`) et le rapport de couverture se trouvent dans les références de `mcp-tool-contracts`.

| Skill | Ce qu'il vous apporte |
|---|---|
| `uefn-mcp-lab-guard` | Comment un agent essaie les outils MCP en toute sécurité dans le projet de laboratoire : forme de chemin GUID, ce que la garde refuse et pourquoi, ne jamais contourner un refus. |
| `uefn-validation-failure-diagnosis` | Que faire quand `StartSession` échoue avec `Validation failed` (par exemple un acteur TargetPoint égaré) et comment lire le journal de validation. |
| `uefn-create-use-remove-one-script` | Créer, utiliser et retirer un objet de test en UN seul appel de script, pour qu'un échec ne laisse jamais de déchets dans le niveau. |
| `uefn-mcp-heavy-calls` | Limites de coût pour les lectures et écritures MCP lourdes : quels appels sont lents ou volumineux, et comment les regrouper ou les filtrer. Les deux pires sont aussi refusés par un hook. |
| `uefn-ui-widgets` | Widget Blueprints via le MCP : arbre de widgets, texte, champs Verse, liaisons MVVM, animations. |
| `uefn-assets-data` | Créer, trouver, copier, déplacer et supprimer des assets et des tables de données via le MCP. |
| `uefn-editor-logs` | Lire seulement les NOUVELLES lignes du journal de l'éditeur après une action ; filtres du journal et limites du journal client. |
| `uefn-level-devices` | Placer et modifier des acteurs et des appareils, tags, dossiers, liaisons d'événements, entités et propriétés d'appareils. |
| `uefn-editor-dispatch` | Une porte contrôlée pour les écritures dans l'éditeur : vérifier l'île, nommer la ressource touchée, sérialiser les conflits, relire. |
| `uefn-plan-verify` | De petites feuilles de tâche avec un contrôle Done.when écrit, puis Diagnose, Fix, Verify avec une preuve indépendante. |
| `uefn-private-publish` | Envoyer un build privé de l'île, garder le code d'accès, et le vérifier sur un client avant de dire qu'il est publiable. |
| `uefn-safe-verification` | Vérifier un build ou un script dans un état jetable ; relire le résultat et ne laisser aucune trace dans le projet du propriétaire. |
| `uefn-agent-discipline` | Règles d'efficacité et de preuve : regrouper les lectures, chercher une fois, garder sa voie, utiliser d'abord les outils cartographiés, prouver le résultat. |
| `uefn-verse-build` | Lire, écrire, construire et corriger du Verse via le MCP : l'écriture, BuildAll, la lecture des erreurs, la boucle de correction. |
| `uefn-session-regression` | Test de fumée en play-in-editor : StartSession, disponibilité de StartGame, verdict du journal, StopGame, StopSession. |
| `uefn-scripting-batch` | Lancer cinq appels MCP ou plus dans un seul script côté serveur, et les pièges (pas de retour arrière, garde aveugle dans les scripts). |
| `uefn-materials` | Matériaux et instances de matériaux : créer, paramètres, parent, drapeaux d'usage. |
| `uefn-vfx-niagara` | Systèmes et émetteurs Niagara : créer, ajouter et régler des modules, lire et restaurer. |
| `uefn-physics-mesh` | Maillages statiques et squelettiques, assets de physique et textures via le MCP, avec les outils connus pour être refusés ou sujets aux plantages. |
| `scenegraph` | Entités Scene Graph, composants et Entity Prefabs depuis Verse : créer, interroger, accorder l'inventaire, caméras et relecture sous autorité serveur. |
| `virtualpointer` | Entrée de pointeur multiplateforme : TouchMapping, PointerSelect/PointerZoom, gestes de tap et de glissement, désprojection d'écran et traces dans le monde. |
| `localization` | Localisation du projet, export PO, traduction automatique et manuelle contrôlée, assets L10N et textes Verse ou UMG localisables. |
| `animation` | Importer, rétargeter, cuire et jouer une animation squelettique : Mixamo/FBX, IK Rig, AnimSequence, appareil Animated Mesh et contrôleur d'animation du joueur. |
| `playtester` | Courts playtests observés avec des scripts d'étapes, des preuves par étape et des testeurs simultanés pour juger ce que voient et font réellement les joueurs. |
| `asset-authoring` | Parcours intégré de création 3D : modéliser, sculpter, UV, PBR, rigger et contrôler un asset, puis le vérifier par rapport au budget UEFN et l'exporter. |
| `blender` | Blender via le MCP : inspecter la scène, lancer des modifications bpy, nettoyer les UV, matériaux et collisions, exporter avec des axes et une échelle explicites pour UEFN. |
| `asset-optimization` | Contrôle de budget avant import : triangles, un seul matériau, collision simple, taille de texture, échelle en centimètres, LODs et verdict de l'éditeur. |
| `unreal-export` | Export Blender vers UEFN : nommage des collisions UCX, transformations appliquées, sockets et os stables, LODs, emplacements de matériaux et contrôles après import. |
| `islandsettings` | Configuration du noyau de session : MaxPlayers, classe de départ, équipes et règles d'apparition, avec un Player Spawn Pad par emplacement et un contrôle de lobby complet. |
| `metahuman` | Pipeline MetaHuman pour UEFN : Creator, Mesh to MetaHuman, UEFN Export, câblage du NPC Spawner, animation du visage et du corps, et budget de la coiffure. |
| `tester` | Tests UEFN reproductibles : simulation du graphe d'appareils, assertions du harnais Verse et sondes de session avec nettoyage et verdicts enregistrés. |
| `game-design-review` | Tri de design transversal : transforme un retour plat, lent ou injuste en trois corrections priorisées avec les skills responsables et des preuves. |
| `balance-check` | Trouve les options trop fortes, les progressions cassées et les stratégies dominantes, puis renvoie des corrections à un seul réglage avec des contrôles reproductibles. |
| `art-bible` | Contrat visuel d'une page pour une île : lecture du gameplay, langage des formes, palette, surfaces, ton de l'interface et critères d'acceptation. |
| `asset-audit` | Inventaire des assets de tout le projet : dérive de nommage, doublons, orphelins, références manquantes et plan de nettoyage classé et relisible. |
| `content-audit` | Tableau des écarts entre la conception et l'île : fonctions promises et livrées, partielles, provisoires ou non documentées, classées par impact sur le joueur. |
| `playtest-report` | Preuves structurées d'un playtest : résultat par étape, gravité, système, une correction et une étape de preuve pour la prochaine exécution. |
| `soak-test` | Protocole de session longue UEFN pour les fuites, la baisse d'images, les bugs d'apparitions répétées, les joueurs tardifs et la fatigue de boucle. |
| `security-audit` | Revue des chemins d'abus pour les récompenses, les inventaires et l'état caché : confiance côté client, déclencheurs répétés, autorité et corrections de validation. |
| `vertical-slice` | Plus petite île jouable complète : une boucle, une zone, une rencontre, une récompense et un verdict clair avancer / corriger / arrêter. |
| `review-all-gdds` | Matrice des conflits entre documents : règles opposées, stratégies dominantes, manques de dépendances et dérive des piliers, avec les décisions du propriétaire. |
| `prototype` | Test le moins cher et jetable d'une hypothèse de design, avec un signal écrit à l'avance et un verdict PROCEED / PIVOT / KILL. |
| `uefn-editor-automation` | Carte sûre des automatisations Python installées pour l'éditeur : modifications en masse, santé du niveau, arènes, pont Verse et particularités, avec le MCP officiel d'abord. |

## Revue de design, tests, art et mouvement

| Skill | Ce qu'il vous apporte |
|---|---|
| `art-bible` | Définit les règles visuelles d'une île UEFN ou Fortnite avant la production d'assets : silhouette, palette, langage des formes, traitement des surfaces, ton de l'interface et critères d'acceptation. |
| `asset-audit` | Audite l'inventaire des assets d'un projet UEFN pour la dérive de nommage, les contenus en double ou orphelins, les références manquantes, les mauvais dossiers et les dépendances cassées. |
| `asset-authoring` | Crée et livre des assets 3D avec un moteur de création intégré basé sur Blender : surface dure, sculpture, retopo, UV, PBR, rig, animation, contrôle qualité et export vers UEFN, UE, Unity, Godot, Roblox ou impression. |
| `asset-optimization` | Contrôle un accessoire ou un matériau par rapport au budget UEFN avant import : fourchette de triangles, un seul matériau, collision simple, taille de texture, échelle en centimètres, LOD et test dans l'éditeur. |
| `balance-check` | Trouve les défauts d'équilibrage dans un jeu UEFN ou Fortnite — options trop fortes ou inutiles, progressions cassées, stratégies dominantes et récompenses injustes — et renvoie une courte liste classée de corrections avec un contrôle reproductible. |
| `blender` | Pilote Blender via le MCP pour les assets UEFN : inspecter la scène, lancer des opérations bpy, importer et exporter FBX ou glTF, définir matériaux, UV et collisions, et orienter les nombreuses sous-skills artistiques qui dépendent d'une scène Blender propre. |
| `content-audit` | Compare ce qu'un document de conception promet avec ce qu'un projet UEFN contient réellement, en trouvant les modes, niveaux, personnages, objets ou mécaniques annoncés qui manquent ou ne sont construits qu'en partie. |
| `game-design-review` | Mène une revue de design transversale d'une idée de jeu UEFN ou Fortnite, d'un prototype ou d'un document de conception, et transforme un retour vague comme plat, lent ou injuste en une liste courte et priorisée de corrections. |
| `islandsettings` | Règle le noyau de session de l'île UEFN : MaxPlayers, classe de départ, équipes et règles d'apparition, avec l'association stricte d'un Player Spawn Pad par emplacement de joueur. |
| `localization` | Localise les îles UEFN : réglages du projet, fichiers PO d'export de localisation, traduction automatique et manuelle, dossiers d'assets L10N, et texte Verse ou UMG réellement traduisible. |
| `metahuman` | Crée et assemble des personnages MetaHuman pour UEFN : MetaHuman Creator, Mesh to MetaHuman, UEFN Export, câblage du NPC Spawner, animation du visage et du corps, et performance de la coiffure. |
| `motion-audit-plan` | Audite tout le mouvement d'interface d'un projet UEFN et écrit des plans de correction priorisés et autonomes, sans modifier les fichiers source. |
| `motion-performance` | Diagnostique le mouvement d'interface UEFN saccadé ou qui fait chuter les images, et renvoie la cause nommée, une correction bornée et la mesure qui la prouve. |
| `motion-review` | Relit le mouvement d'interface existant des projets UEFN et renvoie des constats classés, des corrections concrètes et un verdict clair. |
| `motion-vocabulary` | Transforme une description vague d'un effet de mouvement en terme précis et alternatives proches, puis le relie à une surface d'implémentation UEFN. |
| `playtest-report` | Transforme des notes brutes, des enregistrements ou des observations de playtest en un rapport UEFN structuré avec preuves par étape, gravité, principe concerné, correction concrète et étape de preuve pour la prochaine exécution. |
| `playtester` | Mène de vrais playtests observables avec un ou plusieurs testeurs : un script d'étapes court, une action environ toutes les secondes, et les réactions enregistrées des builds Fortnite, UEFN, UE ou Godot. |
| `prototype` | Teste une idée de jeu avec la maquette jetable la moins chère qui peut répondre à une seule question de design, puis renvoie un verdict explicite PROCEED, PIVOT ou KILL. |
| `review-all-gdds` | Contrôle croisé de plusieurs documents de conception UEFN : contradictions, règles en conflit, stratégies dominantes, manques de dépendances et dérive par rapport aux piliers de l'île. |
| `scenegraph` | Crée et câble des entités, composants et Entity Prefabs Scene Graph UEFN depuis Verse, avec relecture et contrôles d'autorité. |
| `security-audit` | Revoit une île UEFN pour la triche, la confiance côté client, les chemins d'exploitation, la manipulation des sauvegardes ou des scores et les fuites d'information entre joueurs, avec des corrections d'autorité serveur. |
| `soak-test` | Lance une session UEFN plus longue pour trouver les pannes qu'un test de fumée court manque : croissance de la mémoire, baisse des images, bugs d'apparitions répétées, fatigue dans la boucle et cas limites en fin de session. |
| `tester` | Lance la suite de tests UEFN : simulation du graphe d'appareils, assertions du harnais Verse et sondes de session qui vérifient appareils et logique sans playtest manuel. |
| `uefn-editor-automation` | Relie un paquet d'automatisation Python installé pour UEFN à des tâches sûres de création de jeu — santé du niveau, arènes procédurales, organisation des assets, pont Verse et particularités documentées de l'éditeur — tout en gardant le MCP officiel d'Epic en premier. |
| `ui-motion-decisions` | Décide si un moment d'interface en jeu doit s'animer du tout, puis fixe son but, sa fréquence, ses propriétés, sa courbe et sa durée pour les écrans UEFN. |
| `ui-stress-test` | Soumet les écrans d'interface UEFN à des tests de charge avec des données réalistes du pire cas, et signale chaque casse avant de corriger quoi que ce soit. |
| `unreal-export` | Exporte les assets Blender vers Unreal et UEFN avec les détails de compatibilité qui comptent : nommage des collisions UCX, LODs, sockets, maillages squelettiques, emplacements de matériaux et un contrôle après import. |
| `vertical-slice` | Construit la plus petite tranche jouable complète d'une île UEFN — boucle principale, une zone, une rencontre, interface minimale et une récompense — pour que l'équipe juge le vrai jeu avant d'étendre le contenu. |
| `virtualpointer` | Ajoute une entrée de pointeur multiplateforme à UEFN avec Verse Enhanced Input : TouchMapping, PointerSelect, PointerZoom, gestes de glissement et de tap, désprojection d'écran et traces dans le monde. |

## Où elles vivent

Les skills au niveau utilisateur sont installées dans `~/.claude/skills/<name>/`. Le kit ne supprime pas les skills que vous avez ajoutées vous-même. Un projet peut remplacer n'importe quel agent en plaçant un agent du même nom dans son propre dossier `.claude/agents/` ; la version du projet l'emporte, là seulement.
