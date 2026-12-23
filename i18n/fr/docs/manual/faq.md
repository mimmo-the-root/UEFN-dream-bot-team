<!-- i18n: lang=fr source=docs/manual/faq.md reviewed=no srcsha=3b44443c072b -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique, corrections bienvenues. Texte source en anglais (version 1.124.139).</em></p>

# Questions et réponses

## Le kit modifie-t-il ma carte ?

Seulement lorsque vous demandez un changement au codeur, et uniquement via les outils propres à l'éditeur. Le kit écrit également ses propres fichiers : des documents dans `Claude/docs/`, des journaux dans `Claude/logs/` et les fichiers qu'il gère dans `Claude/hooks/`.

## Cela coûte-t-il de l'argent ?

Le kit est gratuit (licence MIT). Vous payez pour Claude lui-même, comme vous le faites normalement. Le kit essaie de garder ce coût bas : modèles moins chers pour les vérifications et les assistants, tailles de tâches et élagage de l'historique. Le [chapitre sur l'équipe](ch:your-team) liste le modèle sur lequel chaque agent fonctionne.

## Ai-je besoin d'Obsidian, d'une clé API ou d'un compte Discord ?

Non aux trois. Le second cerveau est optionnel, le classificateur du conservateur de communauté a besoin d'une clé API optionnelle et le kit fonctionne sans elle, et Discord est seulement l'endroit où les questions reçoivent des réponses.

## Puis-je l'utiliser sur plusieurs cartes ?

Oui, c'est pour cela qu'il a été construit. Faites la Phase 1 une fois et la Phase 2 pour chaque projet. Ce que le kit apprend sur les genres est partagé entre vos cartes ; les notes privées de chaque carte restent dans cette carte.

## Qu'est-ce qui quitte mon ordinateur ?

Rien, sauf si vous activez le partage communautaire et appuyez sur Contribute sur une leçon, après avoir vu le texte exact. Les noms de carte, le code, les blueprints et les notes ne quittent jamais l'ordinateur. Voir [Community](ch:community).

## Cela fonctionne-t-il sur macOS ou Linux ?

Les commandes dans ce manuel sont données pour Windows en priorité car c'est là que UEFN s'exécute. Les scripts du kit sont en Python et shell, et le serveur de console existe à la fois en Python et en PowerShell.

## Claude dit qu'il ne peut pas voir mon projet dans UEFN.

Le serveur MCP sert le projet qui est ouvert dans UEFN. Ouvrez d'abord le bon projet, puis consultez [Claude loses UEFN](ch:troubleshooting#claude-loses-uefn).

## La console est vide.

Ouvrez-la en tant que `http://127.0.0.1:8765/`, pas en tant que fichier. Si le point en haut est rouge, consultez [The console shows a red status](ch:troubleshooting#the-console-shows-a-red-status).

## Ce qui est nouveau est vide.

Consultez [The What's new page is empty](ch:troubleshooting#the-what-s-new-page-is-empty).

## Comment faire la mise à jour ?

Exécutez `/kit-update --fetch` dans une session, puis ouvrez une nouvelle session. Consultez [Troubleshooting](ch:troubleshooting).

## Puis-je changer un agent ?

Oui. Placez un agent avec le même nom dans le dossier `.claude/agents/` du projet. Il remplace celui au niveau utilisateur uniquement dans ce projet.

## Où dois-je signaler une erreur ou demander une fonctionnalité ?

Ouvrez un ticket sur [GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose), ou demandez sur [Discord](https://discord.gg/WXF9UgzvRX).

## Est-ce officiel ?

Non. Le kit n'est pas affilié à Epic Games. Fortnite et UEFN sont des marques déposées d'Epic Games.
