<!-- i18n: lang=de source=docs/manual/mcp-engine.md reviewed=no srcsha=599c8cba683a -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Die MCP-Engine

Der MCP-Server von UEFN ist die Schnittstelle, über die die Agenten lesen und ändern, was sich in UEFN befindet: Geräte im Level, Widgets, Verse-Dateien, Assets, sogar eine laufende Sitzung. Er ist die Engine hinter fast allem, was das Kit tut, und sie wächst schnell.

## Warum das Kit sie erfasst

Epic fügt dem MCP schneller Tools hinzu, als es diese ankündigt. Ein Tool, das niemand kennt, ist ein Tool, das niemand benutzt. Auf der ersten vollständigen Karte, erstellt mit UEFN 42.40, bot der Server **28 Toolsets und 388 Tools**, während die eigenen Tool-Verträge des Kits **6** dokumentierten. Das sind weniger als 2 %.

Das Kit tut also zwei Dinge: Es erstellt eine vollständige Karte des MCP und teilt dir von da an mit, was sich geändert hat.

## Was heute darin enthalten ist

Diese Familien wurden auf der ersten Karte gesehen. Die reine Lese-Nutzung ist immer in Ordnung; alles, was schreibt, speichert, baut oder eine Sitzung startet, fragt dich zuerst.

| Familie | Was es tun kann |
|---|---|
| Devices | Geräteeigenschaften, Verkabelungen und Ereignisse lesen und setzen; Geräte platzieren. |
| Widgets (UMG, Verse fields, view bindings, animations) | Widget-Bäume und -Felder lesen, Widget-Blueprints erstellen und bearbeiten. |
| Verse | Verse-Dateien auflisten und schreiben, das Projekt bauen. |
| Sessions | Eine Sitzung starten, Änderungen übertragen, Client-Logs lesen. |
| Scene graph | Entitäten und deren Komponenten. |
| Editor | Das Viewport erfassen, Logs lesen, Batch-Aufrufe ausführen. |
| Assets | Materialien, Niagara, Physik, Daten- und Kurventabellen, Texturen, Meshes. |

Das meiste davon wird **vom Kit noch nicht genutzt**. Das Lesen von Widget-Bäumen funktionierte beim ersten Test; das Schreiben ist freigelegt, muss aber noch ausprobiert werden. Das Starten einer Sitzung, das Lesen von Client-Logs und das Erfassen des Viewports sehen wie der Weg zu automatischen Spieltests und Screenshots aus, aber das ist eine Vermutung basierend auf den Tool-Namen, nichts Bewiesenes.

## Das Kit erfasst sie selbstständig

Du tust nichts. Bei jedem Sitzungsstart schaut das Kit in Sekundenbruchteilen nach, ob das MCP von UEFN antwortet. Wenn ja, und die letzte vollständige Karte ist älter als sechs Stunden, erfasst es das gesamte MCP im Hintergrund und testet die sicheren Tools. Zwischen den vollständigen Karten führt es eine kostengünstigere Prüfung durch (nur die Liste der Tools, höchstens alle zehn Minuten) und vergleicht einen Fingerabdruck des gesamten Katalogs mit dem gespeicherten: Wenn Epic ohne Release oder Versionsnummer etwas geändert hat, läuft die vollständige Erfassung sofort. Das kostet keine KI-Tokens und verzögert die Sitzung nie. Wenn UEFN geschlossen ist, bleibt es still und versucht es beim nächsten Mal wieder.

**Was die Knowledge-Seite zeigt (Editor-Tools).** Ein Autodiscovery-Feld zählt, was seit der ersten Karte gefunden wurde: gerade entdeckt (7 und 30 Tage), umformuliert und die neuesten neuen Tools mit dem Tag, an dem sie zum ersten Mal gesehen wurden. Ein Tool, das nur seinen Namen geändert hat, ist nicht neu: Es wird mit dem alten abgeglichen (gleiche Beschreibung, gleiche Argumente oder die ausgelieferte 43.00-Namestabelle) und behält sein Erst-Sichtungs-Datum.

**Sind umbenannte Tools weiterhin gültig?** Ein umbenanntes Tool mit derselben Beschreibung und denselben Argumenten ist dasselbe Tool: Seine Rezepte bleiben gültig und werden nicht zur erneuten Prüfung gesendet. Das Kit testet nicht bei jedem Release die gesamte Batterie erneut: Die sicheren Nur-Lese-Tools werden bei jeder vollständigen Karte erneut aufgerufen (kostengünstig), Tools, die umformuliert wurden oder deren Argumente sich geändert haben, werden für eine erneute Prüfung markiert, bevor ihnen vertraut wird, neue Tools starten als noch nie versucht, und Schreib-Tools werden niemals in Massen aufgerufen; sie gelten als bewiesen, wenn echte Arbeit sie aufruft.

