<!-- i18n: lang=fr source=docs/manual/quick-start.md reviewed=no srcsha=82b66ac950d3 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../docs/manual/quick-start.md">docs/manual/quick-start.md</a>.</em></p>

# Démarrage rapide

Du néant à une première session de travail. Faites la partie A une fois par ordinateur et la partie B une fois par projet.

Cette page est le chemin court. [L'installation complète](ch:install) contient la version longue, avec chaque étape facultative.

## Partie A : une fois par ordinateur

1. **Téléchargez le kit** depuis le [dépôt GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team) (bouton vert Code, puis Download ZIP) et décompressez-le à un endroit que vous retiendrez.
2. **Faites parler UEFN avec Claude.** Dans le dossier d'installation d'UEFN (sous Windows, en général `C:\Program Files\Epic Games\Fortnite`), créez un fichier nommé `.mcp.json` avec ce contenu, puis lancez UEFN.

```
{
  "mcpServers": {
    "unreal-mcp": { "type": "http", "url": "http://127.0.0.1:8000/mcp" }
  }
}
```

3. **Activez le serveur** dans UEFN : Edit, Editor Preferences, Model Context Protocol, puis activez *Auto Start Server*.
4. **Installez les agents et les skills.** Copiez tout le contenu du dossier `user-level-agents/` du kit dans `~/.claude/agents/` (sous Windows `%USERPROFILE%\.claude\agents\`). Copiez chaque dossier du dossier `user-level-skills/` dans `~/.claude/skills/`. Copiez `user-level-memory/CLAUDE.md` dans `~/.claude/CLAUDE.md`, ou collez-le à la fin du vôtre si vous en avez déjà un.
5. **Gardez une copie pour les mises à jour automatiques.** Copiez tout le dossier `project-template/` dans `~/.claude/kit-template/`. Désormais, chaque nouvelle session met à jour les fichiers du kit du projet dans lequel vous êtes.
6. **Enregistrez le serveur UEFN une seule fois** en lançant cette commande dans un terminal :

```
claude mcp add --transport http unreal-mcp --scope user http://127.0.0.1:8000/mcp
```

> **Point de contrôle** `claude mcp list` affiche `unreal-mcp` avec la portée user.

## Partie B : une fois par projet

> **Raccourci** Si le projet n'a pas encore de kit, ouvrez une session depuis son dossier `Content/` : le kit demande s'il s'agit d'une carte ou d'un produit Fab et, pour une carte, propose de faire les étapes 2 à 4 à votre place (voir *Un projet de carte UEFN* et *Un projet de produit Fab*). Les étapes ci-dessous sont la méthode manuelle.

1. Dans UEFN, ouvrez **Project Settings** et activez *Python Editor Scripting* et *UEFN MCP Toolsets* pour ce projet.
2. Copiez le **contenu** du dossier `project-template/` du kit dans le dossier `Content/` du projet.
3. Ouvrez un terminal **dans ce dossier `Content/`** et lancez `claude`.
4. Dites-lui : *Read Claude/SETUP-INSTRUCTIONS.md and set up this project.* Il vérifie la connexion, demande ce qu'est le projet et met le reste en place.
5. À la première session, demandez **project-bootstrap**. Si le code existe déjà, il cartographie le projet et rédige une première spécification et une liste de bugs. Si le projet est vide, il vous pose des questions au lieu d'inventer quoi que ce soit.

> **Point de contrôle** Ouvrez `http://127.0.0.1:8765/` dans votre navigateur. La console tourne et affiche 35 agents, tous en attente.

> **Astuce** Ouvrez la console à cette adresse web, et non comme un fichier de votre disque, sinon elle ne peut pas parler au serveur local.

## Votre première idée

Un nouveau jeu part d'une idée. Dites à Claude ce que vous voulez faire, ou demandez-lui des idées (« donne-moi 5 idées de jeu que je peux finir en quelques jours »), puis notez-les avec `/concept-card` et demandez **project-bootstrap** pour transformer la meilleure en plan. Les étapes sont dans [Une journée de travail](ch:daily-work), section « Commencer un nouveau jeu : de l'idée », et pour le concours, voir [le chapitre sur la jam](ch:epic-ai-megajam).

## Et ensuite

Travaillez comme d'habitude. Demandez à l'agent coder une fonctionnalité, laissez les contrôles tourner, et demandez au planificateur de mettre à jour `STATUS.md` avant de fermer. Le chapitre suivant, [Votre équipe](ch:your-team), dit qui fait quoi.
