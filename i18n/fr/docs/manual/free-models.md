<!-- i18n: lang=fr source=docs/manual/free-models.md reviewed=no srcsha=79143896eef6 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique, corrections bienvenues. Texte source en anglais (version 1.124.139).</em></p>

# Modèles gratuits et 24/7

Le Dream Router est un petit programme sur votre PC qui permet à Cod de travailler sur des modèles gratuits : tout le temps, ou seulement lorsque votre plan Claude est à sa limite. Il démarre et s'arrête tout seul avec Cod, et un gardien le redémarre s'il s'arrête jamais.

## Les quatre modes

Choisissez-en un sur la page **Models** de la console. Il s'applique à la prochaine session Cod, quelle que soit la façon dont vous lancez Cod.

| Mode | Ce qui se passe | Votre plan Claude |
|---|---|---|
| **Mixed (plan then free)** (par défaut) | Cod travaille sur votre plan ; à la limite, il bascule sur des modèles gratuits dans la même session. Les tâches de niveau 3 attendent (en pause) | Utilisé en premier ; le routeur transmet la requête et la connexion de Claude Code à Claude sans modification |
| **Paid (plan)** | Votre plan Claude uniquement ; pas de modèles gratuits | Toujours utilisé |
| **Safe** | Travail sur des modèles gratuits ; seul le contrôle de sécurité utilise votre plan, sinon un verdict local | Uniquement pour le contrôle de sécurité |
| **Free** | Modèles gratuits uniquement | Jamais utilisé |

**Le mode choisi est conservé (1.124.97).** Le routeur garde le dernier mode valide dans `last-mode.json` à côté de `routing.json`. Si `routing.json` est manquant, vide, partiellement écrit ou occupé pendant un moment, ou si le routeur redémarre, le mode que vous avez choisi reste ; seule une nouvelle installation démarre sur celui par défaut. Chaque changement de mode et chaque repli est écrit, une ligne chacun, dans `mode-changes.jsonl` dans le dossier du routeur (heure, ancien, nouveau, raison, qui a demandé ; jamais une clé ou un prompt).

Le routeur écrit le mode choisi dans le `env` de vos paramètres Claude Code (`%USERPROFILE%\.claude\settings.json`) : seulement les valeurs dont il a besoin, une copie est conservée sous le nom `settings.json.dream-router.bak`, et tout ce que vous définissez vous-même est laissé intact.

Mixed (plan then free) envoie la connexion de votre plan via un programme sur votre PC. Les conditions du plan de Claude limitent l'utilisation de ses identifiants en dehors des applications d'Anthropic : le choix vous appartient.

## Ce dont vous avez besoin

1. Des comptes gratuits chez quelques fournisseurs. Chacun vous donne une **API key** : un mot de passe long que le routeur utilise pour appeler leurs modèles gratuits. Pas d'abonnement, pas de carte.

| Fournisseur | Où obtenir la clé | Notes |
|---|---|---|
| Google Gemini | https://aistudio.google.com/apikey | la clé commence par `AIza` ; un quota quotidien |
| Z.ai | https://z.ai/manage-apikey/apikey-list | seuls les modèles gratuits GLM Flash sont utilisés |
| NVIDIA | https://build.nvidia.com/settings/api-keys | la clé commence par `nvapi-` ; l'utilisation gratuite est pour l'évaluation ; lent sur les grosses requêtes |
| OpenRouter | https://openrouter.ai/keys | modèles `:free`, 50 requêtes par jour |
| Kilo Gateway | aucune clé nécessaire | modèles gratuits ; les prompts peuvent être enregistrés |
| LLM7.io | https://dash.llm7.io (jeton gratuit, nécessaire depuis 2026) | |
| DeepSeek (payant, bon marché) | https://platform.deepseek.com/api_keys | pas gratuit : environ 0,30 USD par million de jetons d'entrée ; pas dans la chaîne gratuite, donc les modes gratuits ne l'utilisent jamais |
| Groq | https://console.groq.com/keys | seules les petites requêtes tiennent dans sa limite gratuite |
| Ollama Cloud | https://ollama.com/settings/keys | dernier dans l'ordre : son plan gratuit a répondu "add credits" pour chaque modèle lors de notre test |
| Cohere | https://dashboard.cohere.com/api-keys | clé d'essai : environ 20 requêtes par minute et 1 000 par mois ; modèles Command uniquement |
| Cloudflare Workers AI | https://dash.cloudflare.com/profile/api-tokens | le jeton seul suffit (le compte est trouvé tout seul) ; `ACCOUNT_ID:TOKEN` fonctionne aussi |
| api.airforce | https://api.airforce/ | uniquement ses modèles `:free` |
| OrcaRouter | https://www.orcarouter.ai/ | uniquement `orcarouter/free` |
| ZenMux (payant) | https://zenmux.ai | paiement à l'utilisation par jeton ; pas dans la chaîne gratuite, comme DeepSeek |

