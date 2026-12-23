<!-- i18n: lang=fr source=docs/manual/the-second-brain.md reviewed=no srcsha=c57e00169212 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../docs/manual/the-second-brain.md">docs/manual/the-second-brain.md</a>.</em></p>

# Le second cerveau

Un dossier de fichiers texte brut que chaque projet lit et que les assistants tiennent à jour. La session suivante repart là où la précédente s'est arrêtée.

![The second brain](images/13-the-second-brain.png)

Chaque nouvelle conversation commence vierge. Les plans, les décisions et ce qui a marché la semaine dernière disparaissent, sauf s'ils vivent à un endroit que les assistants peuvent lire. Le second cerveau est cet endroit. Il se trouve **en dehors de tout projet**, donc ce qu'une carte apprend, la carte suivante part de là. Il est désactivé tant que vous ne lui donnez pas de dossier, et le kit fonctionne sans lui. Avec lui, chaque carte démarre à partir de ce que le kit sait déjà.

## Ce qu'il contient

| Partie | Ce qu'il y a dedans | Qui l'écrit |
| --- | --- | --- |
| `raw/` | Les sources : la spécification et les bugs d'un projet, un extrait de Verse, des notes. Lu, jamais modifié | Vous, ou un projet terminé |
| `wiki/` | Des pages qui se relient entre elles : une page par mécanique, appareil, leçon ou chapitre du kit | Un seul assistant, le bibliothécaire (`second-brain-librarian`) |
| `wiki/hot.md` | Une douzaine de lignes : sur quoi vous travaillez, ce qui a changé en dernier, ce qui reste ouvert | Le bibliothécaire, après chaque compilation |
| `wiki/kit/` | Ce manuel, écrit sous forme de pages wiki, pour que le kit puisse répondre à « comment le kit fait-il ceci ? » | Produit par le kit à chaque version |
| `output/` | Réponses et brouillons qui peuvent être jetés | N'importe quel assistant |
| `CLAUDE.md` | Les règles du coffre : format des pages, règle de mise à jour sur place, méthodes de travail | Vous, une fois (le kit vous fournit le modèle) |

Les premiers éléments qu'il contient sont des **mécaniques** qui ont fonctionné (un ramassage, un minuteur de manche, un panneau de score en Verse), ce qui n'a **pas** fonctionné (gardé comme contre-preuve), les **leçons** de chaque carte et les **connaissances propres au kit**. Une mécanique a une seule page, et non une page par projet : quand une version meilleure est construite, l'ancienne passe dans un historique daté, et une approche différente mais valide reste comme variante.

## L'activer

Cinq étapes, une seule fois. Elles figurent aussi dans [Installation](ch:install).

1. Créez un dossier n'importe où en dehors de vos projets UEFN, par exemple `C:\UEFN_Progetti\second-brain`, avec `raw`, `wiki` et `output` à l'intérieur.
2. Copiez `second-brain-template/CLAUDE.md` du kit à la racine de ce dossier. Vérifiez le vrai nom du fichier dans un terminal (`dir CLAUDE*`) : il doit s'appeler exactement `CLAUDE.md`.
3. Copiez `second-brain-template/wiki/kit/` dans le dossier `wiki/` du coffre, et créez `wiki/index.md` avec une ligne pour lui.
4. Lancez `update-my-profile.cmd` du kit, puis indiquez le chemin complet du coffre dans la règle 11 (« Second brain path ») de `~/.claude/CLAUDE.md`. La mise à jour ajoute aussi la règle 15, la courte règle qui indique à chaque session comment l'utiliser.
5. Redémarrez votre session Claude, puis lancez `/kit-doctor`. Il indique si le coffre est trouvé et ce qui manque encore (en général seulement `wiki/hot.md`, que le bibliothécaire écrit après sa première compilation).

> **Tip** Vous pouvez demander à Cod de tout faire : la commande de relais « turn the second brain on » exécute les cinq étapes et prouve chacune avec une sortie réelle.

## Ce qui se passe pendant une session

