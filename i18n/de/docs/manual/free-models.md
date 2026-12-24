<!-- i18n: lang=de source=docs/manual/free-models.md reviewed=no srcsha=79143896eef6 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Kostenlose Modelle und 24/7

Der Dream Router ist ein kleines Programm auf deinem PC, mit dem Cod kostenlose KI-Modelle nutzen kann: entweder die ganze Zeit oder nur, wenn dein Claude-Tarif sein Limit erreicht hat. Er startet und stoppt automatisch mit Cod, und ein Wächter startet ihn erneut, falls er jemals stoppen sollte.

## Die vier Modi

Wähle einen auf der Konsolenseite **Models** aus. Er gilt für die nächste Cod-Sitzung, egal wie du Cod startest.

| Modus | Was passiert | Dein Claude-Tarif |
|---|---|---|
| **Mixed (plan then free)** (Standard) | Cod arbeitet mit deinem Tarif; am Limit wechselt er in derselben Sitzung zu kostenlosen Modellen. Tier 3 Aufgaben warten (geparkt) | Wird zuerst verwendet; der Router leitet die eigene Anfrage und das Login von Claude Code unverändert an Claude weiter |
| **Paid (plan)** | Nur dein Claude-Tarif; keine kostenlosen Modelle | Wird immer verwendet |
| **Safe** | Arbeitet mit kostenlosen Modellen; nur der Sicherheitscheck nutzt deinen Tarif, sonst ein lokales Urteil | Nur für den Sicherheitscheck |
| **Free** | Nur kostenlose Modelle | Wird nie verwendet |

**Der gewählte Modus bleibt bestehen (1.124.97).** Der Router speichert den letzten funktionierenden Modus in `last-mode.json` neben `routing.json`. Wenn `routing.json` fehlt, leer, halb geschrieben oder kurzzeitig belegt ist oder der Router neu startet, bleibt der von dir gewählte Modus erhalten; nur bei einer ganz neuen Installation wird der Standardmodus gestartet. Jede Änderung des Modus und jeder Fallback wird zeilenweise in `mode-changes.jsonl` im Router-Ordner protokolliert (Zeit, alt, neu, Grund, wer hat gefragt; niemals ein Schlüssel oder ein Prompt).

Der Router schreibt den gewählten Modus in das `env` deiner Claude Code Einstellungen (`%USERPROFILE%\.claude\settings.json`): nur die Werte, die er benötigt, eine Kopie wird als `settings.json.dream-router.bak` aufbewahrt, und alles, was du selbst eingestellt hast, bleibt unverändert.

Mixed (plan then free) leitet dein Claude-Login durch ein Programm auf deinem PC. Die Tarifbedingungen von Claude begrenzen die Nutzung seiner Zugangsdaten außerhalb der Apps von Anthropic: Die Entscheidung liegt bei dir.

## Was du brauchst

1. Kostenlose Konten bei einigen Anbietern. Jeder gibt dir einen **API key**: ein langes Passwort, das der Router verwendet, um deren kostenlose Modelle aufzurufen. Kein Abonnement, keine Karte.