2. Exécutez `update-my-profile.cmd` une fois (et après chaque mise à jour de kit), afin que le routeur soit dans votre profil.

## Démarrer

Rien à démarrer à la main : lorsque Cod démarre, le kit démarre le **guardian** du routeur, qui démarre le routeur, le redémarre s'il s'arrête, et remplace une ancienne version après une mise à jour. Lorsque vous fermez la dernière session Cod, le routeur s'arrête aussi. `dream-router.cmd` (dans `%USERPROFILE%\.claude\hooks`) le redémarre à la main si jamais vous en avez besoin.

Ouvrez la console, page **Models**, collez chaque clé dans sa case et appuyez sur **Save** (les clés sont enregistrées uniquement sur ce PC, dans `%USERPROFILE%\.dream-router\keys.env`, affichées avec les 4 derniers caractères). Le routeur teste chaque clé au démarrage, toutes les 30 minutes et après que vous en ayez enregistré une ; **Test keys** les teste maintenant. Un fournisseur est vert quand sa clé fonctionne, gris pendant qu'il est vérifié, rouge avec la raison quand il ne fonctionne pas.
## La page Models

- **Free models** : active ou désactive le routeur. **How Cod works** : les quatre modes ci-dessus.
- **Providers and keys** : quels fournisseurs sont prêts, en pause (et quand ils reviennent) ou ne fonctionnent pas, le modèle utilisé par chacun et les champs de clés. **Kilo Gateway est toujours la première carte** (les nombres de modèles de chaque carte portent sur les modèles que le fournisseur liste actuellement : le total des modèles fonctionnels, non fonctionnels et non testés correspond au nombre indiqué ; un modèle qui a quitté la liste n'est pas compté), avec une bordure cyan et le libellé « No key needed - start here » : elle fonctionne sans clé et ses modèles gratuits sont trouvés automatiquement ; tant qu'aucun autre fournisseur n'a de clé, la carte indique également « Add a provider key to unlock more models. ».
- **Models used in the last 72 hours** (8 par page) : chaque modèle apparaît lorsqu'il fonctionne, avec une barre de ses tokens, le plus utilisé en premier. Votre plan s'affiche comme `claude-plan`. Si la liste reste vide bien que Cod ait été exécuté, le fichier `usage-72h.json` du routeur peut être endommagé (après une coupure de courant) : à partir de 1.124.85, le routeur le met de côté sous le nom `usage-72h.json.bad-<time>` et en démarre un nouveau automatiquement (redémarrez le routeur une fois pour charger celui-ci).
- **Where the tokens go** : pour chaque requête Claude Code, le détail des instructions, des outils et de la conversation, et pour la dernière requête, combien d'outils UEFN ont été envoyés et lesquels tool search a chargés.
- **Last errors** : quel fournisseur et quel modèle ont échoué, le message du fournisseur lui-même et la taille de la requête.
- **Model health** (1.124.60) : un tableau avec une ligne par modèle gratuit : fonctionnel, en échec ou non encore testé, la raison de l'échec (limite atteinte, pas gratuit, disparu, problème de serveur, trop lent), quand il sera testé ensuite et combien de fois il a bien répondu. **Test keys** enregistre aussi ses résultats ici. Un modèle qui s'avère être payant est marqué comme permanent et n'est jamais réessayé.
- **The totals** (1.124.120) : les pastilles au-dessus du tableau additionnent le nombre de modèles proposés sur la ligne supérieure : working + failing + paid + needs key + untested. Seul ce que les fournisseurs affichés listent aujourd'hui est compté (les anciens enregistrements restent sur le disque) ; un modèle listé jamais testé compte comme untested. **Tests overdue** indique combien attendent le keeper, qui effectue un nombre limité d'appels par jour.

Un petit assistant, le **model keeper**, vérifie lentement les modèles gratuits en arrière-plan, un par un, avec un espacement entre les fournisseurs. Il refuse tout modèle payant ou à prix inconnu avant qu'une quelconque requête ne soit faite, donc la vérification ne coûte jamais d'argent. La liste des fournisseurs gratuits autorisés (adresses et prix) se trouve dans un fichier de catalogue. Lorsque l'équipe envoie du travail à un modèle gratuit, elle en choisit un qui est sain et répartit les tâches parallèles sur différents fournisseurs afin qu'ils n'atteignent pas tous la même limite.

### Le keeper s'exécute seul (1.124.77)

L'interrupteur **Keeper** en haut de *Providers and keys* active ou désactive le model keeper. Il est **on by default**, dans tous les modes de routeur (free, mixed et paid), et il utilise uniquement des modèles gratuits. Lorsqu'il est activé, un petit processus séparé (`python tools/model_keeper.py loop --lab <Claude folder>`) vérifie un modèle gratuit toutes les 10 minutes, sans rien d'autre : pas de package, pas de pipeline, pas de travail ; il continue donc de s'exécuter lorsque le pipeline est arrêté. La ligne à côté de l'interrupteur indique s'il est en cours d'exécution, quand il a été exécuté pour la dernière fois, quand il s'exécutera ensuite et combien d'appels il a effectués aujourd'hui sur 100.

Ce qu'il ne fera jamais : appeler un fournisseur payant ou un modèle qui n'est pas gratuit (`is_free` et la liste des fournisseurs payants tranchent avant toute requête), effectuer plus de 100 appels par jour (le nombre est dans le code ; la commande peut seulement le réduire), appeler deux fois le même fournisseur en moins de 2 minutes, ou continuer à appeler un fournisseur qui a cessé de répondre. Il n'attend pas que vos agents soient inactifs. Il s'exécute dans tous les modes de routeur (paid, mixed, free), car il n'appelle que des modèles gratuits, et il ignore `Claude/STOP`, qui appartient au pipeline : seul `Claude/KEEPER-STOP` l'arrête (l'interrupteur crée et supprime ce fichier). Au démarrage, il efface aussi les entrées de `lockout.json` et `pauses.json` dont le délai a déjà expiré. Un seul keeper s'exécute à la fois pour un projet (un fichier de verrouillage dans `Claude/logs`).

**Pour l'éteindre :** appuyez sur l'interrupteur Keeper sur la page Models, ou créez le fichier `Claude/KEEPER-STOP` (cela arrête la boucle en quelques secondes ; supprimez le fichier et il redémarrera au prochain lancement de session). **Ce que cela coûte :** rien ; il effectue uniquement des sondages gratuits, une série toutes les 10 minutes et au maximum 100 appels par jour. Le keeper est **on by default** (1.124.79) : un projet sans réglage compte comme activé, et seul un `false` explicite (l'interrupteur éteint) ou `Claude/KEEPER-STOP` l'arrête. L'interrupteur est enregistré sous `model_keeper.enabled` dans `Claude/config/kit-settings.json`. À chaque démarrage de session, `ensure-keeper.ps1` lance la boucle. Il trouve le script dans `~/.claude/kit-template/tools`, où `update-my-profile.cmd` place `model_keeper.py` et les modules dont il a besoin ; `model_keeper.script` est réservé à un emplacement personnalisé.

**Il trouve lui-même les modèles gratuits** (1.124.81) : une fois par jour, et au démarrage quand rien ne fonctionne, le keeper lit la liste des modèles de chaque fournisseur utilisable (Kilo n'a besoin d'aucune clé ; les autres une fois que leur clé est dans `keys.env`, et une clé que vous ajoutez est prise en compte au prochain cycle). Il lit uniquement la liste, n'appelle jamais un modèle pour cela, et maintient le plafond de 100 appels par jour. Un modèle est ajouté comme « never tested » uniquement s'il est gratuit (prix zéro, un nom contenant `:free`, ou une règle de gratuité dans le catalogue) et que la liste indique qu'il répond uniquement en texte. Si une liste ne précise pas ce qu'un modèle produit, il est exclu. Un modèle dont la liste est contradictoire (prix zéro mais marqué non gratuit, ou l'inverse) est également exclu, sauf si son nom se termine par `:free` ou si le catalogue contient une règle de gratuité pour lui. La page Models affiche « Discovering free models: X of Y checked, Z working » et « Add a provider key to find more » lorsque vous n'avez pas encore de clé.

**Quel modèle il teste ensuite** (1.124.79) : d'abord ceux jamais testés, puis les fonctionnels pour les rafraîchir (le plus ancien en premier), puis ceux en échec. Un modèle trouvé par le balayage est appelé à l'adresse de son fournisseur comme tout modèle du catalogue. Un modèle en échec attend 1 heure, doublée à chaque échec consécutif, jusqu'à 24 heures. Un modèle qui répond « not found » (404 ou 410) trois fois de suite est mis de côté jusqu'à ce que le balayage le reliste. **Free or paid** est déterminé à chaque fois à partir du catalogue et de la liste du fournisseur, jamais à partir d'un indicateur enregistré ; un modèle sans information de prix est inconnu et n'est pas appelé.

**La chaîne gratuite** (1.124.77) : DeepSeek et ZenMux (paiement par token) ne font plus partie de la chaîne de fournisseurs gratuits du routeur et les modes gratuits ne les utilisent jamais ; ils restent définis pour le mode paid. La chaîne est désormais composée des douze fournisseurs gratuits.
## Comment le routeur économise les jetons et permet à Cod de fonctionner

- **Quand tous les modèles gratuits sont occupés en même temps** (tous les quotas utilisés pendant un moment), le routeur n'abandonne pas : il conserve la requête et réessaie chaque fournisseur toutes les 3 minutes (plus tôt si la pause de l'un se termine). Si Claude Code finit par abandonner après ses propres tentatives, un hook tape un court "continue" dans la session toutes les 3 minutes jusqu'à ce qu'un modèle réponde : Cod ne s'arrête jamais pour vous attendre.
- **Un modèle épinglé n'est qu'un premier choix.** Un travail épinglé sur un modèle (`--model dream:provider/model`) passe au modèle gratuit suivant lorsque celui-ci est en pause ou en échec, et jamais vers un modèle payant. Pour utiliser uniquement le modèle épinglé, réglez `"pin_strict": true` dans `routing.json`.
- **Un travail arrêté par des modèles occupés est relancé.** Le pipeline attend 2, 4, 8 ... jusqu'à 30 minutes et redémarre le même travail ; ces tentatives ne sont pas comptabilisées contre lui.
- Quand un fournisseur atteint sa limite, est lent ou refuse une requête, le routeur passe au suivant automatiquement. Un modèle qui n'est pas gratuit pour votre compte est mis de côté pendant 6 heures, même après redémarrage.
- **Mixte (plan puis gratuit)** envoie la connexion de votre plan via un programme sur votre PC. Les conditions du plan de Claude limitent l'utilisation de ses identifiants en dehors des applications d'Anthropic : le choix vous appartient.
- Les sorties d'outils envoyées à un modèle gratuit sont réduites de la même manière à chaque fois : couleurs et lignes répétées supprimées, sorties très longues conservées avec leur début et leur fin accompagnés d'une note. Les requêtes sur votre plan passent sans être touchées, afin que le cache de prompts de Claude continue de fonctionner.
- **Effacer les anciens résultats d'outils** (activé par défaut) : dans une longue conversation, le routeur remplace les résultats d'outils antérieurs aux 5 derniers par une note sur une ligne (le nom de l'outil et la quantité coupée), et ne garde que la dernière copie d'un texte long qui apparaît deux fois. Ce que vous avez écrit n'est jamais touché, et le travail récent reste intact. La page Models indique la quantité économisée.
- Les outils UEFN atteignent les modèles gratuits : le routeur les charge comme le fait Claude, uniquement lorsque la recherche d'outils les demande, et raccourcit les noms d'outils plus longs que ce que les fournisseurs gratuits acceptent (64 caractères), puis redonne le vrai nom.
- **Répartir la charge** (activé par défaut) : les fournisseurs qui ont répondu dans les 30 dernières minutes se relaient, afin qu'aucun quota gratuit ne s'épuise en premier. Si cette option est désactivée, le fournisseur ayant répondu en dernier est essayé en premier. Un fournisseur qui bloque ou a utilisé son quota quotidien est laissé tranquille pendant 10 minutes (mémorisé après redémarrage) ; un modèle qui bloque deux fois de suite est mis de côté pour 30 minutes.
- Le mode autorisation automatique fonctionne sur les modèles gratuits : son contrôle de sécurité est envoyé comme une requête ordinaire via le routeur. Ce contrôle renvoie toute la session pour chaque action (environ 45k jetons) : avec **Contrôle de sécurité sur modèles gratuits : Court** (la valeur par défaut), le routeur n'envoie que vos messages et la partie récente de la session, une fraction des jetons. Complet envoie tout, comme le ferait Claude.
- **Accepter les modifications sur les modèles gratuits** (désactivé par défaut) : avec le mode Free, Cod démarre en mode autorisation accept-edits, de sorte que le contrôle de sécurité ne s'exécute jamais, mais Cod demande avant chaque commande qui n'est pas déjà autorisée. Désactivé, Cod reste en mode auto et le contrôle de sécurité est envoyé en version courte. Votre propre mode d'autorisation revient lorsque vous quittez le mode Free.

## Quand votre plan Claude est utilisé

Vous ne tapez jamais combien du plan vous avez utilisé. Le routeur enregistre ce que disent les réponses du plan (`plan-state.json` dans le dossier du routeur) : quand la limite est atteinte, il conserve l'heure exacte de réinitialisation, et après ce délai, la requête réelle suivante tente à nouveau d'utiliser le plan. Aucun appel de sonde n'est effectué. Un pourcentage d'utilisation n'est affiché que lorsque les réponses du plan en contiennent un, et il est oublié lors de la réinitialisation de la fenêtre ou après un jour. Quand rien n'est connu, le mode décide.

| Mode | Quand le plan est utilisé |
|---|---|
| Free | Jamais |
| Safe | Uniquement pour le contrôle de sécurité |
| Mixed (plan then free) | Tant que le plan n'est pas arrêté et que son utilisation rapportée est inférieure au pourcentage de blocage dans les paramètres (95 % sauf modification) |
| Paid (plan) | Toujours ; le refus propre au plan est l'arrêt |

La page Models affiche le mode, l'état et l'utilisation du plan, leur origine, leur ancienneté et qui a servi la dernière requête. Un ancien paramètre `weekly_used_pct` ou un fichier `budget.json` écrit manuellement est ignoré.

## Grosses tâches : petites pièces

Une longue session relit toute sa conversation à chaque requête, ce qui représente la majorité des jetons (et des minutes sur les modèles gratuits). Pour une grosse tâche, utilisez `/pieces <task>` (agent `piece-orchestrator`) : la tâche est découpée en 2-6 petites pièces, chacune exécutée dans une nouvelle session courte qui ne reçoit que son brief et les notes des pièces précédentes. Lorsqu'une pièce échoue, c'est qu'elle était trop grosse : elle est à nouveau découpée en plus petites pièces (jusqu'à 3 niveaux). Une pièce qui échoue toujours est essayée sur au moins 10 autres modèles gratuits, l'un après l'autre, et seulement alors sautée ; les pièces suivantes en sont informées et contournent le problème. L'exécution ne s'arrête jamais sur un échec et complète autant de pièces que possible (`python Claude/hooks/pieces.py status <task>` montre l'arborescence). Les outils UEFN qui ne font que lire le niveau s'exécutent sans demander d'autorisation, donc une session sans surveillance ne s'y arrête pas ; les outils qui modifient la carte continuent de demander.

## À quoi s'attendre

Les modèles gratuits sont plus faibles que Claude sur Verse et sur les outils d'édition : attendez-vous à plus de cycles de correction. Les relecteurs du kit et la règle "le même échec deux fois : arrêter et demander" restent actifs. Les fournisseurs gratuits peuvent utiliser ce que vous envoyez pour entraîner leurs modèles. Les quotas gratuits se terminent au cours de la journée : avec seulement quelques clés, Cod peut trouver tous les fournisseurs en pause pendant un moment.

## Historique des modèles

Le routeur conserve un historique quotidien de chaque modèle gratuit utilisé, et une page de résumé hebdomadaire dans le second brain.

### Fichiers JSONL quotidiens

- **Emplacement** : `%USERPROFILE%\.dream-router\history\YYYY-MM.jsonl` (un fichier par mois)
- **Écrit** : à la première requête après minuit, et à la fermeture du routeur (`/router/quit`)
- **Une ligne par modèle par jour** — jamais de doublons. Chaque ligne contient :
  - `date` (YYYY-MM-DD)
  - `provider` (gemini, openrouter, nvidia, etc.)
  - `model` (par ex. `gemini-flash-latest`, `qwen/qwen3-coder:free`)
  - `requests` (total des requêtes ce jour-là)
  - `failures` (requêtes ayant échoué ce jour-là)
  - `tokens_in`, `tokens_out` (totaux ce jour-là)
  - `median_ms` (temps de réponse médian de `perf.json`)
- Les fichiers vieux de plus de 12 mois sont laissés tels quels (pas de suppression automatique).

### Page de résumé hebdomadaire dans le second brain

- **Quand** : lundi, au premier démarrage du routeur de la semaine.
- **Où** : `<vault>/wiki/kit/modelli-gratuiti.md` (chemin du vault depuis la règle 11 de `~/.claude/CLAUDE.md` ; ignoré s'il s'agit du placeholder `C:\SecondBrainOssidian`).
- **Contenu** : Markdown avec le frontmatter du vault, indiquant qu'il est écrit par le routeur (pas par second-brain-librarian). Se remplace chaque semaine.
- **Index** : ajoute une ligne dans `wiki/indice.md` si elle est manquante.
- **Log** : une ligne dans `wiki/log.md`.

### Résumé CLI

```bash
python %USERPROFILE%\.claude\hooks\model_history.py summary [--weeks 4]
```
Affiche en Markdown :
- Meilleurs modèles (répondu / échoué / temps moyen)
- Fournisseurs ayant fonctionné
- Modèles ayant cessé de fonctionner (ont eu des requêtes mais 0 la semaine dernière)

### Lien historique de la page Models

Un petit lien **"history"** à côté du badge **learned** sur la page Models ouvre `GET /router/history` (même résumé sous forme de texte compatible HTML).

## Quand quelque chose tourne mal

| Ce que vous voyez | Ce qu'il faut faire |
|---|---|
| `cod.cmd --plan` utilise toujours des modèles gratuits | Corrigé dans 1.124.21 : mettez à jour votre profil (`update-my-profile.cmd`) |
| Cod: "Connection refused" | Le routeur ne tourne pas : lancez `dream-router.cmd` ; le guardian le maintient en marche ensuite. Regardez `%USERPROFILE%\.dream-router\guardian.log` et `router.log` |
| Un fournisseur est rouge | Lisez la raison à côté : une clé erronée, un pare-feu, un modèle qui n'est pas gratuit. Collez une nouvelle clé ou laissez-le |
| LLM7 affiche "no key" | LLM7 nécessite désormais un jeton gratuit de dash.llm7.io : collez-le, ou laissez LLM7 de côté |
| Tous les fournisseurs en pause | Les quotas gratuits sont épuisés ; ils reviennent d'eux-mêmes (la page indique quand) |
| En Mixte (plan puis gratuit), une ligne rouge indique que votre identifiant de plan n'atteint pas le routeur | Votre plan ne peut pas passer par le routeur sur ce PC : choisissez Paid (plan) ou Free |
