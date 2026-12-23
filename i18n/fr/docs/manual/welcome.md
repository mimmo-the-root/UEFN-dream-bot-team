<!-- i18n: lang=fr source=docs/manual/welcome.md reviewed=no srcsha=1dab45037533 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../docs/manual/welcome.md">docs/manual/welcome.md</a>.</em></p>

# Ce qu'est ce kit

Une équipe de 35 agents IA pour vos cartes UEFN, une console pour les regarder travailler, et un kit qui apprend de chaque carte que vous construisez.

Dream Bot Team est une configuration de [Claude Code](https://claude.com/claude-code) conçue pour UEFN (Unreal Editor for Fortnite). Au lieu d'un seul assistant qui fait tout, vous obtenez des spécialistes, chacun avec une mission étroite : l'un écrit le code Verse, d'autres le contrôlent, un autre garde votre plan et vos documents honnêtes, un autre donne le feu vert ou le feu rouge avant une version. Il a été construit par un créateur qui gère une cinquantaine d'îles, pour qu'elles ne se mélangent pas.

## Ce qu'il fait pour vous

- **Écrit et corrige le code Verse dans une boucle sûre.** L'agent coder suit un cycle compiler-corriger, et deux relecteurs indépendants contrôlent chaque tâche avant qu'elle compte comme terminée.
- **Tient un plan.** Chaque modification part d'une tâche de `Claude/docs/ROADMAP.md`. L'agent qui écrit le code n'ouvre ni ne ferme jamais une tâche de sa propre autorité.
- **Trouve les régressions après chaque playtest,** automatiquement, et met à jour vos documents.
- **Apprend de vos cartes.** Il lit votre code Verse, vos documents et vos appareils, et propose des leçons pour votre genre. Vous les approuvez. Voir [Skills et leçons](ch:skills-and-lessons).
- **Vous montre ce qui se passe.** Une console locale allume chaque agent pendant qu'il travaille. Voir [La console](ch:the-console).
- **Aide la carte à être trouvée,** avec huit skills de croissance pour les titres, les miniatures, les bandes-annonces, les plans de lancement et les notes de mise à jour.

## Ce qu'il ne fait pas

- Il ne remplace ni UEFN ni Claude Code. Il tourne à l'intérieur de Claude Code, dans un terminal ouvert dans le dossier `Content/` de votre projet.
- Il n'envoie rien à personne de lui-même. Le partage des leçons avec la communauté est activé par défaut, mais rien ne sort tant que vous n'appuyez pas sur un bouton, uniquement les leçons, et seulement après que vous avez appuyé sur un bouton. Voir [Communauté](ch:community).
- Chaque vraie modification passe toujours par vous. La console le dit simplement : *every real change still waits on you*.

> **Note** Le kit est gratuit et open source sous licence MIT. Il n'est pas affilié à Epic Games.

## Ce qu'il vous faut

- UEFN installé, avec le projet sur lequel vous voulez travailler.
- Claude Code, connecté.
- Python 3, utilisé par le serveur de la console et les scripts d'apprentissage. Windows est la plateforme principale ; des versions `.sh` des hooks existent pour macOS et Linux.

Prêt ? Passez au [démarrage rapide](ch:quick-start).
