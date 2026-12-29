<!-- i18n: lang=fr source=docs/manual/troubleshooting.md reviewed=no srcsha=2885dc8f5f41 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../../docs/manual/troubleshooting.md">docs/manual/troubleshooting.md</a>.</em></p>

# Dépannage

Mises à jour, le médecin du kit, et les problèmes que l'on rencontre le plus souvent.

## Garder le kit à jour

Chaque fois que vous lancez `claude` dans un projet, le kit compare les fichiers de ce projet avec la copie dans `~/.claude/kit-template/` et met à jour ce qui est ancien ou manquant. L'ancienne version d'un fichier remplacé est sauvegardée dans `Claude/logs/kit-backup/`. Vos propres données ne sont jamais touchées : `Claude/docs/`, `Claude/logs/` et votre `CLAUDE.md` en dehors des blocs du kit.

> **Note** Les kits antérieurs à la v1.108.3 ne se mettent pas à jour seuls : lancez `/kit-update --fetch` une fois (voir [Installation](ch:install)).

La copie dans `~/.claude/` se met aussi à jour seule : au plus une fois toutes les 6 heures, le démarrage de session vérifie GitHub en arrière-plan et, si une version plus récente existe, la télécharge sans ralentir la session. Le projet se met alors à jour à son prochain démarrage de session. La mise à jour télécharge le fichier de version `kit.zip` ; GitHub compte ces téléchargements, ce qui permet à l'auteur de savoir à peu près combien de machines prennent chaque version (rien n'est envoyé depuis votre ordinateur). La vérification écrit une ligne dans `~/.claude/kit-auto-update.log`. Pour la désactiver, créez un fichier vide `~/.claude/kit-auto-update.off`. Le hook du projet et le hook global lancent tous deux la vérification. La toute première fois, lancez une fois `/kit-update --fetch` (ou `update-my-profile.cmd`), pour que les nouveaux fichiers soient en place.

- `/kit-update` met à jour le projet actuel maintenant.
- `/kit-update --fetch` télécharge d'abord la dernière version depuis GitHub dans `~/.claude/kit-template/`, puis met à jour le projet.
- Après une mise à jour, **ouvrez une nouvelle session** (les règles, les agents et les hooks sont lus au démarrage) et rechargez la page de la console.
- Au premier démarrage après une mise à jour, le kit vous indique ce qui a changé, en chiffres : par exemple « Updated to v1.119.0. Got 8 features, 4 fixes and 1 other change », compté sur chaque version depuis celle que vous aviez, avec jusqu'à trois points marquants. Les chiffres viennent des notes de version (`CHANGELOG.md`) ; une note qui commence par `[feature]`, `[fix]` ou `[other]` est comptée dans cette catégorie, les autres sont classées d'après leur formulation.

## Le médecin

`/kit-doctor` vérifie la santé du projet : versions, hooks, sauvegardes, et les **cinq besoins** d'un projet, chacun marqué critique ou recommandé avec le remède en mots simples : les instructions (les règles du projet sont en place), l'état (une liste de tâches et une page d'état de moins de 14 jours), la vérification (une liste de playtest ou d'audit dès qu'une tâche est Done), le périmètre (chaque tâche dit comment on sait qu'elle fonctionne) et la passation (aucune commande laissée à moitié faite, une note de passation). Il vous dit en quelques lignes ce qui va bien, ce qui ne va pas et quoi faire. `/kit-doctor --fix` répare les problèmes courants.

## Vérifier le kit lui-même

Le contrôle officiel est `python tests/run_all.py`, lancé depuis la racine du dépôt du kit. Il exécute chaque fichier de test dans son propre processus, puis les contrôles de confidentialité, de skills et de jetons, et se termine par une ligne du type `247/247 steps passed`. Utilisez ce chiffre pour dire si une modification est sûre. Une étape qui réussit ne laisse aucun fichier temporaire, et une exécution verte ne garde que son résumé ; après un échec, le journal dans `_private/test-runs/` indique quel dossier temporaire a été conservé.

