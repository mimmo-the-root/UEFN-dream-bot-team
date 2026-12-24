<!-- i18n: lang=fr source=docs/manual/glossary.md reviewed=no srcsha=d761d39a07a4 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../../docs/manual/glossary.md">docs/manual/glossary.md</a>.</em></p>

# Glossaire

Définitions courtes des mots que ce manuel utilise.

## ***anonymized***
Le mot que le kit écrit à la place d'un identifiant personnel (un nom d'utilisateur Windows, une adresse e-mail, un chemin personnel) dans les rapports, documents et journaux, selon le principe de minimisation des données du RGPD (règlement (UE) 2016/679). Dans les assets binaires, le nom est remplacé par des astérisques de même longueur. Cela ne s'applique qu'à vos propres fichiers, jamais aux assets créés par Epic.

## Agent
Un assistant avec une mission étroite et ses propres instructions, par exemple le coder ou l'agent QA. Les agents sont des fichiers dans `~/.claude/agents/`. Voir [Votre équipe](ch:your-team).

## Aura
La couleur d'accent de la console (six choix, sélectionnés avec de petits cubes sous le titre). Les couleurs d'état n'en font jamais partie.

## Blueprint
Ce que le kit a appris sur la façon dont une carte de votre type est construite : disposition, boucle de jeu, appareils et leur câblage, règles avec des chiffres observés, ordre de construction. Gardé dans la skill de genre et réécrit quand votre carte change.

## Console
La page web locale, à l'adresse `http://127.0.0.1:8765/`, qui montre les agents au travail. Voir [La console](ch:the-console).

## Constitution
Les règles d'un jeu tenues sur une page, écrites par `/game-plan` dans `CONSTITUTION.md` : principes avec leur raison, mots interdits, noms et budget, et le bloc Self-healing. Un plan ou une tâche qui la viole est un constat CRITICAL. Voir [D'une idée à un jeu jouable](ch:from-idea-to-game).

## Content folder
Le dossier `Content/` d'un projet UEFN. Claude Code se lance ici, et les fichiers de projet du kit vivent à l'intérieur.

## Curator
Une étape du pipeline communautaire qui propose quelles leçons promouvoir. Le mainteneur valide chaque proposition avant une version. Voir [Communauté](ch:community).

## Doctor
`/kit-doctor`, une commande qui vérifie la santé des fichiers du kit d'un projet.

## Drift
Le bouton de la console qui laisse l'Aura passer tout seul d'une couleur à la suivante.

## Five needs
Ce que `/kit-doctor` vérifie dans un projet : les instructions, l'état, la vérification, le périmètre et la passation.

## Game spec
`GAME-SPEC.md`, écrit par `/spec` : l'idée, la boucle, les histoires, les critères de réussite et les risques. Il dit ce qu'est le jeu et pourquoi, jamais comment il est construit. Ce n'est pas la même chose que `SPEC.md`, qui est déduit du code existant.

## Genre
L'un des genres officiels Discover d'Epic. Le kit vous demande de confirmer le genre et le type de carte avant d'enregistrer quoi que ce soit.

## Hook
Une commande que Claude Code lance tout seul quand un événement se produit, comme la fin d'un playtest.

## Kit
L'ensemble du paquet : agents, skills, règles, squelette de projet et console.

## Lesson
Une petite chose courte et générale apprise d'une carte, avec un niveau de confiance. Vous approuvez, modifiez ou rejetez chacune. Voir [Skills et leçons](ch:skills-and-lessons).

## Loop (MVP)
Le jeu jouable minimum en cinq lignes : Action, Rule, Reward, End, Replay (pourquoi on rejoue). La première histoire de la spécification est la boucle elle-même.

## Map type
Un nom libre pour le type de carte à l'intérieur d'un genre, comme pillars ou checkpoint-race.

## MCP
Model Context Protocol, la façon dont Claude parle à un éditeur UEFN en cours d'exécution. Le serveur écoute sur le port 8000. Voir [Le moteur MCP](ch:mcp-engine).

## Pilot demo
Chicken Roundup, un exemple complet (spécification, constitution, plan, tâches, liste de contrôle du playtest) livré avec le kit. `/demo` (ou `/demo --auto`) le lance dans un nouveau projet de test vide, jamais dans votre vraie carte.

## Pixel wave
Une courte vague de petits cubes translucides qui passe sur un panneau quand ses données changent.

## Plan
`PLAN.md`, écrit par `/game-plan` : pour chaque histoire, les appareils, les fichiers Verse, les assets, les étapes manuelles, l'ordre de construction et la tâche qui réduit chaque risque.

## Plan first
La règle selon laquelle aucun code n'est écrit avant qu'une tâche avec des critères d'acceptation soit ouverte dans `ROADMAP.md`.

## Published map
Une carte qui a un code d'île côté Epic. Seules les leçons d'une carte publiée peuvent être partagées avec la communauté.

## Readiness
Un chiffre honnête sur 100 sur la page Score : seul le travail prouvé compte.

## Recipe
La façon de reconstruire quelque chose (un appareil, une mécanique, un modèle de carte, un matériau), étape par étape, avec son code Verse. Ce n'est pas la même chose qu'une leçon : une leçon est une courte règle. Voir [Communauté](ch:community).

## Restore point
Un instantané de votre code Verse et de vos documents, créé avec `/restore-point`.

## Second brain
Un dossier de fichiers texte brut (un coffre Obsidian) en dehors de tout projet, tenu par `second-brain-librarian`. Il contient ce qui a fonctionné, ce qui n'a pas fonctionné, les leçons et les connaissances propres au kit, et chaque projet le lit. Désactivé tant que vous ne lui donnez pas de dossier. Voir [Le second cerveau](ch:the-second-brain).

## Hot cache
`wiki/hot.md` dans le second cerveau : une douzaine de lignes sur ce sur quoi vous travaillez, ce qui a changé en dernier et ce qui reste ouvert. C'est la première chose lue dans chaque session.

## Self-healing
Le kit corrige seul les petits bugs, uniquement ceux de la liste fermée de la constitution (3 tentatives par bug, 10 par session, avec un point de restauration et une annulation). Tout ce qui est plus gros est d'abord soumis à votre accord.

## Skill
Un dossier de connaissances que Claude ne lit que lorsqu'une tâche en a besoin. Voir [Catalogue des skills](ch:skill-catalog).

## Sources consulted
La section de la spécification et du plan qui liste ce qu'a utilisé l'étape d'étude (second cerveau, leçons de genre, skills, recettes). « None found » est une réponse honnête.

## UEFN
Unreal Editor for Fortnite.

## Verse
Le langage de programmation d'UEFN.
