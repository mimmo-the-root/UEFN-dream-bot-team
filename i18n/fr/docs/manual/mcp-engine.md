<!-- i18n: lang=fr source=docs/manual/mcp-engine.md reviewed=no srcsha=59ec5c500414 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../../docs/manual/mcp-engine.md">docs/manual/mcp-engine.md</a>.</em></p>

# Le moteur MCP

Le serveur MCP d'UEFN est le moyen par lequel les agents lisent et modifient ce qui se trouve dans UEFN : appareils du niveau, widgets, fichiers Verse, assets, et même une session en cours. C'est le moteur sous presque tout ce que fait le kit, et il grandit vite.

## Pourquoi le kit le cartographie

Epic ajoute des outils au MCP plus vite qu'il ne les annonce. Un outil que personne ne connaît est un outil que personne n'utilise. Sur la première carte complète, réalisée sur UEFN 42.40, le serveur proposait **28 toolsets et 388 outils**, alors que les contrats d'outils du kit en documentaient **6**. Cela fait moins de 2 %.

Le kit fait donc deux choses : il prend une carte complète du MCP, et à partir de là il vous dit ce qui a changé.

## Ce qu'il contient aujourd'hui

Ces familles ont été vues sur la première carte. L'usage en lecture seule est toujours permis ; tout ce qui écrit, sauvegarde, construit ou démarre une session vous demande d'abord.

| Famille | Ce qu'elle peut faire |
|---|---|
| Devices | Lire et régler les propriétés, le câblage et les événements des appareils ; placer des appareils. |
| Widgets (UMG, champs Verse, liaisons de vues, animations) | Lire les arbres et les champs des widgets, créer et modifier des widget blueprints. |
| Verse | Lister et écrire des fichiers Verse, construire le projet. |
| Sessions | Démarrer une session, envoyer des modifications, lire les journaux des clients. |
| Scene graph | Entités et leurs composants. |
| Editor | Capturer la fenêtre d'affichage, lire les journaux, lancer des lots d'appels. |
| Assets | Matériaux, Niagara, physique, tables de données et de courbes, textures, maillages. |

La plupart de cela **n'est pas encore utilisé par le kit**. La lecture des arbres de widgets a fonctionné au premier test ; l'écriture est exposée mais reste à essayer. Démarrer une session, lire les journaux des clients et capturer la fenêtre d'affichage semblent être la voie vers des playtests et des captures d'écran automatiques, mais c'est une supposition d'après les noms des outils, pas quelque chose de prouvé.

## Le kit la cartographie tout seul

Vous n'avez rien à faire. À chaque démarrage de session, le kit vérifie en une fraction de seconde si le MCP d'UEFN répond. Si c'est le cas, et si la dernière carte complète date de plus de six heures, il cartographie tout le MCP en arrière-plan et teste les outils sûrs. Entre deux cartes complètes, il fait un examen plus léger (seulement la liste des outils, au plus toutes les dix minutes) et compare une empreinte de tout le catalogue avec celle qui est enregistrée : si Epic a modifié quoi que ce soit sans version ni numéro de release, la carte complète se lance tout de suite. Cela ne coûte aucun jeton d'IA et ne retarde jamais la session. Si UEFN est fermé, il reste silencieux et réessaie la fois suivante.

**Ce que montre la page Knowledge (Editor tools).** Une case Autodiscovery compte ce qui a été trouvé depuis la première carte : les outils juste découverts (7 et 30 jours), reformulés, et les derniers outils nouveaux avec le jour où ils ont été vus pour la première fois. Un outil qui a seulement changé de nom n'est pas nouveau : il est rapproché de l'ancien (même description, mêmes arguments, ou la table de noms livrée avec 43.00) et garde son jour de première vue.

**Les outils renommés sont-ils encore valables ?** Un outil renommé avec la même description et les mêmes arguments est le même outil : ses recettes restent valables. Une mise à jour ne demande pas de tout retester. Seule une recette qui envoie un argument disparu, ou dont l'outil a disparu, apparaît comme **does not work**. Les nouveaux outils commencent à **not tried yet** et les outils d'écriture ne sont jamais appelés en masse.

