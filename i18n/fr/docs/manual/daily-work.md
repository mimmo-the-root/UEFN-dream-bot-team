<!-- i18n: lang=fr source=docs/manual/daily-work.md reviewed=no srcsha=bb9195e5483f -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../docs/manual/daily-work.md">docs/manual/daily-work.md</a>.</em></p>

# Une journée de travail

Comment parler à l'équipe, comment une tâche passe de l'idée à terminée, et ce qui tourne tout seul après un playtest.

## Appeler un agent

Dans une session ouverte dans le dossier `Content/` du projet, vous pouvez :

- demander en mots simples : *use the coder agent to implement the respawn checkpoint* ;
- nommer l'agent pour être certain que c'est lui qui répond : `@"coder (agent)" implement the respawn checkpoint` ;
- ou simplement décrire la tâche et laisser Claude choisir l'agent d'après la description de chacun.

## Commencer un nouveau jeu : de l'idée

Vous voulez voir tout le parcours d'abord ? Lancez `/demo` (avec vous) ou `/demo --auto` (sans questions) dans un nouveau projet de test vide (jamais dans votre vraie carte) : il construit un exemple terminé, Chicken Roundup, et le chronomètre. Les détails sont dans *D'une idée à un jeu jouable*.

Un nouveau jeu part d'une idée, la vôtre ou celle de Claude. Vous n'avez pas besoin d'un document de conception : quelques phrases suffisent.

1. **Créez un nouveau projet UEFN vide.** Ouvrez une session depuis son dossier `Content`. Le kit demande s'il s'agit d'une carte ou d'un produit Fab ; répondez **map**, donnez votre accord, et attendez la fin de la configuration.
2. **Donnez l'idée à Claude.** Il y a deux façons, et vous pouvez les mélanger.
   - *Vous avez une idée.* Dites-la en mots simples : ce que fait le joueur, où, et pourquoi c'est amusant. Par exemple : « une course à 4 joueurs dans un temple qui s'effondre, le dernier debout gagne, des manches de trois minutes ».
   - *Vous n'en avez pas encore.* Demandez-en : « donne-moi 5 idées de jeu pour UEFN que deux personnes peuvent finir en 4 jours », et ajoutez ce qui compte pour vous (un genre, un thème, seul ou en équipe, mobile ou non). Claude utilise les skills de genre et ce que le kit sait sur la rétention et sur ce qu'UEFN peut vraiment faire. Ne prenez pas la première réponse : demandez des variantes, une version plus petite, ou un mélange de deux idées.