Das Kit speichert:

- die **Karte**, einen lesbaren Katalog, gruppiert nach Toolset, mit einer Lese- oder Schreib-Vermutung für jedes Tool, ob es getestet wurde und einer Markierung für die, die das Kit bereits verwendet;
- die **Neuigkeiten**: die Tools, die seit der letzten Karte hinzugefügt, entfernt oder geändert wurden, mit einer Zeile dazu, was jedes neue Tool tut;
- die **Historie**: die vorherige Karte und eine Zeile in einem Änderungsprotokoll für jede Änderung, mit Datum und UEFN-Version.

Dies funktioniert von selbst, egal ob ein neues Kit-Release veröffentlicht wird oder nicht: Es liest dein UEFN, nicht das Kit-Repository.

Das MCP gehört zu UEFN, nicht zu einem Projekt, daher gibt es **eine Karte für alle deine Projekte**. Sie liegt in `.claude\skills\mcp-tool-contracts\references\map\` in deinem Benutzerordner. Die Beschreibungen darin sind Epics Texte, daher bleibt dieser Ordner auf deinem Computer und wird niemals veröffentlicht oder in ein Projekt kopiert.

## Die Tests

Das Kit testet das MCP ebenfalls sicher. Es ruft nur Tools auf, die schreibgeschützt sind (der Server sagt das, oder der Name beginnt mit get, list, find, describe, query, search, count, is oder has) und die keine Argumente benötigen. Schreib-Tools werden niemals aufgerufen. Jedes Ergebnis wird aufgezeichnet, und ein Tool, das beim letzten Mal funktionierte und jetzt fehlschlägt, wird als **stopped working** gemeldet: So bemerkst du ein UEFN-Update, das etwas kaputt gemacht hat, bevor es deine Sitzung unterbricht.

Du kannst die Zahlen auf der **Knowledge**-Seite der Konsole im Bereich UEFN MCP sehen: wie viele Tools ein Rezept von der Gesamtzahl haben und wie viele davon bewiesen sind (bei jeder Karte neu berechnet, du siehst es also wachsen, wenn Rezepte hinzugefügt werden), was die Tests gefunden haben und die neuesten Nachrichten.

## Wie die Agenten es nutzen

Dem Coder, dem QA-Agenten und dem Bootstrap-Agenten wird gesagt: Bevor du etwas über UEFN tust, durchsuche die Karte (`mcp_map.py --find` gefolgt von ein paar Wörtern) und ziehe ein speziell dafür entwickeltes Tool einer Problemumgehung vor. Sie erraten niemals einen Tool-Namen. Wenn die Karte zu Beginn einer Sitzung Neuigkeiten findet, teilt dir der Agent in zwei Zeilen mit, was neu ist und was es für deine Karten tun könnte, und schlägt es nur vor.

## Bemerken, was sich geändert hat

Die Karte aktualisiert sich selbst, sodass die Neuigkeiten beim nächsten Öffnen einer Sitzung eintreffen, nachdem UEFN offen war. `/mcp-snapshot` erledigt das sofort, wenn du nicht warten möchtest. `/kit-doctor` fügt eine Notiz hinzu, wenn es noch keine Karte gibt oder wenn UEFN seit einem Monat nicht geöffnet war. Es ist eine Notiz, niemals ein Problem.

## Rezepte nach einem neuen UEFN

Wenn UEFN ein Tool ändert, sind die Rezepte, die es verwenden, nicht mehr bewiesen. `python Claude/hooks/recipes_status.py --stale` listet die Rezepte auf, deren Tool sich seit dem letzten Retest geändert hat oder entfernt wurde, basierend auf der gespeicherten Kartenhistorie. Spiele sie mit dem Lab-Guard erneut ab und führe dann `--retested` aus, um den heutigen Tag zu stempeln: Von da an werden nur noch neuere Änderungen aufgelistet.

## Was mit den Neuigkeiten passiert

1. Der Agent sagt dir, was neu ist und wofür es verwendet werden könnte. Ohne dein Ja ändert sich dadurch nichts.
2. Wenn sich ein Tool als nützlich erweist, wird es in die Tool-Verträge des Kits aufgenommen, damit jeder Agent dasselbe Tool auf dieselbe Weise verwendet.
3. Tools, auf die sich das Kit verlässt, sind in `Claude/reference/mcp-known-tools.json` aufgelistet; darauf basiert der Zähler „kit uses“.

> **Warning** Schreib-Tools ändern dein Projekt. Speichere nur die Pfade, die du geändert hast: Eine leere Liste speichert jedes ungespeicherte Asset im Projekt, einschließlich der Arbeit, die du nicht speichern wolltest. Die Agenten wissen das, und es ist gut, wenn du es auch weißt.

> **Note** Wenn UEFN geschlossen ist oder das MCP nicht erreichbar ist, wird die Map nicht erstellt und nichts erraten. Eine alte Map ist besser als eine erfundene.

## Das Explorationslabor

Um zu erfahren, was ein Tool wirklich tut, besitzt das Kit ein Labormodul (`Claude/hooks/mcp_lab.py`). Ein Agent verwendet es, um jedes beliebige MCP Tool aufzurufen; jeder Aufruf wird in `Claude/logs/explore-ledger.jsonl` geschrieben, und die Sicherheitsregeln befinden sich im Code, nicht in einer Anfrage.

- **In einem echten Projekt** schreibt das Labor nur innerhalb eines `KitTest`-Ordners, benötigt einen Schalter für Level- und Play-Session-Tools und löscht niemals.
- **In einem Laborprojekt** (einem sauberen Projekt, das du wegwerfen kannst) setzt du `LAB_AGGRESSIVE=1` und `LAB_ROOT=/<project name>` und erstellst die Datei `Claude/LAB-PROJECT.txt`. Das Labor startet nur, wenn diese Datei existiert und das geöffnete Level wirklich innerhalb dieses Projekts liegt. Dann kann es löschen, Geräte platzieren, Spiel-Sessions ausführen, Verse bearbeiten und Python ausführen. Es beendet oder startet den Editor niemals neu und berührt niemals einen Pfad außerhalb des Projekts.

Was eine Exploration herausfindet, wird einmal pro Bereich im Kit festgehalten (`mcp-tool-contracts/references/areas/`), damit niemand die Arbeit wiederholen muss. Die Mission für den Explorer steht in `mcp-tool-contracts/references/exploration-mission.md`.

## Aufrufe, die das Kit verweigert

Zwei Lesezugriffe sind als riesig bekannt: `find_assets` ohne Filter (etwa 120 MB, die Verbindung zum Editor bricht ab) und `GetLogEntries` mit `maxEntries` 0 und ohne Pattern (etwa 2,4 MB). Ein Hook (`mcp_heavy_guard.py`) verweigert diese, bevor sie den Editor erreichen, und gibt an, was stattdessen zu übergeben ist: ein `folder_path` plus ein `name`, ein `asset_type` oder `tags` oder ein `pattern`. Es kostet nichts und lässt sich nicht umstimmen; der Eigentümer kann es mit `UEFN_KIT_GUARD=0` ausschalten.

## Lange Batterien

In einem Laborprojekt kann das Kit das gesamte Toolset testen, ohne dass jemand einen Test pro Tool schreiben muss. `Claude/hooks/mcp_cover.py` liest das Ein- und Ausgabeschema jedes Tools, erkennt, welche Tools welche Art von Objekt erzeugen (ein Tool, das einen Widget-Blueprint zurückgibt, kann das Fixture erstellen, das ein anderes Tool benötigt), erstellt diese Fixtures und ruft jedes Tool in mehreren Durchgängen auf. Destruktive Tools laufen zuletzt, und auflistende Tools sind auf einen Testordner beschränkt, damit sie nicht die gesamte Engine zurückgeben können. Das Ergebnis ist `Claude/docs/mcp/COVERAGE.md`: wie viele Tools geantwortet haben, wie viele aktiv sind, aber noch ein Rezept benötigen, und welche Arten von Objekten wir noch nicht erstellen können.

Drei weitere Suiten wiederholen Dinge, um zu finden, was ein einzelner Aufruf verbirgt: `soak` wiederholt Erstellen, Bearbeiten, Kompilieren, Speichern und Löschen viele Male und warnt, wenn der Editor langsamer wird; `session` führt die Spiel-Session-Schleife mehrmals mit Zeitmessungen aus und stoppt die Session immer; `mapcheck` bestätigt, dass die gespeicherte Map noch mit dem Server übereinstimmt.

`Claude/hooks/mcp_queue.py` führt sie nacheinander aus. Starte es in einem zweiten Terminal und es wartet, ohne Tokens zu verbrauchen, bis die Exploration beendet ist, führt dann die vier Suiten aus und schreibt `QUEUE-REPORT.md`.

## Wie sicher ist ein Rezept?

Jedes Rezept in `recipes.json` hat einen von drei Zuständen in der Datei (die Konsole fügt den Build von UEFN oben hinzu, siehe unten). **Not verified** bedeutet, dass es niemand aufgerufen hat. **Tool answered** (`tool-ok`) bedeutet, dass das Tool einmal geantwortet hat, dieser genaue Aufruf aber während der Arbeit nicht wiederholt wurde. **Proven** bedeutet, dass genau diese Art von Aufruf (gleiches Tool, gleiche Argumentnamen, gleiche Ein-/Ausschalter; der Text und die Zahlen spielen keine Rolle) funktioniert hat, während jemand wirklich gearbeitet hat. Nur Aufrufe, die während der tatsächlichen Arbeit getätigt wurden, zählen (der Hook markiert sie als `work`). Aufrufe, die durch Erkundungen im Labor oder durch die langen Testreihen (batteries) getätigt wurden, zählen niemals als Nachweis.

**Proven on which UEFN?** Ein Nachweis ist nur so viel wert wie das, worauf er erbracht wurde. Die Konsole zeigt *proven on this UEFN* nur dann an, wenn ein Aufruf in der gleichen Form in dem Build funktioniert hat, der gerade geöffnet ist, und *proven on an earlier UEFN, replay here* für den Rest. Zeilen, die vor 1.124.76 geschrieben wurden, haben den UEFN-Build nicht beibehalten, daher zählt jeder Nachweis, der bis dahin erbracht wurde, als früher, einschließlich der Rezepte, die auf 43.00 nachgewiesen wurden. Die in `recipes.json` geschriebenen Status ändern sich nicht: nur die Anzahl und die Wörter. Seit 1.124.76 enthält jede Zeile des Arbeitsprotokolls den UEFN-Build (`uefn`, gelesen aus der gespeicherten Map; leer, wenn keine Map vorhanden ist), sodass der erste erfolgreiche Aufruf der exakten Form eines Rezepts im offenen Build es auf *proven on this UEFN* setzt.

Du musst nichts tun. Jeder Aufruf, den deine Agenten während der tatsächlichen Arbeit an UEFN tätigen, wird von einem kleinen Hook (`Claude/hooks/mcp_work_log.py`) in `Claude/logs/explore-ledger.jsonl` notiert, nur auf deinem Computer, und der Nachweis baut sich von selbst auf. Der Nachweis wird auch in deinem Profil gespeichert (`~/.claude/mcp-evidence.json`, nur die Namen der Argumentfelder), sodass das Löschen eines Projekts von der Festplatte ihn nicht löscht. Um zu sehen, wo du stehst, führe `python Claude/hooks/recipes_status.py --report` aus: Es liest und druckt nur, es schreibt nichts. Der Knowledge-Tab zeigt die gleiche Anzahl in der UEFN MCP tools-Karte: vier Ringe mit dem Prozentsatz der Rezepte (proven, tool answered, not verified, failed), einen Balken pro Bereich, um zu sehen, wo Nachweise fehlen, und eine kleine Linie mit den nachgewiesenen Rezepten der letzten Wochen.

![Die Editor tools-Karte: Tools nach Status, Validierung (ok, failed, not tried) und die geschlossene By area-Linie](images/shot-mcp-map.png)

![Die gleiche Karte mit geöffnetem By area: zwei Spalten, kurze Namen, der vollständige Name in einem Tooltip](images/shot-mcp-map-areas.png)

Um das, was du nachgewiesen hast, zu teilen, öffne den Knowledge-Tab (Contribute to the community ist standardmäßig aktiviert) und drücke **Contribute** neben *UEFN MCP evidence* unter *To share*. Im *UEFN MCP*-Tab listet die Box *Not in the kit yet* die Rezepte auf, die deine Arbeit nachgewiesen hat, mit ihrem Status und den gleichen **Keep private** / **Promote all**-Buttons. Du siehst das exakte JSON und schließt dann auf GitHub mit deinem eigenen Konto ab; nichts wird vom Kit gesendet. (Von einem Terminal aus erstellt `recipes_status.py --export out.json` die gleiche Datei.) Die Datei enthält nur eine Anzahl pro Rezept (wie oft es funktioniert hat, wie oft es fehlgeschlagen ist, der letzte kurze Fehler). Sie enthält keine Argumente, keine Pfade und keine Projektnamen, sodass sie deine Inseln nicht enthüllen kann. Der Maintainer führt die Anzahlen vieler Leute zusammen und markiert die Rezepte mit `--apply --write` im nächsten Release als nachgewiesen. Die nächste Testreihe überspringt Rezepte, die bereits nachgewiesen sind, und ein Rezept, das sie mit ihren eigenen Argumenten erneut abspielt und das funktioniert, wird ebenfalls nachgewiesen.

Du kannst die langen Testreihen auch komplett überspringen: Wenn genügend Leute teilen, was sie nachgewiesen haben, werden die Rezepte (auf dem UEFN, auf dem der Nachweis erbracht wurde) Release für Release nachgewiesen. Die Testreihen machen es nur schneller. Bei jedem Release kann nur ein Validierungslauf, der durch den geschützten Wrapper (`mcp_lab.py`) auf dem UEFN-Build durchgeführt wird, den das Kit in diesem Moment zuordnet, ein Rezept für alle als nachgewiesen markieren; ein Aufruf, der während der normalen Arbeit getätigt wurde, tut dies nie, daher bleibt *proven on this UEFN* bei 0, bis du die Tests mit dem GO des Planers ausführst.

## Wenn UEFN schließt oder abstürzt

`Claude/hooks/uefn_session.py` sagt dir, was UEFN tut, und kann es nur nach einem Absturz wieder starten. Es folgt einer Open-Source-Editor-Bridge-Idee; der Lizenznachweis befindet sich in den Drittanbieter-Hinweisen des Kits.

- `python Claude/hooks/uefn_session.py status` schaut nur nach, ändert aber nichts. Es liest das Editor-Log, die laufenden Programme und die beiden Ports und antwortet mit einem der folgenden Zustände: not running, starting, hub (der Startbildschirm), opening, project open, closing, another project open, open failed, crash dialog.
- `python Claude/hooks/uefn_session.py recover` startet das Projekt erneut. Es verweigert dies, es sei denn, all dies trifft zu: kein Editor läuft, der letzte Lauf endete mit einem Absturz, du hast es eingeschaltet (`auto-recover: yes` in `Claude/LAB-PROJECT.txt` oder `UEFN_AUTO_RECOVER=1`; es ist standardmäßig aus), es ist das gleiche Projekt und es wurde in den letzten 30 Minuten noch nicht zweimal versucht. `--wait 180` wartet, bis das Projekt wieder geöffnet ist (in der Praxis etwa eine Minute).
- Ein normales Schließen ist kein Absturz. Ein beendeter (killed) Editor ist ein Absturz. Das Absturzfenster von Epics Reporter neben einem gesunden Editor ist ebenfalls kein Absturz.
- **Ein laufender Editor wird niemals von einem Agenten geschlossen oder beendet.** Wenn UEFN auf dem Startbildschirm stehen bleibt, sagt dir das der Agent und du öffnest das Projekt. Um das zu vermeiden, stelle UEFN so ein, dass es beim Start das letzte Projekt öffnet: `python Claude/hooks/uefn_session.py set-load-on-startup LastProject` (nur während UEFN geschlossen ist; es behält ein Backup).

## UEFN 43.00: 807 Werkzeuge, eines nach dem anderen benannt

Bevor die erste Karte existiert (eine frische Installation), sagt die Editor-Tools-Karte genau das: Die Werkzeugliste, die mit dem Kit ausgeliefert wird, ist die 43.00-Basislinie, und die Liste deines eigenen UEFN wird beim ersten Verbinden vom Gateway gelesen.

Heute bietet der Server von UEFN 6.0.0 **109 Toolsets und 1676 Werkzeuge** (668 Lese-, 905 Schreib- und 103 Ausführungszugriffe durch den `accessMode` des Servers); bewährt auf diesem UEFN: 0. Dieser Abschnitt ist die Geschichte von 43.00.

Auf 43.00 bietet der Server **807 Werkzeuge in 24 Toolsets**. Jedes Werkzeug hat seinen eigenen Namen für Claude Code (`mcp__unreal-mcp__<Toolset>_<Tool>`) anstelle eines generischen `call_tool`; Skripte sind asynchron (`async def run()` mit `await execute_tool(...)`); Argumentnamen sind camelCase und der Filter von `FindAssets` ist verschachtelt. Die Guards des Kits, die Konsole und die Rezepte lesen sowohl die alte als auch die neue Form, und eine mitgelieferte Tabelle (`mcp-names-43.json`) verknüpft die alten Werkzeugnamen mit den neuen, sodass ein Rezept oder ein Nachweis nicht verloren geht, wenn ein Werkzeug nur umbenannt wird. UEFN ist auch der Container für andere Unreal Editor-Werkzeuge (MetaSound, Niagara, PCG, Sequencer, MetaHuman und mehr): Sie erscheinen als Toolsets desselben Servers und werden wie der Rest abgedeckt.

**Ein stilles Update wird bemerkt.** Der 43.00-Server meldet gar keine Version, daher vergleicht das Kit einen Fingerabdruck des gesamten Katalogs und findet Umbenennungen (gleiche Beschreibung oder derselbe Name mit anderer Groß-/Kleinschreibung oder Unterstrichen), neue Werkzeuge mit ihrem Erstelldatum, umformulierte Werkzeuge und entfernte Werkzeuge, selbst zwischen zwei UEFN-Releases. Ein kostengünstiger Blick auf die Werkzeugliste erfolgt höchstens alle zehn Minuten; die vollständige Karte und die Tests nur dann, wenn sich der Fingerabdruck geändert hat.

**Teste ich nach einer Umbenennung alles erneut?** Nein. Ein Werkzeug, das nur umbenannt wurde, mit derselben Beschreibung und denselben Argumentnamen, behält seinen Nachweis. Ein Rezept kehrt nur dann zum Status *to replay* zurück, wenn sich sein Werkzeug geändert hat, ein übermitteltes Argument verloren hat oder verschwunden ist. Nur neue und fehlgeschlagene Werkzeuge werden erneut versucht; das Labor führt eine Liste dessen, was bereits validiert wurde.

**Werkzeuge, die den Editor stoppen.** Ein Werkzeug, das die Verbindung geschlossen oder den Editor zum Absturz gebracht hat, landet auf einer Avoid-Liste (`mcp-avoid.json`, plus eine Liste, die die Karte auf deinem Computer lernt). Der Guard verweigert es, die sicheren Tests überspringen es, und nur du kannst es entfernen, nachdem du es in einem Wegwerf-Projekt ausprobiert hast. Werkzeuge, die darauf warten, dass du im Viewport agierst (wie das PCG-Spline-Zeichnen), stehen ebenfalls auf der Liste. `tests/test_guard_names.py` prüft offline gegen die gespeicherte Karte, ob jeder Werkzeugname in der Avoid-Liste, die Ablehnungshinweise und die Rezepte noch existieren; ein Name, der weg ist, wird aus den Guard-Dateien gelöscht oder mit einem Grund in `guard-names-allowlist.json` aufgeführt. `kit_doctor` zeigt das Ergebnis in einer Zeile an.

**Erforderliche Argumente kommen vom Server (1.124.86).** Vor einem Aufruf prüft das Kit die Argumente, die das eigene Eingabeschema des Servers als erforderlich markiert, für die aktuellen Werkzeugnamen (UEFN 6.0.0: 1676 Werkzeuge, 1427 mit erforderlichen Argumenten; `python tools/build_required_args.py <schemas.json>` baut die Tabelle neu auf). Ein fehlendes Argument wird mit einer Zeile verweigert, die sagt, was hinzuzufügen ist. Ein Werkzeug, dessen Schema dem Kit unbekannt ist, wird durchgelassen und einmal täglich in `Claude/logs/mcp-preflight-ledger.jsonl` notiert. Die Avoid-Liste enthält auch die 6.0.0-Namen: Wo das alte Werkzeug nicht mehr existiert, sind seine nächsten 6.0.0-Entsprechungen blockiert, bis du sie in einem Wegwerf-Projekt ausprobierst.

**Ein Agent pro Bereich.** Zehn Agenten besitzen jeweils einen Teil des Toolsets (Lesevorgänge des Editors, des Levels und PCG, Assets, Geräte, Scene Graph-Entitäten, Verse und Sitzungen, UI, Effekte und Audio, Profiling, Sequencer), sodass zwei von ihnen nicht gleichzeitig in den Editor schreiben. `python Claude/hooks/mcp_owner.py Toolset/Tool` sagt, wer ein Werkzeug besitzt; ein Werkzeug, das Epic morgen hinzufügt, gehört zur Hauptsitzung, bis eine Regel seinen Besitzer benennt.

**Epics eigene Skills.** Der Server listet etwa dreißig eigene Skills auf. Das Kit kopiert sie nicht: `uefn-epic-skills` sagt, wann man einen zuerst lesen muss und was das Kit hinzufügt (was zu entscheiden und zu beweisen ist).

## Bekannte Fallen von UEFN 43.00

- Eine Level-Sequenz, die über MCP erstellt wurde, wird nicht von selbst gespeichert; ein Neustart des Editors führt zum Verlust. Speichere sie oder erstelle sie neu.
- Einige Werkzeuge stoppen den Editor, wenn sie mit erfundenen Argumenten aufgerufen werden, und die Beispielargumente einer Karte sind erfunden. Rufe ein Werkzeug mit echten Argumenten auf, aus einem Lesevorgang oder an einem dafür erstellten Fixture.
- Positionen werden in LUF angezeigt, aber Werkzeuge verwenden Engine XYZ.
- Der Klassenfilter des Projekts verweigert einige Klassen (zum Beispiel einen einfachen Static Mesh Actor); verwende einen einfachen Actor mit einer Komponente.
- Ein Preset oder Builder, der ein Asset außerhalb des Projekts liest, wird vom Labor-Guard verweigert: Kopiere das Asset zuerst in das Labor.
- Experimentelle Funktionen (die Gesundheits- und Schadens-Pipeline, die Modell-NPCs, `timer`, `playable`, Gaussian Splat) erzeugen eine Insel, die nicht veröffentlicht werden kann.

## Bekannte Fallen von UEFN 42.20

Diese sind auch in den Skills vermerkt, damit die Agents sie vermeiden.

- **Static Mesh-Reader, die den Editor zum Absturz bringen:** `get_lod_count`, `get_number_verts`, `get_num_triangles`, `get_num_sections` und `agg_geom.export_text()`. Rufe sie nicht auf.
- **Dynamisches Eingabeschema:** `GetDynamicInputSchema` hat den Editor einmal bei einer Eingabe zum Absturz gebracht, die nicht dynamisch war. Verwende es nur bei einer verifizierten dynamischen Eingabe.
- **UI-Komponenten:** `AddUIComponent` akzeptiert nur die Klassen, die das Projekt erlaubt; jede andere Klasse antwortet mit "is not permitted in this project".
- **"Overwrite Existing Object":** Das Erstellen eines Assets mit einem Namen, der bereits existiert, öffnet ein Fenster, das auf einen Klick wartet und das MCP blockiert. Wähle einen neuen Namen oder prüfe zuerst, ob er nicht existiert.
- **Tools, die als `[experimental]` markiert sind:** Frage den Besitzer, bevor du sie benutzt; die Map zeigt sie als "ask the owner first" an.
- **Editor im Hintergrund:** Manche Aufrufe warten, bis das UEFN-Fenster im Vordergrund ist. Wenn ein Aufruf hängt, melde dies, anstatt ihn in einer Schleife zu wiederholen.
- **Revision Control getrennt:** `StartSession` schlägt mit "Validation failed" fehl und das MCP kann hängen bleiben. Verbinde es zuerst wieder.
- **Ein Aufruf, der etwas ändert und eine Zeitüberschreitung (Timeout) hat:** Er könnte funktioniert haben. Der Agent liest den Editor-Status vor jeder Wiederholung, damit er kein zweites Device, Entity, File oder Session erstellt.
- **`save_assets` ohne Liste von Assets** würde jedes nicht gespeicherte Asset des Projekts speichern. Der Schutz des Kits verweigert dies; der Agent nennt die Assets, die er geändert hat.
- **Mesh-Zahlen ohne den Absturz:** Lies das asset-registry-Tag `Triangles`, `static_materials`, die Bounding Box oder die Nanite-Einstellungen anstelle der abstürzenden Reader.
- **Weitere Aufrufe, die den Editor zum Absturz bringen:** der Konsolenbefehl `EDIT COPY` ohne World-Kontext und das Öffnen eines Asset-Editors über Python.
- **Aufrufe, die ein Panel benötigen:** Ein Aufruf wie `SelectAssets` kann eine Zeitüberschreitung haben, wenn das benötigte Panel (der Content Browser) nicht geöffnet oder nicht bereit ist. Andere Tools machen die Einstellung 'Use Less CPU when in Background' dafür verantwortlich; in unserem Test antwortete der Aufruf in 1,4 s bei einer darüberliegenden App, also prüfe zuerst das Panel.
- **Rotationen:** Übergib einen Rotator anhand des Namens (roll, pitch, yaw), niemals anhand der Position; die Reihenfolge (roll, pitch, yaw) dreht einen Actor in die falsche Richtung.
- **UEFN 42.40 stellt zwei neue Fragen**, die den Editor blockieren, bis du antwortest: eine Vertrauensabfrage beim Öffnen eines Projekts und ein Hinweis zur Aktivierung von Python Editor Scripting.

## Discovery und die Testbatterie (R17)

Das Kit bildet die Tools nicht nur ab, es probiert sie auch aus. Die erste vollständige Map des Live-Servers enthielt **807 Tools in 24 Toolsets**, und eine zweite Map fand später dieselben 807 Tools, also musste an diesem Tag nichts repariert werden.

- **Schreibgeschützte Batterie.** Alle 358 schreibgeschützten Tools wurden einmal mit leeren Argumenten aufgerufen: 69 antworteten, 253 fragten nach Argumenten, 10 schlugen ohne eine offene Sequence oder Session fehl, 20 wurden absichtlich übersprungen und 6 waren nicht in der Live-Liste. Der Check, der die Standard-30-Aufrufe des Kits ausführt, ergab das gleiche Ergebnis davor und danach (21 von 30 erfolgreich).
- **Skripte sparen beim Lesen.** Dieselbe Arbeit, die als 5 Skripte anstelle von 52 direkten Aufrufen ausgeführt wurde, lieferte 9.658 Zeichen anstelle von 185.086 (-94,8%).
- **Rezepte reparieren sich selbst.** Wenn ein Tool einen Argumentnamen ändert, bildet das Reparatur-Tool das alte Rezept auf den neuen Namen ab, stellt einen Live-Check in die Warteschlange und markiert ein Rezept, das nicht gespeichert werden kann, als nicht funktionierend, sodass es nie wieder gesendet wird. Bei echten Rezepten ist dies noch nicht gelaufen: nicht gemessen.
- **Noch nicht getestet.** Die 411 Schreib-Tools (sie benötigen ein Scratch-Level und Test-Assets) und die 253 Tools, die echte Argumente benötigen. Die 38 gefährlichen Tools bleiben unberührt. Die Liste mit dem Grund für jedes findet sich in `docs/R17-REPORT.md` und `docs/MCP-OPEN-TESTS.md`.

## Das Gateway-Formular (MCP-1A)

Einige UEFN-Builds zeigen nur vier Tools (`call_tool`, `describe_tools`, `describe_toolsets`, `list_toolsets`) und behalten die echten Tools in Toolsets: gemessen wurden 109 Toolsets und 1676 Tools. Die Map liest sie mit `list_toolsets` und `describe_toolsets` (Plural, eine Liste von Namen, 12 pro Anfrage) und speichert jedes Tool separat mit seinem Toolset-Namen und Tool-Namen, da `call_tool` `toolset_name` und `tool_name` getrennt entgegennimmt und für einen Namen, der durch sein Toolset vorangestellt ist, mit "not found" antwortet. Es werden nur Lesezugriffe getätigt.

Lesen, Schreiben und Ausführen kommen vom `accessMode` des Servers; der Name des Tools wird nur verwendet, wenn der Server keinen angibt. Wenn der Name und der Server nicht übereinstimmen, zählt das Tool als Schreibzugriff und das Kit ruft es nie auf. `python Claude/hooks/mcp_map.py --contrasts` listet diese Tools (Toolset, Tool, was der Name sagt, was der Server sagt) in `Claude/logs/mcp-access-contrasts.md` auf. Die Editor-Tools-Karte zeigt Lesen, Schreiben und Ausführen getrennt an.

## Rezepte und das Gateway (MCP-1B)

`python Claude/hooks/recipes_map.py --report` prüft jedes Rezept gegen die gespeicherte Map, ohne etwas auszuführen: Ist das Tool vorhanden (Toolset-Name plus Tool-Name), welchen `accessMode` deklariert der Server dafür, und sind die Argumentnamen, die das Rezept sendet, noch die des Tools (die Schemas stammen von `describe_tools`, nur für die Tools, die die Rezepte verwenden)? Ein Rezept, dessen Tool nur den Toolset-Namen geändert hat, wird *umbenannt*; eines, dessen Argumente sich geändert haben, dessen Tool verschwunden ist oder dessen Übereinstimmung nicht eindeutig ist, wird in `Claude/logs/recipes-to-replay.md` aufgelistet und zählt auf der Editor-Tools-Seite als "to replay". `--apply` kopiert zuerst die Rezepte und das Register der bewährten Aufrufe in `Claude/logs/recipes-backup-<time>/` und gibt dann den umbenannten Rezepten ihren neuen Namen. Es bearbeitet niemals das Register und markiert niemals ein Rezept als bewährt: Nur ein erfolgreicher Aufruf bei der echten Arbeit tut das. Wenn irgendein Schema nicht gelesen werden konnte, wird nichts geschrieben.