Le kit enregistre :

- la **carte**, un catalogue lisible regroupé par toolset, avec une estimation lecture ou écriture pour chaque outil, s'il a été testé, et une marque sur ceux que le kit utilise déjà ;
- les **nouvelles** : les outils ajoutés, supprimés ou modifiés depuis la dernière carte, avec une ligne sur ce que fait chaque nouvel outil ;
- l'**historique** : la carte précédente, et une ligne dans un journal des modifications pour chaque changement, avec la date et la version d'UEFN.

Cela fonctionne tout seul, qu'une nouvelle version du kit soit publiée ou non : cela lit votre UEFN, et non le dépôt du kit.

Le MCP appartient à UEFN, pas à un projet ; il y a donc **une seule carte pour tous vos projets**. Elle vit dans `.claude\skills\mcp-tool-contracts\references\map\` dans votre dossier utilisateur. Les descriptions qu'elle contient sont le texte d'Epic ; ce dossier reste donc sur votre ordinateur et n'est jamais publié ni copié dans un projet.

## Les tests

Le kit teste aussi le MCP, en toute sécurité. Il n'appelle que les outils en lecture seule (le serveur l'indique, ou le nom commence par get, list, find, describe, query, search, count, is ou has) et qui n'ont besoin d'aucun argument. Les outils d'écriture ne sont jamais appelés. Chaque résultat est enregistré, et un outil qui fonctionnait la fois précédente et échoue maintenant est signalé comme **ayant cessé de fonctionner** : c'est ainsi que vous remarquez une mise à jour d'UEFN qui a cassé quelque chose avant que cela ne casse votre session.

Vous pouvez voir les chiffres sur la page **Knowledge** de la console, dans la section UEFN MCP : combien d'outils ont une recette sur le total, et combien de ces recettes sont éprouvées (recalculé à chaque carte, pour que vous voyiez le nombre croître à mesure que des recettes sont ajoutées), ce que les tests ont trouvé, et les dernières nouvelles.

## Comment les agents l'utilisent

Le coder, l'agent QA et l'agent bootstrap sont avertis : avant de faire quoi que ce soit via UEFN, cherchez dans la carte (`mcp_map.py --find` suivi de quelques mots) et préférez un outil conçu pour l'usage à un contournement. Ils ne devinent jamais un nom d'outil. Quand la carte trouve des nouveautés au démarrage d'une session, l'agent vous indique en deux lignes ce qui est nouveau et ce que cela pourrait apporter à vos cartes, et ne fait que proposer.

## Remarquer ce qui a changé

La carte se rafraîchit toute seule, donc les nouveautés arrivent à la prochaine session ouverte après que UEFN a été ouvert. `/mcp-snapshot` fait la même chose tout de suite si vous ne voulez pas attendre. `/kit-doctor` ajoute une note quand il n'y a pas encore de carte, ou quand UEFN n'a pas été ouvert depuis un mois. C'est une note, jamais un problème.

## Recettes après une nouvelle version d'UEFN

Quand UEFN modifie un outil, les recettes qui l'utilisent restent telles quelles tant qu'un appel réel ne dit pas le contraire. `python Claude/hooks/recipes_status.py --stale` liste toujours les recettes dont l'outil a changé ou a été supprimé, à partir de l'historique enregistré de la carte, pour qui veut les rejouer avec la garde du laboratoire.

## Ce qui se passe avec les nouveautés

1. L'agent vous dit ce qui est nouveau et à quoi cela pourrait servir. Rien ne change à cause de cela sans votre oui.
2. Quand un outil s'avère utile, il entre dans les contrats d'outils du kit, pour que chaque agent utilise le même, de la même façon.
3. Les outils sur lesquels le kit s'appuie sont listés dans `Claude/reference/mcp-known-tools.json` ; c'est sur cette liste que repose le compteur « kit uses ».

> **Warning** Les outils d'écriture modifient votre projet. N'enregistrez que les chemins que vous avez modifiés : une liste vide enregistre chaque asset non sauvegardé du projet, y compris un travail que vous ne vouliez pas enregistrer. Les agents sont avertis de cela, et il vaut la peine que vous le sachiez vous-même.

> **Note** Si UEFN est fermé ou si le MCP est injoignable, la carte n'est pas faite et rien n'est deviné. Une ancienne carte vaut mieux qu'une carte inventée.

## Le laboratoire d'exploration

Pour savoir ce que fait vraiment un outil, le kit dispose d'un module de laboratoire (`Claude/hooks/mcp_lab.py`). Un agent l'utilise pour appeler n'importe quel outil MCP ; chaque appel est écrit dans `Claude/logs/explore-ledger.jsonl`, et les règles de sécurité vivent dans le code, pas dans une demande.

- **Dans un vrai projet**, le laboratoire n'écrit qu'à l'intérieur d'un dossier `KitTest`, demande un interrupteur pour les outils de niveau et de session de jeu, et ne supprime jamais rien.
- **Dans un projet de laboratoire** (un projet propre que vous pouvez jeter), vous réglez `LAB_AGGRESSIVE=1` et `LAB_ROOT=/<project name>` et vous créez le fichier `Claude/LAB-PROJECT.txt`. Le laboratoire ne démarre que si ce fichier existe et si le niveau ouvert se trouve réellement dans ce projet. Il peut alors supprimer, placer des appareils, lancer des sessions de jeu, modifier du Verse et exécuter du Python. Il ne ferme ni ne redémarre jamais l'éditeur et ne touche jamais à un chemin disque en dehors du projet.

Ce qu'une exploration trouve est écrit une fois, par domaine, dans le kit (`mcp-tool-contracts/references/areas/`), pour que personne ne refasse le travail. La mission à donner à l'explorateur se trouve dans `mcp-tool-contracts/references/exploration-mission.md`.

## Appels que le kit refuse

Deux lectures sont connues pour être énormes : `find_assets` sans filtre (environ 120 Mo, la connexion à l'éditeur se ferme) et `GetLogEntries` avec `maxEntries` à 0 et sans motif (environ 2,4 Mo). Un hook (`mcp_heavy_guard.py`) les refuse avant qu'elles n'atteignent l'éditeur et indique ce qu'il faut passer à la place : un `folder_path` plus un `name`, un `asset_type` ou des `tags`, ou un `pattern`. Cela ne coûte rien et ne peut pas être contourné ; le propriétaire peut le désactiver avec `UEFN_KIT_GUARD=0`.

## Les longues batteries

Dans un projet de laboratoire, le kit peut tester tout le jeu d'outils sans que personne n'écrive un test par outil. `Claude/hooks/mcp_cover.py` lit le schéma d'entrée et de sortie de chaque outil, repère quels outils produisent quel type d'objet (un outil qui renvoie un widget blueprint peut fabriquer la fixture dont a besoin un autre outil), construit ces fixtures, et appelle chaque outil, en plusieurs passes. Les outils destructifs passent en dernier, et les outils de listage sont limités à un dossier de test pour ne pas renvoyer tout le moteur. Le résultat est `Claude/docs/mcp/COVERAGE.md` : combien d'outils ont répondu, combien sont vivants mais ont encore besoin d'une recette, et quels types d'objets nous ne savons pas encore créer.

Trois autres suites répètent des opérations pour trouver ce qu'un appel isolé cache : `soak` répète plusieurs fois créer, modifier, compiler, sauvegarder et supprimer, et avertit si l'éditeur ralentit ; `session` exécute la boucle de session de jeu plusieurs fois avec des temps mesurés, et arrête toujours la session ; `mapcheck` confirme que la carte sauvegardée correspond encore au serveur.

`Claude/hooks/mcp_queue.py` les lance les unes après les autres. Démarrez-le dans un second terminal : il attend, sans dépenser aucun jeton, la fin de l'exploration, puis lance les quatre suites et écrit `QUEUE-REPORT.md`.

## Quelle est la fiabilité d'une recette ?

Chaque outil et chaque recette a l'un de trois états : **works**, **does not work** ou **not tried yet**. Une recette fonctionne quand ce type exact d'appel (même outil, mêmes noms d'arguments, mêmes interrupteurs ; le texte et les nombres ne comptent pas) a réussi pendant un travail réel. Les appels d'exploration au laboratoire ou des longues batteries ne comptent pas.

**Une preuve expire-t-elle ?** Non. Un outil ou une recette est dans l'un de trois états : **works**, **does not work** ou **not tried yet**. Une mise à jour d'UEFN ou du kit ne change pas l'état et ne demande aucun retest. Un appel réel ultérieur qui échoue le fait passer à *does not work* ; une réussite réelle ultérieure le rétablit. La version d'UEFN de chaque appel est toujours écrite dans le journal de travail, comme simple donnée.

Vous n'avez rien à faire. Chaque appel de vos agents à UEFN pendant un travail réel est noté par un petit hook (`Claude/hooks/mcp_work_log.py`) dans `Claude/logs/explore-ledger.jsonl`, sur votre ordinateur seulement. La preuve est aussi gardée dans votre profil (`~/.claude/mcp-evidence.json`, seulement les noms des champs), donc supprimer un projet ne la perd pas. `python Claude/hooks/recipes_status.py --report` affiche où vous en êtes et n'écrit rien. L'onglet Knowledge montre la même chose dans la carte des outils UEFN MCP. Une preuve faite dans un projet compte aussi dans tous les autres projets du même ordinateur, à condition que la version d’UEFN soit la même.

Pour partager ce que vous avez éprouvé, ouvrez l'onglet Knowledge (Contribute to the community est activé par défaut) et appuyez sur **Contribute** à côté de *UEFN MCP evidence* dans *To share*. La case *Nouvelles recettes à publier*, dans *Editor tools*, liste les recettes que votre travail a prouvées, avec leur état et les boutons **Keep private** / **Promote all**. Vous voyez le JSON exact, puis vous terminez sur GitHub avec votre propre compte ; le kit n'envoie rien. (Depuis un terminal, `recipes_status.py --export out.json` produit le même fichier.) Le fichier ne contient qu'un compte par recette (combien de fois elle a fonctionné, combien ont échoué, la dernière courte erreur). Il n'a ni arguments, ni chemins, ni noms de projets, donc il ne peut pas révéler vos îles. Le mainteneur fusionne les comptes de nombreuses personnes et, avec `--apply --write`, marque les recettes comme éprouvées dans la version suivante. La batterie suivante saute les recettes déjà éprouvées, et une recette qu'elle rejoue avec ses propres arguments et qui fonctionne devient aussi éprouvée.

Vous pouvez aussi vous passer complètement des longues batteries : si assez de personnes partagent ce qu'elles ont éprouvé, les recettes deviennent éprouvées version après version. Les batteries ne font que l'accélérer. À chaque version, seule une exécution de validation faite via l'enveloppe gardée (`mcp_lab.py`) sur la version d'UEFN que le kit cartographie à ce moment peut rendre une recette éprouvée pour tout le monde ; un appel fait pendant un travail ordinaire ne le fait jamais.

## Comment un appel est fait, et ce qui se passe quand il échoue

**Les arguments viennent du serveur.** Avant un appel, le kit compare les noms des arguments avec le schéma publié par le serveur. Un nom manquant ou erroné reçoit sur votre ordinateur une ligne qui dit comment corriger : rien n'est envoyé et aucune longue erreur ne revient.

**Un appel échoué n'est pas répété tel quel.** Après un rejet, le même appel avec les mêmes arguments est retenu 24 heures (le frein de répétition) : changez les arguments ou corrigez la cause. La compilation n'est jamais retenue (son résultat dépend de vos fichiers, pas des arguments), et réessayer un appel retenu ne relance pas les 24 heures.

**Une chose se répare toute seule.** Au laboratoire, si une lecture est refusée parce qu'il faut d'abord ouvrir quelque chose (une séquence par exemple), le kit l'ouvre, relance la lecture une fois et retient l'étape. Les écritures ne sont jamais répétées d'elles-mêmes.

**Ce qui est noté.** Un appel du travail réel qui atteint l'éditeur va dans un journal local comme répondu ou rejeté. Le programme de laboratoire note aussi les appels qu'il refuse et ceux sans réponse, avec la raison. Un appel arrêté par la protection avant de partir n'est pas envoyé : la raison s'affiche aussitôt. `Claude/hooks/mcp_lessons.py` liste les erreurs qui reviennent.

**Dernier test réel (UEFN 6.0.0, 28 décembre 2026).** Lors du dernier passage sur les outils pas encore éprouvés, 41 sont restés sans appel réussi. Les causes : un objet qu'UEFN n'autorise pas, un objet que l'éditeur ne voit pas quand on le passe par son nom, un risque connu de plantage, ou une étape qu'une personne doit faire dans l'éditeur.

| Toolset | Outils sans appel réussi |
|---|---|
| ControlRigSequencerEditorLibrary | 10 |
| SequencerAnimToolsEditorLibrary | 6 |
| MovieSceneSectionExtensions | 4 |
| MovieSceneSequenceExtensions | 3 |
| WidgetBlueprintEditorSubsystem | 3 |
| LevelSequenceEditorSubsystem | 3 |
| SessionToolset | 2 |
| PCGToolset | 2 |
| PCGEditorSubsystem | 2 |
| MetaSoundAuthoringToolset | 1 |
| MovieScenePropertyTrackExtensions | 1 |
| VerseFieldsToolset | 1 |
| ProfilerToolset | 1 |
| CanvasToolset | 1 |
| MVVMToolset | 1 |

## Quand UEFN se ferme ou plante

`Claude/hooks/uefn_session.py` indique ce que fait UEFN et, seulement après un plantage, peut le relancer. Il suit une idée de pont d'éditeur open source ; la mention de la licence se trouve dans les mentions tierces du kit.

- `python Claude/hooks/uefn_session.py status` ne fait qu'observer, il ne modifie jamais rien. Il lit le journal de l'éditeur, les programmes en cours et les deux ports, et répond l'un de : not running, starting, hub (l'écran d'accueil), opening, project open, closing, another project open, open failed, crash dialog.
- `python Claude/hooks/uefn_session.py recover` relance le projet. Il refuse à moins que tout ceci soit vrai : aucun éditeur n'est en cours, la dernière exécution s'est terminée par un plantage, vous l'avez activé (`auto-recover: yes` dans `Claude/LAB-PROJECT.txt`, ou `UEFN_AUTO_RECOVER=1` ; désactivé par défaut), c'est le même projet, et il n'a pas déjà essayé deux fois dans les 30 dernières minutes. `--wait 180` attend que le projet soit de nouveau ouvert (environ une minute en pratique).
- Une fermeture normale n'est pas un plantage. Un éditeur tué est un plantage. La fenêtre de plantage du rapporteur d'Epic à côté d'un éditeur sain n'est pas non plus un plantage.
- **Un éditeur en marche n'est jamais fermé ni tué par un agent.** Si UEFN s'arrête sur l'écran d'accueil, l'agent vous le dit et vous ouvrez le projet. Pour l'éviter, réglez UEFN pour ouvrir le dernier projet au démarrage : `python Claude/hooks/uefn_session.py set-load-on-startup LastProject` (seulement quand UEFN est fermé ; une sauvegarde est gardée).

## UEFN 43.00 : 807 outils, nommés un par un

Avant que la première carte n'existe (une installation neuve), la carte Editor tools le signale : la liste des outils livrée avec le kit est la référence 43.00, et la liste de votre propre UEFN est lue depuis la passerelle à la première connexion.

Aujourd'hui, le serveur d'UEFN 6.0.0 propose **109 toolsets et 1676 outils** (668 en lecture, 905 en écriture et 103 en exécution selon le accessMode du serveur lui-même). Cette section raconte 43.00.

Sur 43.00, le serveur propose **807 outils dans 24 toolsets**. Chaque outil a son propre nom pour Claude Code (`mcp__unreal-mcp__<Toolset>_<Tool>`) au lieu d'un seul `call_tool` générique ; les scripts sont asynchrones (`async def run()` avec `await execute_tool(...)`) ; les noms d'arguments sont en camelCase et le filtre de `FindAssets` est imbriqué. Les gardes du kit, la console et les recettes lisent les deux formes, ancienne et nouvelle, et une table livrée (`mcp-names-43.json`) relie les anciens noms d'outils aux nouveaux, pour qu'une recette ou une preuve ne soit pas perdue quand un outil est seulement renommé. UEFN est aussi le conteneur d'autres outils de l'éditeur Unreal (MetaSound, Niagara, PCG, Sequencer, MetaHuman et plus) : ils apparaissent comme des toolsets du même serveur et sont couverts comme le reste.

**Une mise à jour silencieuse est remarquée.** Le serveur 43.00 n'annonce aucune version, donc le kit compare une empreinte de tout le catalogue et trouve les renommages (même description, ou même nom avec une autre casse ou des tirets bas), les nouveaux outils avec leur date de première vue, les outils reformulés et les outils supprimés, même entre deux versions d'UEFN. Un examen léger de la liste des outils tourne au plus toutes les dix minutes ; la carte complète et les tests ne se lancent que lorsque l'empreinte a changé.

**Dois-je tout retester après un renommage ?** Non. Un outil seulement renommé, avec la même description et les mêmes noms d'arguments, garde sa preuve. Une recette apparaît comme **does not work** seulement si un argument qu'elle envoie, ou son outil, a disparu.

**Outils qui arrêtent l'éditeur.** Un outil qui a fermé la connexion ou planté l'éditeur est placé sur une liste d'évitement (`mcp-avoid.json`, plus une liste que la carte apprend sur votre ordinateur). La garde le refuse, les tests de sécurité le sautent, et seul vous pouvez le retirer après l'avoir essayé dans un projet jetable. Les outils qui attendent que vous agissiez dans la fenêtre d'affichage (comme le dessin de spline PCG) sont aussi sur la liste. `tests/test_guard_names.py` vérifie, hors ligne et contre la carte enregistrée, que chaque nom d'outil de la liste d'évitement, des indices de refus et des recettes existe encore ; un nom disparu est supprimé des fichiers de garde, ou listé avec une raison dans `guard-names-allowlist.json`. `kit_doctor` affiche le résultat en une ligne.

**Les arguments obligatoires viennent du serveur (1.124.86).** Avant un appel, le kit vérifie les arguments que le propre schéma d'entrée du serveur marque comme obligatoires, pour les noms d'outils actuels (UEFN 6.0.0 : 1676 outils, dont 1427 avec des arguments obligatoires ; `python tools/build_required_args.py <schemas.json>` reconstruit la table). Un argument manquant est refusé avec une ligne qui dit quoi ajouter. Un outil dont le kit ne connaît pas le schéma est laissé passer et noté une fois par jour dans `Claude/logs/mcp-preflight-ledger.jsonl`. La liste d'évitement contient aussi les noms de 6.0.0 : là où l'ancien outil n'existe plus, ses outils les plus proches de 6.0.0 sont bloqués jusqu'à ce que vous les essayiez dans un projet jetable.

**Un agent par domaine.** Dix agents possèdent chacun une tranche des outils (lectures de l'éditeur, niveau et PCG, assets, appareils, entités Scene Graph, Verse et sessions, interface, effets et audio, profilage, Sequencer), donc deux d'entre eux n'écrivent jamais dans l'éditeur en même temps. `python Claude/hooks/mcp_owner.py Toolset/Tool` indique qui possède un outil ; un outil qu'Epic ajoute demain appartient à la session principale jusqu'à ce qu'une règle nomme son propriétaire.

**Les skills propres à Epic.** Le serveur liste une trentaine de skills qui lui sont propres. Le kit ne les copie pas : `uefn-epic-skills` indique quand en lire une en premier et ce que le kit ajoute (quoi décider et quoi prouver).

## Pièges connus de UEFN 43.00

- Une séquence de niveau créée via le MCP n'est pas sauvegardée toute seule ; un redémarrage de l'éditeur la fait perdre. Sauvegardez-la, ou reconstruisez-la.
- Certains outils arrêtent l'éditeur quand on les appelle avec des arguments inventés, et les arguments d'exemple d'une carte sont inventés. Appelez un outil avec de vrais arguments, issus d'une lecture, ou sur une fixture conçue pour lui.
- Les positions sont affichées en LUF, mais les outils attendent du XYZ du moteur.
- Le filtre de classes du projet refuse certaines classes (un simple acteur de maillage statique, par exemple) ; utilisez un acteur simple avec un composant.
- Un preset ou un builder qui lit un asset situé en dehors du projet est refusé par la garde du laboratoire : copiez d'abord l'asset dans le laboratoire.
- Les fonctionnalités expérimentales (le pipeline de santé et de dégâts, les PNJ modèles, `timer`, `playable`, le splat gaussien) rendent une île impossible à publier.

## Pièges connus de UEFN 42.20

Ils sont aussi écrits dans les skills, pour que les agents les évitent.

- **Lecteurs de maillages statiques qui plantent l'éditeur :** `get_lod_count`, `get_number_verts`, `get_num_triangles`, `get_num_sections` et `agg_geom.export_text()`. Ne les appelez pas.
- **Schéma d'entrée dynamique :** `GetDynamicInputSchema` a une fois planté l'éditeur sur une entrée qui n'était pas dynamique. Ne l'utilisez que sur une entrée dynamique vérifiée.
- **Composants d'interface :** `AddUIComponent` n'accepte que les classes que le projet autorise ; toute autre classe répond « is not permitted in this project ».
- **« Overwrite Existing Object » :** créer un asset avec un nom qui existe déjà ouvre une fenêtre qui attend un clic et bloque le MCP. Choisissez un nouveau nom, ou vérifiez d'abord qu'il n'existe pas.
- **Outils marqués `[experimental]` :** demandez au propriétaire avant de les utiliser ; la carte les affiche comme « ask the owner first ».
- **Éditeur en arrière-plan :** certains appels attendent que la fenêtre d'UEFN soit au premier plan. Si un appel reste bloqué, dites-le au lieu de réessayer en boucle.
- **Revision Control déconnecté :** `StartSession` échoue avec « Validation failed » et le MCP peut se bloquer. Reconnectez-le d'abord.
- **Un appel qui modifie quelque chose et expire :** il a peut-être réussi. L'agent lit l'état de l'éditeur avant toute nouvelle tentative, pour ne pas créer un second appareil, une deuxième entité, un second fichier ou une seconde session.
- **`save_assets` sans liste d'assets** sauvegarderait chaque asset non sauvegardé du projet. La garde du kit le refuse ; l'agent nomme les assets qu'il a modifiés.
- **Mesurer les maillages sans le plantage :** lisez le tag du registre d'assets `Triangles`, `static_materials`, la boîte englobante ou les réglages Nanite au lieu des lecteurs qui plantent.
- **D'autres appels qui plantent l'éditeur :** la commande console `EDIT COPY` sans contexte de monde, et l'ouverture d'un éditeur d'asset depuis Python.
- **Appels qui ont besoin d'un panneau :** un appel comme `SelectAssets` peut expirer quand le panneau dont il a besoin (le Content Browser) n'est pas ouvert ou pas prêt. D'autres outils accusent le réglage « Use Less CPU when in Background » ; dans notre test, l'appel a répondu en 1,4 s avec une autre application au premier plan, donc vérifiez d'abord le panneau.
- **Rotations :** passez un rotateur par son nom (roll, pitch, yaw), jamais par position ; l'ordre (roll, pitch, yaw) fait tourner un acteur dans le mauvais sens.
- **UEFN 42.40 pose deux nouvelles questions** qui bloquent l'éditeur tant que vous n'avez pas répondu : une demande de confiance à l'ouverture d'un projet et un avis pour activer Python Editor Scripting.

## Découverte et batterie de tests (R17)

Le kit ne fait pas que cartographier les outils ; il les essaie. La première carte complète du serveur en direct contenait **807 outils dans 24 toolsets**, et une seconde carte, plus tard, a trouvé les mêmes 807 outils, donc rien n'a eu besoin d'être réparé ce jour-là.

- **Batterie en lecture seule.** Les 358 outils en lecture seule ont tous été appelés une fois avec des arguments vides : 69 ont répondu, 253 demandaient des arguments, 10 ont échoué faute de séquence ouverte ou de session, 20 ont été sautés volontairement et 6 n'étaient pas dans la liste en direct. Le contrôle qui lance les 30 appels standard du kit a donné le même résultat avant et après (21 sur 30 réussis).
- **Les scripts économisent la lecture.** Le même travail, fait en 5 scripts au lieu de 52 appels directs, a renvoyé 9 658 caractères au lieu de 185 086 (-94,8 %).
- **Les recettes se réparent seules.** Quand un outil change un nom d'argument, l'outil de réparation fait correspondre l'ancienne recette au nouveau nom, met en file une seule revérification en direct, et marque comme non fonctionnelle une recette qui ne peut pas être sauvegardée, pour qu'elle ne soit plus jamais renvoyée. Sur de vraies recettes, cela n'a pas encore tourné : non mesuré.
- **Pas encore testé.** Les 411 outils d'écriture (ils ont besoin d'un niveau de brouillon et d'assets de test) et les 253 outils qui ont besoin de vrais arguments. Les 38 outils dangereux restent intacts. La liste avec la raison de chacun se trouve dans `docs/R17-REPORT.md` et `docs/MCP-OPEN-TESTS.md`.

## La forme passerelle (MCP-1A)

Certaines versions d'UEFN ne montrent que quatre outils (`call_tool`, `describe_tools`, `describe_toolsets`, `list_toolsets`) et gardent les vrais outils dans des toolsets : mesuré 109 toolsets et 1676 outils. La carte les lit avec `list_toolsets` et `describe_toolsets` (au pluriel, une liste de noms, 12 par requête) et enregistre chaque outil avec son nom de toolset et son nom d'outil séparés, car `call_tool` prend `toolset_name` et `tool_name` séparément et répond « not found » pour un nom précédé de son toolset. Seules des lectures sont faites.

La lecture, l'écriture et l'exécution viennent de l'`accessMode` du serveur ; le nom de l'outil n'est utilisé que lorsque le serveur n'en donne aucun. Si le nom et le serveur ne concordent pas, l'outil compte comme écrivant et le kit ne l'appelle jamais. `python Claude/hooks/mcp_map.py --contrasts` liste ces outils (toolset, outil, ce que dit le nom, ce que dit le serveur) dans `Claude/logs/mcp-access-contrasts.md`. La page Editor tools affiche séparément la lecture, l'écriture et l'exécution.

## Recettes et la passerelle (MCP-1B)

`python Claude/hooks/recipes_map.py --report` contrôle chaque recette avec la carte enregistrée sans rien exécuter : outil présent, accessMode déclaré, noms d'arguments inchangés. Si seul le nom du toolset a changé, la recette est *renamed* ; si elle ne correspond plus, elle est listée dans `Claude/logs/recipes-to-replay.md` et apparaît comme **does not work**. `--apply` copie d'abord les recettes et le registre des appels éprouvés dans `Claude/logs/recipes-backup-<time>/`, puis renomme. Il ne marque jamais une recette comme éprouvée. Si un schéma est illisible, rien n'est écrit. Le kit lance aussi `--apply` de lui-même quand la liste des outils change, lors de l’actualisation en arrière-plan au démarrage d’une session.
