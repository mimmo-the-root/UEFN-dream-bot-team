<!-- i18n: lang=fr source=docs/manual/from-idea-to-game.md reviewed=no srcsha=fff83aa9cc5f -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../../docs/manual/from-idea-to-game.md">docs/manual/from-idea-to-game.md</a>.</em></p>

# D'une idée à un jeu jouable

Le parcours complet d'un nouveau jeu dans le kit, étape par étape : ce que vous tapez, ce que Claude écrit, ce que vous décidez, et ce que vous voyez sur la page Docs. C'est le même parcours dans un projet normal et dans une game jam.

## Le parcours en un coup d'œil

| Étape | Vous tapez | Claude écrit | Vous décidez | La page Docs affiche |
|---|---|---|---|---|
| 1. Idée et genre | `/spec "a farm game: round up the chickens"` | la fiche d'idée, trois variantes avec une note | le genre, la variante | onglet **Idea**, avec la note et le badge de genre |
| 2. Spécification | (même commande) | `GAME-SPEC.md` : boucle en cinq lignes, histoires, critères de réussite, risques | une approbation pour la spécification et la note ensemble | onglet **Spec**, avec les histoires et les niveaux de risque |
| 3. Principes et plan | `/game-plan` | `CONSTITUTION.md` et `PLAN.md` | une approbation du plan | onglet **Plan**, un bloc par histoire |
| 4. Tâches | `/task-list` | le tableau Tasks de `ROADMAP.md` | rien, sauf si vous voulez réordonner | onglet **Roadmap**, la prochaine tâche en haut |
| 5. Contrôle | `/consistency` | un rapport en lecture seule, de CRITICAL à LOW | quoi corriger en premier | la bannière de la prochaine action |
| 6. Environnement | `/environment` | une lecture seule de l'environnement, puis les corrections sûres | fermer ou rouvrir UEFN, les étapes que vous seul pouvez faire | onglet **Status** |
| 7. Construction et playtest | `/environment --playtest`, puis le coder | `PLAYTEST.md`, tâches de régression | ce qui est un bug, ce qui est acceptable | onglets **Bugs** et **Roadmap** |
| 8. Audit | `/audit` | `AUDIT.md` : petits bugs corrigés seuls, le reste listé | chaque constat grave | onglet **Bugs** |
| 9. Livraison | `/delivery` | `DELIVERY-GATE.md` | vous cochez chaque case, écrivez le % de mémoire, publiez en privé | onglet **Status** |

Vous pouvez vous arrêter après n'importe quelle étape. Chaque fichier est du texte brut dans `Claude/docs/`, donc vous pouvez le lire ou le modifier avec n'importe quel éditeur.

## Étapes 1 et 2 : `/spec`

`/spec` part d'une idée : la vôtre, ou trois que Claude propose à partir des skills de genre et, dans une jam, à partir du thème. **Avant de proposer quoi que ce soit, il étudie** : le second cerveau, les leçons de genre que le kit a apprises, les skills de rétention et de concurrents, les skills de faisabilité (pièges des appareils, appareils de niveau, contrats MCP) et les recettes éprouvées. Ce qu'il a trouvé est écrit sous *Sources consulted* dans la spécification ; « none found » est une réponse honnête, et le contrôle avertit quand la section est vide.

