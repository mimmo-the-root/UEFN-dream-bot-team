<!-- i18n: lang=fr source=docs/manual/uefn-map-project.md reviewed=no srcsha=ea79b8d67359 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../../docs/manual/uefn-map-project.md">docs/manual/uefn-map-project.md</a>.</em></p>

# Un projet de carte UEFN

Ce que le kit met dans un projet qui est une **carte** (une île que vous jouerez et publierez), et les documents qu'il produit.

## La mise en place

Ouvrez une session depuis le dossier `Content` du projet. Si le projet n'a pas encore de kit, le kit demande s'il s'agit d'une carte ou d'un produit Fab. Répondez **map** : il indique combien de fichiers il copierait, demande votre accord, copie le contenu de `project-template/` dans `Content/` (sans jamais écraser un fichier déjà existant) et lance les étapes de configuration. Les hooks fonctionnent à partir de la session suivante. La méthode manuelle est décrite dans le *Démarrage rapide*.

## Apprendre de la carte

Le kit lit le code Verse, les documents et les appareils à chaque démarrage de session. Pour le faire tout de suite, appuyez sur **Learn from this map** sur la page Knowledge : le kit prépare tout seul les recettes de vos appareils et mécaniques, et l'agent termine l'apprentissage à la fin de sa prochaine réponse (leçons sur le blueprint et sur la manière de faire). Vous approuvez le résultat dans l'onglet *To approve*.

## Ce qu'il y a dans le projet

| Où | Quoi |
|---|---|
| `CLAUDE.md` | L'identité du projet et les règles que suivent les agents. |
| `.claude/` | Les commandes (`/verse-check`, `/handoff`, `/devlog`, `/jam-check`, `/concept-card` et d'autres) et les commandes sûres pré-approuvées. |
| `Claude/hooks/` | Les scripts et les pages de la console. Mis à jour par le kit lui-même. |
| `Claude/docs/` | Les documents propres au projet, listés ci-dessous. Ce sont VOS données : le kit ne les écrase jamais. |
| `Claude/logs/` | Journaux : modifications Verse, erreurs de build, événements de la console. |

## Les documents que produit le kit

- **`SPEC.md`** : ce qu'est la carte et comment elle fonctionne.
- **`ROADMAP.md`** et **`STATUS.md`** : le plan et où vous en êtes.
- **`BUGS.md`** : les problèmes connus, les problèmes résolus étant condensés.
- **`RETENTION-NOTES.md`**, **`RELEASE-READINESS.md`**, **`TEST-PLAN.md`**, **`DESIGN-SYSTEM.md`**, **`DEPENDENCY-MAP.md`** : remplis au fur et à mesure que le travail l'exige.
- **`map/`** : une carte de votre code Verse et de vos appareils que les agents lisent à la place de tout le projet.
- **`HANDOFF.md`** : écrit par `/handoff` pour la session suivante.
- **`concept-card.md`** et **`devlog.md`** : écrits par `/concept-card` et `/devlog`, surtout utiles pour une jam.
- **`archive/`** : anciennes entrées d'état et ancien historique d'en-têtes, sortis des fichiers que lisent les agents.

## Les fichiers Verse

Chaque fichier Verse commence par son nom, un résumé en anglais toujours à jour, et la vraie date et version. Aucun historique des modifications ne vit dans le fichier : chaque modification est une seule ligne dans `Claude/logs/verse-changes.jsonl`.

## Pourquoi le kit vit dans le projet

`Content` est le dossier que UEFN synchronise : les documents et les journaux voyagent donc avec le projet quand vous changez d'ordinateur. Une carte vous appartient pour la publier, et avoir les fichiers du kit dedans est sans danger. C'est exactement ce qui n'est PAS vrai pour un produit Fab : voir le chapitre suivant.
