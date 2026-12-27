<!-- i18n: lang=fr source=docs/manual/spending-fewer-tokens-with-mcp.md reviewed=no srcsha=ae4d4c98d2bc -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../../docs/manual/spending-fewer-tokens-with-mcp.md">docs/manual/spending-fewer-tokens-with-mcp.md</a>.</em></p>

# Dépenser moins de jetons avec le MCP

Les réponses du MCP d'UEFN peuvent être énormes. Une seule liste de tags non filtrée fait 2,87 millions de caractères, soit environ 718 000 jetons, dans une seule réponse. Ce chapitre explique comment le kit garde les réponses petites, et ce que cela a économisé lors de la mesure sur un éditeur en marche (version R16).

## Ce que fait le kit

| Changement | Ce qu'il fait pour vous |
|---|---|
| **Safe set** | 30 appels en lecture seule, prouvés en direct sur UEFN 43.00, sont figés dans `data/mcp-golden.json` ; `tools/mcp_golden.py` les rejoue, pour qu'une modification puisse toujours être comparée avec la même référence. |
| **Recipe search** | `tools/mcp_recipe.py find`, `show` et `schema` donnent d'abord les noms (10 lignes au maximum), pour qu'un agent ne charge jamais tout le fichier de recettes. |
| **Script library** | `Claude/mcp-scripts/` contient 5 scripts (résumé des acteurs, liste des fichiers Verse, inventaire des appareils, infos sur la classe d'un widget, présence des assets). Un seul appel remplace plusieurs et renvoie un JSON compact. `tools/mcp_script.py NAME --arg ...` affiche un script prêt pour `execute_tool_script`. Ces fichiers se trouvent dans le dépôt du kit. |
| **Filter rule** | Les agents n'impriment jamais une liste de plus de 20 lignes : ils filtrent dans le script, ou demandent avec un filtre comme un tag parent, et renvoient des comptes. Trois appels identiques d'affilée deviennent un seul script. |
| **Pre-flight and retry brake** | Avant un appel MCP, le hook vérifie les arguments obligatoires et refuse en local avec une courte ligne de correction, et bloque le même appel après un rejet. |

## Ce qui a été mesuré (éditeur en direct, projet root_example_lab, 25 et 26 novembre 2026)

| Mesure | Avant | Après | Variation |
|---|---|---|---|
| Golden set, caractères des réponses | 3 070 008 | 33 574 | -98,9 % |
| Golden set, appels | 30 | 27 | 3 de moins |
| Cinq scripts face aux mêmes questions : appels | 52 | 5 | 47 de moins |
| Cinq scripts, caractères (réponses plus texte du script envoyé) | 185 086 | 9 658 | -94,8 % |
| Résumer 15 acteurs (tâche réelle), appels | 46 | 1 | 45 de moins |
| Résumer 15 acteurs, caractères | 96 062 | 4 095 | -95,7 % |
| Une liste de tags, filtrée par tag parent | 2 871 529 | 8 056 | -99,7 % |

Les jetons sont les caractères divisés par 4, c'est une estimation : le compteur de jetons compte chaque session du PC, donc son écart (934 210 pour la mesure de référence) est partagé et n'est pas utilisé pour le chiffre par ensemble. Le hook pre-flight et les règles des agents n'ont pas été mesurés : ils ont été fusionnés après la mesure en direct, donc leur propre économie est **non mesurée**.

## Garder ou retirer

La règle était : garder une modification seulement si les jetons baissent d'au moins 30 % et si chaque appel ayant reçu une réponse passe toujours. Les scripts et la règle de filtre passent (-94,8 % et -98,9 %, 0 rejet dans la comparaison). La recherche de recettes et le safe set sont gardés, ils ne coûtent aucun appel. Le pre-flight et le frein de nouvelle tentative sont gardés pour l'instant, leur chiffre est **non mesuré** ; les 10 appels du golden set que le serveur refuse encore ont besoin d'assets de test dans le laboratoire.

Le rapport complet avec chaque chiffre et sa source est `docs/R16-MCP-TOKENS-REPORT.md`.
