<!-- i18n: lang=fr source=docs/manual/daily-work.md reviewed=no srcsha=bb9195e5483f -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique, corrections bienvenues. Texte source en anglais (version 1.124.139).</em></p>

# Une journée de travail

Comment parler à l'équipe, comment une tâche passe de l'idée à la réalisation, et ce qui s'exécute seul après un playtest.

## Appeler un agent

Dans une session ouverte dans le dossier `Content/` du projet, vous pouvez :

- demander en langage clair : *use the coder agent to implement the respawn checkpoint* ;
- nommer l'agent pour être certain que c'est lui qui répond : `@"coder (agent)" implement the respawn checkpoint` ;
- ou simplement décrire la tâche et laisser Claude choisir l'agent à partir de la description de chaque agent.

## Démarrer un nouveau jeu : à partir de l'idée

Vous voulez voir tout le cheminement d'abord ? Exécutez `/demo` (avec vous) ou `/demo --auto` (sans questions) dans un nouveau projet de test vide (jamais dans votre map réelle) : cela construit un exemple complet, Chicken Roundup, et le chronomètre. Les détails sont dans *From an idea to a playable game*.

Un nouveau jeu commence par une idée, la vôtre ou celle de Claude. Vous n'avez pas besoin de document de conception : quelques phrases suffisent.

1. **Créez un nouveau projet UEFN vide.** Ouvrez une session depuis son dossier `Content`. Le kit demande s'il s'agit d'une map ou d'un produit Fab ; répondez **map**, donnez votre accord, et attendez que la configuration se termine.
2. **Donnez l'idée à Claude.** Il y a deux manières de faire, et vous pouvez les combiner.
   - *Vous avez une idée.* Exprimez-la en termes simples : ce que fait le joueur, où, et pourquoi c'est amusant. Par exemple : "a 4-player race through a collapsing temple, last one standing wins, rounds of three minutes".
   - *Vous n'en avez pas encore.* Demandez-en quelques-unes : "give me 5 game ideas for UEFN that two people can finish in 4 days", et ajoutez ce qui vous tient à cœur (un genre, un thème, en solo ou en équipe, mobile ou non). Claude utilise les compétences de genre et ce que le kit sait sur la rétention et sur ce que UEFN peut réellement faire. Ne prenez pas la première réponse : demandez des variantes, une version plus petite, ou un mélange de deux idées.
