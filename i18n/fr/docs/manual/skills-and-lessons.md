<!-- i18n: lang=fr source=docs/manual/skills-and-lessons.md reviewed=no srcsha=ddc6b9267594 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../../docs/manual/skills-and-lessons.md">docs/manual/skills-and-lessons.md</a>.</em></p>

# Skills et leçons

Chaque carte sur laquelle vous travaillez apprend quelque chose au kit. Vous approuvez ce qu'il garde.

Une **skill de genre** est la mémoire du kit sur un type de jeu : survie, jeux de groupe, roguelike, et ainsi de suite, en utilisant les genres Discover officiels d'Epic. Elle contient des schémas qui ont fonctionné, et le coder les lit avant d'écrire du code. Les skills restaient vides jusqu'à ce que vous écriviez des leçons à la main. Désormais, elles se remplissent à partir de vos vraies cartes.

## Ce qu'il lit

Au premier message d'une session, avant de répondre, le kit lit trois choses, et seulement ce qui a changé depuis la fois précédente :

1. Votre **code Verse**, à travers une carte du projet construite par un script sans coût d'IA.
2. Vos **documents de projet**, comparés au code. Quand ils ne concordent pas, le kit corrige le document, avec une sauvegarde, jamais en silence.
3. Les **appareils placés dans le niveau**, leur câblage et leurs réglages, et la configuration de l'île, par la connexion UEFN. Cela demande qu'UEFN soit ouvert ; sinon, cela attend la prochaine fois.

Il ne vous interroge jamais sur votre carte. Si une session s'arrête à mi-chemin, la suivante reprend là où elle s'était arrêtée. L'apprentissage se fait par tranches (1.122) : `/learn-map` ne fait que coordonner, et un `learn-slicer` neuf fait chaque tranche (genre, un lot de code, un lot de documents, les appareils, le blueprint), de sorte qu'une grande carte ne fait plus relire à un seul agent tout son historique à chaque reprise ; la progression est dans les fichiers, pas dans la mémoire de quelqu'un. Vous pouvez le forcer avec `/learn-map`, et reconstruire seulement la carte Verse avec `/verse-map`.

## Vérifier que le code compile

`/verse-check` demande à votre UEFN ouvert de construire tout le projet Verse, le même build que « Build Verse Code » dans Visual Studio Code, et répond par l'un de trois états : **clean** (construit, sans erreur), **errors** (avec le journal de build : fichier, ligne, message) ou **not analyzed** (UEFN n'est pas joignable, donc rien n'a été vérifié). Le coder le lance avant de déclarer une tâche Done, et la porte de version le lance avant un verdict ; « not analyzed » n'est jamais présenté comme « compiles ». Il ne modifie rien dans votre projet.