N'utilisez pas `pytest tests` seul comme contrôle de tout le kit. Plusieurs anciens fichiers de test autonomes appellent `sys.exit()` pendant leur import, donc pytest s'arrête pendant la collecte avec `INTERNALERROR`. Lancer un seul fichier de test avec pytest reste possible pendant que vous travaillez sur ce fichier ; le contrôle de version reste toujours `python tests/run_all.py`.

## La console ne bouge pas

Windows a un réglage, Animation effects (Paramètres, Accessibilité, Effets visuels). Quand il est désactivé, votre navigateur indique à la page de réduire le mouvement, et la console arrête les éléments qui bougent : la lumière en haut, le soulèvement des panneaux, le reflet sur les barres. La respiration des panneaux, les points qui pulsent et la vague de pixels restent. Appuyez sur **Motion** dans l'en-tête pour tout voir malgré tout. Pour désactiver seule la vague de cubes, exécutez `localStorage.setItem("kit-pixel-wave","off")` dans la console du navigateur de la page.

## Points de restauration

`/restore-point` fait un instantané de votre code Verse et de vos documents, montre ce qui a changé depuis, ou annule une modification. Lancez-le sans argument pour voir ce qui a changé. Une restauration montre toujours ce qui changerait avant d'agir, et ne supprime jamais de fichiers.

## Ce que les agents ont modifié dans l'éditeur

`/editor-changes` liste ce que les agents ont écrit dans l'éditeur ouvert, session par session (créé, défini, déplacé, supprimé ; les appels de lecture sont omis). `/editor-changes undo-plan` affiche les étapes qui annuleraient la session la plus récente. Il ne touche jamais à l'éditeur : une création peut être annulée en supprimant ce qu'elle a créé, mais une valeur modifiée, un déplacement ou un renommage ne le peuvent pas, parce que l'ancienne valeur n'a pas été enregistrée. Pour ceux-là, il indique « manual » : utilisez l'annulation propre à l'éditeur, ou un point de restauration pour le code Verse. Supprimer dans un vrai projet attend toujours votre oui.

Une seule session à la fois peut écrire dans l'éditeur. Si une deuxième session Claude essaie, son écriture est refusée avec un message qui nomme la première session ; la lecture n'est jamais bloquée. Le verrou devient périmé après dix minutes sans écriture. `python Claude/hooks/editor_lock.py status` indique qui le détient, `release` le retire, et `UEFN_KIT_LOCK=0` le désactive pour une session.

## Une lecture a été refusée

Si un agent essaie de lire un document entier de plus de 40 Ko (un long changelog, une grande page de manuel, un gros json), le kit refuse et répond avec les titres ou les clés et les numéros de ligne. L'agent lit alors une partie. Cela économise des jetons et ce n'est pas une erreur. Pour lire un fichier en entier volontairement, réglez `UEFN_KIT_READ_KB` sur une valeur plus grande, ou `UEFN_KIT_READ_GUARD=0` pour désactiver la protection.

## Une écriture a été refusée par la garde de chemin

Windows n'a pas de bac à sable pour Claude Code, donc un hook (`Claude/hooks/path_guard.py`) garde les agents dans le kit et le projet. Il refuse, avec la sortie 2 et un message qui nomme le chemin, un Write, Edit ou MultiEdit dont la cible est en dehors des dossiers autorisés : ce projet et le dossier du projet UEFN autour de `Content`, le dépôt du kit, le coffre du second cerveau, et les fichiers gérés par le kit dans `~/.claude`. Il refuse aussi un nouveau dossier ou une copie d'un projet dans le dossier des projets UEFN, et tout fichier dans Temp ou Downloads. Les dossiers autorisés se trouvent dans un seul fichier, `Claude/config/path-roots.json` (jetons, sans chemins de machine) ; pour autoriser un dossier de plus, ajoutez-le dans `permissions.additionalDirectories` de `.claude/settings.json`. Désactivez-le pour une session avec `UEFN_KIT_PATH_GUARD=0`.

