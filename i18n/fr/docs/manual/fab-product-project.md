<!-- i18n: lang=fr source=docs/manual/fab-product-project.md reviewed=no srcsha=a26631848833 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique, corrections bienvenues. Texte source en anglais (version 1.124.139).</em></p>

# Un projet de produit Fab

Un **produit Fab** est un petit projet UEFN dont les composants sont ajoutés par le client à son propre projet. Cela change ce que le kit peut y placer.

## La règle : le kit n'installe rien

Les fichiers propres au kit (`Claude/`, `.claude/`, `CLAUDE.md`) ne doivent jamais se trouver dans un produit Fab. Les règles d'Epic pour un téléchargement "UEFN Source" n'autorisent pas les scripts Python (`.py`) dans l'archive, et les hooks du kit sont en Python. Même sans cette règle, le client doit recevoir vos composants, pas nos outils.

Ainsi, dans un nouveau projet, répondez **Fab product** lorsque le kit pose la question. Il n'installe rien et mémorise votre réponse sur votre ordinateur (en dehors du projet), de sorte qu'il ne pose la question qu'une seule fois.

## Ce qui fonctionne toujours, et ce qui ne fonctionne pas

Fonctionne : les agents, les skills et la connexion à l'éditeur ouvert, car ils résident dans votre profil utilisateur, et non dans le projet.