| Anbieter | Wo du den Schlüssel bekommst | Hinweise |
|---|---|---|
| Google Gemini | https://aistudio.google.com/apikey | Schlüssel beginnt mit `AIza`; ein tägliches Kontingent |
| Z.ai | https://z.ai/manage-apikey/apikey-list | nur die kostenlosen GLM Flash Modelle werden genutzt |
| NVIDIA | https://build.nvidia.com/settings/api-keys | Schlüssel beginnt mit `nvapi-`; kostenlose Nutzung ist für die Evaluierung; langsam bei großen Anfragen |
| OpenRouter | https://openrouter.ai/keys | `:free` Modelle, 50 Anfragen pro Tag |
| Kilo Gateway | kein Schlüssel nötig | kostenlose Modelle; Prompts können protokolliert werden |
| LLM7.io | https://dash.llm7.io (kostenloser Token, nötig seit 2026) | |
| DeepSeek (kostenpflichtig, günstig) | https://platform.deepseek.com/api_keys | nicht kostenlos: ca. 0,30 USD pro Million Eingabe-Tokens; nicht in der kostenlosen Kette, daher nutzen die kostenlosen Modi ihn nie |
| Groq | https://console.groq.com/keys | nur kleine Anfragen passen in dessen kostenloses Limit |
| Ollama Cloud | https://ollama.com/settings/keys | der Letzte in der Reihenfolge: dessen kostenloser Tarif antwortete in unserem Test bei jedem Modell mit „Credits hinzufügen“ |
| Cohere | https://dashboard.cohere.com/api-keys | Testschlüssel: ca. 20 Anfragen pro Minute und 1.000 im Monat; nur Command Modelle |
| Cloudflare Workers AI | https://dash.cloudflare.com/profile/api-tokens | der Token allein reicht (das Konto wird automatisch gefunden); `ACCOUNT_ID:TOKEN` funktioniert auch |
| api.airforce | https://api.airforce/ | nur dessen `:free` Modelle |
| OrcaRouter | https://www.orcarouter.ai/ | nur `orcarouter/free` |
| ZenMux (kostenpflichtig) | https://zenmux.ai | pay-as-you-go pro Token; nicht in der kostenlosen Kette, wie DeepSeek |

2. Führe einmal `update-my-profile.cmd` aus (und nach jedem Kit-Update), damit der Router in deinem Profil ist.

## Starte ihn

Nichts muss von Hand gestartet werden: Wenn Cod startet, startet das Kit den **Guardian** des Routers, der den Router startet, ihn erneut startet, wenn er stoppt, und eine ältere Version nach einem Update ersetzt. Wenn du die letzte Cod-Sitzung schließt, stoppt der Router ebenfalls. `dream-router.cmd` (in `%USERPROFILE%\.claude\hooks`) startet ihn von Hand neu, falls du ihn jemals brauchst.

Öffne die Konsole, Seite **Models**, füge jeden Schlüssel in sein Feld ein und drücke **Save** (Schlüssel werden nur auf diesem PC gespeichert, in `%USERPROFILE%\.dream-router\keys.env`, angezeigt mit den letzten 4 Zeichen). Der Router testet jeden Schlüssel beim Start, alle 30 Minuten und nachdem du einen gespeichert hast; **Test keys** testet sie sofort. Ein Anbieter ist grün, wenn sein Schlüssel funktioniert, grau während er geprüft wird, und rot mit dem Grund, wenn er nicht funktioniert.

## Die Seite „Models“