**C'est un filet de sécurité au mieux pour Bash.** Une règle Bash ne voit que le texte de la commande. Le hook contrôle les redirections (`>`, `>>`, `2>`), `cp`, `mv`, `copy`, `xcopy`, `robocopy`, `tee`, `touch`, `mkdir`, `sed -i`, `curl -o`, `wget -O`, `unzip -d`, `tar -C`, `git clone` et les commandes PowerShell `Copy-Item`, `Move-Item`, `Out-File`, `Set-Content`. Il ne peut pas voir un chemin construit à partir d'une variable, un fichier écrit par un script (`python -c`, un fichier `.py`) ni tout ce qu'un programme décide d'écrire, et une cible qu'il ne peut pas déduire du texte est laissée passer. C'est un bon filet contre les erreurs honnêtes, pas un mur contre quelqu'un de déterminé. Si le hook casse, l'appel passe (il ne bloque jamais le travail par une panne). Le médecin du kit affiche une ligne « Path guard is on ». La vérification elle-même prend moins de 1 ms ; l'essentiel des quelque 60 ms qu'un appel passe dans le hook correspond au démarrage de Python.

## La porte dit « not assessed »

`Claude/hooks/release_gate.py` se termine par une ligne `NOT ASSESSED` et le code 2 quand il n'a pas pu examiner une partie du projet : l'analyse du paquet n'a jamais tourné, il n'y a pas d'audit, ou une ligne de playtest n'a pas été observée. Ce n'est ni un échec ni un succès : lancez `/audit`, remplissez `PLAYTEST.md` en jouant, puis vérifiez de nouveau. Le même mot apparaît sur la page Score pour un critère qu'aucune tâche ne mesure, et dans `/kit-doctor` pour un contrôle qui n'a pas pu tourner.

## Vérifier Verse avant un build

