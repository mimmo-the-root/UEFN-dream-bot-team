<!-- i18n: lang=fr source=docs/manual/commands.md reviewed=no srcsha=ac2551dad030 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../../docs/manual/commands.md">docs/manual/commands.md</a>.</em></p>

# Toutes les commandes

Tapez une commande dans le chat de Claude Code. Une commande ne s'exécute jamais toute seule : c'est vous qui la tapez, et chaque modification attend toujours votre approbation. Cette liste est rédigée à partir des fichiers de commandes, elle est donc toujours la vraie.

## De l'idée au jeu, dans l'ordre

| Commande | Ce qu'elle fait | Quand |
|---|---|---|
| `/spec [idea or material] [--new-idea] [--improve N] [--jam] [--days N] [--theme "..."]` | Démarre un jeu à partir d'une idée, ou améliore sa spécification : genre, idée notée, boucle en 5 lignes, spec v0, risques techniques, une approbation | Vous avez une idée, ou aucune : commencez ici. |
| `/mechanic find WORDS | show ID | check ID ID ...` | Consulte une mécanique de jeu (ce qu'elle demande, ses paramètres, cas limites, bugs, la façon dont UEFN la gère) ou vérifie un ensemble de mécaniques avant de les construire | Vous choisissez ce que fait le jeu : consultez une mécanique, ou vérifiez un ensemble avant de construire. |
| `/game-plan [--jam]` | Transforme la spécification de jeu approuvée en principes (CONSTITUTION.md) et en plan technique (PLAN.md), avec une approbation | La spécification est approuvée. |
| `/task-list` | Découpe le plan approuvé en tâches (T-xxx) avec des critères vérifiables, des histoires, des dépendances et des marques de parallélisme, prêtes pour coder | Le plan est approuvé. |
| `/consistency` | Contrôle de cohérence en lecture seule de la spécification, du plan et des tâches, avec une gravité par constat, avant de construire ou après une modification | Avant de construire : la spécification, le plan et les tâches concordent-ils ? |
| `/environment [--playtest]` | Contrôle l'environnement du jeu prévu (lecture seule), corrige ce qui est sûr, liste ce que seul le propriétaire peut faire, puis la liste de contrôle du playtest | Avant de construire et avant le playtest. |
| `/audit [fix]` | Audite le jeu terminé à la recherche de bugs : corrige seul les petits dans les limites, liste les graves pour le propriétaire | Un build est prêt : vérifiez-le selon les règles, Fab et la conformité de l'île. |
| `/delivery` | Avant la livraison : la liste de ce que seul le propriétaire peut faire, la version privée, le contrôle de mémoire avec les indicateurs du propriétaire, puis le playtest | Avant la version privée. |

## Voir le kit travailler

| Commande | Ce qu'elle fait | Quand |
|---|---|---|
| `/demo [--auto]` | Tout le parcours du kit sur un jeu pilote, de l'idée au playtest, chronométré : /demo avec vous, /demo --auto sans une seule question | Vous voulez voir tout le parcours sur un jeu pilote, dans un nouveau projet de test vide. |

## Fab et jam

| Commande | Ce qu'elle fait | Quand |
|---|---|---|
| `/fab-check` | Lance tous les contrôles Fab sur ce produit, puis propose une correction pour chaque problème et applique celles que choisit le propriétaire |  |
| `/concept-card` | Note une idée de jeu sur les sept critères de jam d'Epic plus la faisabilité et la portée (sur 100) et rédige la fiche d'idée |  |
| `/jam-check` | Vérifie une participation à une jam avant de la remettre (en-têtes Verse, noms des assets et longueur des chemins, journal de développement, fiche d'idée) plus la liste du manuel |  |
| `/devlog` | Rédige le journal de développement de la jam (ce qui a été construit, jour après jour, et comment l'IA a été utilisée) à partir des journaux du kit |  |
| `/text-scan` | Analyse les textes de publication à la recherche d'emojis, d'Unicode décoratif et de caractères invisibles |  |
| `/ui-kit-check` | Vérifie que le Verse UI Kit d'Epic et son AGENTS.md sont installés, et si Epic a modifié le guide |  |

## Verse et l'éditeur

| Commande | Ce qu'elle fait | Quand |
|---|---|---|
| `/verse-check` | Demande à l'UEFN ouvert de compiler le projet Verse et indique clean / errors / not analyzed |  |
| `/verse-map` | Construit ou met à jour la carte Verse (index, fiches de composants, symboles, câblage) pour qu'il n'y ait rien à relire |  |
| `/editor-changes` | Ce que les agents ont modifié dans l'éditeur ouvert, session par session, et un plan pour annuler la session la plus récente |  |
| `/mcp-snapshot` | Cartographie le MCP d'UEFN maintenant (le kit le fait aussi tout seul) et montre ce qui est nouveau |  |
| `/learn-map` | Apprend tout de suite à partir du code Verse, des documents du projet et des appareils du niveau, une tranche à la fois avec un agent neuf par tranche ; met en file les propositions de skills ; signale où les documents contredisent le code |  |
| `/performance [memory | spatial | trace]` | Mesure la carte ouverte avec le profileur pendant une session de jeu et écrit Claude/docs/PERFORMANCE.md (mesures par rapport au budget, pires zones, corrections) ; ne modifie jamais la carte | La carte rame ou est lourde : mesurez-la dans une session de jeu (nouveau, pas encore essayé sur une vraie carte). |

## Sécurité et continuité

| Commande | Ce qu'elle fait | Quand |
|---|---|---|
| `/restore-point` | Points de restauration pour le code Verse et les documents : en créer un, voir ce qui a changé depuis, ou annuler |  |
| `/handoff` | Rédige un HANDOFF.md court pour qu'une session neuve (ou un autre modèle) puisse continuer sans tout relire |  |

## Le kit lui-même

| Commande | Ce qu'elle fait | Quand |
|---|---|---|
| `/kit-update` | Met ce projet à jour vers la dernière version du kit maintenant ; avec --fetch, télécharge d'abord la dernière version depuis GitHub |  |
| `/kit-doctor` | Vérifie la santé du kit de ce projet et répare les problèmes courants (versions, hooks, sauvegardes .verse, chemin du second cerveau) |  |
| `/riavvia-server` | Redémarre le serveur de l'Agent Console de ce projet (après une mise à jour du kit, ou quand une page indique que le serveur n'a pas encore de route) |  |

## Autres

| Commande | Ce qu'elle fait |
|---|---|
| `/learn-slice` | Une tranche de l'apprentissage (genre, un lot de code, un lot de documents, les appareils ou le blueprint) ; lancée par /learn-map, un agent neuf par tranche |
| `/pieces` | Découpe une grosse tâche en petits morceaux, chacun exécuté dans une session courte et neuve ; les échecs sont redécoupés ou relancés sur d'autres modèles, sans jamais s'arrêter |
| `/relay` | Devient le worker de la boîte aux lettres : interroge Claude/relay/inbox, lance jusqu'à 5 commandes en parallèle (relay_plan.py), répond dans outbox (ou affiche l'état avec `status`) |
| `/release-run` | Mène une version de bout en bout à partir des lignes de ROADMAP : crée les paquets du relais, boucle pm_routine/integrate/gate/task_status, s'arrête avec un résumé |
| `/verse-test` | Cycle de test Verse en jeu : écrire les tests, les lancer dans une session, lire les résultats |

## Deux façons de voir le circuit fonctionner

- `/demo` : le tour complet sur un jeu pilote (idée, spécification, plan, tâches, environnement, build, audit, livraison), en vous demandant une approbation à chaque étape.
- `/demo --auto` : le même tour, sans questions : l'IA approuve à votre place et le consigne. La page Docs affiche l'horloge.