- **Free models**: schaltet den Router ein oder aus. **How Cod works**: die vier Modi oben.
- **Providers and keys**: welche Anbieter bereit sind, pausiert (und wann sie zurückkommen) oder nicht funktionieren, das Modell, das jeder verwendet, und die Schlüsselfelder. **Kilo Gateway ist immer die erste Karte** (die Modellanzahl jeder Karte setzt sich aus den Modellen zusammen, die der Anbieter jetzt auflistet: funktionierend, nicht funktionierend und ungetestet summieren sich zur aufgeführten Zahl; ein Modell, das die Liste verlassen hat, wird nicht gezählt), mit einem cyanfarbenen Rand und dem Label "No key needed - start here": es funktioniert ohne Schlüssel und seine kostenlosen Modelle werden automatisch gefunden; solange kein anderer Anbieter einen Schlüssel hat, zeigt die Karte auch "Add a provider key to unlock more models."
- **Models used in the last 72 hours** (8 pro Seite): jedes Modell erscheint, sobald es funktioniert, mit einem Balken seiner Tokens, das meistgenutzte zuerst. Dein Plan wird als `claude-plan` angezeigt. Falls die Liste leer bleibt, obwohl Cod lief, könnte die `usage-72h.json` des Routers beschädigt sein (nach einem Stromausfall): ab 1.124.85 legt der Router sie als `usage-72h.json.bad-<time>` beiseite und startet selbst eine neue (starte den Router einmal neu, um diese zu laden).
- **Where the tokens go**: für jede Claude Code Anfrage, wie viel auf Anweisungen, tools und Unterhaltung entfällt, und für die letzte Anfrage, wie viele UEFN tools gesendet wurden und welche tool search geladen hat.
- **Last errors**: welcher Anbieter und welches Modell fehlgeschlagen sind, die eigene Meldung des Anbieters und wie groß die Anfrage war.
- **Model health** (1.124.60): eine Tabelle mit einer Zeile pro kostenlosem Modell: funktionierend, fehlerhaft oder noch nicht getestet, Grund des Fehlers (Limit erreicht, nicht kostenlos, verschwunden, Serverprobleme, zu langsam), wann es als Nächstes getestet wird und wie oft es gut geantwortet hat. **Test keys** zeichnet seine Ergebnisse hier ebenfalls auf. Ein Modell, das sich als kostenpflichtig herausgestellt hat, wird permanent markiert und nie wieder versucht.
- **The totals** (1.124.120): die Chips über der Tabelle addieren die Anzahl der in der obersten Zeile angebotenen Modelle: funktionierend + fehlerhaft + kostenpflichtig + benötigt Schlüssel + ungetestet. Nur das, was die angezeigten Anbieter heute auflisten, wird gezählt (alte Aufzeichnungen bleiben auf der Festplatte); ein gelistetes Modell, das nie getestet wurde, zählt als ungetestet. **Tests overdue** sagt, wie viele auf den Keeper warten, der eine begrenzte Anzahl von Aufrufen pro Tag tätigt.

Ein kleiner Helfer, der **model keeper**, prüft die kostenlosen Modelle langsam im Hintergrund, eines nach dem anderen, mit Pausen zwischen den Anbietern. Er lehnt ein kostenpflichtiges oder Modell mit unbekanntem Preis ab, bevor eine Anfrage gestellt wird, sodass der Test nie Geld kostet. Die Liste der erlaubten kostenlosen Anbieter (Adressen und Preise) befindet sich in einer Katalogdatei. Wenn das Team Arbeit an ein kostenloses Modell sendet, wählt es eines aus, das gesund ist, und verteilt parallele Jobs auf verschiedene Anbieter, damit sie nicht alle dasselbe Limit erreichen.

### Der Keeper läuft von selbst (1.124.77)

Der **Keeper**-Schalter oben unter *Providers and keys* schaltet den model keeper ein oder aus. Er ist **standardmäßig an**, in jedem Router-Modus (free, mixed und paid), und er verwendet nur kostenlose Modelle. Wenn er an ist, prüft ein kleiner separater Prozess (`python tools/model_keeper.py loop --lab <Claude folder>`) alle 10 Minuten ein kostenloses Modell, ohne etwas anderes: kein Paket, keine Pipeline, keine Arbeit, sodass er weiterläuft, wenn die Pipeline gestoppt ist. Die Zeile neben dem Schalter sagt, ob er läuft, wann er zuletzt lief, wann er als Nächstes läuft und wie viele Aufrufe er heute von 100 getätigt hat.

Was er niemals tun wird: einen kostenpflichtigen Anbieter oder ein Modell, das nicht kostenlos ist, aufrufen (`is_free` und die Liste der kostenpflichtigen Anbieter entscheiden dies vor jeder Anfrage), mehr als 100 Aufrufe am Tag tätigen (die Zahl steht im Code; der Befehl kann sie nur verringern), denselben Anbieter zweimal innerhalb von 2 Minuten aufrufen oder einen Anbieter weiter aufrufen, der nicht mehr antwortet. Er wartet nicht darauf, dass deine Agents untätig sind. Er läuft in jedem Router-Modus (paid, mixed, free), da er immer nur kostenlose Modelle aufruft, und er ignoriert `Claude/STOP`, das zur Pipeline gehört: nur `Claude/KEEPER-STOP` stoppt ihn (der Schalter erstellt und entfernt diese Datei). Beim Start löscht er auch die Einträge aus `lockout.json` und `pauses.json`, deren Zeit bereits abgelaufen ist. Pro Projekt läuft immer nur ein Keeper (eine Sperrdatei in `Claude/logs`).