Fonctionne également : **l'apprentissage**. Un dossier dont le nom contient le mot FAB (par exemple `root_FAB_rainbow`) est un produit Fab en soi, sans aucune question. Appuyez sur *Learn from this product* sur la page Knowledge : l'agent propose des leçons (principalement sur la façon dont les choses sont faites, pas seulement les erreurs) et prépare les recettes de vos appareils et mécaniques, que vous approuvez dans *To approve*. Les recettes Fab comptent comme confirmées immédiatement, car vous les vérifiez dans l'éditeur. Le kit n'installe rien dans le projet, il enregistre donc votre travail dans l'éditeur dans votre profil à la place (`~/.claude/fab-lab/<Product>/`) : chaque appel MCP, réussi ou échoué, comme dans une map. `fab_lab.py status <project>` affiche ce qui a été enregistré, `fab_lab.py card <project>` écrit une ébauche de carte de clôture pour un matériau ou une mécanique terminé(e) (ce qui a changé, ce qui a échoué, TODO pour la recette finale et les actifs tiers), et `fab_lab.py console <project> --foreground` ouvre l'Agent Console sur ces données (port 8766, donc cela n'entre pas en conflit avec une console de map ; exécutez-le dans votre propre fenêtre PowerShell et laissez cette fenêtre ouverte, fermez-la pour arrêter la console). La console montre également les agents (par exemple `materials-expert`) au travail pendant leur exécution. Une carte ne devient une skill ou une recette qu'avec votre accord. Sur la page Knowledge de la console Fab, la section **FAB LAB** dispose d'un bouton "Learn from this product" : elle collecte les candidats issus des appels ayant échoué et demande des leçons à l'agent (à la fin de sa réponse suivante) ; vous les modifiez, les approuvez ou les rejetez à cet endroit, et les éléments approuvés sont lus par chaque produit Fab au démarrage. Les recettes enregistrées à partir d'un produit Fab comptent comme confirmées immédiatement. Outre les matériaux, il existe un type de recette **mechanics** pour les appareils autonomes, les mécaniques de jeu et les templates de map complets : `fab_lab.py draft-recipe <project> "<name>"` l'ébauche à partir du produit (fichiers Verse avec leur code, les appels de l'éditeur qui ont fonctionné), l'agent complète les appareils, les paramètres, le câblage, les actifs et la méthode de vérification, et l'enregistre avec `skills_lib.py recipe-add mechanics`. Pour en reconstruire une, demandez-la par son nom ou exécutez `skills_lib.py recipes mechanics <keyword>`. Le kit prépare ces recettes lui-même à partir du code Verse (pour un produit Fab lorsque la console le lit, pour une map à chaque début de session). Sur la page Knowledge, chaque recette apprise comporte **Share in the kit** ou **Keep private** : seules celles que vous partagez sont collectées par `publish.ps1` (`tools/collect_recipes.py`, confidentialité vérifiée) dans les recettes officielles du kit, afin que chaque utilisateur les reçoive lors de la mise à jour suivante. Une recette partagée est publique, avec son code Verse, sous la licence MIT du kit. Les recettes voyagent également au sein de la communauté comme des leçons : **Send to the community** ouvre une proposition GitHub que vous finalisez vous-même ; ce que les autres ont partagé arrive avec une mise à jour du kit dans une boîte de réception sur la page Knowledge, est vérifié à nouveau, et n'est utilisé qu'après votre approbation. Nécessite la mise à jour du profil (`update-my-profile.cmd`) et une nouvelle session.

Ne fonctionne pas : les commandes fournies avec le squelette de projet (`/verse-check`, `/handoff`, `/devlog`, `/jam-check`, `/concept-card`) et la mémoire `Claude/docs/` entre les sessions. Celles-ci appartiennent à une map.

## Noms à l'intérieur des actifs

L'éditeur se souvient de l'endroit d'où un fichier a été importé, donc une texture peut porter un nom d'utilisateur Windows ou le nom d'un autre de vos projets. Avant chaque `check` et `zip`, le kit remplace ces noms par des astérisques de la même longueur (la taille du fichier ne change pas), conserve l'original dans votre profil en dehors du projet, et indique ce qu'il a nettoyé ; dans ses propres rapports, le nom est écrit `***anonymized***`. Rien d'autre dans un actif n'est touché.

**Règle de confidentialité (RGPD).** Le Règlement (UE) 2016/679 (le RGPD, en vigueur dans l'Union européenne) demande de ne traiter que les données personnelles nécessaires (minimisation des données, article 5(1)(c)) ; un nom d'utilisateur Windows, une adresse e-mail ou un chemin de dossier personnel dans un fichier que vous partagez est une donnée personnelle. Dans chaque texte que le kit écrit (rapports, listes, documents, journaux, messages de commit), un identifiant personnel est écrit `***anonymized***`. Dans vos propres actifs binaires, où la longueur du texte ne peut pas changer, le nom est écrasé par des astérisques de la même longueur (le fichier conserve sa taille). La règle s'applique UNIQUEMENT à vos propres fichiers : les actifs créés par Epic (bibliothèques, templates, contenu Fortnite et Engine) ne sont jamais touchés, pour éviter les problèmes avec l'éditeur et avec la validation d'Epic. Les données anonymisées sont exclues du champ d'application du RGPD (considérant 26). Ceci n'est pas un conseil juridique.

## Ce qu'Epic demande pour un téléchargement Fab

D'après la documentation Fab d'Epic : pas de scripts Python dans l'archive ; noms d'actifs et de dossiers avec uniquement des lettres, des chiffres et des traits de soulignement ; chemins ne dépassant pas 140 caractères, en comptant le dossier de niveau supérieur du projet ; pas de dossiers `Saved` ou `Intermediate` ; testez le package dans un projet propre ; logiciels et actifs tiers déclarés dans la fiche ; un titre d'environ 30 caractères ou moins. Epic ne donne pas de dimensions d'image pour la fiche, vérifiez donc les pages Fab actuelles avant de créer des images.

## Structure de dossiers que l'agent doit suivre

À l'intérieur de `Content/<Product>/`, chaque type d'actif possède son propre dossier, et le kit le vérifie lui-même (station 1, pas de coche à la main). Exemple d'un produit fini :

```
CurrencySystem/
  Documentation/  FabListing/
  Material/  (CustomizableMaterial, Glint, MaterialInstance, UI_C, ui_Font)
  Texture/  Widget_ui/  Player_ui/  Verse_device/  custom_popups/  Custom_mat/
```

- **Aucun actif ne traîne librement** dans le dossier du produit, et **aucun dossier ne mélange les types** (un widget parmi des matériaux). Le type est lu à partir du préfixe Epic : matériaux `M_`, `MI_`, `MF_`, widgets `WBP_`, textures `T_`, maillages `SM_`, blueprints `BP_`. Les noms sans préfixe connu ne sont pas jugés.
- **Chaque déplacement ou renommage laisse un redirecteur.** L'agent exécute *Fix Up Redirectors* sur le dossier du produit juste après. Le kit trouve les restes dans les fichiers et échoue sur "No redirectors left in the folders", en nommant chacun d'eux.
- Les deux règles se trouvent également dans le texte de début de session de l'agent et dans la skill `fab-product` (règles 12 et 13).

## Documents : map et Fab côte à côte

| | Projet Map | Produit Fab |
|---|---|---|
| Kit installé dans le projet | Oui | **Non, jamais** |
| Documents du projet | `Claude/docs/` (spec, status, roadmap, bugs, map, handoff, dev log) | `Documentation/` et `FabListing/` (faits par `fab_pack.py docs`) |
| À qui sont destinés les documents | Vous et les agents | Le client et la fiche Fab |
| En-têtes Verse | Résumé, date, version ; changements dans le log | Même règle pour le code que vous écrivez |
| Fichiers Python et kit dans le package | Inoffensifs | **Interdits** |

## La page Status d'un produit Fab (1.123)

Dans un produit Fab, la page Docs ne montre pas le parcours d'une map. Ses flèches correspondent aux huit stations de la checklist ci-dessous, chacune indiquant combien de vérifications sont vertes ; la barre en dessous constitue le verdict (pourcentage, réussites, échecs, à faire, vos vérifications) ; un clic sur une station liste ses vérifications avec l'état, qui les effectue, la preuve et ce qu'il faut faire. Une vérification échouée rend sa station rouge. Pour cocher une de vos vérifications ou coller la validation UEFN, utilisez la page Checklist.
## La page Checklist

Dans la console d'un produit Fab, un onglet **Checklist** apparaît (les autres projets ne l'ont pas). Il regroupe chaque vérification dans huit stations : Project, Content, Build (build Verse, validation UEFN et les performances mesurées avec `/performance` dans une session de jeu), Listing, Docs (README, AUTHOR, SETTINGS, listing et déclaration de tiers, chacun avec son compte de TODO), Extra (calcul de mémoire et release privée, un tour de validation supplémentaire), Zip et Submit. Les textures sont lues depuis l'éditeur ouvert par le kit ; les vérifications qui ne s'appliquent pas (audio sans son, appareils et boucle de jeu sans code Verse) s'ignorent elles-mêmes. Chaque ligne indique ce que le kit a examiné et ce qu'il faut faire ; l'étiquette indique qui le vérifie : le kit, l'éditeur (un enregistrement depuis UEFN), vous, ou "extra" (une vérification ajoutée après un rejet). Le verdict affiche NOT READY tant que quelque chose bloque l'upload, avec une barre et le pourcentage de vérifications réussies.

Les lignes que vous seul pouvez juger ont une case : cochez-la quand vous avez effectué la vérification. Pour la validation UEFN, exécutez-la dans UEFN avec **Skip Fix-up**, copiez le résultat et collez-le dans la case de la station 3 ; le kit compte les erreurs et les avertissements et conserve l'enregistrement. Démarrez la page avec `fab_lab.py console <project>`, comme pour les leçons. Rien n'est écrit dans le projet.

![La page Checklist d'un produit Fab (données de démonstration)](images/shot-fab.png)

## Le helper Fab (version 1.109)

Demandez dans le chat la compétence **fab-product**, ou exécutez le helper vous-même. Il se trouve dans votre profil (`~/.claude/hooks/fab_pack.py`), jamais dans le projet, et ne nécessite aucun kit dans le projet.

| Commande | Ce qu'elle fait |
|---|---|
| `python fab_pack.py check "<project>"` | Vérifie le package par rapport aux règles d'Epic et liste ce qui bloque l'upload, les avertissements et les notes. Les chemins sont comptés comme `<ProjectName>/Content/<path>`. |
| `python fab_pack.py docs "<project>"` | Affiche les documents qu'il créerait. Ajoutez `--apply` pour les écrire. |
| `python fab_pack.py grid "<images folder>" [out.png]` | Place les images d'un dossier (les captures pour le listing) dans une grille panoramique sur un fond uni. Options `--cols`, `--size`, `--bg`. Nécessite Pillow. |
| `python fab_pack.py zip "<project>"` | Écrit `<ProjectName>.zip` à côté du projet, un dossier racine, sans `.py`, `Saved`, `Intermediate`, ou fichiers de kit. Il refuse si les noms ou les chemins sont incorrects. |

### Style des fichiers Verse

Dans un produit Fab, chaque fichier Verse commence par un en-tête manuel (ce qu'il fait, pourquoi il est utile, configuration rapide, bon à savoir, version et date) et termine l'en-tête par votre bloc de signature : auteur, art ASCII et liens. Enregistrez le bloc une fois à partir d'un fichier terminé avec `python fab_pack.py signature save <file>` (il est conservé dans votre profil, jamais dans un projet) ; `python fab_pack.py header <Name>` affiche un nouvel en-tête avec celui-ci, et `check` avertit quand une partie de l'en-tête ou la signature manque. Cela s'applique uniquement aux produits Fab, pas aux cartes.

### Où vont les fichiers

Fab veut le **projet entier zippé**, donc chaque fichier généré vit à l'intérieur de `Content`, dans le dossier qui contient les assets du produit (`Content/<Product>/`). Le helper choisit le dossier Content avec le plus de fichiers (jamais `Collections`, `Developers` ou une bibliothèque tierce telle que `VerseUIKit`) ; utilisez `--product NAME` pour en choisir un autre. Si une ancienne version a laissé `Documentation/` ou `FabListing/` à côté de `Content`, `docs --apply` les déplace à l'intérieur (rien n'est écrasé) et renomme `third-party.md` en `third_party.md`, car les noms à l'intérieur de l'archive ne doivent pas contenir de trait d'union.

### Les deux dossiers

- **`Documentation/`** (à l'intérieur de `Content/<Product>/`, voyage avec le produit) : `README.md` (configuration et utilisation, avec des champs TODO pour vous), `SETTINGS.md` (généré à partir des paramètres `@editable`, leurs valeurs par défaut et la note `#` au-dessus de chacun, plus le résumé de chaque fichier Verse ; régénéré uniquement tant qu'il porte le marqueur généré, donc vos modifications manuelles sont conservées).
- **`FabListing/`** (à l'intérieur de `Content/<Product>/` également : Fab prend le projet entier, donc les textes du listing voyagent dans l'archive ; copiez-les dans le portail) : `listing.md` (titre, description, tags, détails techniques), `third_party.md` (assets et bibliothèques à déclarer, par exemple le Verse UI Kit d'Epic). Les images du listing sont faites à la main.

Les documents existants ne sont jamais écrasés. Rien n'est écrit sans `--apply`.

### Images pour le listing

Prenez les captures dans l'éditeur (la compétence utilise les recettes (éprouvées sur une version antérieure de UEFN) et le lab guard), gardez-les au format PNG dans `FabListing/images/`, puis exécutez `grid` pour créer l'image panoramique. Epic ne donne aucune taille d'image : vérifiez les pages Fab actuelles avant de choisir `--size`.

### Pas partie du kit

Le raccourcissement des chemins trop longs et la vérification des licences tierces se font à la main : `check` liste les chemins dépassant la limite et le contenu tiers, et vous décidez de ce qu'il faut renommer ou déclarer.
