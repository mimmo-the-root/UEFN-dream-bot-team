<!-- i18n: lang=fr source=docs/manual/free-models.md reviewed=no srcsha=79143896eef6 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../docs/manual/free-models.md">docs/manual/free-models.md</a>.</em></p>

# Modèles gratuits et 24h/24

Le Dream Router est un petit programme sur votre PC qui permet à Cod de travailler sur des modèles d'IA gratuits : en permanence, ou seulement quand votre forfait Claude atteint sa limite. Il démarre et s'arrête avec Cod tout seul, et un gardien le relance s'il s'arrête.

## Les trois modes

Choisissez-en un sur la page de la console **Models**. Il s'applique à la prochaine session de Cod, quelle que soit la façon dont vous lancez Cod.

| Mode | Ce qui se passe | Votre forfait Claude |
|---|---|---|
| **Plan, then free (PAID)** (par défaut) | Cod travaille sur votre forfait ; quand le seuil de pourcentage de blocage est atteint, il passe aux modèles gratuits pour cette session. Les tâches de niveau 3 attendent (mises en pause) | Utilisé en premier ; le routeur transmet tel quel la requête et la connexion de Claude Code à Claude |
| **Mixed (MIXED)** | Le travail se fait sur les modèles gratuits, le forfait payant n'est utilisé que pour les contrôles de sécurité, sinon verdict local | Forfait payant seulement pour le contrôle de sécurité |
| **Free only (FREE)** | Seuls les modèles gratuits sont utilisés | Jamais utilisé |