**Um ihn auszuschalten:** drücke den Keeper-Schalter auf der Seite Models oder erstelle die Datei `Claude/KEEPER-STOP` (er stoppt die Schleife innerhalb von Sekunden; lösche die Datei und er startet beim nächsten Sitzungsstart erneut). **Was er kostet:** nichts; er macht nur kostenlose Tests, eine Runde alle 10 Minuten und maximal 100 Aufrufe am Tag. Der Keeper ist **standardmäßig an** (1.124.79): ein Projekt ohne die Einstellung zählt als an, und nur ein explizites `false` (der Schalter aus) oder `Claude/KEEPER-STOP` stoppt ihn. Der Schalter wird als `model_keeper.enabled` in `Claude/config/kit-settings.json` gespeichert. Bei jedem Sitzungsstart startet `ensure-keeper.ps1` die Schleife. Er findet das Skript in `~/.claude/kit-template/tools`, wo `update-my-profile.cmd` `model_keeper.py` und die benötigten Module ablegt; `model_keeper.script` ist nur für einen benutzerdefinierten Speicherort gedacht.

**Er findet kostenlose Modelle von selbst** (1.124.81): einmal am Tag und beim Start, wenn nichts funktioniert, liest der Keeper die Modellliste jedes verwendbaren Anbieters (Kilo benötigt keinen Schlüssel; die anderen, sobald ihr Schlüssel in `keys.env` steht, und ein Schlüssel, den du hinzufügst, wird in der nächsten Runde aufgenommen). Er liest nur die Liste, ruft niemals ein Modell dafür auf und behält das Limit von 100 Aufrufen pro Tag bei. Ein Modell wird nur als "nie getestet" hinzugefügt, wenn es kostenlos ist (Preis null, ein `:free`-Name oder eine kostenlose Regel im Katalog) und die Liste sagt, dass es nur Text antwortet. Wenn eine Liste nicht sagt, was ein Modell produziert, wird das Modell ausgelassen. Ein Modell, dessen Liste sich widerspricht (Preis null, aber als nicht kostenlos markiert, oder umgekehrt), wird ebenfalls ausgelassen, es sei denn, sein Name endet auf `:free` oder der Katalog hat eine kostenlose Regel dafür. Die Seite Models zeigt "Discovering free models: X of Y checked, Z working" und "Add a provider key to find more", wenn du noch keinen Schlüssel hast.

**Welches Modell er als Nächstes versucht** (1.124.79): zuerst die nie getesteten, dann die funktionierenden zur Aktualisierung (die ältesten zuerst), dann die fehlgeschlagenen. Ein durch den Suchlauf gefundenes Modell wird an seiner Anbieteradresse wie jedes Katalogmodell aufgerufen. Ein fehlgeschlagenes Modell wartet 1 Stunde, die sich bei jedem aufeinanderfolgenden Fehler verdoppelt, bis zu 24 Stunden. Ein Modell, das dreimal hintereinander "nicht gefunden" (404 oder 410) antwortet, wird beiseitegelegt, bis der Suchlauf es wieder auflistet. **Kostenlos oder kostenpflichtig** wird jedes Mal aus dem Katalog und der eigenen Auflistung des Anbieters ermittelt, niemals aus einem gespeicherten Flag; ein Modell ohne Preisinformation ist unbekannt und wird nicht aufgerufen.

**Die freie Kette** (1.124.77): DeepSeek und ZenMux (Zahlung pro Token) sind nicht mehr in der Kette der kostenlosen Anbieter des Routers und die kostenlosen Modi verwenden sie nie; sie bleiben für den Modus paid definiert. Die Kette besteht nun aus den zwölf kostenlosen Anbietern.

## Wie der Router Token spart und Cod am Laufen hält

