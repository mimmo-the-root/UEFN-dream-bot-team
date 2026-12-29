<!-- i18n: lang=fr source=docs/manual/community.md reviewed=no srcsha=598b2c152be1 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique, corrections bienvenues. Texte source en anglais (version 1.124.139).</em></p>

# Community

Partagez ce que vos maps vous ont appris, et recevez ce que les maps de tout le monde ont appris. Volontaire, activé par défaut (rien n'est envoyé tant que vous n'appuyez pas sur un bouton), leçons uniquement.

## Ce qui est partagé, et ce qui ne l'est jamais

Partagé, une leçon à la fois et seulement après avoir appuyé sur **Contribute** : le genre, le type de map, la section, et les trois lignes de la leçon (énoncé, condition, action). Votre nom GitHub apparaît sur la pull request.

Jamais partagé : les noms de maps, le Verse code, les appareils, les blueprints, les codes d'île, les notes, les preuves et les identifiants de tâches. Ils restent sur votre ordinateur. Le kit n'envoie rien de lui-même.

## Uniquement des leçons provenant d'une map publiée

Une leçon ne peut être partagée que si elle a été apprise sur une map **publiée**. Le kit vérifie que le projet possède un code d'île et qu'Epic dispose de données publiques à ce sujet. Une leçon provenant d'une map qui n'est pas publiée reste sur votre ordinateur, et le bouton Contribute explique pourquoi. Lorsque la map est publiée, les leçons deviennent partageables. La vérification est mise en cache pour une journée et s'exécute au début d'une session ; la page Knowledge et la page What's new affichent la réponse et la raison.

## Comment contribuer

1. Sur la page Knowledge, onglet **Community**, vérifiez que *Contribute to the community* est activé et enregistrez votre nom GitHub une fois (il est intégré au nom de fichier, donc vous ne renommez jamais rien).
2. Ouvrez l'onglet **To share** et appuyez sur **Contribute** à côté d'une leçon ou d'une recette qui est *Ready*. Vous voyez le JSON exact qui quitterait votre ordinateur, et GitHub s'ouvre avec le nom de fichier, le titre et la description déjà remplis : vous n'avez qu'à cliquer. Chaque élément passe par les mêmes états : *Collected* (en attente, la raison est affichée) → *Ready* → *Shared* ; **Keep private** le retire à tout moment avant qu'il ne soit partagé (**Make shareable** le remet).
3. Appuyez sur **Open GitHub**. La page de création de fichier s'ouvre avec la leçon remplie. Sur GitHub, appuyez sur *Propose new file*. GitHub ouvre une pull request depuis votre propre compte.

> **Note** En proposant le fichier, vous acceptez que la leçon anonymisée fasse partie du kit sous la licence du dépôt, et que votre pseudo soit crédité.

## Ce qui se passe ensuite

Une vérification automatique lit la pull request : seulement votre fichier de leçon, un format valide, et un filtrage contre tout ce qui tente d'instruire un assistant. Rien n'est supprimé. Une leçon passe par quatre niveaux : screened, hypothesis, confirmed, archived. Une leçon unique est publiée comme hypothesis, marquée "to verify". Deux créateurs différents envoyant la même leçon, ou la décision du responsable, la rendent confirmed. Un agent curateur prépare une proposition hebdomadaire, et le responsable la valide avant une release.

Vous recevez les leçons et recettes de la communauté avec les mises à jour du kit. Elles attendent dans l'onglet **To approve** de votre page Knowledge, comme les vôtres : rien n'est utilisé tant que vous ne l'approuvez pas, et un élément approuvé quitte la liste. Une recette contient du Verse code écrit par d'autres personnes, donc lisez-la avant de l'approuver.

## Recipes

Une **recipe** est la façon de reconstruire quelque chose (un appareil, une mécanique, un modèle de map, un matériau), étape par étape, avec son Verse code. Le kit prépare vos recettes lui-même à partir du Verse code de vos maps et produits Fab. Une recette rejoint le kit d'elle-même (publique, avec son code, sous la licence du dépôt) sauf si vous appuyez sur **Keep private** dans **To share**. Une recette que vous avez partagée peut être envoyée à la communauté de la même manière qu'une leçon, et celle qui arrive de la communauté est filtrée pour détecter les liens, les secrets et tout ce qui instruit un assistant.

## Pour le responsable

Le responsable n'envoie pas ses propres leçons et recettes via GitHub. `publish.ps1` les prend directement depuis son profil : les recettes qu'il n'a pas gardées privées rejoignent les recettes officielles, et les leçons qu'il n'a pas gardées privées deviennent des packs communautaires du dépôt (`genre/<skill>/community/`). Les deux sont soumis à une vérification de confidentialité, et un fichier avec des résultats est ignoré et signalé. Une de vos compétences qui n'est pas encore dans le kit est intégrée en totalité lors de la release (l'onglet Knowledge la marque *new*) ; celle qui y est déjà reçoit uniquement ses leçons. Après la release, les utilisateurs les reçoivent dans **To approve**. Sur l'onglet Lessons, la colonne *In the kit* et le filtre *Not in the kit yet* montrent ce qui a déjà été diffusé.

## Reputation

Votre pseudo est affiché sur vos leçons. Le score augmente lorsque vos leçons sont confirmed (3 points, et 1 de plus pour chaque autre créateur ayant envoyé la même leçon) et baisse lorsqu'une leçon est révoquée (5 points). Les nouveaux pseudos commencent à zéro et subissent les vérifications les plus strictes. Il n'y a pas de niveaux ou de badges, seulement le score.

## Signaler une leçon erronée

Utilisez **Submit an issue** sur la page What's new, ou le formulaire *Wrong community lesson* sur GitHub. Une leçon erronée ou dangereuse est révoquée et quitte les compétences de tout le monde lors de la mise à jour suivante.

## Corriger une traduction

Sur la page Skills, section **Community**, **Corriger un texte** propose une meilleure formulation pour un libellé de l’interface ou un texte du manuel, dans toute langue du kit. Vous voyez exactement ce qui est envoyé, puis vous ouvrez GitHub avec votre compte ; rien ne part tout seul et le mainteneur approuve avant la publication.
