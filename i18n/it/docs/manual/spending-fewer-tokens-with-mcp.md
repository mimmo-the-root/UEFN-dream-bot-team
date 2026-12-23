<!-- i18n: lang=it source=docs/manual/spending-fewer-tokens-with-mcp.md reviewed=no srcsha=d099717e9036 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../docs/manual/spending-fewer-tokens-with-mcp.md">docs/manual/spending-fewer-tokens-with-mcp.md</a>.</em></p>

# Spendere meno token con l'MCP

Le risposte dell'MCP di UEFN possono essere enormi. Un elenco di tag senza filtro sono 2.87 milioni di caratteri, circa 718,000 token, in una sola risposta. Questo capitolo spiega come il kit mantiene piccole le risposte e quanto ha fatto risparmiare, misurato su un editor attivo (release R16).

## Cosa fa il kit

| Modifica | Cosa fa per te |
|---|---|
| **Insieme sicuro** | 30 chiamate in sola lettura provate dal vivo su UEFN 43.00 sono congelate in `data/mcp-golden.json`; `tools/mcp_golden.py` le riproduce, così una modifica può sempre essere confrontata con lo stesso metro. |
| **Ricerca di ricette** | `tools/mcp_recipe.py find`, `show` e `schema` danno prima i nomi (al massimo 10 righe), così un agente non carica mai l'intero file delle ricette. |
| **Libreria di script** | `Claude/mcp-scripts/` contiene 5 script (riepilogo degli attori, elenco dei file Verse, inventario dei device, informazioni sulle classi dei widget, esistenza degli asset). Una sola chiamata ne sostituisce molte e restituisce JSON compatto. `tools/mcp_script.py NAME --arg ...` stampa uno script pronto per `execute_tool_script`. |
| **Regola del filtro** | Gli agenti non stampano mai un elenco più lungo di 20 righe: filtrano nello script, oppure chiedono con un filtro come un tag padre, e restituiscono conteggi. Tre o più chiamate identiche di fila diventano uno script. |
| **Controllo preliminare e freno ai tentativi** | Prima di una chiamata MCP l'hook controlla gli argomenti obbligatori e rifiuta in locale con una breve riga di correzione, e blocca la stessa chiamata dopo un rifiuto. |

## Cosa è stato misurato (editor attivo, progetto root_ai_lab, 2026-11-25 e 26)

| Misura | Prima | Dopo | Variazione |
|---|---|---|---|
| Insieme golden, caratteri di risposta | 3,070,008 | 33,574 | -98.9% |
| Insieme golden, chiamate | 30 | 27 | 3 in meno |
| Cinque script sulle stesse domande: chiamate | 52 | 5 | 47 in meno |
| Cinque script, caratteri (risposte più testo degli script inviato) | 185,086 | 9,658 | -94.8% |
| Riepilogo di 15 attori (compito reale), chiamate | 46 | 1 | 45 in meno |
| Riepilogo di 15 attori, caratteri | 96,062 | 4,095 | -95.7% |
| Un elenco di tag, filtrato per tag padre | 2,871,529 | 8,056 | -99.7% |

I token sono i caratteri divisi per 4, una stima: la console dei token conta ogni sessione del PC, quindi il suo scarto (934,210 per la misura di riferimento) è condiviso e non viene usato per la cifra di ogni insieme. Il controllo preliminare e le regole degli agenti non sono stati misurati: sono stati uniti dopo la prova dal vivo, quindi il loro risparmio è **non misurato**.

## Tenere o scartare

La regola era: tenere una modifica solo se i token calano di almeno il 30% e ogni chiamata con risposta passa ancora. Script e regola del filtro superano il test (-94.8% e -98.9%, 0 respinte nel confronto). Ricerca di ricette e insieme sicuro restano, non costano chiamate. Controllo preliminare e freno ai tentativi restano per ora, il loro numero è **non misurato**; le 10 chiamate dell'insieme golden che il server ancora respinge hanno bisogno di asset di fixture nel lab.

Il rapporto completo con ogni numero e la sua fonte è in `docs/R16-MCP-TOKENS-REPORT.md`.
