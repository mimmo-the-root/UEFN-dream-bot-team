<!-- i18n: lang=fr source=docs/manual/your-team.md reviewed=no srcsha=68ea7e0f12a8 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../../docs/manual/your-team.md">docs/manual/your-team.md</a>.</em></p>

# Votre équipe

Trente-cinq agents, chacun avec une mission étroite, pour que celui qui écrit ne soit jamais celui qui approuve.

Vous n'avez pas besoin de tous les retenir. Au quotidien, vous parlez à Claude, et il appelle le bon agent. Vous pouvez aussi en demander un par son nom.

## Comment appeler un agent

- En mots simples : *use the coder agent to add the respawn checkpoint*.
- Par son nom, ce qui garantit le passage de relais : `@"coder (agent)" add the respawn checkpoint`.
- Ou simplement décrire la tâche. Claude peut choisir l'agent d'après la description de chacun.

## Le parcours d'une tâche

Chaque modification suit les mêmes cinq étapes, affichées en direct sur la console :

1. **planner-docs** ouvre une tâche dans la feuille de route avec ses critères d'acceptation.
2. **intent-gate** vérifie que la tâche est assez concrète pour être construite sans deviner.
3. **coder** écrit le code et le compile.
4. **intent-reviewer** vérifie que le résultat correspond aux critères d'acceptation, ligne par ligne.
5. **compliance-reviewer** vérifie les règles mécaniques du kit : journalisation, nommage, autorité multijoueur, et ainsi de suite. Ce n'est qu'ensuite que **planner-docs** marque la tâche Done.

> **Note** Le coder ne ferme jamais sa propre tâche. Deux relecteurs indépendants doivent d'abord la valider.

## Les agents et leurs modèles

Le coût compte. Le kit place le modèle le moins cher sur le travail qui consiste surtout à contrôler ou à tenir les comptes, et le plus puissant là où il faut du jugement et du code.