Ensuite il pose le minimum (idée, **combien de joueurs**, durée d'une manche, thème, jours restants), vous demande de confirmer le genre, note trois variantes (les 70 points de jugement plus 30 points réalisables) et écrit la boucle : **Action, Rule, Reward, End, Replay**. La spécification dit quoi et pourquoi, jamais comment. La liste de qualité, `spec_check.py`, est son test : une première histoire qui est la boucle entière avec un test que vous pouvez faire en jeu, des critères de réussite mesurables, un tableau de risques, aucune question ouverte. En dessous de 60 points, vous pouvez quand même continuer : vous l'imposez, et c'est noté.

![Idea tab](images/shot-docs-idea.png)

![Spec tab](images/shot-docs-spec.png)

## Étape 3 : `/game-plan`

Seulement avec une spécification approuvée (`python spec_check.py --gate`). Il écrit la **constitution** (principes avec leur raison et leur source, mots interdits, noms et budget, et le bloc **Self-healing** : quels petits bugs le kit peut corriger seul, avec 3 tentatives par bug et 10 corrections par session) et le **plan** : pour chaque histoire, les appareils (une recette éprouvée, une skill documentée, ou « explore » : essayer d'abord), les fichiers Verse, les assets (présents, à importer, à créer), les étapes manuelles que vous seul pouvez faire, l'ordre de construction en deux passes avec un échantillon essayé seul d'abord, et la première tâche qui réduit chaque risque. L'étude vient aussi en premier ici.

![Plan tab](images/shot-docs-plan.png)

## Étapes 4 et 5 : `/task-list` et `/consistency`

`/task-list` transforme le plan en tâches, chacune avec un test que vous pouvez faire en jeu, l'histoire qu'elle sert, ce qu'elle attend et ce qui peut tourner en parallèle. Les trois premières tâches couvrent les risques élevés. `/consistency` peut être lancé à tout moment : il ne modifie jamais un fichier, il liste ce qui ne va pas ensemble (une histoire sans tâche, une tâche sans test, un mot que la constitution interdit). Un conflit avec la constitution est toujours CRITICAL.

![Roadmap tab](images/shot-docs-road.png)

## Étapes 6 et 7 : `/environment` et le playtest

`/environment` lit le plan et vous indique, sans rien toucher, quels assets restent à importer ou à créer et ce que seul vous pouvez faire (Beta Access, script Python, le toolset MCP). Le décor de la carte (le tableau `## Environment` du plan : sol, ciel et lumière, accessoires, son, limites) fait partie du jeu : après la lecture, il est construit dans la carte ligne par ligne, et chaque ligne n'est marquée `built` qu'après l'avoir relue. Un point de contrôle Lore est sauvegardé avant le premier playtest. `/environment --playtest` écrit `PLAYTEST.md` à partir de la spécification : pour chaque histoire ce que vous attendez et ce que vous observez, pour chaque critère de réussite une case. Une ligne en échec devient une tâche de régression ; un petit bug suit le bloc Self-healing.

## Joueurs et réglages de l'île

Le nombre de joueurs est demandé à l'étape 1 et écrit dans la spécification (`Players:`, `Teams:`) : un jeu multijoueur ne peut pas être figé plus tard. `/game-plan` écrit ensuite un tableau **Island settings** (joueurs max, joueurs min pour démarrer, équipes, manche, réapparition, rejoindre en cours de partie). La plupart se règlent à la main dans les Island Settings d'UEFN : `/environment` vous les lit un par un, et la liste de contrôle du playtest contient les cas avec 1 joueur et avec tous les joueurs. Le contrôle bloque un plan dont le nombre maximal de joueurs est inférieur à la spécification.

## Relecture après chaque étape

Chaque étape est contrôlée par son script, puis relue par un second agent (`intent-reviewer`, `qa-regression`) avant que vous décidiez. Tout ce qui demande une décision vous revient sous forme de question. Si vous modifiez la spécification, le plan et les tâches sont listés comme à refaire.

## Étapes 8 et 9 : `/audit` et `/delivery`

Quand le build est terminé, `/audit` cherche des bugs. Les petits, présents dans la liste de la constitution, sont corrigés par le kit (3 tentatives par bug, 10 par audit, avec un point de restauration) ; un bug qui casse un critère de réussite ou touche la spécification n'est **jamais** corrigé seul : il vous revient avec une recommandation. `/delivery` écrit `DELIVERY-GATE.md` : ce que Claude ne peut pas faire (Beta Access, script Python, Island settings, les étapes manuelles), la version privée, et la mémoire que vous lisez dans UEFN : `Memory used: NNN MB` (UEFN 43.00 la vérifie à chaque cook, limite 300 MB) ou l'ancien pourcentage. **Vous seul cochez les cases.** À la limite, il bloque ; à 85 % de celle-ci, il avertit. La porte a une sixième section de dix contrôles d'accessibilité simples (texte lisible, rien par la seule couleur, pas de clignotement rapide, aucune action uniquement par appui long, assez de temps, un départ indulgent, et ainsi de suite). `/performance` mesure d'abord la carte ouverte avec le profileur, et écrit `PERFORMANCE.md`. Après un bon playtest, le jeu est livré et le cycle repart : nouvelles idées, `/spec`, `/game-plan`, `/task-list`.

## Lire la page Docs

La page garde son en-tête et les trois anneaux de progression (Roadmap, Bug fixing, Release status). Sous eux :

- **Next action** : la seule chose à faire maintenant, dans un ordre fixe (Found, Advice, Then, et enfin la Question pour vous), avec un bouton **Copy command** (à coller dans le chat). Quand tout ce que Claude pouvait construire est construit et n'attend plus que votre playtest, elle affiche « Your turn ».
- **Onglets** Idea, Spec, Plan, puis Roadmap, Bugs, Status, Documents. Un point indique où en est chaque étape : gris = pas commencée, ambre = celle-ci en cours, vert = terminée. Les anciens projets qui ont déjà des tâches et pas de spécification de jeu ne voient pas les trois premiers onglets.
- **Documents** a une carte par fichier ; les nouveaux fichiers portent un badge NEW, et un fichier qui n'existe pas encore indique « not created yet ».
- La page suit les fichiers et se redessine en environ cinq secondes.

![Documents tab with the pilot demo card](images/shot-docs-docs.png)

## La démo pilote : Chicken Roundup

La démo est le kit entier en fonctionnement, sur un petit jeu construit à partir de l'exemple de ferme d'Epic. Elle fait le **tour complet** : idée, spécification (avec d'abord le nombre de joueurs demandé), plan avec les Island settings, tâches, contrôle de l'environnement, la carte construite dans UEFN tâche par tâche, l'audit avec le contrôle de conformité Fab et île, la liste de livraison et la liste de contrôle du playtest. Elle s'arrête avant la version privée et la publication, qui vous reviennent.

Il y a deux façons de la lancer, et le travail est exactement le même : **`/demo`** vous demande à chaque approbation, **`/demo --auto`** ne s'arrête jamais pour demander (l'IA approuve chaque point à votre place et l'écrit à côté de l'approbation). Un chronomètre tourne du début jusqu'au moment où tout est prêt ; la page Docs affiche le total en grand et, plus petite, la phase en cours avec son propre temps. Pratique pour chronométrer une vidéo promo.

**Ne la lancez pas dans votre vraie carte.** La démo a besoin d'un projet de test :

1. Dans UEFN, créez un **nouveau projet vide** réservé aux tests (Fortnite > Create).
2. Ouvrez Claude Code dans son dossier `Content` et installez le kit (`/kit-update`).
3. Sur la page Docs, onglet **Documents**, appuyez sur **Copy /demo** ou **Copy /demo --auto** et collez-la dans le chat. C'est tout.

La démo refuse quand le projet contient déjà votre propre spécification, un plan ou des tâches, et elle n'écrase jamais un fichier. Pour la relancer dans le même projet de test, relancez-la simplement : les fichiers de la démo précédente sont déplacés dans `_to_delete`. Elle ne lance jamais UEFN et ne supprime jamais rien.

## Quand quelque chose n'est pas clair

- La spécification indique « not ready » : lancez `python spec_check.py` depuis `Claude/hooks` et lisez les lignes BLOCK.
- `/game-plan` s'arrête à la porte : la spécification n'a pas d'approbation, ou a une question ouverte. Corrigez-la avec `/spec`.
- Un onglet manque : le projet a des tâches et pas de `GAME-SPEC.md` ; lancez `/spec` ou la démo dans un projet de test.