- **Wenn jedes kostenlose Modell gleichzeitig ausgelastet ist** (alle Kontingente für eine Weile aufgebraucht), gibt der Router nicht auf: Er behält die Anfrage bei und versucht es alle 3 Minuten erneut bei jedem Anbieter (früher, wenn eine Pause endet). Wenn Claude Code nach seinen eigenen Wiederholungsversuchen trotzdem aufgibt, tippt ein Hook alle 3 Minuten ein kurzes „continue“ in die Sitzung, bis ein Modell antwortet: Cod bleibt nie stehen, um auf dich zu warten.
- **Ein festes Modell ist nur die erste Wahl.** Ein Job, der an ein Modell gebunden ist (`--model dream:provider/model`), wechselt zum nächsten freien Modell, wenn das aktuelle pausiert oder fehlschlägt, und niemals zu einem kostenpflichtigen. Um ausschließlich das feste Modell zu verwenden, setze `"pin_strict": true` in `routing.json`.
- **Ein durch ausgelastete Modelle gestoppter Job wird wiederholt.** Die Pipeline wartet 2, 4, 8 ... bis zu 30 Minuten und startet denselben Job erneut; diese Versuche werden nicht angerechnet.
- Wenn ein Anbieter an seinem Limit ist, langsam reagiert oder eine Anfrage ablehnt, wechselt der Router von selbst zum nächsten. Ein Modell, das für dein Konto nicht frei ist, wird für 6 Stunden beiseitegelegt, auch über Neustarts hinweg.
- **Mixed (plan then free)** sendet die Zugangsdaten deines Tarifs über ein Programm auf deinem PC. Die Nutzungsbedingungen von Claude beschränken die Verwendung seiner Zugangsdaten außerhalb der Apps von Anthropic: Die Entscheidung liegt bei dir.
- Tool-Ausgaben, die an ein kostenloses Modell gehen, werden jedes Mal auf dieselbe Weise verkleinert: Farben und wiederholte Zeilen werden entfernt, sehr lange Ausgaben auf ihren Anfang und ihr Ende mit einem Hinweis gekürzt. Anfragen über deinen Tarif werden unangetastet durchgereicht, damit Claude's Prompt-Cache weiter funktioniert.
- **Alte Tool-Ergebnisse löschen** (standardmäßig an): In einem langen Gespräch ersetzt der Router Tool-Ergebnisse, die älter als die letzten 5 sind, durch einen einzeiligen Hinweis (der Name des Tools und wie viel gekürzt wurde) und behält nur die letzte Kopie eines langen Textes, der zweimal erscheint. Was du geschrieben hast, wird niemals angerührt, und die aktuelle Arbeit bleibt vollständig. Die Seite Models zeigt, wie viel gespart wurde.
- Die UEFN-Tools erreichen die kostenlosen Modelle: Der Router lädt sie so, wie Claude es tut, nur wenn die Tool-Suche danach fragt, und kürzt Tool-Namen, die länger sind, als kostenlose Anbieter akzeptieren (64 Zeichen), und gibt dann den echten Namen zurück.
- **Auslastung verteilen** (standardmäßig an): Die Anbieter, die in den letzten 30 Minuten geantwortet haben, wechseln sich ab, sodass kein einzelnes kostenloses Kontingent zuerst erschöpft ist. Wenn es aus ist, wird zuerst der Anbieter versucht, der zuletzt geantwortet hat. Ein Anbieter, der hängt oder sein tägliches Kontingent aufgebraucht hat, wird für 10 Minuten in Ruhe gelassen (wird über Neustarts hinweg gespeichert); ein Modell, das zweimal hintereinander hängt, wird für 30 Minuten beiseitegelegt.
- Der Auto-Berechtigungsmodus funktioniert bei kostenlosen Modellen: Seine Sicherheitsüberprüfung wird als normale Anfrage durch den Router gesendet. Diese Überprüfung sendet die gesamte Sitzung für jede Aktion erneut (etwa 45k Token): Mit **Safety check on free models: Short** (Standard) sendet der Router nur deine Nachrichten und den aktuellen Teil der Sitzung, nur einen Bruchteil der Token. Full sendet alles, wie Claude es tun würde.
- **Accept edits on free models** (standardmäßig aus): Im Free-Modus startet Cod im Accept-Edits-Berechtigungsmodus, sodass diese Sicherheitsüberprüfung gar nicht erst läuft, aber Cod fragt vor jedem Befehl, der nicht bereits erlaubt ist. Wenn es aus ist, bleibt Cod im Auto-Modus und die Sicherheitsüberprüfung wird kurz gesendet. Dein eigener Berechtigungsmodus kehrt zurück, wenn du den Free-Modus verlässt.