- **Au début**, un hook affiche `wiki/hot.md`, l'ordre de lecture et le nombre de sources brutes qui attendent d'être ingérées. Cela ne coûte aucun jeton d'IA.
- **Avant de vous poser une question**, un assistant cherche la réponse dans le coffre (et dans les leçons de genre). S'il en trouve une, il la propose et ne demande qu'un oui.
- **L'ordre de lecture est toujours** `hot.md`, puis `wiki/index.md`, puis l'index du sujet, puis la page. Un assistant ne lit jamais le coffre pour une question générale de code, ce qui le garde peu coûteux.
- **Quand un assistant construit quelque chose de réutilisable**, il le transmet au bibliothécaire avec un bref message. Le bibliothécaire met à jour la seule page de cette mécanique et réécrit `hot.md`.
- **Après chaque page écrite sous `wiki/`**, un hook lance les contrôles gratuits ci-dessous. Si un lien est cassé ou si une citation ne figure pas dans sa source, le problème revient dans le même tour et la page est corrigée avant que le travail n'avance.

## Les contrôles gratuits

Ce sont des scripts simples (`vault_check.py` dans la skill `second-brain-query`). Aucune IA n'intervient, donc ils ne coûtent rien et ne peuvent pas être convaincus d'approuver une erreur.

| Commande | Ce qu'elle vous dit |
| --- | --- |
| `status` | Quels fichiers bruts sont nouveaux, modifiés ou supprimés depuis la dernière ingestion (selon le contenu, pas la date), et quelles pages sont périmées. Exemple : `status: 2 pending (1 new, 1 changed, 0 deleted)` |
| `done raw/<file> wiki/<page>...` | Enregistre qu'une source a été ingérée dans ces pages |
| `quotes` | Chaque citation `> "exact text" - raw/<file>` doit exister mot pour mot dans ce fichier brut. Exemple : `quotes: 3 checked, 0 problem(s)` |
| `links` | Liens cassés entre les pages. Exemple : `links: 22 article file(s), 0 broken link(s)` |
| `stats`, `dups`, `names` | Champs ou sections manquants, pages en double possibles, noms de dossiers (les coffres anglais et italiens fonctionnent tous deux) |
| `hot` | Affiche `wiki/hot.md` |

## Rester honnête

L'assistant qui écrit une page ne doit pas être le seul à la contrôler : un modèle qui relit son propre travail a tendance à se donner raison. C'est pourquoi les contrôles sont des scripts. Une affirmation forte porte une ligne de citation, et le script prouve que la citation figure dans la source. Une source modifiée après son ingestion est signalée, avec les pages qui en dépendent.

Les contrôles prouvent qu'une page recopie sa source, pas que la source a raison. Une source fausse produit une page fidèlement fausse. Donc, quand les sources se contredisent, le bibliothécaire écrit les deux sous *Counter-evidence* au lieu de lisser le désaccord, et la commande `audit` cherche, sur demande, les contradictions, les pages orphelines et les pages périmées.

## Où il est faible

- **Il est vide au début.** Avec moins d'une cinquantaine de pages, il se comporte comme une bonne recherche. Il se rentabilise sur plusieurs cartes.
- **Les pages deviennent périmées.** Lancez l'audit de temps en temps. Un wiki qui ne fait que grandir finit par se contredire.
- **Il ne vaut que ce qu'on y met.** Gardez les fichiers privés, les codes d'île et les clés hors de `raw/`. Ce que les assistants lisent est envoyé au modèle.
- **Il est à vous.** Ce sont des fichiers simples : ouvrez-les dans Obsidian, modifiez-les, déplacez-les. Rien n'est verrouillé.

## Si quelque chose ne fonctionne pas

| Ce que vous voyez | Ce que cela signifie |
| --- | --- |
| `/kit-doctor` : « second brain: off (placeholder) » | La règle 11 contient encore `<SECOND_BRAIN_PATH>`. Indiquez le chemin (étape 4) |
| « not a valid vault » | Le dossier a besoin de `CLAUDE.md` et de `wiki/` à sa racine |
| « the kit's own knowledge is not in the vault yet » | Copiez `wiki/kit/` (étape 3) |
| Rien ne s'affiche au début d'une session | Le projet n'a pas encore le hook `brain_brief.py` : lancez `/kit-update` et redémarrez la session |
| Une page échoue toujours à `quotes` | La citation n'est pas dans le fichier brut mot pour mot : recopiez-la exactement, ou supprimez la ligne de citation |