3. **Lancez `/spec`.** Il part de votre idée (ou en propose trois), pose le minimum (idée, joueurs, durée d'une manche, thème, jours restants), et vous propose le genre à confirmer : le genre est votre décision, et dans une jam il est proposé à partir du thème. Il note ensuite trois variantes sur 100 avec la fiche d'idée (sept critères de qualité, plus la question de savoir si UEFN peut le faire et si cela rentre dans le temps dont vous disposez). En dessous de 60, il indique comment augmenter la note ; vous pouvez tout de même continuer, c'est votre décision.
4. **Rédigez la boucle et approuvez la spécification.** Avec la variante gagnante, `/spec` écrit la boucle jouable en cinq lignes (action, règle, récompense, fin, pourquoi on rejoue), puis `Claude/docs/GAME-SPEC.md` : une première histoire qui est la boucle entière, trois à cinq critères de réussite mesurables, chaque choix qu'il a fait à votre place (hypothèses), ce qui est coupé, et un tableau des risques techniques (ce que l'API ne peut pas faire, étapes que vous devez faire à la main comme les références `@editable`, les assets, la performance). `python Claude/hooks/spec_check.py` est la liste de tests de la spécification : elle doit afficher *Spec is ready*. Vous approuvez une fois, spécification et note ensemble. Une nouvelle mécanique plus tard est une nouvelle histoire, et une modification d'une spécification approuvée vous sera de nouveau demandée.
5. **Lancez `/game-plan`.** Seulement avec une spécification approuvée. Il écrit `CONSTITUTION.md` (les règles qui ne changent jamais : noms, budget, ce qui est interdit, quels petits bugs le kit peut corriger seul) et `PLAN.md` : une section par histoire avec les appareils (une recette éprouvée, une skill documentée, ou quelque chose à essayer d'abord dans un projet de test), les assets qui existent vraiment, les étapes que vous seul pouvez faire, et l'ordre de construction en deux passes. Vous approuvez une fois.
6. **Lancez `/task-list`.** Il découpe le plan en tâches dans `ROADMAP.md`, chacune avec un test que vous pouvez faire en jeu, l'histoire à laquelle elle appartient, ce qu'elle attend, et ce qui peut tourner en parallèle. Les trois premières tâches réduisent les parties les plus risquées. `/consistency` est le contrôle en lecture seule de la spécification, du plan et des tâches, à tout moment ; une tâche ou un plan qui va à l'encontre de la constitution est un constat CRITICAL et n'est jamais négocié.
7. **Lancez `/environment` avant de construire.** Il lit le plan et vous indique, sans rien modifier, quels assets restent à importer ou à créer, quelles étapes manuelles sont à vous, et ce que seul vous pouvez faire (Beta Access, script Python, le toolset MCP). Les corrections sûres sont faites tout de suite ; fermer ou rouvrir UEFN est demandé d'abord, et un point de contrôle Lore est sauvegardé avant le premier playtest.
8. **Construisez la première version jouable, puis faites un playtest.** Demandez au coder la première tâche du plan, et laissez les contrôles tourner (`/verse-check`). `/environment --playtest` écrit `PLAYTEST.md` à partir de la spécification : par histoire ce que vous attendez et ce que vous observez, par critère de réussite une case. Une ligne en échec devient une tâche de régression ; les petits bugs suivent le bloc Self-healing de la constitution. Ensuite, le déroulement normal ci-dessous prend le relais.

Si vous changez d'avis, dites-le dans le chat et demandez au planificateur de mettre à jour `ROADMAP.md` : c'est le plan qui vous suit, et non l'inverse.

## La première session sur un projet

Demandez **project-bootstrap**. S'il y a déjà du code, il écrit, en quelques minutes, une carte du projet (`SPEC.md`), une liste de bugs avec un ordre de correction (`BUGS.md`) et des idées de rétention (`RETENTION-NOTES.md`). Avec un projet vide, il vous pose des questions et écrit les réponses dans `ROADMAP.md` et `STATUS.md`. Il n'invente jamais ce que vous n'avez pas dit. Utilisez-le une fois ; les sessions suivantes suivent le déroulement normal ci-dessous.

## Le déroulement normal

1. Ouvrez le projet dans UEFN, puis lancez `claude` dans son dossier `Content/`.
2. Demandez au **coder** ce dont vous avez besoin.
3. Laissez **qa-regression** contrôler les journaux, ou laissez-le tourner tout seul après un playtest.
4. Avant de fermer, demandez à **planner-docs** de mettre à jour `STATUS.md`.
5. La fois suivante, dites *read the project status* et Claude sait où vous en étiez.

## Planifier d'abord : ROADMAP et STATUS

Toute l'équipe suit un seul ordre : **demande, tâche ouverte, code, revue, tâche fermée.** Personne n'écrit de code avant qu'il existe une tâche.

Le tableau `Tasks` de `ROADMAP.md` est l'unique source de vérité.

| ID | Fonctionnalité | Statut | Critères d'acceptation | Priorité |
|---|---|---|---|---|
| T-014 | Double saut | Done | Le joueur peut sauter une seconde fois en l'air, une fois par chute | MVP |
| T-015 | Storm shrink phase 2 | In progress | Le rayon de la tempête est à 50 % à la marque des 3 minutes | MVP |
| T-016 | Interface du classement | To do | Les 5 meilleurs joueurs sont affichés à la fin de la manche | Later |

Seul **planner-docs** ajoute une ligne, la modifie ou la marque **Done**, et seulement après deux verdicts PASS du coder. Le coder peut seulement faire passer une ligne entre To do, In progress et Blocked, rien de plus.

Une demande de fonctionnalité, étape par étape :

1. Vous dites *add a double jump*. Aucune tâche ne correspond encore.
2. Le coder s'arrête et demande une ligne de critères d'acceptation au lieu de deviner.
3. Le planificateur ouvre la tâche T-014.
4. Le coder marque la tâche In progress et demande à **intent-gate** si les critères sont assez concrets. Sinon, la question vous revient, et non la meilleure supposition du coder.
5. Le coder écrit le code et le compile.
6. **intent-reviewer** vérifie que le résultat correspond aux critères, puis **compliance-reviewer** vérifie les règles mécaniques du kit. L'un ou l'autre peut renvoyer le travail.
7. Le planificateur marque la tâche Done et met à jour `STATUS.md`. Avant une version, **release-gate** vérifie que chaque tâche MVP est Done.

> **Note** `growth-manager`, `second-brain-librarian` et les petites corrections qui vivent dans `BUGS.md` n'ont pas besoin de tâche. La règle 13 de `~/.claude/CLAUDE.md` trace la limite exacte.

## Les règles de base

Quelques règles vivent dans `~/.claude/CLAUDE.md` et s'appliquent à chaque projet sans être répétées dans chacun :

- **Nommage :** nouveau contenu dans les dossiers `custom_*`, dossiers de l'Outliner nommés d'après les zones de la carte, appareils nommés `<DeviceType>_<Function>`.
- **Un seul journal :** un seul schéma `DebugLoggingEnabled`. Quand les journaux ne suffisent pas, le premier réflexe est d'ajouter des journaux, pas de deviner.
- **Toujours multijoueur :** le coder et l'agent QA raisonnent sur l'autorité et sur plusieurs joueurs, pas seulement sur l'aperçu solo.
- **Performance :** le project-bootstrap signale le travail par tick, les boucles sans limite et les appels d'API dépréciées ; le QA signale les chutes d'images au playtest.
- **Machines à états** pour la logique par phases.
- **Un commentaire d'en-tête** dans chaque fichier Verse, avec une description à jour en anglais, la vraie date et la version. Il ne contient aucun historique des modifications : chaque modification est écrite sur une seule ligne dans `Claude/logs/verse-changes.jsonl` (ce qui a changé, pourquoi, le résultat), à côté de `verse-errors.jsonl`. À la première session après la mise à jour, le kit déplace les anciennes lignes d'historique hors des en-têtes existants vers `Claude/docs/archive/` ; le code n'est jamais touché.
- **Un stand DemoDisplay** pour chaque appareil Verse personnalisé, avec ses appareils posés dessus. Les appareils dont la position compte pour le gameplay restent où ils sont.
- **Un fichier qui ne peut pas être supprimé est mis de côté, pas forcé :** quand un fichier doit disparaître (remplacé lors d'une mise à jour, obsolète, reste d'un test) et que l'équipe n'a pas le droit de le supprimer, il est déplacé dans un dossier `_to_delete` à la racine du projet, dans un sous-dossier daté, et vous êtes prévenu. Vous videz ce dossier quand vous êtes sûr. Il en va de même pour le kit lorsqu'il se met à jour.
- **Les appareils de support hors de la zone de jeu,** regroupés sur leur stand, pour que les joueurs ne les voient ni ne les atteignent jamais.

## Après chaque playtest

Claude Code a des hooks : des commandes qui s'exécutent quand un événement se produit. Le kit en utilise un qui se déclenche après la fin d'un playtest. Le serveur MCP expose un seul outil générique, donc le hook ne peut pas distinguer un arrêt d'un autre appel à son nom. Un petit script lit l'appel et n'agit que lorsqu'il s'agit vraiment d'un arrêt de jeu. Ensuite, tout seul :

1. **qa-regression** lit les journaux et ajoute tout problème dans `BUGS.md`, sous « Newly reported » ;
2. **planner-docs** met à jour `STATUS.md` et trie les nouveaux bugs ;
3. tout est aussi écrit dans `Claude/logs/`.

Tout autre appel MCP s'arrête aussitôt et ne coûte rien.

> **Astuce** Une fois par projet, lancez un playtest et vérifiez qu'un journal apparaît dans `Claude/logs/` seulement quand vous l'**arrêtez**. Pendant les premières semaines, lisez de temps en temps `BUGS.md` et les journaux, pour pouvoir corriger un rapport erroné.

## Sessions longues et passage de relais

Une longue session ralentit et devient coûteuse parce que la conversation se remplit. Trois habitudes la gardent saine :

- **`/handoff`** écrit une courte note, `Claude/docs/HANDOFF.md` (objectif, ce qui est fait et vérifié, fichiers touchés, ce qui a échoué, prochaines étapes). Ensuite lancez `/clear` (ou changez de modèle avec `/model`) et démarrez la nouvelle session avec « read Claude/docs/HANDOFF.md and continue ». La nouvelle session lit une page, et non toute l'ancienne conversation.
- **`/compact` avec des instructions**, par exemple `/compact keep the plan, the failing builds and the files we changed; drop the exploration`. Sans instructions, le résumé garde ce qu'il devine important.
- **`/rewind`** (ou appuyez deux fois sur Échap) revient à un point antérieur, dans le code, la conversation ou les deux. Il n'annule que les modifications que Claude a faites avec ses propres outils de fichiers : les changements faits par des commandes shell, par des agents auxiliaires, ou par vous hors de Claude Code ne sont pas annulés. Les points de restauration du projet (`/restore-point`) et Git couvrent ces cas.

Si vous laissez une session tourner pendant la nuit avec UEFN ouvert, Claude Code peut attendre la fin des erreurs « overloaded » au lieu de s'arrêter. Réglez `CLAUDE_CODE_RETRY_WATCHDOG=1` (il faut une version récente de Claude Code, 2.1.186 ou ultérieure) et, pour limiter l'attente, `CLAUDE_CODE_RETRY_WATCHDOG_MAX_WAIT_MS=1800000` (30 minutes ; 2.1.295 ou ultérieure). L'ordinateur et UEFN doivent rester éveillés et ouverts, et une erreur de limite de dépense arrête tout de même l'exécution.

## Modifications risquées : les tests de « terminé » avant le code

Pour une modification qui peut tout casser, demandez les tests de « terminé » avant le code : ils sont écrits dans `tests/acceptance/`, lancés une fois et montrés en échec, et seulement alors le travail commence. Le worker ne peut pas les modifier ensuite (une règle de refus), donc il ne peut pas faire réussir la modification en changeant ce que « réussir » veut dire. Un mauvais test est modifié par le planificateur, pas par celui qui fait le travail.

Pour vérifier le résultat en exécutant réellement le kit, utilisez la skill `verify` : un clone neuf, une installation dans un dossier jetable, la console démarrée, chaque page chargée et deux cas qui doivent échouer.

## Un paquet n'est terminé que lorsque son fichier est dans `relay/done`

Les workers sur modèles gratuits peuvent oublier ce qu'ils ont fait. Le kit donne à chaque worker les mêmes quatre lignes : écrire paquet, objectif et étapes restantes en haut du journal de nuit ; cocher commit, résultat dans `relay/outbox`, déplacer vers `relay/done`, ligne de la feuille de route Done, dans cet ordre ; écrire `STOPPED AT <step>` avant de s'arrêter ; au démarrage, lire d'abord les 20 dernières lignes du journal de nuit et `relay/running`. Le watchdog renforce cela : un paquet en cours qui a déjà son résultat et un commit est clos, pas relancé ; avec un résultat mais sans commit, il est mis en attente et consigné jusqu'à ce que vous ou Cod regardiez.

## Consulter une mécanique avant de la construire

Avant que le coder écrive une mécanique, `/mechanic find WORDS` et `/mechanic show ID` impriment sa fiche : ce qu'elle demande, les plages de paramètres habituelles, les cas limites, les bugs que rencontrent les gens, les notes d'équilibrage et d'accessibilité, et la ligne sur la façon dont UEFN la gère (un appareil, Verse, ou aucun moyen direct ; chaque ligne indique si elle a été vérifiée dans l'éditeur). `/mechanic check ID ID ...` prend l'ensemble que vous avez choisi et liste ce que vous avez oublié (une mécanique qui en nécessite une autre), ce qui entre en conflit, les systèmes que l'on construit une seule fois pour plusieurs mécaniques, un coût approximatif, et la première tranche à construire. Le catalogue compte 223 mécaniques issues d'un jeu de données ouvert (domaine public) et une colonne UEFN qui grandit à mesure que les appareils sont vérifiés.