## Wenn dein Claude-Tarif verwendet wird

Du tippst niemals ein, wie viel deines Tarifs du verbraucht hast. Der Router zeichnet auf, was die Antworten des Tarifs selbst sagen (`plan-state.json` im Ordner des Routers): Wenn das Limit erreicht ist, behält er die genaue Reset-Zeit bei, und nach dieser Zeit versucht die nächste echte Anfrage den Tarif erneut. Es werden keine Probe-Aufrufe getätigt. Ein Nutzungsprozentsatz wird nur angezeigt, wenn die Antworten des Tarifs einen enthalten, und er wird beim Zurücksetzen des Fensters oder nach einem Tag vergessen. Wenn nichts bekannt ist, entscheidet der Modus.

| Modus | Wann der Tarif verwendet wird |
|---|---|
| Free | Niemals |
| Safe | Nur für die Sicherheitsüberprüfung |
| Mixed (plan then free) | Solange der Tarif nicht gestoppt ist und die gemeldete Nutzung unter dem Block-Prozentsatz in den Einstellungen liegt (95 %, sofern nicht geändert) |
| Paid (plan) | Immer; die eigene Ablehnung des Tarifs ist der Stopp |

Die Seite Models zeigt den Modus, den Status und die Nutzung des Tarifs, woher sie stammen, wie alt sie sind und wer die letzte Anfrage bearbeitet hat. Eine alte `weekly_used_pct`-Einstellung oder eine handgeschriebene `budget.json` wird ignoriert.

## Große Aufgaben: kleine Stücke

Eine lange Sitzung liest ihr gesamtes Gespräch bei jeder Anfrage neu ein, und das macht die meisten Token (und Minuten bei kostenlosen Modellen) aus. Verwende für eine große Aufgabe `/pieces <task>` (Agent `piece-orchestrator`): Die Aufgabe wird in 2-6 kleine Stücke geschnitten, von denen jedes in einer neuen, kurzen Sitzung ausgeführt wird, die nur ihr Briefing und die Notizen der Stücke davor erhält. Wenn ein Stück fehlschlägt, war es zu groß: Es wird erneut in kleinere Stücke geschnitten (bis zu 3 Ebenen). Ein Stück, das immer noch fehlschlägt, wird bei mindestens 10 anderen kostenlosen Modellen nacheinander versucht und erst dann übersprungen; die nächsten Stücke werden benachrichtigt und arbeiten darum herum. Der Lauf stoppt bei einem Fehler niemals und schließt so viele Stücke wie möglich ab (`python Claude/hooks/pieces.py status <task>` zeigt den Baum). UEFN-Tools, die das Level nur lesen, laufen, ohne um Erlaubnis zu fragen, sodass eine unbeaufsichtigte Sitzung dort nicht stoppt; Tools, die die Karte verändern, fragen weiterhin nach.

## Was zu erwarten ist

Kostenlose Modelle sind schwächer als Claude bei Verse und den Editor-Tools: Erwarte mehr Korrekturrunden. Die Reviewer des Kits und die Regel „derselbe Fehler zweimal: stoppen und fragen“ bleiben aktiv. Kostenlose Anbieter könnten das, was du sendest, nutzen, um ihre Modelle zu trainieren. Kostenlose Kontingente enden tagsüber: Mit nur wenigen Schlüsseln kann Cod jeden Anbieter finden, der für eine Weile pausiert.

