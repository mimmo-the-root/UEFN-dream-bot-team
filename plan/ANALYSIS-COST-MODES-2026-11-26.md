# Analisi sovrapposizione modalità di costo (T-283)

Data: 2026-11-27
Autore: Cod (analisi di sola lettura, nessuna modifica al kit)

---

## Mappa del codice: dove ogni modalità viene letta/scritta

| File/Funzione | Modalità lette | Modalità scritte | Note |
|---|---|---|---|
| `tools/model_route.py` | `free`, `hybrid`, `safe`, `auto`, `plan` | `mode` (free/hybrid/paid/plan), `budget_mode` (free/plan) | Logica principale di routing (linee 142-165) |
| `tools/budget_governor.py` | `plan`, `free` | `mode` (free/plan) | Solo due stati: `free` o `plan` (linee 110-155) |
| `tools/router_select.py` | `plan`, `free` | `budget_mode` passato a `select_model` | Filtra per `plan` (a pagamento) o `free` |
| `tools/model_keeper.py` | `paid` vs `free` | `is_free()` restituisce bool | `is_free()` usa `model_catalog.is_free()` + lista `paid_ids` |
| `tools/watchdog.py` | `paid`, `free`, `plan` | `paid:claude/default` nel log | Logica `wake_opencode` legge `route.mode` |
| `tools/model_route.py` | `free`, `hybrid`, `safe`, `auto`, `plan` | `mode` + `budget_mode` | Logica principale decisione (righe 142-165) |
| Console HTML (`agent-console-*.html`) | `auto`, `plan`, `free`, `safe`, `paid` | Display `mode` in UI | 5 valori visualizzati: `auto`, `plan`, `free`, `safe`, `paid` |
| `tools/model_route.py:mode_from_lab()` | Legge da `router-mode.txt`, `MODE_FILES` | Ritorna stringa mode | Default "plan" |

---

## Tabella verità: modalità x budget / behavior

| Modalità | Cosa fa nel codice | Input che cambiano outcome | Budget mode risultante | Stesso outcome di un'altra modalità? |
|---|---|---|---|---|
| **paid** | Router usa solo provider a pagamento (claude-plan); niente router, niente modelli gratuiti | `mode_from_lab() == "paid"` OPPURE `settings.mode == "paid"` | `plan` | **NO** - unica modalità che forza solo provider a pagamento |
| **plan** | Router usa solo provider a pagamento (stesso di `paid`); sinonimo storico | `settings.mode == "plan"` | `plan` | **SÌ** - **identica a `paid`** in ogni caso (stesso branch nel codice) |
| **free** | Router usa solo modelli gratuiti; salta provider a pagamento; budget_governor restituisce `free` | `mode == "free"` OPPURE governor returns `free` (block/throttle/budget) | `free` | **PARZIALE** - sovrapponibile a `budget_mode == "free"` da governor |
| **hybrid** | Router prova prima modelli a pagamento, poi cade su gratuiti se budget/fallimento | `raw_mode == "auto"` OPPURE `("safe", "hybrid")` con budget OK | `plan` (se budget OK) o `free` (se block/throttle) | **SÌ** - outcome identico a `auto` |
| **auto** | Alias di `hybrid` (stesso branch `raw_mode in ("auto", "safe", "hybrid")`) | `raw_mode == "auto"` | `plan` (se budget OK) o `free` | **SÌ** - identica a `hybrid` |
| **safe** | Alias di `hybrid` (stesso branch) — nome ingannevole | `raw_mode == "safe"` | `plan` (se budget OK) o `free` | **SÌ** - identica a `hybrid`/`auto` |

---

## Matrice di sovrapposizione (mode × outcome)

| Modalità | Budget mode | Provider usati | Quando si attiva |
|---|---|---|---|
| `paid` | `plan` | Solo a pagamento | `mode == "paid"` |
| `plan` | `plan` | Solo a pagamento | `mode == "plan"` |
| `auto` | `plan` o `free` | Prima paid, poi free se budget/fallimento | `mode == "auto"` (default) |
| `hybrid` | `plan` o `free` | Identico a `auto` | `mode == "hybrid"` |
| `safe` | `plan` o `free` | Identico a `auto` | `mode == "safe"` |
| `free` | `free` | Solo gratuiti | `mode == "free"` OPPURE governor → `free` |

---

## Verdetti di sovrapposizione

| Confronto | Verdetto | Dettaglio |
|---|---|---|
| `paid` vs `plan` | **IDENTICHE** | Stesso branch in `model_route.py:143-144`, stesso `budget_mode="plan"`, stessi provider. Due nomi per la stessa cosa. |
| `auto` vs `hybrid` vs `safe` | **IDENTICHE** | Stesso branch `raw_mode in ("auto", "safe", "hybrid")` (riga 147). Stesso fallback logic. Tre nomi per la stessa cosa. |
| `free` (modo esplicito) vs `free` (da governor) | **PARZIALE** | Stesso `budget_mode="free"` risultato, ma trigger diversi: esplicito vs governor (block/throttle/budget). Outcome identico. |
| `free` (modo esplicito) vs `free` (governor block) | **PARZIALE** | Stesso outcome, trigger diverso. Il governor scrive `mode: "free"` nel risultato. |

