<!-- i18n: lang=fr source=docs/manual/fab-product-project.md reviewed=no srcsha=cd85ee7398cc -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../docs/manual/fab-product-project.md">docs/manual/fab-product-project.md</a>.</em></p>

# Un projet de produit Fab

Un **produit Fab** est un petit projet UEFN dont le client ajoute les composants à son propre projet. Cela change ce que le kit peut y mettre.

## La règle : le kit n'installe rien

Les fichiers propres au kit (`Claude/`, `.claude/`, `CLAUDE.md`) ne doivent jamais se trouver dans un produit Fab. Les règles d'Epic pour un envoi « UEFN Source » n'autorisent pas les scripts Python (`.py`) dans l'archive, et les hooks du kit sont en Python. Même sans cette règle, le client doit recevoir vos composants, et non notre outillage.

Donc, dans un nouveau projet, répondez **Fab product** quand le kit le demande. Il n'installe rien et retient votre réponse sur votre ordinateur (en dehors du projet), donc il ne pose la question qu'une fois.

## Ce qui fonctionne encore, et ce qui ne fonctionne pas

Fonctionne : les agents, les skills et la connexion à l'éditeur ouvert, parce qu'ils vivent dans votre profil utilisateur, et non dans le projet.

Fonctionne aussi : **l'apprentissage**. Un dossier dont le nom contient FAB comme mot (par exemple `root_FAB_rainbow`) est un produit Fab à lui seul, sans question. Appuyez sur *Learn from this product* sur la page Knowledge : l'agent propose des leçons (surtout sur la manière de faire les choses, pas seulement les erreurs) et prépare les recettes de vos appareils et mécaniques, et vous les approuvez dans *To approve*. Les recettes Fab comptent comme confirmées tout de suite, parce que vous les vérifiez dans l'éditeur. Le kit n'installe rien dans le projet, il enregistre donc votre travail dans l'éditeur dans votre profil (`~/.claude/fab-lab/<Product>/`) : chaque appel MCP, réussi ou échoué, comme pour une carte. `fab_lab.py status <project>` montre ce qui a été enregistré, `fab_lab.py card <project>` écrit un brouillon de fiche de clôture pour un matériau ou une mécanique terminés (ce qui a changé, ce qui a échoué, TODO pour la recette finale et les assets tiers), et `fab_lab.py console <project> --foreground` ouvre l'Agent Console sur ces données (port 8766, pour ne pas entrer en conflit avec la console d'une carte ; lancez-la dans votre propre fenêtre PowerShell et laissez cette fenêtre ouverte, fermez-la pour arrêter la console). La console montre aussi les agents (par exemple `materials-expert`) au travail pendant qu'ils tournent. Une fiche ne devient une skill ou une recette qu'avec votre accord. Sur la page Knowledge de la console Fab, la section **FAB LAB** a un bouton « Learn from this product » : il recueille des candidats à partir des appels échoués et demande à l'agent (à la fin de sa prochaine réponse) des leçons ; vous les modifiez, les approuvez ou les rejetez là, et les approuvées sont lues par chaque produit Fab au démarrage. Les recettes enregistrées depuis un produit Fab comptent comme confirmées tout de suite. Outre les matériaux, il existe un type de recette **mechanics** pour les appareils autonomes, les mécaniques de jeu et des modèles de cartes complets : `fab_lab.py draft-recipe <project> "<name>"` en rédige un brouillon à partir du produit (fichiers Verse avec leur code, appels à l'éditeur qui ont fonctionné), l'agent complète les appareils, les réglages, le câblage, les assets et la manière de vérifier, puis l'enregistre avec `skills_lib.py recipe-add mechanics`. Pour en reconstruire un, demandez-le par son nom ou lancez `skills_lib.py recipes mechanics <keyword>`. Le kit prépare ces recettes tout seul à partir du code Verse (pour un produit Fab quand la console le lit, pour une carte à chaque démarrage de session). Sur la page Knowledge, chaque recette apprise a **Share in the kit** ou **Keep private** : seules celles que vous partagez sont collectées par `publish.ps1` (`tools/collect_recipes.py`, contrôlé pour la confidentialité) dans les recettes officielles du kit, de sorte que chaque utilisateur les reçoit avec la prochaine mise à jour. Une recette partagée est publique, avec son code Verse, sous la licence MIT du kit. Les recettes circulent aussi par la communauté comme les leçons : **Send to the community** ouvre une proposition GitHub que vous terminez vous-même ; ce que d'autres ont partagé arrive avec une mise à jour du kit dans une boîte de réception sur la page Knowledge, est contrôlé de nouveau, et n'est utilisé qu'après votre approbation. Il faut la mise à jour du profil (`update-my-profile.cmd`) et une nouvelle session.

Ne fonctionne pas : les commandes livrées avec le squelette du projet (`/verse-check`, `/handoff`, `/devlog`, `/jam-check`, `/concept-card`) et la mémoire `Claude/docs/` entre les sessions. Elles appartiennent à une carte.

## Noms à l'intérieur des assets

L'éditeur se souvient d'où un fichier a été importé, donc une texture peut porter un nom d'utilisateur Windows ou le nom d'un autre de vos projets. Avant chaque `check` et chaque `zip`, le kit remplace ces noms par des astérisques de même longueur (la taille du fichier ne change pas), garde l'original dans votre profil en dehors du projet, et indique ce qu'il a nettoyé ; dans ses propres rapports, le nom est écrit `***anonymized***`. Rien d'autre dans un asset n'est touché.

**Règle de confidentialité (RGPD).** Le règlement (UE) 2016/679 (le RGPD, en vigueur dans l'Union européenne) demande de ne traiter que les données personnelles nécessaires (minimisation des données, article 5, paragraphe 1, point c) ; un nom d'utilisateur Windows, une adresse e-mail ou un chemin de dossier personnel dans un fichier que vous partagez sont des données personnelles. Dans chaque texte que le kit écrit (rapports, fiches, documents, journaux, messages de commit), un identifiant personnel est écrit `***anonymized***`. Dans vos propres assets binaires, où la longueur du texte ne peut pas changer, le nom est remplacé par des astérisques de même longueur (le fichier garde sa taille). La règle ne s'applique QU'À vos propres fichiers : les assets créés par Epic (bibliothèques, modèles, contenu de Fortnite et de l'Engine) ne sont jamais touchés, pour éviter des problèmes avec l'éditeur et avec la validation d'Epic. Les données anonymisées sortent du champ d'application du RGPD (considérant 26). Ce n'est pas un avis juridique.

## Ce qu'Epic demande pour un envoi Fab

D'après la documentation Fab d'Epic : aucun script Python dans l'archive ; noms d'assets et de dossiers avec seulement des lettres, des chiffres et le tiret bas ; chemins de 140 caractères au maximum, en comptant le dossier de premier niveau du projet ; pas de dossiers `Saved` ni `Intermediate` ; tester le paquet dans un projet propre ; logiciels et assets tiers déclarés dans la fiche ; un titre d'environ 30 caractères ou moins. Epic ne donne pas de tailles d'images pour la fiche, donc vérifiez les pages Fab actuelles avant de faire vos images.

## Organisation des dossiers que l'agent doit suivre

Dans `Content/<Product>/`, chaque type d'asset a son propre dossier, et le kit le vérifie tout seul (étape 1, sans case à cocher à la main). Exemple tiré d'un produit terminé :

```
CurrencySystem/
  Documentation/  FabListing/
  Material/  (CustomizableMaterial, Glint, MaterialInstance, UI_C, ui_Font)
  Texture/  Widget_ui/  Player_ui/  Verse_device/  custom_popups/  Custom_mat/
```

- **Aucun asset ne traîne** dans le dossier du produit, et **aucun dossier ne mélange les types** (un widget parmi les matériaux). Le type se lit au préfixe Epic : `M_`, `MI_`, `MF_` pour les matériaux, `WBP_` pour les widgets, `T_` pour les textures, `SM_` pour les maillages, `BP_` pour les blueprints. Les noms sans préfixe connu ne sont pas jugés.
- **Chaque déplacement ou renommage laisse une redirection.** L'agent lance *Fix Up Redirectors* sur le dossier du produit juste après. Le kit trouve les restes dans les fichiers et échoue sur « No redirectors left in the folders », en nommant chacun.
- Les deux règles figurent aussi dans le texte de démarrage de session de l'agent et dans la skill `fab-product` (règles 12 et 13).

## Documents : carte et Fab côte à côte

| | Projet de carte | Produit Fab |
|---|---|---|
| Kit installé dans le projet | Oui | **Non, jamais** |
| Documents du projet | `Claude/docs/` (spécification, état, feuille de route, bugs, carte, passage de relais, journal de développement) | Aucun pour l'instant |
| Pour qui sont les documents | Vous et les agents | Le client et la fiche Fab |
| En-têtes Verse | Résumé, date, version ; modifications dans le journal | La même règle pour le code que vous écrivez |
| Python et fichiers du kit dans le paquet | Sans danger | **Interdit** |

## La page Status d'un produit Fab (1.123)

Dans un produit Fab, la page Docs ne montre pas le parcours d'une carte. Ses flèches sont les huit étapes de la liste de contrôle ci-dessous, chacune avec le nombre de contrôles au vert ; la barre en dessous est le verdict (pourcentage, réussites, échecs, à faire, vos contrôles) ; un clic sur une étape liste ses contrôles avec l'état, qui s'en charge, la preuve et ce qu'il faut faire. Un contrôle en échec fait passer son étape au rouge. Pour cocher un contrôle qui vous revient ou coller la validation UEFN, utilisez la page Checklist.

## La page Checklist

Dans la console d'un produit Fab, un onglet **Checklist** apparaît (les autres projets ne l'ont pas). Il regroupe chaque contrôle en huit étapes : Project, Content, Build (build Verse, validation UEFN, et la performance mesurée avec `/performance` pendant une session de jeu), Listing, Docs (README, AUTHOR, SETTINGS, déclaration de la fiche et des tiers, chacune avec son nombre de TODO), Extra (calcul de la mémoire et version privée, une passe de validation supplémentaire), Zip et Submit. Les textures sont lues par le kit dans l'éditeur ouvert ; les contrôles qui ne s'appliquent pas (audio sans son, appareils et boucle de jeu sans code Verse) se passent tout seuls. Chaque ligne indique ce que le kit a regardé et ce qu'il faut faire ; l'étiquette indique qui la vérifie : le kit, l'éditeur (un enregistrement venant d'UEFN), vous, ou « extra » (un contrôle ajouté après un rejet). Le verdict affiche NOT READY tant qu'un point bloque l'envoi, avec une barre et le pourcentage de contrôles réussis.

Les lignes que seul vous pouvez juger ont une case : cochez-la quand vous avez fait le contrôle. Pour la validation UEFN, lancez-la dans UEFN avec **Skip Fix-up**, copiez la sortie et collez-la dans la case de l'étape 3 ; le kit compte les erreurs et les avertissements et garde l'enregistrement. Démarrez la page avec `fab_lab.py console <project>`, comme pour les leçons. Rien n'est écrit dans le projet.

## L'assistant Fab (version 1.109)

Demandez dans le chat la skill **fab-product**, ou lancez l'assistant vous-même. Il vit dans votre profil (`~/.claude/hooks/fab_pack.py`), jamais dans le projet, et n'a besoin d'aucun kit dans le projet.

| Commande | Ce qu'elle fait |
|---|---|
| `python fab_pack.py check "<project>"` | Vérifie le paquet selon les règles d'Epic et liste ce qui bloque l'envoi, les avertissements et les notes. Les chemins sont comptés comme `<ProjectName>/Content/<path>`. |
| `python fab_pack.py docs "<project>"` | Montre les documents qu'il créerait. Ajoutez `--apply` pour les écrire. |
| `python fab_pack.py grid "<images folder>" [out.png]` | Dispose les images d'un dossier (les captures pour la fiche) dans une grille panoramique sur un fond uni. Options `--cols`, `--size`, `--bg`. Nécessite Pillow. |
| `python fab_pack.py zip "<project>"` | Écrit `<ProjectName>.zip` à côté du projet, avec un seul dossier de premier niveau, sans `.py`, `Saved`, `Intermediate` ni fichiers du kit. Il refuse tant que les noms ou les chemins sont incorrects. |

### Style des fichiers Verse

Dans un produit Fab, chaque fichier Verse commence par un en-tête manuel (ce qu'il fait, pourquoi il est utile, installation rapide, bon à savoir, version et date) et termine l'en-tête par votre bloc de signature : auteur, art ASCII et liens. Enregistrez le bloc une fois à partir d'un fichier terminé avec `python fab_pack.py signature save <file>` (il est gardé dans votre profil, jamais dans un projet) ; `python fab_pack.py header <Name>` affiche un nouvel en-tête avec lui, et `check` avertit quand un en-tête oublie une partie ou la signature. Cela ne s'applique qu'aux produits Fab, pas aux cartes.

### Où vont les fichiers

Fab veut le **projet entier zippé**, donc chaque fichier généré vit dans `Content`, dans le dossier qui contient les assets du produit (`Content/<Product>/`). L'assistant choisit le dossier Content qui contient le plus de fichiers (jamais `Collections`, `Developers` ni une bibliothèque tierce comme `VerseUIKit`) ; utilisez `--product NAME` pour en choisir un autre. Si une ancienne version a laissé `Documentation/` ou `FabListing/` à côté de `Content`, `docs --apply` les déplace (rien n'est écrasé) et renomme `third-party.md` en `third_party.md`, car les noms dans l'archive ne peuvent pas contenir de trait d'union.

### Les deux dossiers

- **`Documentation/`** (dans `Content/<Product>/`, voyage avec le produit) : `README.md` (installation et utilisation, avec des champs TODO pour vous), `SETTINGS.md` (généré à partir des réglages `@editable`, de leurs valeurs par défaut et de la note `#` au-dessus de chacun, plus le Summary de chaque fichier Verse ; régénéré seulement tant qu'il porte le marqueur de génération, de sorte que vos corrections à la main sont conservées).
- **`FabListing/`** (dans `Content/<Product>/` aussi : Fab prend le projet entier, donc les textes de la fiche voyagent dans l'archive ; copiez-les dans le portail) : `listing.md` (titre, description, tags, détails techniques), `third_party.md` (assets et bibliothèques à déclarer, par exemple le Verse UI Kit d'Epic). Les images de la fiche se font à la main.

Les documents existants ne sont jamais écrasés. Rien n'est écrit sans `--apply`.

### Images pour la fiche

Prenez les captures dans l'éditeur (la skill utilise les recettes, éprouvées sur un UEFN antérieur, et la protection du laboratoire), gardez-les en PNG dans `FabListing/images/`, puis lancez `grid` pour faire l'image panoramique. Epic ne donne pas de tailles d'images : vérifiez les pages Fab actuelles avant de choisir `--size`.

### Hors du périmètre du kit

Raccourcir les chemins trop longs et vérifier les licences tierces se font à la main : `check` liste les chemins au-dessus de la limite et le contenu tiers, et c'est vous qui décidez quoi renommer ou déclarer.