3. **Exécutez `/spec`.** Cela part de votre idée (ou en propose trois), demande le minimum (idée, joueurs, durée de manche, thème, jours restants), et vous donne le genre à confirmer : le genre est votre décision, et lors d'une jam, il est proposé à partir du thème. Il note ensuite trois variantes sur 100 avec le concept card (sept critères de qualité, plus la faisabilité avec UEFN et l'adéquation avec votre temps). En dessous de 60, il indique comment augmenter le score ; vous pouvez continuer si vous le souhaitez, c'est votre choix.
4. **Écrivez la boucle et approuvez la spec.** Avec le gagnant, `/spec` écrit la boucle jouable en cinq lignes (action, règle, récompense, fin, pourquoi rejouer), puis `Claude/docs/GAME-SPEC.md` : un premier récit qui constitue la boucle entière, trois à cinq critères de succès mesurables, tous les choix faits pour vous (hypothèses), ce qui est supprimé, et un tableau des risques techniques (ce que l'API ne peut pas faire, les étapes que vous devez faire manuellement comme les références `@editable`, les assets, la performance). `python Claude/hooks/spec_check.py` est la liste de vérification de la spec : elle doit indiquer *Spec is ready*. Vous approuvez une fois, spec et score ensemble. Une nouvelle mécanique plus tard est un nouveau récit, et un changement sur une spec approuvée vous sollicitera à nouveau.
5. **Exécutez `/game-plan`.** Uniquement avec une spec approuvée. Il écrit `CONSTITUTION.md` (les règles qui ne changent jamais : noms, budget, ce qui est interdit, quels petits bugs le kit peut corriger seul) et `PLAN.md` : une section par récit avec les appareils (une recette éprouvée, une compétence documentée, ou quelque chose à essayer d'abord dans un projet de test), les assets qui existent réellement, les étapes que vous seul pouvez faire, et l'ordre de construction en deux passes. Vous approuvez une fois.
6. **Exécutez `/task-list`.** Il fragmente le plan en tâches dans `ROADMAP.md`, chacune avec un test que vous pouvez faire en jeu, le récit auquel elle appartient, ce qu'elle attend, et ce qui peut s'exécuter en parallèle. Les trois premières tâches réduisent les parties les plus risquées. `/consistency` est la vérification en lecture seule de la spec, du plan et des tâches à tout moment ; une tâche ou un plan qui va à l'encontre de la constitution est une anomalie CRITIQUE et n'est jamais débattue.
7. **Exécutez `/environment` avant de construire.** Il lit le plan et vous indique, sans rien changer, quels assets doivent encore être importés ou créés, quelles étapes manuelles vous incombent, et ce que vous seul pouvez faire (Beta Access, Python scripting, le jeu d'outils MCP). Les corrections sûres sont effectuées immédiatement ; la fermeture ou la réouverture d'UEFN est demandée en premier, et un point de contrôle Lore est enregistré avant le premier playtest.
8. **Construisez la première version jouable, puis testez.** Demandez au coder la première tâche du plan, et laissez les vérifications s'exécuter (`/verse-check`). `/environment --playtest` écrit `PLAYTEST.md` à partir de la spec : pour chaque récit ce que vous attendez et ce que vous observez, pour chaque critère de succès une case. Une ligne échouée devient une tâche de régression ; les bugs mineurs suivent le bloc Self-healing de la constitution. Ensuite, le déroulement normal ci-dessous prend le relais.

Si vous changez d'avis, dites-le dans le chat et demandez au planner de mettre à jour `ROADMAP.md` : le plan vous suit, pas l'inverse.

## La première session sur un projet

Demandez **project-bootstrap**. Avec du code déjà présent, il écrit, en quelques minutes, une carte du projet (`SPEC.md`), une liste de bugs avec un ordre de correction (`BUGS.md`) et des idées de rétention (`RETENTION-NOTES.md`). Avec un projet vide, il vous pose des questions et écrit les réponses dans `ROADMAP.md` et `STATUS.md`. Il n'invente jamais ce que vous n'avez pas dit. Utilisez-le une fois ; les sessions ultérieures utilisent le déroulement normal ci-dessous.

## Le déroulement normal

1. Ouvrez le projet dans UEFN, puis démarrez `claude` dans son dossier `Content/`.
2. Demandez au **coder** ce dont vous avez besoin.
3. Laissez **qa-regression** vérifier les journaux, ou laissez-le s'exécuter seul après un playtest.
4. Avant de fermer, demandez à **planner-docs** de mettre à jour `STATUS.md`.
5. La prochaine fois, dites *read the project status* et Claude saura où vous vous êtes arrêté.

## Planifiez d'abord : ROADMAP et STATUS

Toute l'équipe suit un seul ordre : **requête, tâche ouverte, code, revue, tâche fermée.** Personne n'écrit de code avant qu'une tâche n'existe.

Le tableau `Tasks` dans `ROADMAP.md` est la source unique de vérité.

| ID | Feature | Status | Acceptance criteria | Priority |
|---|---|---|---|---|
| T-014 | Double saut | Done | Le joueur peut sauter une seconde fois en l'air, une fois par chute | MVP |
| T-015 | Rétrécissement de la tempête, phase 2 | In progress | Le rayon de la tempête est à 50 % à la 3e minute | MVP |
| T-016 | Interface du classement | To do | Les 5 meilleurs joueurs sont affichés à la fin de la manche | Later |

Seul **planner-docs** ajoute une ligne, l'édite ou la marque **Done**, et seulement après que le coder a obtenu deux verdicts PASS. Le coder peut déplacer une ligne entre To do, In progress et Blocked, rien de plus.

Une requête de fonctionnalité, étape par étape :

1. Vous dites *add a double jump*. Aucune tâche ne correspond encore.
2. Le coder s'arrête et demande une ligne de critères d'acceptation au lieu de deviner.
3. Le planner ouvre la tâche T-014.
4. Le coder la marque In progress et demande à **intent-gate** si les critères sont assez concrets. Sinon, la question vous revient, pas à la supposition du coder.
5. Le coder écrit le code et le compile.
6. **intent-reviewer** vérifie que le résultat correspond aux critères, puis **compliance-reviewer** vérifie les règles mécaniques du kit. L'un ou l'autre peut renvoyer le travail.
7. Le planner marque la tâche Done et met à jour `STATUS.md`. Avant une release, **release-gate** vérifie que chaque tâche MVP est Done.

> **Note** `growth-manager`, `second-brain-librarian` et les petits correctifs qui vivent dans `BUGS.md` n'ont pas besoin de tâche. La règle 13 dans `~/.claude/CLAUDE.md` trace la ligne exacte.

## Les règles de base

Quelques règles vivent dans `~/.claude/CLAUDE.md` et s'appliquent à chaque projet sans être répétées dans chacun :

- **Naming :** nouveau contenu dans les dossiers `custom_*`, dossiers Outliner nommés selon les zones de la map, appareils nommés `<DeviceType>_<Function>`.
- **One logger :** un seul motif `DebugLoggingEnabled`. Quand les logs ne suffisent pas, la première action est d'ajouter du logging, pas de deviner.
- **Always multiplayer :** le coder et l'agent QA raisonnent sur l'autorité et plusieurs joueurs, pas seulement sur la prévisualisation solo.
- **Performance :** le bootstrap signale le travail par tick, les boucles non bornées et les appels d'API obsolètes ; le QA signale les chutes d'images lors du playtest.
- **State machines** pour la logique basée sur les phases.
- **Un commentaire d'en-tête** dans chaque fichier Verse avec une description à jour en anglais, la date réelle et la version. Il ne contient pas d'historique de modification : chaque changement est écrit sur une ligne dans `Claude/logs/verse-changes.jsonl` (ce qui a changé, pourquoi, le résultat), à côté de `verse-errors.jsonl`. Lors de la première session après la mise à jour, le kit déplace les anciennes lignes d'historique des en-têtes existants vers `Claude/docs/archive/` ; le code n'est jamais touché.
- **Un support DemoDisplay** pour chaque appareil Verse personnalisé, avec ses appareils placés dessus. Les appareils dont la position est importante pour le gameplay restent là où ils sont.
- **Un fichier qui ne peut être supprimé est parqué, pas forcé :** lorsqu'un fichier doit disparaître (remplacé lors d'une mise à jour, obsolète, reste de test) et que l'équipe n'est pas autorisée à le supprimer, il est déplacé dans un dossier `_to_delete` à la racine du projet, dans un sous-dossier daté, et vous en êtes informé. Vous videz ce dossier quand vous êtes sûr. Il en va de même pour le kit lorsqu'il se met à jour.
- **Supportez les appareils en dehors de la zone de jeu,** groupés sur leur support, afin que les joueurs ne les voient ou ne les atteignent jamais.
## Après chaque playtest

Claude Code possède des hooks : des commandes qui s'exécutent lorsqu'un événement se produit. Le kit en utilise un qui se déclenche après la fin d'un playtest. Le serveur MCP expose un seul outil générique, le hook ne peut donc pas distinguer un arrêt d'un autre appel par son nom. Un petit script lit l'appel et n'agit que lorsqu'il s'agit réellement d'un arrêt de jeu. Ensuite, de lui-même :

1. **qa-regression** lit les logs et ajoute tout problème dans `BUGS.md`, sous "Newly reported" ;
2. **planner-docs** met à jour `STATUS.md` et trie les nouveaux bugs ;
3. tout est également écrit dans `Claude/logs/`.

Tout autre appel MCP se termine immédiatement et ne coûte rien.

> **Astuce** Une fois par projet, lancez un playtest et vérifiez qu'un log apparaît dans `Claude/logs/` uniquement lorsque vous l'**arrêtez**. Durant les premières semaines, lisez `BUGS.md` et les logs de temps en temps, afin de pouvoir corriger un rapport erroné.

## Longues sessions et passation

Une longue session ralentit et devient coûteuse car la conversation se remplit. Trois habitudes permettent de la maintenir saine :

- **`/handoff`** écrit une courte note, `Claude/docs/HANDOFF.md` (objectif, ce qui est fait et vérifié, fichiers modifiés, ce qui a échoué, prochaines étapes). Ensuite, exécutez `/clear` (ou changez de modèle avec `/model`) et commencez la nouvelle session par "read Claude/docs/HANDOFF.md and continue". La nouvelle session lit une page, pas l'intégralité de l'ancienne conversation.
- **`/compact` avec des instructions**, par exemple `/compact keep the plan, the failing builds and the files we changed; drop the exploration`. Sans instructions, le résumé conserve tout ce qu'il devine être important.
- **`/rewind`** (ou appuyez deux fois sur Échap) revient à un point antérieur, dans le code, la conversation ou les deux. Cela n'annule que les modifications effectuées par Claude avec ses propres outils de fichiers : les changements effectués via des commandes shell, par des agents assistants, ou par vous en dehors de Claude Code ne sont pas annulés. Les points de restauration de votre projet (`/restore-point`) et Git couvrent cela.

Si vous laissez une session ouverte toute la nuit avec UEFN, Claude Code peut attendre que les erreurs "overloaded" disparaissent au lieu de s'arrêter. Définissez `CLAUDE_CODE_RETRY_WATCHDOG=1` (nécessite une version récente de Claude Code, 2.1.186 ou ultérieure) et, pour plafonner l'attente, `CLAUDE_CODE_RETRY_WATCHDOG_MAX_WAIT_MS=1800000` (30 minutes ; 2.1.295 ou ultérieure). L'ordinateur et UEFN doivent rester éveillés et ouverts, et une erreur concernant une limite de dépense arrêtera toujours l'exécution.

## Changements risqués : les tests de "terminé" passent avant le code

Pour un changement qui peut casser quelque chose, demandez les tests de "terminé" avant le code : ils sont écrits dans `tests/acceptance/`, exécutés une fois et montrés en échec, et seulement alors le travail commence. L'exécuteur ne peut pas les modifier par la suite (une règle de refus), donc il ne peut pas faire passer le changement en modifiant ce que "passer" signifie. Un test erroné est modifié par le planificateur, pas par celui qui effectue le travail.

Pour vérifier le résultat en exécutant réellement le kit, utilisez le skill `verify` : un clone frais, une installation dans un dossier temporaire, la console démarrée, chaque page chargée et deux cas qui doivent échouer.

## Un paquet est terminé uniquement lorsque son fichier est dans `relay/done`

Les exécuteurs sur des modèles gratuits peuvent oublier ce qu'ils ont fait. Le kit donne à chaque exécuteur les quatre mêmes lignes : écrire le paquet, l'objectif et les étapes restantes en haut du log de nuit ; cocher le commit, le résultat dans `relay/outbox`, déplacer vers `relay/done`, ligne Done du ROADMAP.md, dans cet ordre ; écrire `STOPPED AT <step>` avant de s'arrêter ; au démarrage, lire d'abord les 20 dernières lignes du log de nuit et `relay/running`. Le watchdog sauvegarde cela : un paquet en cours qui a déjà son résultat et un commit est fermé, pas redémarré ; avec un résultat mais sans commit, il est conservé et loggé jusqu'à ce que vous ou Cod interveniez.

## Rechercher un mécanisme avant de le construire

Avant que le codeur n'écrive un mécanisme, `/mechanic find WORDS` et `/mechanic show ID` affichent sa carte : ce dont il a besoin, les plages de paramètres habituelles, les cas limites, les bugs rencontrés, les notes d'équilibrage et d'accessibilité, et la ligne sur la façon dont UEFN le gère (un appareil, Verse, ou aucun moyen direct ; chaque ligne indique s'il a été vérifié dans l'éditeur). `/mechanic check ID ID ...` prend l'ensemble que vous avez choisi et liste ce que vous avez oublié (un mécanisme qui en nécessite un autre), ce qui entre en conflit, les systèmes que vous construisez une fois pour plusieurs mécanismes, un coût approximatif et la première tranche à construire. Le catalogue contient 223 mécanismes provenant d'un jeu de données ouvert (domaine public) et une colonne UEFN qui s'enrichit au fur et à mesure que les appareils sont vérifiés.

## Quand Epic publie un nouvel UEFN

Environ tous les 15 jours. Le skill `uefn-version-upgrade` est la routine : enregistrez les digests Verse avant la mise à jour, comparez-les après (`digest_diff.py`), lisez ce que les outils ont appris par eux-mêmes (Knowledge, *Editor tools* : outils nouveaux, renommés, reformulés et supprimés, également issus des mises à jour silencieuses), ne conservez des notes de version que ce qui touche au kit, et écrivez un court fichier par version. Un projet réalisé sur une version antérieure est construit en premier, et la première erreur est lue, pas la dernière.

## Commandes qui s'exécutent sans demander

Les nouveaux projets sont livrés avec une courte liste de commandes pré-approuvées dans `.claude/settings.json` : les vérifications en lecture seule du kit (`verse_check`, `verse_map`, `text_scan`, `agent_cost`, et `ui_kit_check` avec `--check` ou `--diff`, exécutées avec `py -3`, `python` ou `python3`) et les commandes Git en lecture seule `git status`, `git diff` et `git log`. Tout ce qui écrit, supprime ou publie vous demande toujours confirmation. Les projets créés avant la version 1.105.0 conservent leurs propres paramètres intacts : pour obtenir la même commodité, copiez la liste `allow` du fichier `project-template/.claude/settings.json` du kit dans le fichier de votre projet, ou ajoutez les règles une par une avec `/permissions`.

## Plusieurs projets à la fois

Le `STATUS.md` de chaque projet a le même format, donc un court script peut scanner tous vos dossiers de projet et construire un tableau avec la dernière mise à jour, l'étape suivante et les problèmes en cours. Le kit ne le fournit pas car cela dépend de la façon dont vous organisez votre disque.
