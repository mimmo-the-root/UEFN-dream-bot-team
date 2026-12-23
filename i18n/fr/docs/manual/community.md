<!-- i18n: lang=fr source=docs/manual/community.md reviewed=no srcsha=a2f11a2335e8 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../docs/manual/community.md">docs/manual/community.md</a>.</em></p>

# Communauté

Partagez ce que vos cartes vous ont appris, et recevez ce que les cartes de tout le monde ont appris. Volontaire, activé par défaut (rien n'est envoyé tant que vous n'avez pas appuyé sur un bouton), leçons uniquement.

## Ce qui est partagé, et ce qui ne l'est jamais

Partagé, une leçon à la fois et seulement après que vous avez appuyé sur **Contribute** : le genre, le type de carte, la section et les trois lignes de la leçon (énoncé, condition, action). Votre nom GitHub apparaît sur la pull request.

Jamais partagé : les noms de cartes, le code Verse, les appareils, les blueprints, les codes d'île, les notes, les preuves et les identifiants de tâches. Ils restent sur votre ordinateur. Le kit n'envoie rien de lui-même.

## Seulement les leçons d'une carte publiée

Une leçon ne peut être partagée que si elle a été apprise sur une carte **publiée**. Le kit vérifie que le projet a un code d'île et qu'Epic dispose de données publiques pour lui. Une leçon issue d'une carte non publiée reste sur votre ordinateur, et le bouton Contribute indique pourquoi. Quand la carte est publiée, les leçons deviennent partageables. La vérification est mise en cache pendant un jour et s'exécute au démarrage d'une session ; la page Knowledge et la page What's new affichent la réponse et la raison.

## Comment contribuer

1. Sur la page Knowledge, onglet **Community**, vérifiez que *Contribute to the community* est activé et enregistrez une fois votre nom GitHub (il entre dans le nom du fichier, vous n'avez donc jamais rien à renommer).
2. Ouvrez l'onglet **To share** et appuyez sur **Contribute** à côté d'une leçon ou d'une recette *Ready*. Vous voyez le JSON exact qui quitterait votre ordinateur, et GitHub s'ouvre avec le nom du fichier, le titre et la description déjà remplis : il ne vous reste qu'à cliquer. Chaque élément passe par les mêmes états : *Collected* (en attente, la raison est affichée) → *Ready* → *Shared* ; **Keep private** le retire à tout moment avant qu'il soit partagé (**Make shareable** le remet).
3. Appuyez sur **Open GitHub**. La page de nouveau fichier s'ouvre avec la leçon remplie. Renommez le fichier avec votre identifiant GitHub (par exemple `ada.json`) et appuyez sur *Propose new file*. GitHub ouvre une pull request depuis votre propre compte.

> **Note** En proposant le fichier, vous acceptez que la leçon anonymisée rejoigne le kit sous la licence du dépôt, et que votre identifiant soit cité.

## Et ensuite

Une vérification automatique lit la pull request : seulement votre fichier de leçon, un format valide, et un filtrage contre tout ce qui tenterait de donner des instructions à un assistant. Rien n'est supprimé. Une leçon passe par quatre niveaux : screened, hypothesis, confirmed, archived. Une seule leçon est publiée comme hypothèse, marquée « à vérifier ». Deux créateurs différents qui envoient la même leçon, ou la décision du mainteneur, la rendent confirmed. Un agent curateur prépare une proposition hebdomadaire, et le mainteneur la valide avant une version.

Vous recevez les leçons et recettes de la communauté avec les mises à jour du kit. Elles attendent dans l'onglet **To approve** de votre page Knowledge, comme les vôtres : rien n'est utilisé avant que vous l'approuviez, et un élément approuvé quitte la liste. Une recette contient du code Verse écrit par d'autres personnes, lisez-la donc avant de l'approuver.

## Recettes

Une **recette** explique comment reconstruire quelque chose (un appareil, une mécanique, un modèle de carte, un matériau), étape par étape, avec son code Verse. Le kit prépare vos recettes tout seul à partir du code Verse de vos cartes et de vos produits Fab. Une recette entre dans le kit d'elle-même (publique, avec son code, sous la licence du dépôt) sauf si vous appuyez sur **Keep private** dans **To share**. Une recette que vous avez partagée peut être envoyée à la communauté de la même façon qu'une leçon, et celle qui arrive de la communauté est filtrée pour les liens, les secrets et tout ce qui donne des instructions à un assistant.

## Pour le mainteneur

Le mainteneur n'envoie pas ses propres leçons et recettes par GitHub. `publish.ps1` les prend directement depuis son profil : les recettes qu'il n'a pas gardées privées rejoignent les recettes officielles, et les leçons qu'il n'a pas gardées privées deviennent des packs communautaires du dépôt (`genre/<skill>/community/`). Les deux sont contrôlés pour la confidentialité, et un fichier avec des constats est ignoré et signalé. Une skill à vous qui n'est pas encore dans le kit entre en entier lors de la version (l'onglet Knowledge la marque *new*) ; une skill déjà présente ne reçoit que ses leçons. Après la version, les utilisateurs les reçoivent dans **To approve**. Dans l'onglet Lessons, la colonne *In the kit* et le filtre *Not in the kit yet* montrent ce qui est déjà parti.

## Réputation

Votre identifiant est affiché sur vos leçons. Le score augmente quand vos leçons sont confirmées (3 points, et 1 de plus pour chaque autre créateur qui a envoyé la même leçon) et baisse quand l'une est révoquée (5 points). Les nouveaux identifiants partent de zéro et subissent les contrôles plus stricts. Il n'y a ni niveaux ni badges, seulement le score.

## Signaler une leçon erronée

Utilisez **Submit an issue** sur la page What's new, ou le formulaire *Wrong community lesson* sur GitHub. Une leçon fausse ou dangereuse est révoquée et quitte les skills de tout le monde à la prochaine mise à jour.