**Le mode choisi reste (1.124.97).** Le routeur garde le dernier mode valide dans `last-mode.json`, à côté de `routing.json`. Si `routing.json` est absent, vide, à moitié écrit ou occupé un instant, ou si le routeur redémarre, le mode que vous avez choisi reste ; seule une toute nouvelle installation démarre sur le mode par défaut. Chaque changement de mode et chaque repli est écrit, une ligne chacun, dans `mode-changes.jsonl` dans le dossier du routeur (heure, ancien, nouveau, raison, qui l'a demandé ; jamais une clé ni un prompt).

Le routeur écrit le mode choisi dans le `env` de vos réglages Claude Code (`%USERPROFILE%\.claude\settings.json`) : seulement les valeurs dont il a besoin, une copie est gardée sous `settings.json.dream-router.bak`, et tout ce que vous avez réglé vous-même est laissé intact.

Plan, then free (PAID) fait passer la connexion de votre forfait par un programme sur votre PC. Les conditions du forfait de Claude limitent l'usage de ses identifiants en dehors des applications d'Anthropic : le choix vous appartient.

## Ce qu'il vous faut

1. Des comptes gratuits chez quelques fournisseurs. Chacun vous donne une **clé API** : un long mot de passe que le routeur utilise pour appeler leurs modèles gratuits. Pas d'abonnement, pas de carte.

| Fournisseur | Où obtenir la clé | Remarques |
|---|---|---|
| Google Gemini | https://aistudio.google.com/apikey | la clé commence par `AIza` ; un quota quotidien |
| Z.ai | https://z.ai/manage-apikey/apikey-list | seuls les modèles GLM Flash gratuits sont utilisés |
| NVIDIA | https://build.nvidia.com/settings/api-keys | la clé commence par `nvapi-` ; l'usage gratuit est destiné à l'évaluation ; lent sur les grosses requêtes |
| OpenRouter | https://openrouter.ai/keys | modèles `:free`, 50 requêtes par jour |
| Kilo Gateway | aucune clé nécessaire | modèles gratuits ; les prompts peuvent être journalisés |
| LLM7.io | https://dash.llm7.io (jeton gratuit, nécessaire depuis 2026) | |
| DeepSeek (payant, bon marché) | https://platform.deepseek.com/api_keys | pas gratuit : environ 0,30 USD par million de jetons d'entrée ; en dernier dans l'ordre, utilisé seulement quand tous les fournisseurs gratuits échouent |
| Groq | https://console.groq.com/keys | seules les petites requêtes rentrent dans sa limite gratuite |
| Ollama Cloud | https://ollama.com/settings/keys | en dernier dans l'ordre : son forfait gratuit a répondu « add credits » pour chaque modèle dans notre test |
| Cohere | https://dashboard.cohere.com/api-keys | clé d'essai : environ 20 requêtes par minute et 1 000 par mois ; modèles Command uniquement |
| Cloudflare Workers AI | https://dash.cloudflare.com/profile/api-tokens | le jeton seul suffit (le compte est trouvé tout seul) ; `ACCOUNT_ID:TOKEN` fonctionne aussi |
| ZenMux (payant) | https://zenmux.ai | paiement à l'usage : par jeton, après les gratuits, comme DeepSeek |

2. Lancez `update-my-profile.cmd` une fois (et après chaque mise à jour du kit), pour que le routeur soit dans votre profil.

## Le démarrer

Rien à lancer à la main : quand Cod démarre, le kit démarre le **gardien** du routeur, qui lance le routeur, le relance s'il s'arrête, et remplace une ancienne version après une mise à jour. Quand vous fermez la dernière session de Cod, le routeur s'arrête aussi. `dream-router.cmd` (dans `%USERPROFILE%\.claude\hooks`) le relance à la main si jamais vous en avez besoin.

Ouvrez la console, page **Models**, collez chaque clé dans sa case et appuyez sur **Save** (les clés ne sont enregistrées que sur ce PC, dans `%USERPROFILE%\.dream-router\keys.env`, et affichées avec les 4 derniers caractères). Le routeur teste chaque clé au démarrage, toutes les 30 minutes et après chaque enregistrement ; **Test keys** les teste tout de suite. Un fournisseur est vert quand sa clé fonctionne, gris pendant le contrôle, rouge avec la raison quand elle ne fonctionne pas.

## La page Models

- **Free models** : active ou désactive le routeur. **How Cod works** : les trois modes ci-dessus.
- **Providers and keys** : quels fournisseurs sont prêts, en pause (et quand ils reviennent) ou en panne, le modèle que chacun utilise, et les cases des clés. **Kilo Gateway est toujours la première carte** (les compteurs de modèles de chaque carte sont calculés sur les modèles que le fournisseur liste aujourd'hui : fonctionnel, en panne et non testé s'additionnent jusqu'au nombre listé ; un modèle sorti de la liste n'est pas compté), avec une bordure cyan et l'étiquette « No key needed - start here » : il fonctionne sans clé et ses modèles gratuits sont trouvés automatiquement ; tant qu'aucun autre fournisseur n'a de clé, la carte dit aussi « Add a provider key to unlock more models. »
- **Models used in the last 72 hours** (8 par page) : chaque modèle apparaît à mesure qu'il travaille, avec une barre de ses jetons, les plus utilisés en premier. Votre forfait s'affiche sous le nom `claude-plan`. Si la liste reste vide alors que Cod a tourné, le fichier `usage-72h.json` du routeur est peut-être abîmé (après une coupure de courant) : à partir de la 1.124.85, le routeur le met de côté sous `usage-72h.json.bad-<time>` et en crée un nouveau tout seul (redémarrez le routeur une fois pour le charger).
- **Where the tokens go** : pour chaque requête de Claude Code, la part des instructions, des outils et de la conversation, et pour la dernière requête combien d'outils UEFN ont été envoyés et lesquels l'outil de recherche a chargés.
- **Last errors** : quel fournisseur et quel modèle ont échoué, le message du fournisseur lui-même et la taille de la requête.
- **Model health** (1.124.60) : un tableau avec une ligne par modèle gratuit : fonctionnel, en échec ou pas encore testé, pourquoi il a échoué (limite atteinte, pas gratuit, disparu, problème serveur, trop lent), quand il sera testé ensuite et à quelle fréquence il répond bien. **Test keys** enregistre ici aussi ses résultats. Un modèle qui s'avère payant est marqué définitivement et n'est plus jamais essayé.
- **The totals** (1.124.120) : les pastilles au-dessus du tableau s'additionnent au nombre de modèles proposés dans la ligne du haut : fonctionnel + en échec + payant + clé requise + non testé. Seul ce que les fournisseurs affichés listent aujourd'hui est compté (les anciens enregistrements restent sur le disque) ; un modèle listé jamais testé compte comme non testé. **Tests overdue** indique combien attendent le gardien, qui fait un nombre limité d'appels par jour.

Un petit assistant, le **gardien des modèles**, contrôle lentement les modèles gratuits en arrière-plan, un à la fois, avec un espacement entre les fournisseurs. Il refuse un modèle payant ou au prix inconnu avant toute requête, donc le contrôle ne coûte jamais d'argent. La liste des fournisseurs gratuits autorisés (adresses et prix) vit dans un fichier de catalogue. Quand l'équipe envoie du travail à un modèle gratuit, elle en choisit un qui est en bonne santé et répartit les tâches parallèles entre des fournisseurs différents pour qu'elles ne tapent pas toutes sur la même limite.

### Le gardien tourne tout seul (1.124.77)

L'interrupteur **Keeper** en haut de *Providers and keys* active ou désactive le gardien des modèles. Il est **activé par défaut**, dans chaque mode du routeur (free, mixed et paid), et il n'utilise que des modèles gratuits. Quand il est actif, un petit processus séparé (`python tools/model_keeper.py loop --lab <Claude folder>`) contrôle un modèle gratuit toutes les 10 minutes, sans rien d'autre : ni paquet, ni pipeline, ni travail, donc il continue de tourner quand le pipeline est arrêté. La ligne à côté de l'interrupteur indique s'il tourne, quand il a tourné pour la dernière fois, quand il tournera ensuite et combien d'appels il a faits aujourd'hui sur 100.

Ce qu'il ne fera jamais : appeler un fournisseur payant ou un modèle qui n'est pas gratuit (`is_free` et la liste des fournisseurs payants décident avant toute requête), faire plus de 100 appels par jour (le nombre est dans le code ; la commande ne peut que le baisser), appeler deux fois le même fournisseur dans un délai de 2 minutes, ou continuer d'appeler un fournisseur qui ne répond plus. Il n'attend pas que vos agents soient inactifs. Il tourne dans chaque mode du routeur (paid, mixed, free), car il n'appelle jamais que des modèles gratuits, et il ignore `Claude/STOP`, qui appartient au pipeline : seul `Claude/KEEPER-STOP` l'arrête (l'interrupteur crée et supprime ce fichier). Au démarrage, il efface aussi les entrées de `lockout.json` et `pauses.json` dont le délai est déjà passé. Un seul gardien tourne à la fois pour un projet (un fichier de verrou dans `Claude/logs`).

**Pour le désactiver :** appuyez sur l'interrupteur Keeper de la page Models, ou créez le fichier `Claude/KEEPER-STOP` (il arrête la boucle en quelques secondes ; supprimez le fichier et il redémarre au prochain démarrage de session). **Ce qu'il coûte :** rien ; il ne fait que des sondes gratuites, un tour toutes les 10 minutes et au plus 100 appels par jour. Le gardien est **activé par défaut** (1.124.79) : un projet sans ce réglage compte comme actif, et seule une valeur `false` explicite (l'interrupteur éteint) ou `Claude/KEEPER-STOP` l'arrête. L'interrupteur est enregistré sous `model_keeper.enabled` dans `Claude/config/kit-settings.json`. À chaque démarrage de session, `ensure-keeper.ps1` lance la boucle. Il trouve le script dans `~/.claude/kit-template/tools`, où `update-my-profile.cmd` place `model_keeper.py` et les modules dont il a besoin ; `model_keeper.script` ne sert qu'à un emplacement personnalisé.

**Il trouve les modèles gratuits tout seul** (1.124.81) : une fois par jour, et au démarrage quand rien ne fonctionne, le gardien lit la liste des modèles de chaque fournisseur utilisable (Kilo n'a pas besoin de clé ; les autres une fois que leur clé est dans `keys.env`, et une clé que vous ajoutez est prise en compte au tour suivant). Il ne lit que la liste, n'appelle jamais un modèle pour cela, et respecte la limite de 100 appels par jour. Un modèle n'est ajouté comme « jamais testé » que s'il est gratuit (prix zéro, un nom `:free`, ou une règle gratuite dans le catalogue) et que la liste indique qu'il répond seulement en texte. Si une liste ne dit pas ce qu'un modèle produit, le modèle est laissé de côté. Un modèle dont la liste se contredit (prix zéro mais marqué non gratuit, ou l'inverse) est laissé de côté lui aussi, sauf si son nom finit par `:free` ou si le catalogue a une règle gratuite pour lui. La page Models affiche « Discovering free models: X of Y checked, Z working », et « Add a provider key to find more » quand vous n'avez encore aucune clé.

**Quel modèle il essaie ensuite** (1.124.79) : d'abord ceux jamais testés, puis les modèles qui fonctionnent pour les rafraîchir (les plus anciens en premier), puis les modèles en échec. Un modèle trouvé par le balayage est appelé à l'adresse de son fournisseur comme tout modèle du catalogue. Un modèle en échec attend 1 heure, durée doublée à chaque échec d'affilée, jusqu'à 24 heures. Un modèle qui répond « not found » (404 ou 410) trois fois d'affilée est mis de côté jusqu'à ce que le balayage le liste de nouveau. **Gratuit ou payant** se calcule à chaque fois à partir du catalogue et de la liste du fournisseur elle-même, jamais à partir d'un indicateur enregistré ; un modèle sans information de prix est inconnu et n'est pas appelé.

**La chaîne gratuite** (1.124.77) : DeepSeek et ZenMux (paiement par jeton) ne font plus partie de la chaîne du routeur pour les fournisseurs gratuits, et les modes gratuits ne les utilisent jamais ; ils restent définis pour le mode payant. La chaîne compte désormais les douze fournisseurs gratuits.

## Comment le routeur économise des jetons et fait tourner Cod

- **Quand tous les modèles gratuits sont occupés en même temps** (tous les quotas utilisés pendant un moment), le routeur n'abandonne pas : il garde la requête et réessaie tous les fournisseurs toutes les 3 minutes (plus tôt quand la pause de l'un se termine). Si Claude Code abandonne quand même après ses propres nouvelles tentatives, un hook tape un court « continue » dans la session toutes les 3 minutes jusqu'à ce qu'un modèle réponde : Cod ne s'arrête jamais pour vous attendre.
- **Un modèle imposé n'est que le premier choix.** Un travail fixé à un modèle (`--model dream:provider/model`) passe au modèle gratuit suivant quand celui-ci est en pause ou en échec, et jamais à un modèle payant. Pour utiliser le modèle imposé et rien d'autre, mettez `"pin_strict": true` dans `routing.json`.
- **Un travail arrêté par des modèles occupés est relancé.** Le pipeline attend 2, 4, 8 ... jusqu'à 30 minutes et relance le même travail ; ces tentatives ne sont pas comptées contre lui.
- Quand un fournisseur est à sa limite, lent ou refuse une requête, le routeur passe tout seul au suivant. Un modèle qui n'est pas gratuit pour votre compte est mis de côté pendant 6 heures, même à travers les redémarrages.
- **Plan, then free (PAID)** fait passer la connexion de votre forfait par un programme sur votre PC. Les conditions du forfait de Claude limitent l'usage de ses identifiants en dehors des applications d'Anthropic : le choix vous appartient.
- Les sorties d'outils envoyées à un modèle gratuit sont réduites de la même façon à chaque fois : couleurs et lignes répétées retirées, les sorties très longues gardées par leur début et leur fin avec une note. Les requêtes de votre forfait passent sans modification, pour que le cache de prompt de Claude continue de fonctionner.
- **Effacer les anciens résultats d'outils** (activé par défaut) : dans une longue conversation, le routeur remplace les résultats d'outils plus anciens que les 5 derniers par une note d'une ligne (le nom de l'outil et la quantité coupée), et ne garde que la dernière copie d'un long texte qui apparaît deux fois. Ce que vous avez écrit n'est jamais touché, et le travail récent reste entier. La page Models indique combien a été économisé.
- Les outils UEFN parviennent aux modèles gratuits : le routeur les charge comme le fait Claude, seulement quand l'outil de recherche les demande, et raccourcit les noms d'outils plus longs que ce que les fournisseurs gratuits acceptent (64 caractères), puis rend le vrai nom.
- **Répartir la charge** (activé par défaut) : les fournisseurs qui ont répondu dans les 30 dernières minutes se relaient, pour qu'aucun quota gratuit ne s'épuise en premier. Désactivé, le fournisseur qui a répondu en dernier est essayé en premier. Un fournisseur qui se bloque ou a utilisé son quota quotidien est laissé tranquille pendant 10 minutes (retenu à travers les redémarrages) ; un modèle qui se bloque deux fois de suite est mis de côté pendant 30 minutes.
- Le mode de permission automatique fonctionne sur les modèles gratuits : son contrôle de sécurité est envoyé comme une requête ordinaire par le routeur. Ce contrôle renvoie toute la session à chaque action (environ 45 000 jetons) : avec **Safety check on free models: Short** (par défaut), le routeur n'envoie que vos messages et la partie récente de la session, une fraction des jetons. Full envoie tout, comme le ferait Claude.
- **Accepter les modifications sur les modèles gratuits** (désactivé par défaut) : avec Free only (FREE), Cod démarre en mode de permission « accept edits », donc ce contrôle de sécurité ne tourne jamais, mais Cod demande avant chaque commande qui n'est pas déjà autorisée. Désactivé, Cod reste en mode automatique et le contrôle de sécurité est envoyé court. Votre propre mode de permission revient quand vous quittez Free only (FREE).

## Quand votre forfait Claude est utilisé

Vous n'avez jamais à taper la part du forfait que vous avez utilisée. Le routeur enregistre ce que disent les réponses du forfait lui-même (`plan-state.json` dans le dossier du routeur) : quand la limite est atteinte, il garde l'heure exacte de réinitialisation, et après cette heure la prochaine vraie requête retente le forfait. Aucune requête de sonde n'est faite. Un pourcentage d'utilisation n'est affiché que si les réponses du forfait en apportent un, et il est oublié à la réinitialisation de la fenêtre ou après un jour. Quand rien n'est connu, le mode décide.

| Mode | Quand le forfait est utilisé |
|---|---|
| Free only | Jamais |
| Safe | Seulement pour le contrôle de sécurité |
| Plan, then free | Tant que le forfait n'est pas arrêté et que son utilisation déclarée est sous le pourcentage de blocage des réglages (95 % sauf modification) |
| Plan only | Toujours ; le refus du forfait lui-même est l'arrêt |

La page Models affiche le mode, l'état et l'utilisation du forfait, d'où ils viennent, leur âge et qui a servi la dernière requête. Un ancien réglage `weekly_used_pct` ou un `budget.json` écrit à la main est ignoré.

## Grosses tâches : petits morceaux

Une longue session relit toute sa conversation à chaque requête, et c'est là l'essentiel des jetons (et des minutes sur les modèles gratuits). Pour une grosse tâche, utilisez `/pieces <task>` (agent `piece-orchestrator`) : la tâche est découpée en 2 à 6 petits morceaux, chacun exécuté dans une session courte et neuve qui ne reçoit que son brief et les notes des morceaux précédents. Quand un morceau échoue, il était trop gros : il est redécoupé en morceaux plus petits (jusqu'à 3 niveaux). Un morceau qui échoue encore est tenté sur au moins 10 autres modèles gratuits, l'un après l'autre, et seulement alors sauté ; les morceaux suivants en sont informés et contournent le problème. La série ne s'arrête jamais sur un échec et termine autant de morceaux qu'elle peut (`python Claude/hooks/pieces.py status <task>` affiche l'arbre). Les outils UEFN qui ne font que lire le niveau tournent sans demander la permission, donc une session sans surveillance ne s'arrête pas là ; les outils qui modifient la carte demandent toujours.

## À quoi s'attendre

Les modèles gratuits sont moins bons que Claude en Verse et sur les outils de l'éditeur : attendez-vous à plus de tours de correction. Les relecteurs du kit et la règle « le même échec deux fois : s'arrêter et demander » restent actifs. Les fournisseurs gratuits peuvent utiliser ce que vous envoyez pour entraîner leurs modèles. Les quotas gratuits s'épuisent au cours de la journée : avec seulement quelques clés, Cod peut trouver tous les fournisseurs en pause pendant un moment.

## Historique des modèles

Le routeur garde un historique quotidien de chaque modèle gratuit qu'il utilise, et une page de résumé hebdomadaire dans le second cerveau.

### Fichiers JSONL quotidiens

- **Emplacement** : `%USERPROFILE%\.dream-router\history\YYYY-MM.jsonl` (un fichier par mois)
- **Écrit** : à la première requête après minuit, et à la fermeture du routeur (`/router/quit`)
- **Une ligne par modèle et par jour** — jamais de doublons. Chaque ligne contient :
  - `date` (YYYY-MM-DD)
  - `provider` (gemini, openrouter, nvidia, etc.)
  - `model` (par ex. `gemini-flash-latest`, `qwen/qwen3-coder:free`)
  - `requests` (total des requêtes du jour)
  - `failures` (requêtes en échec du jour)
  - `tokens_in`, `tokens_out` (totaux du jour)
  - `median_ms` (temps médian de réponse, depuis `perf.json`)
- Les fichiers de plus de 12 mois sont laissés tranquilles (pas de suppression automatique).

### Page de résumé hebdomadaire dans le second cerveau

- **Quand** : le lundi, au premier démarrage du routeur de la semaine.
- **Où** : `<vault>/wiki/kit/modelli-gratuiti.md` (chemin du coffre, règle 11 de `~/.claude/CLAUDE.md` ; ignorée quand il s'agit de l'espace réservé `C:\SecondBrainOssidian`).
- **Contenu** : Markdown avec le frontmatter du coffre, indiquant qu'il est écrit par le routeur (et non par second-brain-librarian). Se remplace lui-même chaque semaine.
- **Index** : ajoute une ligne dans `wiki/indice.md` si elle manque.
- **Journal** : une ligne dans `wiki/log.md`.

### Résumé en ligne de commande

```bash
python %USERPROFILE%\.claude\hooks\model_history.py summary [--weeks 4]
```
Affiche du Markdown avec :
- Les meilleurs modèles (réponses / échecs / temps moyen)
- Les fournisseurs qui ont fonctionné
- Les modèles qui ont cessé de fonctionner (ayant eu des requêtes mais 0 la dernière semaine)

### Lien d'historique sur la page Models

Un petit lien **« history »** à côté de la pastille **learned** sur la page Models ouvre `GET /router/history` (le même résumé, en texte sûr pour HTML).

## Quand quelque chose ne va pas

| Ce que vous voyez | Quoi faire |
|---|---|
| `cod.cmd --plan` utilise encore des modèles gratuits | Corrigé dans la 1.124.21 : mettez à jour votre profil (`update-my-profile.cmd`) |
| Cod : « Connection refused » | Le routeur ne tourne pas : lancez `dream-router.cmd` ; le gardien le fait tourner ensuite en permanence. Regardez `%USERPROFILE%\.dream-router\guardian.log` et `router.log` |
| Un fournisseur est rouge | Lisez la raison à côté : une mauvaise clé, un pare-feu, un modèle qui n'est pas gratuit. Collez une nouvelle clé ou laissez-le |
| LLM7 affiche « no key » | LLM7 demande maintenant un jeton gratuit sur dash.llm7.io : collez-le, ou retirez LLM7 |
| Tous les fournisseurs en pause | Les quotas gratuits sont épuisés ; ils reviennent tout seuls (la page indique quand) |
| En Plan, then free, une ligne rouge dit que la connexion de votre forfait n'atteint pas le routeur | Votre forfait ne peut pas passer par le routeur sur ce PC : choisissez Plan only ou Free only |