Quand un build se termine par des erreurs, le kit le note dans `Claude/logs/verse-errors.jsonl` (heure, codes d'erreur, un court extrait sans chemins de fichiers). Si la même erreur apparaît dans deux builds différents, le coder vous dit en une ligne ce qu'elle était et ce qui l'a corrigée, et demande s'il faut l'ajouter aux leçons Verse. Il n'écrit la leçon qu'après votre oui. Les modifications des fichiers Verse sont consignées de la même façon dans `Claude/logs/verse-changes.jsonl` (fichier, heure, résumé, raison, résultat) au lieu de l'en-tête du fichier ; `python Claude/hooks/verse_changes.py list` affiche les plus récentes.

## Construire des écrans avec le Verse UI Kit d'Epic

Le Verse UI Kit d'Epic est un téléchargement Fab gratuit, avec des widgets prêts à l'emploi (boutons, interrupteurs, curseurs, onglets, toasts, boîtes de dialogue, menus) et le code Verse qui les pilote. Il se présente en deux parties : le kit lui-même, qui va dans chaque projet qui l'utilise, et un téléchargement distinct sur la même page Fab, un guide `AGENTS.md` pour les assistants IA. Le guide est gardé une seule fois sur votre ordinateur pour tous les projets, dans `.claude\skills\verse-ui-kit\references\epic\` à l'intérieur de votre dossier utilisateur, donc vous ne le copiez pas dans chaque projet (`py -3 Claude/hooks/ui_kit_check.py --store <the downloaded file>` le range là).

`/ui-kit-check` vous indique votre situation, en une ligne : **ok**, **package missing** (le kit est facultatif ; le coder construit l'écran sans lui et signale que le kit gratuit peut faire gagner du temps), **guide missing** (téléchargez le `AGENTS.md` depuis la page Fab et rangez-le une fois) ou **guide changed** (Epic l'a mis à jour). Le coder lance cette commande avant tout travail d'interface et suit la skill `verse-ui-kit`, qui contient les règles de focus, de manette, de Back et de câblage des clics, ainsi que de courts extraits de code.

Le kit ne contient jamais le guide d'Epic : la licence Fab ne permet pas de le transmettre, donc seule une empreinte de la version sur laquelle il a été écrit est conservée. Quand Epic modifie le guide, le kit vous le dit et propose d'analyser ce qui a changé ; rien dans la skill ne change tant que vous n'avez pas dit oui. Les extraits sont marqués « not compiled » jusqu'à ce que `/verse-check` les ait construits dans un projet qui contient le kit.

`/mcp-snapshot` cartographie chaque outil que le serveur MCP d'UEFN propose et, lors des exécutions suivantes, montre ce qui est nouveau. Il a besoin qu'UEFN soit ouvert. Voir [Le moteur MCP](ch:mcp-engine).

## Vérifier les textes de publication

`/text-scan` parcourt les textes que vous allez publier (titre de l'île, description, tags, notes de mise à jour, publications sur les réseaux) à la recherche d'emojis, de lettres en gras factice, de flèches et de symboles de cases, et de caractères invisibles comme les espaces de largeur nulle. Il lit par défaut le dossier `Claude/docs/publish/`, ou les fichiers que vous nommez. La skill de titre et de description et le rédacteur de mises à jour y enregistrent leurs textes et le lancent. Il fonctionne hors ligne, ne fait que signaler, et ne modifie jamais votre texte. Les accents normaux, les guillemets typographiques et les tirets sont sans problème.

## Vous confirmez le genre et le type de carte

Le kit ne fait que **proposer** le genre et le type de carte (un nom libre comme pillars, red-vs-blue ou checkpoint-race). Tant que vous ne les confirmez pas sur la page Knowledge, rien n'est écrit dans vos skills. Une confirmation enregistre tout seul le blueprint et les leçons en attente.

> **Note** Une carte qui est le même jeu de base habillé pour une autre franchise est un type du même genre. Le kit lit la franchise dans vos documents ; la base commune est le type `base`.

## Le blueprint

Ce qu'il a appris devient un blueprint dans la skill de genre : la disposition avec les nombres, la boucle de jeu, les appareils et leur câblage, les règles avec les chiffres observés, et l'ordre de construction. Il est marqué périmé quand le code, les documents ou les appareils changent, et réécrit à la prochaine occasion. Ce qu'il n'a pas pu lire reste marqué `unknown` et est réessayé, jamais inventé.

## Leçons et confiance à leur accorder

Chaque carte analysée met aussi en file trois à cinq leçons générales. Vous les approuvez, modifiez ou rejetez sur la page Knowledge, ou utilisez **Approve all**. Une leçon gagne en confiance quand davantage de vos cartes la confirment :

| Niveau | Signification |
|---|---|
| Hypothesis | Une carte. Seulement une suggestion ; le coder est informé qu'elle n'est pas prouvée. |
| Confirmed | Deux cartes. |
| Proven | Trois cartes ou plus, ou deux plus une mesure de rétention. Une règle à suivre. |
| Reference | Conseils écrits fournis avec le kit (documentation d'Epic, guides de design du kit, et cas limites et bugs du catalogue des mécaniques, dix leçons pour chacun des neuf genres). Pas encore prouvés dans vos cartes : c'est le point de départ, et vos propres leçons l'emportent sur elles. |
| Contested | Quelque chose la contredit. |

## Guides de design livrés avec le kit

En plus de ce que vous apprenez, le kit contient des guides de départ pour qu'un nouveau genre ne soit pas vide. Ils apparaissent sur la page Knowledge comme une proposition pour chaque genre, et rien ne change tant que vous n'avez pas approuvé.

- **Guides de genre** : Strategy (tower et wave defense), Shooter, Deathrun & Platformer, Adventure & RPG (quêtes et salles d'évasion), Simulation & Tycoon, plus des éléments supplémentaires pour Survival et Roguelike. Chacun donne la boucle, les systèmes dont le genre a besoin, les chiffres à régler et les erreurs qui apparaissent en jeu.
- **Recettes de mécaniques** dans la skill `mechanics` : loot box pondérée, directeur de vagues, monnaie et boutique, niveaux persistants, faim et besoins, objectifs ordonnés, points de contrôle de parcours. Chacune vient avec les étapes, les appareils et le Verse. Une recette qui n'a pas encore été construite dans un éditeur le dit, et `BuildAll` doit être propre avant que vous vous y fiez.
- **Règles de design** pour la sensation, la mise en page des niveaux, la caméra et le son, et les ennemis, trouvées par l'index `uefn-disciplines`.

## Ce qui reste sur votre ordinateur

Les noms de vos cartes, les identifiants de tâches, les notes et les preuves restent dans une couche privée appelée `local/` et ne sortent jamais. Seuls les schémas généralisés peuvent être partagés, après un contrôle de confidentialité, et seulement si vous le choisissez. Voir [Communauté](ch:community).

## Où le trouver

Sur la page **Skills** de la [console](ch:the-console). L'onglet Knowledge de chaque page de la console affiche un compteur tant que des leçons ou des lots de mises à jour attendent votre oui, ou qu'une confirmation de genre attend votre décision.

![The Knowledge page (demo data)](images/shot-skills.png)

### Comment la page est organisée

En haut, quatre cartes : ce qui **attend votre décision** (deux lignes sur lesquelles vous pouvez cliquer), les **leçons**, les **recettes** et les **projets** dont le kit apprend, chacune avec un anneau qui indique la part fiable, décidée ou apprise. Dessous, le bloc **LEARN**, le même pour une carte et pour un produit Fab : un bouton demande à l'agent de lire le projet et de proposer des leçons, et la barre indique la part d'apprentissage accomplie.

Puis les onglets, par groupes. **Files d'attente** : *To approve* (leçons de votre travail, lots de leçons et recettes revenus de la communauté, leçons Fab ; une seule liste, cinq par page, avec *Approve all*, qui inclut les lots de leçons sans conflit et demande une fois ; un lot avec un conflit est revu à la main) et *To share* (chaque leçon, recette et la preuve UEFN MCP, avec son état). **Knowledge** : *Lessons*, *Recipes* et *Skills*. Chaque liste a la même colonne *State* et les mêmes boutons : un élément est *Collected* (appris, en attente de quelque chose, la raison est affichée), *Ready*, *Shared* (envoyé à la communauté, ou publié avec le kit) ou *Private*. **Keep private** retire un élément et **Make shareable** le remet ; **Promote all** et **Keep all private** agissent sur la liste affichée, et les filtres sont les états. Personne ne choisit une section ni ne décide recette par recette : une recette sort sauf si vous la gardez privée. **Sources** : *Maps & products* (chaque projet dont le kit apprend, avec une barre) et *This map* ou *This product*. **Engine** : *UEFN MCP*. **Settings** : *Community*. Un élément que vous approuvez ou envoyez quitte sa file d'attente, et les chiffres des onglets correspondent toujours aux listes.

Une **leçon** est une courte règle. Une **recette** est la façon de reconstruire quelque chose, étape par étape, avec son code Verse. Ce sont des choses différentes, avec des onglets différents.