| Agent | Modèle | Ce qu'il fait |
|---|---|---|
| project-bootstrap | Sonnet | À utiliser une fois, au début d'un projet : cartographie le code existant ou pose les questions pour un projet neuf. |
| planner-docs | Haiku | Possède la feuille de route et l'état. Ouvre et ferme les tâches. |
| intent-gate | Haiku | Vérifie que la tâche est claire avant qu'on écrive la moindre ligne de code. |
| coder | Sonnet | Écrit et corrige le code, dans une boucle compiler-corriger. |
| coder-prep | Sonnet | Aide interne : écrit une zone de code indépendante, en parallèle. |
| intent-reviewer | Sonnet | Première porte de revue : fait-il ce que la tâche demandait ? |
| compliance-reviewer | Haiku | Seconde porte de revue : suit-il les règles du kit ? |
| qa-regression | Sonnet | Trouve les régressions et les bugs non signalés après les modifications et les playtests. |
| release-gate | Sonnet | Feu vert ou rouge avant une version, à partir des documents du projet. |
| codebase-auditor | Sonnet | Audit indépendant de tout le code, à la demande. |
| skill-reflector | Haiku | Propose des leçons pour votre genre après un vrai playtest. |
| piece-orchestrator | Sonnet | Découpe une grosse tâche en petits morceaux et lance chacun dans une session courte et neuve (`/pieces`) ; un morceau en échec est redécoupé (jusqu'à 3 niveaux), puis tenté sur au moins 10 autres modèles gratuits, puis sauté : la série ne s'arrête jamais sur un échec. |
| learn-slicer | Sonnet | Interne : exécute UNE tranche de l'apprentissage de la carte (un lot de code, un lot de documents, les appareils, le blueprint) avec un contexte neuf ; démarré uniquement par `/learn-map`. |
| growth-manager | Sonnet | Tout ce qui fait trouver et jouer la carte : titres, miniatures, bandes-annonces, plans de lancement. |
| materials-expert | Sonnet | Audite et réutilise les matériaux du projet. |
| template-reader | Sonnet | Lit un modèle Epic, en lecture seule. |
| second-brain-librarian | Sonnet | Facultatif : tient un coffre Obsidian partagé de mécaniques réutilisables. |
| second-brain-trainer | Sonnet | Facultatif : un balayage délibéré du projet pour remplir ce coffre. |
| Explore | Haiku | Recherche et lecture en lecture seule : trouve des fichiers, lit des journaux, liste le contenu d'un dossier, résume de longs documents. À utiliser à la place d'un agent généraliste (qui tourne sur le modèle de la session et coûte environ dix fois plus pour la même lecture). Il ne modifie ni ne décide jamais. |
| second-brain-scout | Haiku | Aide interne du trainer : analyse une zone, en lecture seule. |

Haiku est le modèle léger et bon marché ; Sonnet est le plus puissant. Aucun agent n'utilise Opus.

> **Tip** Les agents qui ne font que contrôler gardent volontairement des rapports courts : leur rapport arrive dans votre session principale, l'endroit le plus coûteux où dépenser des mots.

## Les cinq sous-agents MCP

Cinq des trente-cinq sont des sous-agents (les trois marqués « Laboratoire d'exploration » ne sont pas installés dans votre profil) qui font le travail pratique via le MCP d'UEFN. Vous ne les appelez pas vous-même : le `coder` les appelle, une mission étroite chacun (environ 15 appels MCP, une réponse de 10 lignes au maximum), et assemble le résultat. Un seul d'entre eux écrit à la fois, car l'éditeur est une instance unique partagée.

| Sous-agent | Modèle | Mission |
|---|---|---|
| mcp-build | Haiku | Laboratoire d'exploration : écritures Verse, `BuildAll`, lots de scripts, dans un projet de laboratoire jetable. Non utilisé pour construire votre jeu. |
| mcp-session | Sonnet | Test de fumée en play-in-editor et verdict sur les journaux. |
| mcp-level | Sonnet | Laboratoire d'exploration : acteurs, appareils, liaisons d'événements, entités, maillages, assets de physique, dans un projet de laboratoire jetable. Non utilisé pour construire votre jeu. |
| mcp-ui-assets | Haiku | Widget Blueprints, assets et tables de données. |
| mcp-material-vfx | Haiku | Laboratoire d'exploration : matériaux, instances de matériaux et Niagara, dans un projet de laboratoire jetable. Non utilisé pour construire votre jeu. |

## Les dix agents de domaine

Pour votre propre jeu, dix autres agents possèdent chacun un domaine des outils d'UEFN. La session principale (ou Cod comme coordinateur) confie une étape au bon ; chacun relit ce qu'il a modifié et répond en dix lignes. La protection du kit refuse un outil qui appartient à un autre agent et indique qui le possède, pour que deux agents ne se disputent jamais l'éditeur. Les lectures du noyau de l'éditeur sont ouvertes à tous.

| Agent | Modèle | Possède |
|---|---|---|
| scene-scout | Haiku | Lectures de la scène et des assets ; capture de scène. Ne modifie jamais rien. |
| env-builder | Sonnet | Acteurs, composants, dossiers, couches de données, caméra, PCG, géométrie, assets de physique. |
| asset-builder | Sonnet | Matériaux, textures, tables de données, collections, maillages, imports. |
| device-builder | Sonnet | Pose des appareils, propriétés, liaisons d'événements, tags de gameplay. |
| entity-builder | Sonnet | Entités Scene Graph, composants, prefabs. |
| verse-dev | Sonnet | Build Verse, envoi, sessions, journaux. |
| ui-builder | Sonnet | Widgets, view models, animations de widgets. |
| fx-audio | Sonnet | Niagara et MetaSound. |
| perf-profiler | Sonnet | Mesures du Spatial Profiler et d'Insights. |
| cinematics | Sonnet | Séquences Sequencer, pistes, clés. |

## Ce que vous disent les rapports

Les agents d'audit (`qa-regression`, `release-gate`, `codebase-auditor`) terminent chaque rapport par deux lignes : ce qu'ils ont **vérifié** et ce qu'ils n'ont **pas vérifié**. Un succès ne reste jamais muet sur ce qu'il n'a pas contrôlé.

## Remplacer un agent pour un seul projet

Créez un agent du même nom dans le dossier `.claude/agents/` de ce projet. Il l'emporte là, et seulement là.

## Dépenser moins de jetons

La session qui écrit reste sur un seul modèle (Sonnet 5.5 à effort moyen suffit pour un code bien délimité) et reste la seule à écrire dans l'éditeur. Les économies viennent de qui fait la lecture, et non d'un modèle plus grand.

- **La lecture va à `Explore` (Haiku).** Trouver des fichiers, lire des journaux, lister un dossier ou le niveau, résumer de longs documents : demandez `Explore`, pas un agent généraliste. Lire sur Haiku coûte environ un dixième de lire sur Sonnet. `coder`, les relecteurs et l'auditeur gardent leurs propres modèles.
- **Ne réglez pas `CLAUDE_CODE_SUBAGENT_MODEL`.** Selon la version de Claude Code, cela peut forcer tous les agents, le coder compris, sur le petit modèle sans aucun avertissement.
- **L'apprentissage se fait par tranches** (`/learn-map`) : un `learn-slicer` neuf par tranche. L'ancien agent unique, repris encore et encore, relisait de 136 k à 425 k jetons à chaque reprise et était le plus gros coût unique du projet mesuré.
- **Gardez le premier message d'une tâche court et exact**, avec les noms de fichiers, pour qu'aucun agent n'ait à parcourir tout le projet.

### Mesurer pendant un vrai travail

Avant de changer quoi que ce soit d'autre, prenez des mesures sur un vrai travail (une game jam en est un bon exemple). Pour chaque tâche terminée, ajoutez une ligne dans `Claude/logs/token-notes.md` : date, identifiant de tâche, modèle et effort de la session, sous-agents lancés (type et modèle), et les chiffres de `/usage` (et de `/context` au début de la session). Comparez seulement des tâches de même taille.

Ce qu'il faut tester ensuite, un changement à la fois, par rapport à ces lignes :
1. Les tâches avec un contrôle automatique (`/verse-check`, les tests, la liste de contrôle Fab) : lancer à faible effort, et ne recommencer à effort élevé que si le contrôle échoue.
2. `learn-slicer` sur Haiku au lieu de Sonnet : ne le garder que si les propositions qu'il met en file restent aussi bonnes.
3. `CLAUDE_CODE_SUBAGENT_EFFORT` (Claude Code 2.1.316 ou ultérieur) pour les sous-agents, d'abord dans un projet de laboratoire.
4. Déplacer les parties situationnelles des deux fichiers `CLAUDE.md` vers des références lues à la demande, une fois que `/context` montre la taille réelle de la partie fixe.
Un coordinateur qui lance des agents écrivains n'est adopté que s'il coûte autant ou moins par tâche terminée que l'écrivain unique, avec le même contrôle final.