## Quand Epic publie une nouvelle version d'UEFN

Environ tous les 15 jours. La skill `uefn-version-upgrade` est la routine : sauvegarder les empreintes Verse avant la mise à jour, les comparer après (`digest_diff.py`), lire ce que les outils ont appris d'eux-mêmes (Knowledge, *Editor tools* : outils nouveaux, renommés, reformulés et supprimés, y compris depuis les mises à jour silencieuses), ne garder des notes de version que ce qui touche le kit, et écrire un court fichier par version. Un projet créé sur une version plus ancienne est d'abord construit, et la première erreur est lue, pas la dernière.

## Commandes qui s'exécutent sans demander

Les nouveaux projets arrivent avec une courte liste de commandes pré-approuvées dans `.claude/settings.json` : les contrôles en lecture seule du kit (`verse_check`, `verse_map`, `text_scan`, `agent_cost`, et `ui_kit_check` avec `--check` ou `--diff`, lancés avec `py -3`, `python` ou `python3`) et les commandes Git en lecture seule `git status`, `git diff` et `git log`. Tout ce qui écrit, supprime ou publie vous demande toujours. Les projets créés avant la 1.105.0 gardent leurs propres réglages intacts : pour avoir le même confort, copiez la liste `allow` de `project-template/.claude/settings.json` du kit dans le fichier de votre projet, ou ajoutez les règles une à une avec `/permissions`.

## Plusieurs projets à la fois

Le `STATUS.md` de chaque projet a le même format, donc un court script peut parcourir tous vos dossiers de projets et construire un seul tableau avec la dernière mise à jour, l'étape suivante et les problèmes ouverts. Le kit ne le fournit pas, car cela dépend de la façon dont vous organisez votre disque.