`python Claude/hooks/verse_static.py` lit les fichiers Verse sans l'éditeur et signale les erreurs certaines d'après le texte : crochets déséquilibrés, tabulations et espaces mélangés, `@editable` sur une `var`, `OnBegin` sans `<override>`, la même classe définie dans deux fichiers, et les imports manquants (un avertissement). Un résultat propre ne signifie pas que le code compile : seul `/verse-check` (qui a besoin de l'éditeur ouvert) le dit.

## La console affiche un état rouge

La page ne peut pas joindre son serveur local. Dans l'ordre :

1. Ouvrez la console à l'adresse `http://127.0.0.1:8765/`, et non comme un fichier de votre disque.
2. Démarrez le serveur à la main dans un terminal ouvert dans le projet :

```
powershell -ExecutionPolicy Bypass -File Claude\hooks\agent-console-server.ps1
```

ou, sur tout système avec Python 3 :

```
python3 Claude/hooks/agent-console-server.py
```

3. Rechargez la page. Si vous venez de mettre le kit à jour pendant que le serveur tournait, redémarrez-le : il ne remarque pas seul les changements de fichiers. Ouvrir une nouvelle session le fait pour vous.

## La console reste muette pendant que les agents travaillent

Rien ne s'affiche tant qu'un agent ne tourne pas réellement. Si les agents tournent et que la page reste vide, vérifiez que le `.claude/settings.json` du projet contient toujours les hooks du kit, ce que `/kit-doctor` fait pour vous. Après une mise à jour de Claude Code qui renomme son outil de répartition interne, la console devient muette de la même façon jusqu'à ce que les hooks soient mis à jour par une mise à jour du kit.

## La manche commence avec 0 participant après que j'ai modifié des références

Une référence (d'un appareil à un autre, un widget, un asset) ou une liste de références a été réglée par le MCP et le gestionnaire de jeu a perdu le lien : ses réglages semblent corrects mais personne ne participe. L'éditeur ne signale aucune erreur. Ouvrez l'appareil et regardez les champs de référence ; restaurez-les à la main ou depuis un point de restauration (`/restore-point`). Désormais, les agents lisent une référence avant et après l'avoir modifiée, et s'arrêtent si elle diffère (skill `mcp-tool-contracts`). Si vous n'avez pas demandé la modification, demandez à l'agent de lister chaque référence qu'il a écrite (`/editor-changes`).

## Claude perd UEFN

Le serveur UEFN écoute par défaut sur `http://127.0.0.1:8000/mcp`.

**Le kit le rétablit tout seul (v1.124.54).** Quand un appel MCP échoue parce que le serveur a disparu, la session attend jusqu'à 8 minutes que UEFN réponde de nouveau, puis continue ; si la propre connexion de Claude Code reste fermée, elle appelle les outils par `python Claude/hooks/uefn_mcp.py call`, une nouvelle connexion à chaque fois. Une session qui tente de finir son tour en attendant votre réponse à cause du MCP est renvoyée au travail (`uefn_mcp.py wait`, puis les tâches qui n'ont pas besoin de l'éditeur). Ce qui s'est passé est consigné dans `Claude/logs/mcp-reconnect.log`. `python Claude/hooks/uefn_mcp.py status` indique tout de suite si le serveur répond.

Si le serveur reste arrêté, suivez cet ordre :

1. **Quelque chose écoute-t-il sur le port 8000 ?** Dans PowerShell : `Get-NetTCPConnection -LocalPort 8000 -State Listen`. Aucun résultat signifie que le serveur est éteint.
2. **Lisez le Output Log de l'éditeur** pour les lignes de démarrage du serveur. Un conflit de port y apparaît.
3. **Il écoute mais ne répond pas ?** Lancez `npx @modelcontextprotocol/inspector` et connectez-vous à `http://127.0.0.1:8000/mcp` avec le transport Streamable HTTP. Si les outils sont listés, le serveur va bien et le problème est côté Claude : redémarrez la session.
4. **Redémarrez le serveur à la main** depuis la console de l'éditeur : `ModelContextProtocol.StartServer`, éventuellement avec un port, par exemple `ModelContextProtocol.StartServer 8000`.

## Il y a deux fichiers appelés settings.json

Ils sont différents et ne doivent jamais être fusionnés à la main. `~/.claude/settings.json` est le vôtre : les préférences propres à Claude Code. `<project>/.claude/settings.json` appartient à ce projet : les hooks et les permissions du kit. Claude Code lit les deux et les combine. Le tableau complet se trouve dans [Installation complète](ch:install#two-files-called-settings-json).

## Le mode automatique bloque sans cesse les scripts propres au kit

Il existe un bloc facultatif pour le mode automatique. Rien ne l'ajoute tout seul : lancez `python tools\auto_mode_block.py apply` si vous le voulez. Il indique au contrôle de sécurité de Claude Code quels dossiers et scripts sont à vous, et que pousser et publier restent bloqués là. Il montre d'abord la différence et n'écrit que si vous tapez GO ; vos propres entrées ne sont pas modifiées. Pour faire confiance aussi à un projet de test, réglez `DREAM_KIT_LAB` sur son dossier `Content` avant de le lancer. Consultez la différence à tout moment avec `python tools\auto_mode_block.py show`, et retirez le bloc avec `python tools\auto_mode_block.py remove`. Le bloc fait confiance à des scripts que les assistants peuvent modifier : lisez-le avant de taper GO. `/kit-doctor` signale aussi les règles d'autorisation trop larges, périmées, ou qui laissent passer un push.

## La page Knowledge d'un produit Fab semble ancienne, ou n'a pas d'onglet Checklist

La console que vous voyez a été lancée avant la dernière mise à jour. Lancez `update-my-profile.cmd`, puis redémarrez la console avec `fab_lab.py console <project> --foreground` : elle remplace désormais seule une ancienne console du même produit. Appuyez sur Ctrl+F5 dans le navigateur.

## La console s'arrête toute seule

Le hook SessionEnd (`Claude/hooks/agent-console-shutdown.ps1`) n'arrête le serveur de la console et le gardien du pipeline que lorsque la session qui se termine est la dernière session interactive. Un worker sans interface (`claude -p`, ou une session lancée par un paquet) n'arrête rien, et une session interactive non plus tant qu'une autre session reste ouverte. Pour voir ce qu'il a décidé, créez un fichier vide `Claude/logs/shutdown-debug.on`, fermez une session, puis lisez `Claude/logs/shutdown.log` : les lignes disent `worker session: nothing stopped`, `left running: N other sessions` ou quel processus a été arrêté. Si le pipeline est éteint après un redémarrage, `Claude/plan/NIGHT-LOG-<date>.md` contient une ligne indiquant qu'aucun gardien n'était actif et que `Claude/STOP` a été écrit : activez l'interrupteur du pipeline sur la page Roadmap.

## Une page de la console ne charge pas, ou se termine sur une page d'erreur

Depuis la v1.124.122, la console envoie chaque page en petits morceaux, car sur certains PC Windows un gros morceau envoyé à `127.0.0.1` arrivait coupé et le navigateur abandonnait après environ 20 secondes. Elle refuse aussi de démarrer un second serveur sur un port déjà occupé, et les pages affichent toujours la version lue dans `Claude/KIT-VERSION`. Un serveur lancé avant la mise à jour exécute encore l'ancien code : redémarrez-le avec `python Claude/hooks/console_restart.py`, puis appuyez sur Ctrl+F5.

## La page What's new est vide

Elle affiche le résumé de la dernière version, livré avec le kit. Après une version, lancez `/kit-update --fetch` et ouvrez une nouvelle session. Les sections sur les contributeurs ne se remplissent que lorsque des leçons d'autres créateurs arrivent.

## Ma carte est affichée comme « not published »

La page indique pourquoi. Les raisons habituelles : le projet n'a pas de code d'île enregistré, Epic n'a pas encore de données publiques pour lui, ou Epic n'a pas pu être joint. Voir [Communauté](ch:community).

## Quelque chose ne va pas avec une leçon de la communauté

Utilisez **Submit an issue** sur la page What's new. Voir [Communauté](ch:community).

## Le pipeline automatique s'arrête aux outils de l'éditeur

Une session que personne ne surveille (le pipeline lance `claude -p`) s'arrête au premier appel à l'éditeur qui demande votre autorisation, car personne ne peut répondre. Dans les versions où l'éditeur n'offre qu'un outil passerelle, chaque appel, lectures comprises, passe par `mcp__unreal-mcp__call_tool`.

Pour le laisser passer, ajoutez ceci aux `permissions` d'un fichier de réglages (ajoutez la ligne à la liste existante, ne remplacez pas le fichier) :

```json
{ "permissions": { "allow": ["mcp__unreal-mcp__call_tool"] } }
```

- Un seul projet : `<project>/Content/.claude/settings.local.json`
- Tous vos projets : `~/.claude/settings.json`

Si votre UEFN donne un nom à chaque outil (43.00), la règle pour tout le serveur est `mcp__unreal-mcp`.

Au lieu de modifier le fichier, vous pouvez taper `/permissions` dans Claude Code, choisir Allow, ajouter la même règle et choisir le projet ou vos réglages utilisateur.

**Risque :** avec cette règle, les appels qui modifient ou suppriment dans le niveau s'exécutent sans demander. Les protections du kit qui refusent un appel restent actives dans les projets équipés du kit. Travaillez sur une carte que vous pouvez restaurer.

**Annuler :** supprimez la ligne (ou retirez la règle dans `/permissions`) et ouvrez une nouvelle session.

> **Note** Avec Claude Code interactif, ce blocage n'existe pas : vous êtes là et répondez à la demande. Si vous ne voulez pas ajouter la ligne, faites en mode interactif le travail qui utilise l'éditeur.

## Vous êtes toujours bloqué ?

Ouvrez une issue sur le [dépôt GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose), ou posez la question sur le [Discord](https://discord.gg/WXF9UgzvRX) du créateur. Indiquez la version de votre kit (affichée en haut de chaque page de la console) et ce que `/kit-doctor` a dit.
