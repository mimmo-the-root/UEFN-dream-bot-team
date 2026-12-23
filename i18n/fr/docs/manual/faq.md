<!-- i18n: lang=fr source=docs/manual/faq.md reviewed=no srcsha=3b44443c072b -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../docs/manual/faq.md">docs/manual/faq.md</a>.</em></p>

# Questions et réponses

## Le kit modifie-t-il ma carte ?

Seulement quand vous demandez au coder une modification, et uniquement par les outils propres à l'éditeur. Le kit écrit aussi ses propres fichiers : des documents dans `Claude/docs/`, des journaux dans `Claude/logs/`, et les fichiers qu'il gère dans `Claude/hooks/`.

## Cela coûte-t-il de l'argent ?

Le kit est gratuit (licence MIT). Vous payez Claude lui-même, comme vous le feriez normalement. Le kit essaie de maintenir ce coût bas : des modèles moins chers pour les contrôles et les aides, des tailles de tâches, et la réduction de l'historique. Le [chapitre sur l'équipe](ch:your-team) indique le modèle utilisé par chaque agent.

## Ai-je besoin d'Obsidian, d'une clé API ou d'un compte Discord ?

Non pour les trois. Le second cerveau est facultatif, le classificateur du curateur communautaire demande une clé API facultative et le kit fonctionne sans elle, et Discord sert seulement à répondre aux questions.

## Puis-je l'utiliser sur plusieurs cartes ?

Oui, c'est pour cela qu'il a été conçu. Faites la phase 1 une fois et la phase 2 pour chaque projet. Ce que le kit apprend sur les genres est partagé entre vos cartes ; les notes privées de chaque carte restent dans cette carte.

## Que quitte mon ordinateur ?

Rien, à moins que vous n'activiez le partage communautaire et n'appuyiez sur Contribute pour une leçon, après avoir vu le texte exact. Les noms de cartes, le code, les blueprints et les notes ne sortent jamais. Voir [Communauté](ch:community).

## Cela fonctionne-t-il sur macOS ou Linux ?

Les commandes de ce manuel sont données d'abord pour Windows, car c'est là qu'UEFN tourne. Les scripts du kit sont en Python et en shell, et le serveur de la console existe à la fois en Python et en PowerShell.

## Claude dit qu'il ne voit pas mon projet dans UEFN.

Le serveur MCP sert le projet ouvert dans UEFN. Ouvrez d'abord le bon projet, puis consultez [Claude perd UEFN](ch:troubleshooting#claude-loses-uefn).

## La console est vide.

Ouvrez-la à l'adresse `http://127.0.0.1:8765/`, et non comme un fichier. Si le point en haut est rouge, consultez [La console affiche un état rouge](ch:troubleshooting#the-console-shows-a-red-status).

## What's new est vide.

Consultez [La page What's new est vide](ch:troubleshooting#the-what-s-new-page-is-empty).

## Comment mettre à jour ?

Lancez `/kit-update --fetch` dans une session, puis ouvrez une nouvelle session. Consultez [Dépannage](ch:troubleshooting).

## Puis-je modifier un agent ?

Oui. Placez un agent du même nom dans le dossier `.claude/agents/` du projet. Il remplace celui de niveau utilisateur, dans ce projet seulement.

## Où signaler une erreur ou demander une fonctionnalité ?

Ouvrez une issue sur [GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose), ou posez la question sur [Discord](https://discord.gg/WXF9UgzvRX).

## Est-ce officiel ?

Non. Le kit n'est pas affilié à Epic Games. Fortnite et UEFN sont des marques déposées d'Epic Games.
