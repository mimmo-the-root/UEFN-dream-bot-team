<!-- i18n: lang=fr source=docs/manual/install.md reviewed=no srcsha=cf5932ad5bb4 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../../docs/manual/install.md">docs/manual/install.md</a>.</em></p>

# Installation complète

Le [démarrage rapide](ch:quick-start) est le chemin court. Ce chapitre ajoute tout ce qu'il laisse de côté : le plugin de skills Unreal Engine, la mise à niveau d'une ancienne installation, les extras facultatifs, ce que fait la première session, et comment mettre à jour un projet sans rien perdre.

## Deux phases, deux dossiers

Confondre les phases est la source de confusion la plus fréquente ; gardez donc ce tableau en tête.

| | Phase 1 : environnement | Phase 2 : projet |
|---|---|---|
| Fréquence | Une fois par ordinateur | Une fois par projet UEFN |
| Vous lancez `claude` depuis | Le dossier d'**installation** d'UEFN (sous Windows, en général `C:\Program Files\Epic Games\Fortnite`) | Le dossier `Content/` du projet lui-même |
| Ce qu'elle fait | Fait tourner le serveur MCP et l'enregistre auprès de Claude | Installe le squelette du projet et le relie à ce projet |

## Phase 1 en détail

Les étapes du [démarrage rapide](ch:quick-start) (le fichier `.mcp.json`, *Auto Start Server*, la copie des agents et des skills, l'enregistrement du serveur) font partie de la phase 1. Voici les parties qu'il ne répète pas.

### Vérifier que le serveur écoute

Le port par défaut est 8000. Sous Windows, lancez `netstat -ano | findstr :8000` ; sous macOS ou Linux, `lsof -i :8000`. Une ligne qui indique que le port est en écoute signifie que cela a fonctionné. Aucune sortie signifie que non : vérifiez que `.mcp.json` est dans le bon dossier, qu'UEFN a été redémarré **après** la création du fichier, et que *Auto Start Server* est bien activé.

### Mise à niveau depuis un ancien kit : supprimer les agents retirés

Copier `user-level-agents/` dans `~/.claude/agents/` ne fait qu'ajouter ou remplacer des fichiers. Laissez de côté `mcp-build.md`, `mcp-level.md` et `mcp-material-vfx.md` : ils sont réservés au laboratoire d'exploration. Un agent que le kit a depuis renommé ou retiré reste sur le disque et peut encore être appelé par habitude. Dans la console, il apparaît comme un agent absent de l'effectif. Avant de copier une nouvelle version, comparez la liste des fichiers avec ce qui se trouve dans `~/.claude/agents/`, et supprimez tout ce qui ne fait pas partie des 35 agents listés dans [Votre équipe](ch:your-team).

### Installer le plugin de skills Unreal Engine d'Anthropic

C'est un plugin distinct, maintenu par Anthropic, qui complète ce kit. Il demande Git sur votre ordinateur ([Git for Windows](https://gitforwindows.org/) sous Windows).

> **Avertissement** Si Claude Code tournait déjà dans PowerShell quand vous avez installé Git, cette fenêtre ne voit pas la nouvelle commande `git`. Fermez la fenêtre et ouvrez-en une nouvelle avant de continuer, sinon l'installation du plugin échoue avec « Git is missing ».

Lancez ensuite cette commande dans Claude Code :

```
/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official
```

### Facultatif : un second cerveau dans Obsidian

Un wiki distinct, en dehors de tout projet, tenu par l'agent `second-brain-librarian`. Les mécaniques réutilisables, les leçons et les connaissances propres au kit y sont écrites une fois et retrouvées dans chaque projet. Il est désactivé tant que vous ne lui donnez pas de dossier : sautez cette étape et le kit fonctionne, mais chaque carte repart de zéro. [Comment le kit raisonne](ch:how-the-kit-thinks) explique ce qu'il contient et comment les assistants l'utilisent.

1. Créez un coffre n'importe où sur votre ordinateur (pas dans un projet UEFN) avec les dossiers `raw/`, `wiki/` et `output/`, et copiez `second-brain-template/CLAUDE.md` à la racine du coffre.
2. Vérifiez le nom du fichier depuis un terminal (`dir CLAUDE*` sous Windows, `ls CLAUDE*` ailleurs). Il doit s'appeler exactement `CLAUDE.md`.
3. Copiez `second-brain-template/wiki/kit/` dans le dossier `wiki/` du coffre et ajoutez une ligne pour lui dans `wiki/index.md`. Il contient le manuel du kit sous forme de pages wiki, pour que les assistants puissent répondre à « comment le kit fait-il ceci ? » depuis le second cerveau.
4. Ouvrez `~/.claude/CLAUDE.md` et indiquez le chemin complet du coffre comme « Second brain path » dans la règle 11. À partir de la session suivante, un hook affiche `wiki/hot.md` et le nombre de sources brutes encore à ingérer, et un autre lance les contrôles gratuits (liens cassés, citations introuvables dans `raw/`) après chaque page que le bibliothécaire écrit.

> **Avertissement** L'Explorateur de fichiers masque les extensions connues, donc un fichier peut être enregistré sous `CLAUDE.MD.md` et ressembler exactement au bon nom. Seul le terminal dit la vérité.

### Facultatif : des réponses plus courtes

Le plugin tiers `caveman` rend les réponses de Claude beaucoup plus courtes et économise les jetons de sortie. Il ne fait pas partie du kit et n'est pas obligatoire. Les règles de coût propres au kit (modèles bon marché, dimensionnement des tâches petites, moyennes et grandes, réduction de l'historique) font déjà la plus grande partie de l'économie.

