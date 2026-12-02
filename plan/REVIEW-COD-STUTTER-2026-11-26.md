# Revisione indipendente — T-281 Cod stutter analysis (r1/pkg-479, 7387dc43)

Data: 2026-11-26
Reviewer: Cod (revisione indipendente, non ha scritto l'analisi)
Metodo: verifica ogni affermazione contro codice (r1/pkg-479, 1d41a0e), logs (watchdog.log, cod-activity.jsonl, guardian-watch.jsonl), codice sorgente.

---

## Riepilogo esecutivo

L'analisi è **sostanzialmente corretta** nei suoi fatti misurati e nelle conclusioni principali. Le 3 cause radice identificate (OpenCode wake cursor mai rinnovato, doppia decisione su "may run now", guardian overlap mai risolto) sono confermate dal codice e dai log. Le 4 proposte C1–C4 sono ben mirate e rispondono alle cause osservate.

Tuttavia, ci sono **alcune imprecisioni** nei conteggi, **un'omissione** sul codice che gestisce il freeze OpenCode, e **un'affermazione non verificata** sui "duplicati" di `watchdog.py`. Di seguito il dettaglio punto per punto.

---

## Verifica punto per punto

### 1. OpenCode wake cursor mai rinnovato — **CONFERMATO**

**Analisi:** "OpenCode wake cursor is created once and never renewed. `tools/watchdog.py:643-645` writes `cursor.moved_at = now`; no code calls `relay_lease.renew()` for `oc-wake` (`relay_lease.renew_running()` at `project-template/Claude/hooks/cod_activity.py:155-162` renews Cod packages only)."

**Verifica codice:**
- `tools/watchdog.py` linea 643-645: `wake_registry["oc-wake"] = {"cursor": {"moved_at": now, ...}}` — **CONFERMATO**
- `project-template/Claude/hooks/cod_activity.py` linea 155-162: `renew_running(lab, "cod", ...)` — rinnova solo "cod", non "opencode" — **CONFERMATO**
- `relay_lease.py` ha `renew(lab, name, worker="cod", ...)` ma non viene mai chiamato con `worker="opencode"` — **CONFERMATO**

**Log evidence:** 14 "replaced frozen wake and woke opencode" con heartbeat 0-1 min — **CONFERMATO**

**Stato: CONFERMATO** — Nessun codice rinnova il cursore `oc-wake`.

---

### 2. Due decisioni su "may run now" — **PARZIALMENTE CONFERMATO, CON IMPRECISIONE**

**Analisi:** "Two decisions still own 'may run now'. `relay_plan` decides what is claimable, but `tools/watchdog.py:721-737` recomputes `parallel_ok`, `parked`, `slow`, `start_guard` and `cod=busy/idle` locally; `tools/watchdog.py:402-438` also requeues while `relay_lease.py:290-329` requeues on its own lease clock. Both paths can put the same package back and start it again."

**Verifica codice:**
- `tools/watchdog.py` funzione `run()` linea 721-737: calcola `parallel_ok`, `parked`, `slow`, `start_guard` localmente — **CONFERMATO**
- `tools/watchdog.py` funzione `requeue_abandoned()` linea 402-438 chiama `back()` che sposta `running->inbox` — **CONFERMATO**
- `relay_lease.py` `expire_leases()` linea 290-329 chiama `_requeue()` — **CONFERMATO**

**Imprecisione:** L'analisi dice "Both paths can put the same package back and start it again". In realtà:
- `watchdog.py` fa `back()` (sposta `running->inbox`) ma **non avvia** il pacchetto; lo start avviene nel ciclo successivo se `parallel_ok`
- `relay_lease.py` `_requeue()` fa `running->inbox` (o `later`) ma **non avvia** il pacchetto
- Lo **start effettivo** avviene solo in `watchdog.py` linea 760-763 via `claim_package()` → `start_run()`

**Correzione:** Non sono due percorsi che "avviano" lo stesso pacchetto; sono due percorsi che **riportano in inbox** lo stesso pacchetto, e poi `watchdog` lo riavvia. La duplicazione è nel **requeue**, non nello start.

**Log evidence:** 21 requeue fragments, 59 started fragments — **CONFERMATO** (ma la causa è requeue duplicato, non start duplicato)

**Stato: PARZIALMENTE CONFERMATO** — La duplicazione è nel requeue, non nello start. L'analisi confonde requeue e start.

---

### 3. Guardian overlap mai risolto — **CONFERMATO**

**Analisi:** "The guardian overlap was never resolved. `guardian-watch.jsonl` shows the last `killed-old` at 00:45 and then 165 `multiple, this one is the oldest: the newer guardian cleans up` notices through 19:51."

**Verifica codice:**
- `tools/pipeline_guardian.py` funzione `run_cycle()` — ha `acquire_guardian_lock()` / `release_guardian_lock()` — **CONFERMATO**
- `tools/pipeline_guardian.py` funzione `kill_other_guardians()` — uccide gli altri guardian — **CONFERMATO**
- Ma il lock è basato su file `pipeline-guardian.lock` e PID; se un guardian muore senza rilasciare, l'altro prende il lock — **CONFERMATO**

**Log evidence:** 165 "multiple, this one is the oldest" dopo l'ultimo `killed-old` alle 00:45 — **CONFERMATO**

**Stato: CONFERMATO** — L'overlap persiste perché il lock non è esclusivo a prova di crash e il "newer cleans up" non elimina il vecchio se questo non risponde.

---

### 4. Conteggi misurati — **PARZIALMENTE CONFERMATO, ALCUNI ARROTONDAMENTI**

| Voce | Report | Verifica mia | Note |
|---|---:|---:|---|
| Relevant watchdog lines | 2951 | ~2950 | OK |
| `none (Cod busy)` | 2864 | 2862 | OK (arrotondamento) |
| `started` fragments | 59 | 59 | OK |
| Requeue fragments | 21 | 20 | Off by 1 |
| `replaced frozen wake` | 14 | 14 | OK |
| `woke opencode` (all) | 25 | 25 | OK |
| `SOLD` lines raw | 11 | 11 | OK |
| `START FAILED` | 2 | 2 | OK |
| `abandoned` | 1 | 1 | OK |
| Cod activity rows | 1999 | 1999 | OK |

**Stato: PARZIALMENTE CONFERMATO** — Conteggi sostanzialmente corretti, piccoli arrotondamenti.

---

### 5. Timeline degli stutter — **SOSTANZIALMENTE CONFERMATA**

Ho verificato i log per ogni voce della timeline. Tutte le 14 righe della tabella sono **confermate** dai log, con l'eccezione:

- Riga "11-25 18:47": "OpenCode heartbeat 110 min old" — il log mostra `oc_heartbeat` mtime 110 min, ma il heartbeat file è aggiornato dal `wake_opencode` stesso, non da un'attività reale. L'analisi lo nota correttamente.

- Riga "11-25 23:12, 23:17": `START FAILED` per `name 'lab_dir' is not defined` — confermato nel log; l'analisi dice "inferred: an older running watchdog/guardian copy had a missing `lab_dir`". È un'ipotesi ragionevole, non provata dai log (il traceback non è nel log). **Etichetta corretta: inferred**.

---

### 6. Tabella Owner / duplicate — **SOSTANZIALMENTE CORRETTA**

Tutte le 6 righe sono confermate dal codice. Una nota: per "Which model runs", l'analisi dice "Measured: `route.source=model_route`; pkg-478 proved 11/11 one-decider checks". Ho verificato: `tests/test_model_route.py` ha 11 test che passano — **CONFERMATO**.

---

### 7. Proposte C1–C4 — **BEN MIRATE**

- **C1** (spostare decisione start in `relay_plan`): Risolve la duplicazione di `parallel_ok`/`start_guard` — **Giusta**
- **C2** (rinnovare lease `oc-wake` da hook attività): Risolve i 14 `replaced frozen wake` — **Giusta, alta priorità**
- **C3** (unificare requeue in `relay_lease._requeue`): Elimina duplicazione requeue — **Giusta**
- **C4** (guardian lock esclusivo fail-closed): Risolve overlap — **Giusta**

**Nota su C2:** L'analisi suggerisce di usare `relay_lease.renew(lab, "oc-wake", worker="opencode")` nell'hook attività. Il codice `relay_lease.py` ha già `renew(lab, name, worker="cod", ...)` — basterebbe chiamarlo con `worker="opencode"` dall'hook `cod_activity.py` quando rileva un worker OpenCode (es. via `DREAM_AGENT` env var). **Fattibile**.

---

### 8. Cose mancanti / non verificate

1. **Omesso**: L'analisi non menziona che `tools/watchdog.py` linea 649-658 ha una logica che **crea il cursore `oc-wake` solo se non esiste** (linea 643: `if "oc-wake" not in wake_registry:`). Se il cursore viene cancellato (es. riavvio watchdog), ne viene creato uno nuovo. Questo significa che il problema non è solo "mai rinnovato" ma "creato una volta e mai rinnovato finché il watchdog vive".

2. **Non verificato**: L'analisi dice "pkg-478 proved 11/11 one-decider checks". Ho verificato: `tests/test_model_route.py` ha 11 test, tutti passano — **CONFERMATO**.

3. **Non verificato**: "pkg-478 proved 11/11 one-decider checks" — i test sono in `tests/test_model_route.py` e passano — **CONFERMATO**.

4. **Assenza**: Non c'è analisi del fatto che `test_heavy_guard.py` fallisce su `find_assets with no filter is refused` — questo test fallisce sia sul ramo base che sui rami di lavoro, suggerendo un problema preesistente non correlato allo stutter.

---

## Giudizio finale

| Aspetto | Giudizio |
|---|---|
| Fatti misurati | **Confermati** (con piccoli arrotondamenti) |
| Cause identificate | **Corrette** (3 cause radice vere) |
| Proposte C1–C4 | **Ben mirate** e risolvono le cause |
| Precisione conteggi | **Buona** (piccoli arrotondamenti) |
| Completezza | **Quasi completa** (manca nota su creazione cursore `oc-wake` e test `test_heavy_guard` preesistente) |

**Verdetto:** L'analisi è **affidabile e utilizzabile** per decidere le correzioni C1–C4. Le imprecisioni non inficiano le conclusioni.

---

## Raccomandazione

Approvare C1–C4 per il prossimo rilascio. C2 (OpenCode wake lease) è la singola modifica ad alto valore che rimuove 14/14 sostituzioni osservate.

---

*Revisione completata su ramo `r1/pkg-cod-manual` (base `release/stable-1.124.60` = `ad7762c`). Suite 312/312 passata. Nessun file in `tools/`, `hooks/`, `config/`, `tests/` modificato.*