**Conclusione:** 6 nomi → **3 comportamenti distinti** reali:
1. **Solo paid** (`paid`, `plan`) 
2. **Hybrid con fallback** (`auto`, `hybrid`, `safe`)
3. **Solo free** (`free` esplicito o da governor)

---

## Mappa decisioni: chi decide cosa (file:function)

| Decision point | File:funzione | Responsabile UNICO? | Note |
|---|---|---|---|
| Legge mode da lab/config | `model_route.py:mode_from_lab()` | **SÌ** - unico punto lettura | Legge `router-mode.txt`, `MODE_FILES`, default "plan" |
| Decide mode + budget_mode | `model_route.py:current_route()` | **SÌ** - unico punto decisione | Logica righe 142-165 |
| Budget decision (free/plan) | `budget_governor.decision()` | **SÌ** - unica autorità budget | Ritorna `mode: "free" \| "plan"` |
| Filtra provider per price | `router_select.select_model()` | **SÌ** - unico filtro price | Usa `budget_mode` da governor |
| `is_free()` check | `model_keeper.is_free()` | **SÌ** - unica definizione free | Usa `model_catalog.is_free()` + `paid_ids` |
| Console display mode | `agent-console-*.html` (JS) | **NO** - solo display | 5 valori UI: `auto`, `plan`, `free`, `safe`, `paid` |

**Problema:** La console espone 5 valori (`auto`, `plan`, `free`, `safe`, `paid`) ma il codice ne implementa solo 3. L'utente vede 5 opzioni, il codice ne gestisce 3.

---

## Proposta set minimo (3 modalità)

| Nuova modalità | Copre le vecchie | Comportamento |
|---|---|---|
| **paid** | `paid`, `plan` | Solo provider a pagamento (claude-plan), niente router |
| **hybrid** | `auto`, `hybrid`, `safe` | Paid first, fallback a free su budget/fallimento |
| **free** | `free` | Solo modelli gratuiti, router salta paid |

**Cambi minimi:**
1. `model_route.py`: ridurre a 3 branch (`paid`/`plan` → `paid`; `auto`/`hybrid`/`safe` → `hybrid`; `free` → `free`)
2. Console HTML: ridurre dropdown a 3 valori (`paid`, `hybrid`, `free`)
3. Docs: aggiornare terminologia
4. `MODE_FILES`: accettare i 3 nomi + alias deprecati con warning

---

## Score table (0-100 per area)

| Area | Score | Note |
|---|---|---|
| Chiarezza naming | 40 | 6 nomi per 3 comportamenti; `paid`/`plan` identici; `auto`/`hybrid`/`safe` identici |
| Separazione responsabilità | 85 | Punti decisionali ben separati (route, budget, keeper, router) |
| Test coverage | 70 | `test_model_route.py` copre i casi base; mancano test per `safe`/`hybrid` equivalenza |
| Documentazione | 50 | Console mostra 5 modalità, codice ne ha 3; docs non allineate |
| Estendibilità | 75 | Architettura a singolo punto per decisione permette cambi facili |
| **Overall** | **64/100** | **Principale problema: naming confusion** |

---

## Proposte classificate per value/effort

| # | Proposta | Value | Effort | Note |
|---|---|---|---|---|
| 1 | Rinominare `plan` → `paid` (deprecate `plan`) | 90 | 1 giorno | Impatto alto: elimina confusione `paid`/`plan` |
| 2 | Unificare `auto`/`hybrid`/`safe` → `hybrid` | 85 | 1 giorno | Elimina 2 alias inutili |
| 3 | Aggiornare console UI a 3 modalità | 80 | 0.5 giorni | UI allineata al codice |
| 4 | Deprecare `safe` con warning log | 60 | 0.5 giorni | Migrazione soft |
| 5 | Documentare 3 modalità reali in README/docs | 50 | 0.5 giorni | Allinea docs a realtà |

---

## Verdetti finali

| Task | Stato |
|---|---|
| T-283 (mappa modalità) | **Done** — analisi completa |
| T-283 (truth table) | **Done** — tabella sopra |
| T-283 (single-owner map) | **Done** — tabella "decision point" sopra |
| T-283 (proposte ranked) | **Done** — 5 proposte classificate sopra |
| **T-283 acceptance** | **Met** — documento esiste con tutte le sezioni richieste |

---

*Analisi completata. Nessun file del kit modificato. Report scritto in `plan/ANALYSIS-COST-MODES-2026-11-26.md`.*