## Phase 2 en détail

Avant la première session, dans UEFN, ouvrez **Project Settings** pour ce projet et activez *Python Editor Scripting* et *UEFN MCP Toolsets*. C'est par projet et cela ne peut pas être sauté.

Copiez le **contenu** de `project-template/` dans le dossier `Content/` du projet, ouvrez un terminal là, lancez `claude` et dites : *Read Claude/SETUP-INSTRUCTIONS.md and set up this project.* L'agent alors :

1. lit le vrai nom du projet dans le dossier situé au-dessus de `Content/` et l'écrit dans `CLAUDE.md` ;
2. vérifie que la connexion MCP répond vraiment depuis ce dossier ;
3. vous demande ce qu'est le projet, son type et les conventions éventuelles ;
4. liste les outils MCP disponibles et met en place le hook post-playtest ;
5. vérifie que le projet ouvert dans UEFN est le bon ;
6. seulement alors lance `project-bootstrap` pour la première analyse.

Vous pouvez laisser `SETUP-INSTRUCTIONS.md` en place ensuite ; cela ne fait aucun mal.

> **Note** Le serveur MCP sert toujours le projet qui est **ouvert dans UEFN**, et non le dossier où vous avez lancé Claude. Ouvrez d'abord le projet dans UEFN, puis démarrez la session. Chaque agent qui utilise le serveur vérifie cela avant de toucher à quoi que ce soit.

## Mettre à jour un projet

> **Note** Si vous avez installé le kit **avant la v1.108.3**, mettez-le à jour à la main une fois : lancez `/kit-update --fetch` dans une session (ou `update-my-profile.cmd` depuis le dossier du dépôt), puis ouvrez une nouvelle session. Les anciens kits ne regardent jamais GitHub, donc ils ne peuvent pas trouver seuls la nouvelle version. À partir de la v1.108.3, une vérification en arrière-plan au démarrage de session (au plus toutes les 6 heures) télécharge seule les nouvelles versions, et chaque projet suit à sa session suivante. Pour la désactiver, créez un fichier vide `~/.claude/kit-auto-update.off`.

La méthode facile est décrite dans [Dépannage](ch:troubleshooting) : avec `~/.claude/kit-template/` en place, chaque session met à jour les fichiers du kit du projet que vous ouvrez. Si vous préférez le faire à la main, voici la règle.

**Écrasable à tout moment :** `Claude/hooks/` (la console, son serveur et chaque hook), `Claude/reference/`, `Claude/community/`, `Claude/SETUP-INSTRUCTIONS.md`, et `.claude/settings.json` (comparez-le d'abord si vous avez modifié un filtre de hook).

**Ne jamais copier par-dessus :** `Claude/docs/` (SPEC, STATUS, ROADMAP, BUGS : tout l'historique du projet), votre `CLAUDE.md` et `Claude/logs/`. Ce sont les données propres au projet. La mémoire par projet des agents vit entièrement en dehors du dossier et n'est pas touchée non plus.

Après une mise à jour, rechargez la page de la console en forçant le rafraîchissement. L'ancienne page peut encore être dans le navigateur.

### La mise à jour ajoute des règles de protection

Depuis la v1.124.157, la mise à jour du kit ajoute aussi des règles de protection au fichier `.claude/settings.json` du projet, dans `permissions.deny`. Une règle deny est quelque chose que Claude n'a pas le droit de faire. La liste se trouve dans le fichier `Claude/config/protection-rules.json` du modèle du kit, et elle contient aujourd'hui une seule règle : `Edit(tests/acceptance/**)`, pour que Claude ne puisse pas modifier les fichiers de `tests/acceptance/` (les contrôles qui disent si le travail est terminé). Une nouvelle installation reçoit la même règle.

- Seules des règles deny sont ajoutées. La mise à jour n'ajoute jamais de règle allow ou ask, et ne supprime ni ne réordonne jamais les vôtres.
- Le fichier précédent est d'abord sauvegardé dans `Claude/logs/kit-backup/`.
- Le message de démarrage de session nomme chaque règle ajoutée.
- Si vous retirez une règle, elle n'est pas ajoutée de nouveau. Le projet s'en souvient dans `Claude/config/kit-protection-state.json` ; gardez ce fichier.

## Un projet sur un second ordinateur

L'enregistrement du serveur MCP est stocké par ordinateur, donc un projet que vous avez configuré sur l'ordinateur A n'affiche aucun outil MCP la première fois que vous l'ouvrez sur l'ordinateur B. Cela ne signifie pas qu'il faut une nouvelle configuration. Faites la phase 1 une fois sur l'ordinateur B ; les agents enregistrent eux-mêmes le serveur quand ils constatent qu'il manque.

## Deux fichiers appelés settings.json

Votre ordinateur contient deux dossiers nommés `.claude`, chacun avec son propre `settings.json`, et ils ne sont jamais fusionnés à la main.

| | `~/.claude/settings.json` | `<project>/.claude/settings.json` |
|---|---|---|
| Où | Dans votre dossier utilisateur, un par ordinateur | Dans chaque projet, un par projet |
| Créé par | Claude Code lui-même | Le kit, copié depuis `project-template/` |
| Contient | Vos préférences personnelles (thème, canal de mise à jour) | Le hook post-playtest et les permissions de ce projet |
| Que faire | Ne pas le toucher | Le copier avec le reste de `project-template/` |

Claude Code lit les deux et superpose celui du projet au vôtre.
