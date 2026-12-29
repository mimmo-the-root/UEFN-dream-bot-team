<!-- i18n: lang=it source=docs/manual/spending-fewer-tokens-with-mcp.md reviewed=no srcsha=ac6782ed83aa -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica, correzioni benvenute. Testo inglese di origine (versione 1.124.139).</em></p>

# Risparmiare token con MCP

Le risposte MCP di UEFN possono essere enormi. Un singolo elenco di tag non filtrato conta 2,87 milioni di caratteri, circa 718.000 token, in una sola risposta. Questo capitolo spiega come il kit mantiene le risposte contenute e cosa ha fatto risparmiare quando è stato misurato su un editor live (release R16).

## Cosa fa il kit

| Modifica | Cosa fa per te |
|---|---|
| **Safe set** | 30 chiamate in sola lettura verificate live su UEFN 43.00 sono congelate in `data/mcp-golden.json`; `tools/mcp_golden.py` le riproduce, così una modifica può sempre essere confrontata con lo stesso metro di paragone. |
| **Recipe search** | `tools/mcp_recipe.py find`, `show` e `schema` forniscono prima i nomi (al massimo 10 righe) in modo che un agente non carichi mai l'intero file delle ricette. |
| **Script library** | `Claude/mcp-scripts/` contiene 5 script (riepilogo attori, elenco file Verse, inventario dispositivi, informazioni sulla classe widget, esistenza asset). Una chiamata ne sostituisce molte e restituisce JSON compatto. `tools/mcp_script.py NAME --arg ...` ne stampa uno pronto per `execute_tool_script`. Questi file sono nel repository del kit. |
| **Filter rule** | Gli agenti non stampano mai un elenco più lungo di 20 righe: filtrano nello script, o chiedono con un filtro come un tag genitore, e restituiscono conteggi. Tre o più chiamate identiche di fila diventano uno script. |
| **Pre-flight and retry brake** | Prima di una chiamata MCP, l'hook verifica gli argomenti necessari e rifiuta localmente con una breve riga di correzione, e blocca la stessa chiamata dopo un rifiuto. |

## Cosa è stato misurato (editor live, progetto root_example_lab, 25 e 26-11-2026)

| Misura | Prima | Dopo | Modifica |
|---|---|---|---|
| Golden set, caratteri risposta | 3.070.008 | 33.574 | -98,9% |
| Golden set, chiamate | 30 | 27 | 3 in meno |
| Cinque script contro le stesse domande: chiamate | 52 | 5 | 47 in meno |
| Cinque script, caratteri (risposte più testo dello script inviato) | 185.086 | 9.658 | -94,8% |
| Riassumi 15 attori (attività reale), chiamate | 46 | 1 | 45 in meno |
| Riassumi 15 attori, caratteri | 96.062 | 4.095 | -95,7% |
| Un elenco di tag, filtrato per tag genitore | 2.871.529 | 8.056 | -99,7% |

I token sono caratteri divisi per 4, una stima: la console dei token conta ogni sessione del PC, quindi il suo delta (934.210 per l'esecuzione di base) è condiviso e non è usato per la cifra per singolo set. L'hook di pre-flight e le regole dell'agente non sono stati misurati: sono stati uniti dopo l'esecuzione live, quindi il loro risparmio **non è misurato**.

## Mantenere o eliminare

La regola era: mantieni una modifica solo se i token diminuiscono di almeno il 30% e ogni chiamata con risposta viene comunque superata. Gli script e la filter rule passano (-94,8% e -98,9%, 0 rifiuti nel confronto). La recipe search e il safe set vengono mantenuti, non costano chiamate. Il pre-flight e il retry brake sono mantenuti per ora, il loro numero **non è misurato**; le 10 chiamate del golden set che il server ancora rifiuta necessitano di asset fixture nel lab.

Il rapporto completo con ogni numero e la sua fonte è `docs/R16-MCP-TOKENS-REPORT.md`.
