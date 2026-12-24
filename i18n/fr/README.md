<!-- i18n: lang=fr source=README.md reviewed=no srcsha=29957bda1ecc -->
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../it/README.md) &#183; [Espa&#241;ol](../es-419/README.md) &#183; [Portugu&#234;s (BR)](../pt-BR/README.md) &#183; [Fran&#231;ais](README.md) &#183; [Deutsch](../de/README.md) &#183; [&#26085;&#26412;&#35486;](../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../README.md">README.md</a>.</em></p>

<p align="center"><img src="../../docs/images/logo.jpg" alt="Dream Bot Team for UEFN: AI agents for Fortnite maps" width="640"></p>

# UEFN Dream Bot Team : agents IA et outils MCP pour les cartes Fortnite

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases) [![Tests](https://img.shields.io/github/actions/workflow/status/mimmo-the-root/UEFN-dream-bot-team/tests.yml?branch=main&label=tests&style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/actions/workflows/tests.yml) [![GitHub stars](https://img.shields.io/github/stars/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/stargazers)
![UEFN: Unreal Editor for Fortnite](https://img.shields.io/badge/UEFN-Unreal_Editor_for_Fortnite-blueviolet?style=flat-square&logo=fortnite&logoColor=white) ![Verse code](https://img.shields.io/badge/Verse-code-informational?style=flat-square) ![format: Agent Skills](https://img.shields.io/badge/format-Agent_Skills-0A7BBF?style=flat-square) ![last commit](https://img.shields.io/github/last-commit/mimmo-the-root/UEFN-dream-bot-team?style=flat-square) ![Claude Code kit](https://img.shields.io/badge/Claude_Code-kit-orange?style=flat-square) ![Fortnite maps](https://img.shields.io/badge/Fortnite-maps-blue?style=flat-square) [![Sitemap](https://img.shields.io/badge/sitemap-xml-lightgrey?style=flat-square)](https://mimmo-the-root.github.io/UEFN-dream-bot-team/sitemap.xml) [![Downloads](https://img.shields.io/github/downloads/mimmo-the-root/UEFN-dream-bot-team/total?style=flat-square&label=kit%20downloads&color=success)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases)
![UEFN MCP tools mapped](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.mcp_tools&label=UEFN%20MCP%20tools%20known%20%2843.00%20list%29&color=informational&style=flat-square) ![proven UEFN MCP recipes](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.recipes_earlier_uefn&label=MCP%20recipes%20proven%20on%20an%20earlier%20UEFN&color=informational&style=flat-square) ![AI agents](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.agents&label=AI%20agents&color=success&style=flat-square) ![skills](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.skills&label=skills&color=informational&style=flat-square) ![lessons](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.lessons&label=genre%20lessons&color=success&style=flat-square)


**Dream Bot Team** est un kit gratuit et open source pour Claude Code qui construit, teste et améliore les cartes **UEFN** (Unreal Editor for Fortnite) avec une équipe d'agents IA. Vous décrivez le jeu ; l'équipe le planifie, le construit avec le **UEFN MCP**, écrit le code **Verse**, contrôle son propre travail avec deux relecteurs indépendants, et s'arrête pour vous demander votre avis chaque fois qu'une étape vous revient. Rien n'est supprimé à votre insu et rien n'est publié tant que vous ne le dites pas.

**[L'idée de départ](docs/PHILOSOPHY.md)** (cinq minutes) | **[L'histoire](docs/MANIFESTO.md)** | **[Le manuel](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**

La v1.114 est la **première étape**, pas la fin : toute la boucle, de l'idée à un MVP jouable, et une base pour continuer à progresser. Nous ne nous arrêtons pas là.

## Ce que vous obtenez

- **Trente-cinq agents, chacun avec une seule mission** (vingt agents d'équipe, cinq sous-agents UEFN MCP pour le laboratoire et dix agents de domaine, chacun responsable d'une partie des outils de l'éditeur). Celui qui écrit le code ne le relit jamais.
- **Une boucle qui planifie avant d'agir.** Idée, spécification, plan, tâches, environnement, build, audit, livraison. Une tâche n'est terminée que lorsque deux relecteurs indépendants sont d'accord, et une étape qui vous revient s'affiche comme « à vous », jamais comme vert.
- **Tout l'UEFN MCP cartographié et suivi.** 109 toolsets et 1676 outils sur UEFN 6.0.0 (668 en lecture, 905 en écriture, 103 en exécution, tels que le serveur les déclare ; 807 sur 43.00, 388 sur 42.40), trouvés et comparés automatiquement, de sorte qu'une mise à jour silencieuse ou un outil renommé soit remarqué ; chaque outil est dans l'un de cinq états (éprouvé sur cet UEFN, éprouvé sur un UEFN antérieur et à rejouer ici, répondu, non essayé, à rejouer) et les outils connus pour faire planter l'éditeur sont refusés.
- **Un gardien des modèles gratuits, activé par défaut.** Un petit assistant en arrière-plan ne contrôle que les modèles gratuits (un tour toutes les 10 minutes, au plus 100 appels par jour, jamais un modèle payant, dans tous les modes du routeur). Pour l'éteindre, utilisez l'interrupteur Gardien sur la page Modèles de la console ou créez le fichier `Claude/KEEPER-STOP` ; cela ne coûte rien.
- **Un catalogue de 223 mécaniques de jeu** (`/mechanic`) : ce dont chacune a besoin, ses cas limites et ses bugs habituels, et la manière dont UEFN la gère.
- **Une Agent Console.** Un tableau de bord local : qui travaille, où en est le jeu, ce qui vous attend, ce que cela a coûté, et une page Score qui compare le jeu à son propre plan.
- **Il apprend de vos cartes** et garde vos données sur votre ordinateur. Partager les leçons est facultatif et privé par défaut.
- **Un mode Fab** pour les produits que vous vendez : le kit vérifie le paquet selon les règles d'Epic et rédige la fiche de vente et le manuel utilisateur, sans rien installer dans le produit.
- **Gratuit, sous licence MIT**, pour une île ou pour cinquante.

## Ce qui est éprouvé, et ce qui ne l'est pas

Nous séparons ce qui a été exécuté sur un éditeur réel de ce qui a seulement été vérifié hors ligne. Chaque version répète ce tableau.

| Partie | État |
|---|---|
| Recettes UEFN MCP (599 sur 614) | Chacune a été exécutée et relue sur un éditeur réel d'un UEFN antérieur (43.00 et avant). Aucune n'est encore éprouvée sur la version actuelle d'UEFN (6.0.0) : la preuve n'est comptée que lorsque la version d'UEFN est enregistrée avec elle, elles sont donc présentées comme éprouvées sur un UEFN antérieur, à rejouer ici |
| Carte pilote Chicken Roundup (construite via le MCP, Verse compile, références relues) | Construite et relue sur un éditeur réel ; une manche complète avec des joueurs est en cours de validation et cette ligne change lorsqu'elle a été jouée |
| Pages de la console, règles de design, tests du kit | Vérifiés hors ligne par les tests et par `ui_lint.py` ; `tools/shoot_consoles.py` ouvre chaque page dans un vrai navigateur |
| Contrôles Fab, simulateur d'économie, contrôles de jam, contrôle statique de Verse | Vérifiés hors ligne sur des projets d'exemple |

## Quand vous N'avez PAS besoin de ce kit

- Vous modifiez un seul appareil ou une seule ligne de Verse. Demandez directement à Claude Code ; le plan, la relecture et les documents du kit sont un surcoût pour une correction de dix minutes.
- Vous écrivez déjà du Verse avec aisance et un seul assistant vous suffit. Le kit est rentable lorsque vous jonglez avec beaucoup de cartes ou que vous voulez une piste d'audit.
- Votre projet n'est pas un projet UEFN. Les recettes, la carte MCP et les agents concernent tous Unreal Editor for Fortnite.
- Vous n'utilisez pas Claude Code, ou vous ne voulez aucun fichier supplémentaire dans votre projet. Un projet de carte reçoit un dossier `Claude/` et des règles de projet (un produit Fab n'en reçoit aucun).
- Vous voulez la consommation de jetons la plus faible possible. Deux relecteurs et des documents vivants coûtent des jetons volontairement.

## D'une idée à un jeu jouable

| Étape | Vous tapez | Claude écrit | Vous décidez |
|---|---|---|---|
| Idée, genre, spécification | `/spec "votre idée"` | `GAME-SPEC.md` (boucle en 5 lignes, histoires, critères de réussite, risques, sources) | le genre, une approbation |
| Principes et plan | `/game-plan` | `CONSTITUTION.md`, `PLAN.md` | une approbation |
| Tâches | `/task-list` | le tableau Tasks de `ROADMAP.md` | rien |
| Contrôle | `/consistency` | un rapport en lecture seule | quoi corriger en premier |
| Environnement et playtest | `/environment`, `/environment --playtest` | l'état de l'environnement, `PLAYTEST.md` | les étapes que vous seul pouvez faire |
| Audit | `/audit` | `AUDIT.md` : petits bugs corrigés, graves listés | quoi faire de chacun des graves |
| Livraison | `/delivery` | `DELIVERY-GATE.md` | cocher chaque case vous-même, faire la version privée |

### Essayez la démo pilote

Le kit contient Chicken Roundup : spécification, plan, tâches et une liste de contrôle de playtest. **N'utilisez pas votre vraie carte.** Créez un nouveau projet UEFN vide, ouvrez Claude Code dans son dossier `Content`, lancez `/kit-update`, puis `/demo` (avec vous) ou `/demo --auto` (l'IA approuve chaque étape). Un chronomètre sur la page Docs mesure la course. Si elle s'arrête sur rouge, faites seulement ce qui est indiqué et continuez.

## L'Agent Console

Un seul système de design pour chaque page : la couleur indique l'état (vert terminé, ambre à vous, rouge bloqué, cyan en cours, gris non commencé), uniquement des animations légères, un contraste lisible, des mots simples. Voir [le design de la console](docs/console/DESIGN.md) et [le produit de la console](docs/console/PRODUCT.md).

**Console**, l'équipe au travail (données de démonstration) :

![Agent Console](docs/images/agent-console.png)

**Docs**, de l'idée à la livraison, avec la prochaine action et ce qui vous revient :

![Docs page, Plan tab](docs/images/agent-console-docs-plan.png)

**Skills**, ce qui vous attend et ce que le kit a appris :

![Knowledge page](docs/images/agent-console-skills.png)

**Flow**, le pipeline sous forme de tableau, avec les jetons par agent :

![Flow page](docs/images/agent-console-flow-of-flows.png)

Aussi : **Stats** (temps et jetons), **Score** (le jeu face à son plan, critère par critère), **News** (ce qui a changé dans le kit), **Models** (routage gratuit et clés) et **Fab** (le paquet du produit est-il prêt ?).

## Nouveautés (v1.108 - v1.124.150)

- **v1.124.108 à v1.124.150** : le pipeline automatique a un interrupteur marche/arrêt unique et un interrupteur par tâche ou par version, se nettoie tout seul et fait tourner ses journaux ; la page Problems ne liste que ce qui ne va toujours pas ; la page Flow montre toujours ce que fait le pipeline ; la console et le manuel sont disponibles dans d'autres langues (`i18n/`).
- **v1.124.107** : les tests du watchdog passent sur une machine sans Claude Code ni OpenCode installés (runners GitHub).
- **v1.124.95** : le kit n'agit que sur les projets UEFN et n'arrête que la console qu'il a lancée, jamais un programme qui occupe simplement le port.
- **v1.124.94** : le pipeline automatique lance son propre worker (Claude Code en mode headless ou OpenCode, selon ce qui est installé ; réglage `pipeline.worker`), et indique clairement quand un programme worker manque.
- **v1.124.92** : Cod réserve chaque paquet du relais par script (dossier running, bail actif, HEARTBEAT, tâche de la feuille de route), de sorte que la page Tasks reste juste pendant son travail.
- **v1.124.68** : la page Nouveautés retire la carte de la game jam et la liste des fichiers mis de côté réessaie toute seule.
- **v1.124.67** : `exit` ferme le serveur de la console et le gardien du pipeline, et l'erreur du hook Stop après une mise à jour du kit a disparu.
- **v1.124.66** : les contrôles de publication passent sur GitHub : un test bloqué ne fait plus planter le runner, le test de reset-lab (Windows uniquement) est ignoré ailleurs.

- **v1.124.61** : corrections de sécurité dans le routeur : les valeurs d'en-têtes ne peuvent plus couper une réponse, la réduction du transcript lit le texte en un seul passage, le contrôle Origin refuse un saut de ligne final.

- **v1.124.60** : trois modes de coût (paid/mixed/free), la sonde de progression garde les paquets lancés, gardien des modèles sans limite, cache chaud par worker, guardian/watchdog réparés, une seule route de décision des modèles.

- **v1.119, un agent par domaine.** Dix agents possèdent chacun une partie des 807 outils de l'éditeur (lectures, niveaux et PCG, assets, appareils, Scene Graph, Verse et sessions, UI, effets et audio, profilage, Sequencer) ; le gardien maintient chacun dans son domaine.
- **v1.118, mécaniques.** Un catalogue de 223 mécaniques avec `/mechanic find`, `show` et `check` ; 90 leçons de référence pour neuf genres ; contrôles d'accessibilité dans la porte de livraison ; « Tout approuver » pour les lots de leçons ; les chiffres de la Knowledge suivent le laboratoire.
- **v1.117, UEFN 43.00.** Nouveaux noms d'outils, détection automatique des outils nouveaux, renommés et supprimés, les skills d'Epic, `uefn-version-upgrade` pour chaque version, les skills de quêtes, de profilage et de PCG, la barre de cycle de chaque version sur la page Docs, et la console voit les scripts du worker.
- **v1.116, contrôles honnêtes.** Un contrôle qui n'a pas pu regarder est signalé comme non évalué et jamais comme réussi (porte de livraison, Score, `/kit-doctor`), et un document de plus de 40 Ko est lu par parties, pas en entier.
- **v1.115, guides de genre et règles de design.** Guides de départ pour la stratégie (tower defense), le tir, le deathrun et le platformer, l'aventure et le RPG, la simulation et le tycoon, plus le survival et le roguelike ; sept recettes de mécaniques (loot box, vagues, boutique, niveaux, besoins, étapes ordonnées, points de contrôle) ; de courtes règles de design pour la sensation, la mise en page, la caméra et le son, et les ennemis ; le bouton Motion et la lumière en haut fonctionnent de nouveau.
- **v1.114, étude et design.** `/spec` et `/game-plan` partent des connaissances du kit et écrivent leurs sources ; `/environment` liste ce que vous seul pouvez faire ; un seul système de design pour toutes les pages de la console (skill `console-ui` et `ui_lint.py`), des pulsations plus légères, des chiffres alignés, sans bandes latérales ; l'idée et la philosophie en mots et en images.
- **v1.113, de la spécification aux tâches.** `/game-plan`, `/task-list`, `/consistency`.
- **v1.112, partir d'une idée.** `/spec` avec genre, trois variantes et critères mesurables.
- **v1.111, un seul circuit pour tout ce que vous partagez.** Leçons, recettes, skills et preuves MCP partagent états et boutons.
- **v1.110, page Knowledge à onglets, LEARN, Checklist Fab.**
- **v1.109, produits Fab, simulateur d'économie, modification sûre** (verrou de l'éditeur, plan d'annulation, contrôle statique de Verse).
- **v1.108, prêt pour la jam et page Score** ; le kit se met à jour tout seul depuis GitHub.

Chaque version est décrite dans [CHANGELOG.md](CHANGELOG.md).

## Pour commencer

Lisez **[le manuel](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)** : un démarrage rapide de 15 minutes, l'installation complète (une fois par machine, puis une fois par projet), l'équipe, la console page par page et le dépannage. Le même manuel est dans le kit à `http://127.0.0.1:8765/manual/` pendant que le serveur de la console tourne. L'installation comporte volontairement quelques étapes manuelles, pour que vous voyiez ce qui est installé.

## Structure du dépôt

```
project-template/       Files copied into each map project's Content/ folder (hooks, document
                         templates, the Agent Console, the project rules)
user-level-agents/       The 35 agent definitions, installed once into ~/.claude/agents/
user-level-memory/       Base rules loaded in every session
user-level-skills/       Shared skills, installed once into ~/.claude/skills/
second-brain-template/   Optional Obsidian vault for reusable mechanics
docs/                    The manual, the console design, the philosophy and manifesto, decisions
CHANGELOG.md             Version history
```

## Contribuer

Les issues et les pull requests sont les bienvenues, voir [`CONTRIBUTING.md`](CONTRIBUTING.md). Si vous trouvez un bug dans le kit lui-même, ouvrez une issue en indiquant l'agent ou le hook concerné et ce que vous attendiez par rapport à ce qui s'est passé. Merci de suivre le [Code de conduite](CODE_OF_CONDUCT.md) ; signalez les problèmes de sécurité en privé comme décrit dans [`SECURITY.md`](.github/SECURITY.md). Les idées de design pour les mécaniques des Skills sont adaptées d'un projet tiers (MIT, voir `THIRD-PARTY-NOTICES.md`).

## Licence

MIT, voir [`LICENSE`](LICENSE). Utilisez-le, forkez-le, déployez-le dans la configuration de votre équipe.