## Modell-Historie

Der Router führt eine tägliche Historie über jedes kostenlose Modell, das er verwendet, sowie eine wöchentliche Übersichtsseite im Second Brain.

### Tägliche JSONL-Dateien

- **Speicherort**: `%USERPROFILE%\.dream-router\history\YYYY-MM.jsonl` (eine Datei pro Monat)
- **Geschrieben**: bei der ersten Anfrage nach Mitternacht und beim Beenden des Routers (`/router/quit`)
- **Eine Zeile pro Modell pro Tag** — niemals Duplikate. Jede Zeile enthält:
  - `date` (YYYY-MM-DD)
  - `provider` (gemini, openrouter, nvidia, etc.)
  - `model` (z. B. `gemini-flash-latest`, `qwen/qwen3-coder:free`)
  - `requests` (Gesamtzahl der Anfragen an diesem Tag)
  - `failures` (fehlgeschlagene Anfragen an diesem Tag)
  - `tokens_in`, `tokens_out` (Summen an diesem Tag)
  - `median_ms` (Median der Antwortzeit aus `perf.json`)
- Dateien, die älter als 12 Monate sind, bleiben unberührt (kein automatisches Löschen).

### Wöchentliche Übersichtsseite im Second Brain

- **Wann**: Montag, beim ersten Router-Start der Woche.
- **Wo**: `<vault>/wiki/kit/modelli-gratuiti.md` (Vault-Pfad aus Regel 11 von `~/.claude/CLAUDE.md`; wird übersprungen, wenn es der Platzhalter `C:\SecondBrainOssidian` ist).
- **Inhalt**: Markdown mit dem Frontmatter des Vaults, das angibt, dass es vom Router geschrieben wurde (nicht vom second-brain-librarian). Ersetzt sich jede Woche selbst.
- **Index**: fügt eine Zeile in `wiki/indice.md` hinzu, falls diese fehlt.
- **Log**: eine Zeile in `wiki/log.md`.

### CLI-Zusammenfassung

```bash
python %USERPROFILE%\.claude\hooks\model_history.py summary [--weeks 4]
```
Gibt Markdown aus mit:
- Den besten Modellen (beantwortet / fehlgeschlagen / durchschnittliche Zeit)
- Providern, die funktionierten
- Modellen, die nicht mehr funktionieren (hatten Anfragen, aber 0 in der letzten Woche)

### Link zur Historie der Modellseite

Ein kleiner Link **"history"** neben dem **learned**-Chip auf der Models-Seite öffnet `GET /router/history` (dieselbe Zusammenfassung als HTML-sicherer Text).

## Wenn etwas schiefgeht

| Was du siehst | Was zu tun ist |
|---|---|
| `cod.cmd --plan` verwendet immer noch kostenlose Modelle | Korrigiert in 1.124.21: Aktualisiere dein Profil (`update-my-profile.cmd`) |
| Cod: "Connection refused" | Der Router läuft nicht: führe `dream-router.cmd` aus; der Guardian hält ihn ab dann am Laufen. Schaue in `%USERPROFILE%\.dream-router\guardian.log` und `router.log` |
| Ein Provider ist rot | Lies den Grund daneben: ein falscher Schlüssel, eine Firewall, ein Modell, das nicht kostenlos ist. Füge einen neuen Schlüssel ein oder lass es |
| LLM7 zeigt "no key" | LLM7 benötigt jetzt einen kostenlosen Token von dash.llm7.io: füge ihn ein oder lass LLM7 weg |
| Jeder Provider pausiert | Die kostenlosen Kontingente sind aufgebraucht; sie kommen von alleine zurück (die Seite sagt, wann) |
| Bei Mixed (plan then free) besagt eine rote Zeile, dass dein Plan-Login den Router nicht erreicht | Dein Plan kann den Router auf diesem PC nicht passieren: wähle Paid (plan) oder Free |
