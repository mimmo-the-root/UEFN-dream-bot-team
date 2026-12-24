<!-- i18n: lang=de source=docs/manual/the-console.md reviewed=no srcsha=c14787c90493 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# The console

Eine lokale Webseite, die anzeigt, was dein Team tut, was das Kit gelernt hat und was sich geändert hat.

Die Konsole läuft auf deinem eigenen Computer. Sie startet von selbst, wenn du eine Session in einem Projekt öffnest, unter `http://127.0.0.1:8765/`. Nichts darin wird irgendwohin gesendet. Das Menü oben enthält Console, Stats, Roadmap, Flow, Knowledge, What's new, Score and Models sowie Problems und Settings. Ein Fab Produkt hat zudem Checklist.

> **Tipp** Öffne sie über diese Webadresse, nicht als Datei von deiner Festplatte, und lade die Seite nach einem Kit-Update neu.

## Console

Die Live-Ansicht, gezeichnet wie ein kleines Sonnensystem. Der Chief of Staff, also deine Haupt-Claude-Session, ist die Sonne. Sechs **Planeten** umkreisen sie, einer pro Gruppe: BUILD (Coder), CONTROL (Intent-Reviewer), RELEASE (Release-Gate), MEMORY (der Obsidian Vault), UEFN MCP (der MCP-Server) und UEFN AREAS (die zehn Agents, von denen jeder einen Bereich der Tools des Editors besitzt, siehe [Your team](ch:your-team)). Die anderen Agents sind die **Monde** ihres Planeten: Sie drehen sich in die entgegengesetzte Richtung und langsamer um ihn. Ein Agent leuchtet auf, während er arbeitet, und ein Impuls wandert bei einer Übergabe von einem zum anderen. Du bist die kleine rote Karte in der Nähe der Sonne. Der MCP-Server pulsiert bei jedem Aufruf an den Editor, egal ob er von einer Session oder einem Skript kommt, das durch den Lab-Wrapper geht (der Impuls trägt den Namen des Aufrufers: der Chief of Staff, `cod` oder ein Area-Agent), und die Linien zwischen dem arbeitenden Agent, seinem Planeten und der Sonne bewegen sich, während er arbeitet. Ein Agent, der auf dich wartet, hat ein gelbes Badge.

- **Session running for** und **tokens this session** in einer kompakten Zeile oben, damit das gesamte System ohne Scrollen sichtbar bleibt. Die Token-Anzahl ist eine Näherung, summiert aus dem Session-Transkript; ihre Details (in, out, cache) stehen neben der Gesamtsumme. Wenn ein Modell-Anbieter keine Cache-Zahlen sendet, steht bei den Cache-Details "not reported by this provider" anstatt einer irreführenden Null.
- **Summary line** (1.114): eine Zeile unter dem Menü gibt an, wo die Arbeit steht (erledigte Aufgaben, woran Claude arbeitet, was fertig ist und auf deinen Playtest wartet, offene Bugs) und, wenn nur du weitermachen kannst, den bernsteinfarbenen Satz "Your turn: play one round and tell Claude what you saw". Er wird aus der Roadmap und der Bugliste des Projekts gelesen, niemals getippt.
- **Look and screen size.** Das Standard-Aussehen ist tiefes Indigo mit einem violetten Akzent; die Aura-Würfel bieten immer noch die anderen fünf Farben an. Jede Seite passt auf ein Telefon (390px) und ein Tablet (820px): der Header bricht um, die Tab-Leiste scrollt in sich selbst und Tabellen scrollen in ihrem eigenen Bereich.
- **The kit's numbers** (1.114): in der Karte neben den Token finden sich Badges für **AI agents**, **skills**, **genre lessons** und **recipes proven on an earlier UEFN**, mit dem Status der Agents (idle, working, broken, waiting) darunter. Unter den Karten zeigt ein Streifen aus Badges die **UEFN MCP tools mapped** und die öffentlichen Badges des Kits (licence, release, downloads, stars, UEFN, Verse, Claude Code, Fortnite maps). Die Zahlen werden aus dem Kit gelesen, nicht von Hand getippt: falls der Streifen fehlt, lade die Seite neu, nachdem der Konsolen-Server neu gestartet wurde. Ein Badge mit einem Gehirn-Symbol zeigt das [second brain](ch:the-second-brain): `off` in Grau oder die Anzahl der Wiki-Seiten in Bernstein, zusammen mit der Anzahl der Rohdaten, die noch auf ihre Verarbeitung warten.
- Die **fünfstufige Schiene** folgt der aktuellen Aufgabe von intent-gate bis planner-docs.
- Das **activity log** auf der rechten Seite listet auf, was jeder Agent begonnen und beendet hat.
- Ein farbiger Bogen um das gesamte System, einer pro Gruppe, so lang wie die Token, die diese Gruppe verwendet hat (letzte 30 Tage). Die Zahlen auf den Bögen sind diese Token.
- Ein kleines Licht an jeder Karte: grau im Ruhezustand, grün während der Arbeit, gelb während des Wartens auf einen Helfer, rot, wenn es verdächtig lange gelaufen ist.

Unter den Karten öffnet **Tokens per agent (last 30 days)** eine Tabelle, die für jeden Agent anzeigt, wie oft er lief und wie viele Token er verbrauchte (input, output, cache read, cache write, total) und auf welchem Modell. Sie wird aus den Transkripten gelesen, die Claude Code für jeden Helfer führt, daher zeigt sie nur an, was auf diesem Computer existiert: Wenn nichts gefunden wird, steht dort "not available" anstatt Null. Sie zählt Token, nicht Geld, da sich Preise ändern, und lässt deine Haupt-Session aus, die das obere Feld bereits zeigt. Das erste Öffnen kann einige Sekunden dauern, während ältere Durchläufe eingelesen werden.

Unter der Karte befindet sich eine Reihe von sechs runden Schaltern. Jeder zeigt oder verbirgt eine Sache, und die Wahl wird in diesem Browser gespeichert:

- **Token**: die farbigen Bögen um das System.
- **Queue**: ein rotes `⏳ n` Label bei einer Gruppe, wenn einige ihrer Agents auf einen Helfer warten.
- **Chain**: Nummern 1, 2, 3 auf den Linien der Agents, die arbeiten, in der Reihenfolge ihres Starts.
- **Detail**: klicke auf eine beliebige Karte, um zu sehen, was sie tut, wie oft sie in dieser Session lief und ihre Token, in einer Karte unter der Karte.
- **Pins**: drücke Pin in dieser Karte, und der Agent bleibt in einer Reihe kleiner Karten unter der Karte.
- **Needs you**: eine rote Linie unter der Karte, wenn ein Agent auf deine Zustimmung wartet.

Die lange Erklärung jeder Animation ist unter **How to read this page** eingeklappt.

**Why it is there.** Um eine Frage zu beantworten, ohne ein Log zu lesen: Arbeitet mein Team, woran, und steckt etwas fest? Der Ring zeigt, wer beschäftigt ist, die Schiene zeigt, wie weit die Aufgabe gekommen ist, und das rote Licht warnt vor einem Agent, der verdächtig lange läuft.

![The Console page while a task runs (demo data)](images/shot-console.png)

Das **Your turn** Feld listet die Schritte auf, die nur du erledigen kannst.

- **Queue depth** (1.124.60): die Cod und OpenCode Karten zeigen jeweils, wie viele Befehle warten, wie viele laufen, wie viele startbereit sind und wie viele heute beendet wurden. Wenn Befehle warten und nichts läuft, zeigt die Karte auch seit wann, sodass ein festsitzender Queue auf einen Blick erkennbar ist.
- **Backlog in the summary line** (1.124.60): wenn die Zusammenfassung den gesamten Plan zählt, werden bereits erledigte Aufgaben, die im Backlog liegen, als `+N in Backlog` gezählt, anstatt aus der Summe zu verschwinden.

## Stats

Echte Zahlen aus Epics öffentlichen Daten zu deiner Insel: Plays, Unique Players, gespielte Minuten, Minuten pro Spieler, Favoriten, Empfehlungen, Peak Players sowie Day-1- und Day-7-Retention über die letzten 7 Tage. Jede Kachel hat einen kleinen Chip mit der Veränderung gegenüber dem Vortag (`+26.3%`, grün für Anstieg, rot für Rückgang). Klicke auf eine Kachel, um ihr Diagramm zu sehen: ein dicker Verlaufsbalken pro Tag, der beste Tag ist heller markiert. Ein Tag ohne Daten von Epic ist ein Punkt, niemals ein erfundener Balken.

Epic zeigt Zahlen normalerweise erst, nachdem die Map veröffentlicht wurde und Besucher hatte; daher zeigt eine neue Map eine Nachricht statt leerer Kacheln. Die Seite benötigt den in dem Projekt gespeicherten Insel-Code.

**Warum das hier ist.** Epics Zahlen sagen dir, ob Leute kommen, bleiben und wiederkommen. Day-1- und Day-7-Retention sind die wichtigsten Kennzahlen: Sie zeigen, ob die ersten Minuten funktionieren und ob es sich lohnt, zur Map zurückzukehren. Der Analytics-Coach arbeitet mit denselben Zahlen, wenn er Änderungen vorschlägt.

![Die Stats-Seite (Demodaten)](images/shot-stats.png)

## Roadmap

Die projekteigenen Dokumente, die aus `Claude/docs/` gelesen werden: die Spielidee, Spezifikationen und Plan, die Roadmap, Fehler, Status und Release-Bereitschaft. Es handelt sich um eine schreibgeschützte Ansicht dessen, was die Agents aktuell halten. Der vollständige Pfad eines Spiels befindet sich im Kapitel *From an idea to a playable game*.

**Was du siehst**

- Drei Fortschrittsbalken oben: **Roadmap progress**, **Bug fixing progress** und **Release status**.
- **Next action** (1.114): die Karte hat eine feste Reihenfolge: **Found** (wo wir sind), **Advice** (was Claude tut), **Then** und zuletzt, in einem bernsteinfarbenen Kasten, die **Question for you**. Sie hat einen **Copy text**-Button: Nichts läuft von allein, du fügst den Text in Claude Code ein und jede Änderung wartet weiterhin auf deine Freigabe. Eine Aufgabe, die fertiggestellt ist und nur noch auf deinen Playtest wartet, wird als "Your turn" angezeigt, niemals als "Claude is building". Der Projektname wird daneben und in der Verbindungslinie angezeigt (bei einem UEFN-Projekt der Name des Ordners über `Content`).
- **The loop bar** (1.117): unter den Schritten Release to Play and confirm zeigt ein Balken die Aufgaben des laufenden Releases an (zum Beispiel `P1-R1: 6/11 tasks`). Diese Schritte wiederholen sich bei jedem Release, daher haben sie ihre eigene Farbe. Wenn du das Release in *Play and confirm* bestätigst, bewegt sich der Balken zum nächsten Release der Release-Spalte von `ROADMAP.md`; *Later* ist das Backlog und wird nicht mitgezählt. Derselbe Schritt zeigt einen Zähler für erledigte Aufgaben.
- **Running means In progress** (1.124.117): sobald ein Worker ein Paket übernimmt, zeigt jede Aufgabe, die es abdeckt, **In progress** an; wenn das Paket zurückgegeben wird, erhält jede Aufgabe ihren früheren Status zurück.
- **A switch per task, a whole release or section, and Fix all** (1.124.116): jedes Release sowie die Abschnitte Tasks, Bugs, Audit und Performance haben **Put in pipeline** und **Take out**. Sie funktionieren wie der Schalter, einmal pro Aufgabe, nach einer Liste dessen, was in die Warteschlange eingereiht und was übersprungen wird (erledigt, wartet auf dich, bereits eingereiht, läuft). **Fix all** verschiebt die Aufgaben, die es aktiviert, ebenfalls in das aktive Release in `ROADMAP.md` (das niedrigste Release mit einer Aufgabe in Bearbeitung) und behält eine Kopie der Datei in `Claude/backup`. Jede offene Aufgabenzeile hat einen Schalter, *in the pipeline* oder *off*. On fragt zuerst und reiht dann nur diese Aufgabe ein: ihr wartendes Paket wird zurück in die Warteschlange verschoben, oder ein Befehl wird aus einem fixen Text erstellt. Off nimmt eine Aufgabe nur heraus, solange sie nicht gestartet wurde: das Paket geht zurück zum Warten und die Planer-Routinen lassen es dort, oder ein vom Schalter erstellter Befehl wird in `Claude/relay/withdrawn` geparkt. Eine laufende Aufgabe oder eine, die in einem Befehl mit anderen Aufgaben geteilt wird, hat den Schalter mit dem entsprechenden Grund auf fest eingestellt. Das Banner und die Statusspalte zeigen **Scheduled**, **In progress**, dann **Done**. Der Audit-Tab zeigt für jedes Ergebnis die Aufgabe und das Release an, das es trägt (die Source-Spalte von `ROADMAP.md`: `AUDIT #4`). Wenn keine Claude Code-Sitzung das Postfach abfragt, sagt das Banner **Nobody is listening**; seit 1.121.6 startet eine neue Sitzung `/relay` von selbst (schalte es mit einer leeren Datei `Claude/relay/NO-AUTOSTART` aus).
- **The Pipeline column** (1.124.119): in den Tabellen der Aufgaben befindet sich der Schalter in einer eigenen Spalte direkt nach der ID. Das Wort daneben ist der tatsächliche Zustand: **running** (ein Worker bearbeitet die Aufgabe gerade), **blocked**, **no worker** (das Paket ist beansprucht, aber kein Worker ist damit aktiv), **shared command**, **in pipeline** (in der Warteschlange) oder **off**.
- **The Roadmap tab** (1.122): die laufenden oder eingereihten Releases befinden sich in einem Raster von maximal vier pro Zeile, die fertigen sind jeweils eine dünne Linie darunter: keine horizontale Bildlaufleiste. Jede Arbeitseinheit ist eine Aufgabe mit einer *Art* (feature, bug, audit, perf) und einer *Quelle* (`B-033`, `AUDIT #7`, `PERF #2`).
- **Audit and Performance tabs** (1.117): in der zweiten Tab-Reihe (Roadmap, Tasks, Bugs, Audit, Performance, Documents) zeigt *Audit* das letzte Audit (Fehler nach Schweregrad, was verifiziert wurde und was nicht) und *Performance* zeigt `PERFORMANCE.md` (Metriken gegenüber dem Budget, Speicher in MB, die schlechtesten Bereiche). Die zweite Reihe hat das gleiche Aussehen wie das obere Menü.
- **The workflow as arrows** (1.114): Idea, Spec, Genre, Plan, Release, Environment, Build, Your turn, Learn, Audit, Delivery, Play and confirm. Der Pfeil des laufenden Schritts leuchtet und pulsiert; ein abgeschlossener Schritt wird vollständig grün; die noch nicht gestarteten sind grau. Wenn ein Schritt endet, öffnet die Seite den nächsten von selbst, sodass du während Claude Code arbeitet nicht klicken musst: Build zeigt jede Aufgabenzeile aufleuchtend, wenn sie sich ändert, Environment jede Kulissenzeile. Eine Aufgabe, die durch etwas blockiert ist, das nur du tun kannst, färbt den Build-Pfeil rot und der Ablauf stoppt dort, bis du handelst. Roadmap, Tasks, Bugs, Audit, Performance und Documents sind die kleinen Tabs darunter. Jeder Schritt zeigt seine Seite bereits an, bevor Daten vorhanden sind (ausgegraut, mit dem Befehl, der sie füllt), damit du sehen kannst, was kommt.
- **Your turn and Play and confirm** (1.115): zwei Schritte, in denen nur du handelst. Der Schritt "Your turn" listet auf, worauf der Build wartet (ein Gerätefeld, das die Tools nicht füllen können, eine Auswahl), jeweils mit einem **Done**-Button; der Agent wartet und macht von selbst weiter, wenn alle erledigt sind. Der letzte Schritt listet die wichtigsten Dinge auf, die der Spieler tut (aus der Spielschleife); du spielst und drückst nur dann **Gameplay works: confirm**, wenn du gesehen hast, dass es funktioniert. Was der Agent während des Builds selbst überprüft hat, wird im Build-Panel angezeigt und nicht noch einmal von dir abgefragt.
- **Ideas** (Idea-Schritt): ein Tab pro Idee, bis zu 5, jeweils mit Punktzahl, Urteil, Schwachstellen und Punktverlauf sowie einem **Compare**-Tab. Mit `/spec --improve N` überarbeitest du eine Idee, um ihre Punktzahl zu erhöhen; `/spec --new-idea` fügt eine weitere hinzu. Wenn du eigenes Material hast (Notizen, eine halb geschriebene Spezifikation), gib es an `/spec`: es ist der Ausgangspunkt; ohne etwas schlägt Claude Code drei Ideen vor und arbeitet mit dir zusammen.
- **A new map** zeigt absichtlich etwas anderes: die drei oberen Karten werden zur Reise (0 von 8 Schritten), Fehler 0 und das Release nicht gestartet, und die Next-Action-Karte bietet nur zwei Einstiege: dein eigenes Spiel (`/spec`) oder die Demo (`/demo`, `/demo --auto`), jeweils mit einem Kopier-Button.
- **The demo clock** ist ein Kasten neben der Next Action, der sichtbar ist, es sei denn, du drückst **Hide next action and demo**: Stunden, Minuten und Sekunden in Kacheln, bei 00:00:00 bis eine Demo startet. Während sie läuft, zeigt sie die laufende Phase; wenn sie beendet ist, steht dort "Last demo finished in ..." mit dem Datum, sodass ein alter Durchlauf niemals mit einem aktuellen verwechselt wird.
- **The same header on every page**: der Inselstreifen (mit einer Notiz, solange die Karte nicht veröffentlicht ist), dann das Detail der Seite. Die Sitzungs-, Token- und Projektkarten bleiben nur auf der Console-Seite, damit die anderen Seiten ihren Platz für Daten behalten. Unter dem Streifen zeigt eine Zeile die Befehle, die auf dieser Seite nützlich sind, und die Fußzeile jeder Seite verlinkt auf **All commands**, die Liste jedes Befehls des Kits (`/commands`-Kapitel, geschrieben aus den Befehlsdateien, daher ist es immer die echte).
- **Pilot demo** (die Demo-Box über den Schritten): **Copy text** neben `/demo` (mit dir) und `/demo --auto` (von selbst). Sie führen das vollständige Chicken Roundup-Beispiel in ein Testprojekt aus; der **Demo timer** zeigt die Gesamtzeit oben und kleiner darunter die laufende Phase mit ihrer eigenen Zeit; er stoppt, wenn alles bereit ist.
- **Files parked for cleaning** (What's new und Models-Seiten): das Kit löscht niemals deine Dateien; ersetzte oder alte warten im `_to_delete`-Ordner des Projekts. **Open the folder to inspect** zeigt ihn im Dateimanager; **Delete everything** oder **Delete this one** (ein geparkter Ordner nach dem anderen, mit einem zweiten Klick zur Bestätigung) bereinigt ihn, wenn du dich entscheidest. Alte Projekte werden automatisch bei `/kit-update` migriert: der alte Demo-Kopierordner wird dorthin verschoben.
- **Roadmap, open tasks by release**: was noch zu tun ist, gruppiert nach dem Release, zu dem es gehört.
- **Open bugs, sorted by severity**: die schlimmsten zuerst, mit Status.
- **Recent status**: die Prioritäten und die Aktionen, die auf dich warten, übernommen aus `STATUS.md`.
- **Documentation**: eine Karte pro Dokument (`GAME-SPEC`, `CONSTITUTION`, `PLAN`, `STATUS`, `ROADMAP`, `SPEC`, `BUGS`, `RETENTION-NOTES`, `RELEASE-READINESS`; die ersten drei tragen ein NEW-Badge). Klicke auf eines, um es zu lesen, gerendert oder als roher Text. Ein Dokument, das noch nicht existiert, sagt "not created yet", anstatt das Öffnen nicht zu schaffen.
- **Live, who is working now**: die Agents, die in diesem Moment aktiv sind.

Die Seite folgt den Dateien: wenn ein Agent ein Dokument speichert, zeichnet sich die Seite innerhalb von etwa fünf Sekunden neu, sodass du den Tab offen lassen kannst.

**Why it is there.** Damit du sehen kannst, wo das Projekt steht, ohne Dateien zu öffnen, und überprüfen kannst, was die Agents geschrieben haben. `planner-docs` ist das einzige, das die Roadmap und den Status bearbeitet; du liest und genehmigst, was nach deiner Entscheidung fragt.

![The Roadmap page, Roadmap tab (demo data)](images/shot-docs-road.png)

![The Roadmap page, Idea tab](images/shot-docs-idea.png)

## Flow

Eine Live-Karte der Funktionsweise des Kits, in sechs Spalten: Actors, Control, Hooks and guards, Orchestration, Router and skills sowie MCP, UEFN and kit.

**Was du siehst**

- Zahlen oben: aktive Tracks, Relay, Roadmap, Agents und erledigte Aufgaben.
- Eine Timeline (15 Min, 1 Std, 6 Std, 24 Std, **Live**), um die Vergangenheit abzuspielen.
- Rechts: Parallel Tracks, Flows (wähle einen aus und sein Pfad leuchtet auf) und Steps.
- Tabs darunter listen Agents, Skills, Hooks, MCP, Providers, Commands und das Second Brain auf.

**Warum es hier ist.** Um zu sehen, wo eine Aufgabe ist, was sie tut und warum sie wartet.

![The Flow page (demo data)](images/shot-flow.png)

**Was gerade läuft.** Jedes Paket, das ein Worker hält, hat eine eigene Zeile: wer es hat, die Aufgabe, den Sub-Agent (ab dem Moment des Starts), das Modell und ob es arbeitet, auf das Modell wartet, pausiert ist, weil die kostenlosen Modelle beschäftigt sind, blockiert oder gestoppt ist, mit dem jeweiligen Grund. Ein rotes Dreieck auf einer Box zeigt, was dort fehlgeschlagen ist: ein feststeckender Pipeline-Guardian, ein fehlgeschlagener Step, eine gesperrte Roadmap oder ein abgelaufener Lease. Ein Worker, der nur wartet, lässt die Karte nicht aufleuchten.

## Knowledge

**Knowledge** zeigt, was das Kit gelernt hat und was auf dich wartet. Oben vier Karten (was auf dich wartet, Lessons, Rezepte, die Projekte, von denen das Kit lernt), jede mit einem Ring, und ein **LEARN**-Block mit einem Button: *Learn from this map* oder *Learn from this product*. Darunter die Tabs:

- **To approve**: Lessons aus deiner Arbeit, Lesson-Packs und Rezepte, die aus der Community zurückkamen, und die Lessons eines Fab Produkts. Eine Liste, fünf pro Seite, mit *Approve all*. Was du genehmigst, verlässt die Liste.
- **To share**: Alles, was deinen Computer verlassen kann (Lessons, Rezepte, der UEFN MCP Nachweis) in einer Liste, mit Status (collected, ready, shared, private) und einem **Keep private** Button. Auf dem Computer des Maintainers gehen fertige Elemente mit dem nächsten Release raus; der Community-Tab hat einen *View* Schalter (Maintainer / Contributor), um zu sehen, was ein Nutzer sieht.
- **Lessons**, **Recipes**, **Skills**: Alles, was das Kit weiß, mit Filtern und einer Suche.
- **Maps & products**: Jedes Projekt, von dem das Kit lernt, mit einem Balken für den Lernfortschritt.
- **This map** (oder **This product** in einem Fab Produkt): das Genre und der Typ, die Schritte des Lernens, der Blueprint und die Rezepte des Projekts, in dem du dich befindest.
- **Editor tools** (vor 43.00: UEFN MCP): das gesamte Toolset in denselben fünf Zuständen, für Tools und für Rezepte: **proven on this UEFN** (der exakte Aufruf funktionierte während der echten Arbeit, auf dem UEFN Build, der jetzt offen ist), **proven on an earlier UEFN, replay here** (es funktionierte früher, auf 43.00 oder davor, oder der Build wurde nicht aufgezeichnet (Zeilen vor 1.124.76): nicht bewiesen hier, bis ein Aufruf derselben Form auf diesem Build funktioniert), **answered** (das Tool hat einmal geantwortet), **not tried** und **to replay** (ein Aufruf, der fehlgeschlagen ist, oder ein Tool, das Epic geändert, umbenannt oder entfernt hat). Die *By area* Zeile ist standardmäßig geschlossen (sie sagt, wie viele Bereiche es gibt, wie viele ein bewiesenes Tool haben und die drei größten); öffne sie für einen Balken mit denselben vier Farben pro Bereich, in zwei Spalten. Die Seite merkt sich, ob du sie offen gelassen hast, und ein langer Bereichsname wird mit einem Tooltip abgekürzt, der den vollständigen Namen zeigt. Daneben zeigt *Autodiscovery*, was von selbst gefunden wurde (neue, umbenannte, umformulierte, entfernte Tools; Daten der ersten Sichtung; Skills von Epic) und eine kompakte *Not in the kit yet* Liste. Unter der Rezept-Zeile sagt *Checked against the editor tools*, wie viele Rezepte unverändert sind, umbenannt wurden (neuer Name), geänderte Argumente haben, deren Tool weg ist oder die mehrdeutig sind, und wie viele ein Tool verwenden, das der Server als write oder execute markiert. Die *Validation* Zeile zählt jedes Tool als **ok** (es hat geantwortet), **failed** (ein Aufruf, der einen Fehler ergab, in Rot, nur wenn es einen gibt) oder **not tried** (niemand hat es bisher aufgerufen, in Grau): ein Tool, das nie aufgerufen wurde, wird nie als failed gezählt. Die Zahlen folgen dem Lab: jeder beantwortete Aufruf in seinem Ledger verschiebt ein Tool zu *answered*. Es füllt sich von selbst, siehe [The MCP engine](ch:mcp-engine).
- **Community**: der Schalter zum Teilen, behandelt in [Community](ch:community).

In einem Fab Produkt hat die Konsole auch einen **Checklist** Tab (siehe [A Fab product project](ch:fab-product-project)).

Die Tabs tragen kleine Zähler mit echten Zahlen, die bei Null ausgeblendet werden: **Knowledge** zeigt die Lessons oder Pack-Updates, die auf dein Ja warten (plus ein zu bestätigendes Genre), **Roadmap** zeigt die Aufgaben, die auf dich warten (dein Playtest oder deine Entscheidung). Der aktuelle Tab ist eine gefüllte Pille mit einem weichen Farbverlauf. Mehr in [Skills and lessons](ch:skills-and-lessons).

**Warum es hier ist.** Das Kit lernt von deinen Maps und du entscheidest, was es behält. Auf dieser Seite genehmigst oder lehnst du eine Lesson ab, siehst, wie viel vom UEFN Toolset das Kit wirklich nutzt, und entscheidest, ob du etwas mit der Community teilst.

![The Knowledge page (demo data)](images/shot-skills.png)

## What's new

Das letzte Release in einfachen Worten, die Skills, die sich verbessert haben, die Top-Contributor, der Dank und ein Link, um ein Issue auf GitHub einzureichen. Direkt unter den Zahlen bittet dich eine kleine Karte, dem Repo einen Stern zu geben und für Updates auf X zu folgen. Sie zeigt auch deinen eigenen Anteil: ob das Teilen aktiviert ist, wie viele Lessons du geteilt hast und ob deine Map veröffentlicht ist.

**Warum es hier ist.** Nach einem Update, um zu wissen, was sich geändert hat und ob es dich betrifft, und um den Anteil der Community daran zu sehen.

![The What's new page (demo data)](images/shot-news.png)

## Models

Freies Routing ein oder aus, wie Cod funktioniert (Free, Paid (plan), Mixed (plan then free), Safe), deine Provider-Keys mit **Test keys**, der Keeper, die in den letzten 72 Stunden verwendeten Modelle und die letzten Fehler. Es erfordert einen laufenden Free-Router: siehe [Free models and 24/7](ch:free-models).

**Warum es hier ist.** Damit du wählen kannst, was eine Sitzung kostet, und sehen kannst, welche kostenlosen Modelle wirklich antworten.

![The Models page (demo data)](images/shot-models.png)

## Score

Wie weit das Projekt im Vergleich zum eigenen Plan ist, Release für Release. Ein Diagramm zeigt den Plan, was gebaut und was belegt ist, mit einer Prognose zum aktuellen Tempo. Darunter hat jedes Kriterium eine Ampel (rot: jetzt handeln, gelb: beobachten, grün: in Ordnung) und eine Zahl, die angibt, wo zuerst gearbeitet werden muss. Die primären Kriterien sind die Qualitätskriterien des Wettbewerbs oder Genres (70 Punkte); die zusätzlichen sind unsere (Machbarkeit, Umfang, Spielerbindung, Veröffentlichungsreife, Dokumentation; 30 Punkte); eine Bonus-Spur wird angezeigt, aber nicht gezählt.

Nichts wird von Hand eingegeben. Die Seite liest ROADMAP, BUGS und das Urteil zur Veröffentlichungsreife des Projekts; das Abschließen einer Aufgabe oder eines Fehlers in den Dokumenten ändert die Punktzahl also von selbst. Aufgaben, die die Seite keinem Kriterium zuordnen kann, werden aufgelistet, und das Team klassifiziert sie. Neue Kriterien werden auf der Wissensseite vorgeschlagen und benötigen deine Zustimmung.

**Readiness** (1.114): unter den vier Kacheln, eine ehrliche Zahl von 100. Nur belegte Arbeit zählt (offene Fehler senken sie bereits); ein Kriterium, das nur aus einer einzigen Aufgabe gespeist wird, zählt halb, da eine kleine Stichprobe wenig beweist; eine Aufgabe, die als Done markiert ist, ohne schriftlichen Beleg nach dem Wort, zählt halb, und die Seite benennt dies. Das Kriterium **Scope** vergleicht den Plan mit der Anzahl der Aufgaben bei Projektbeginn: Während der Plan noch geschrieben wird, zählt dies nicht als Scope Creep.

**Warum es da ist.** Um auf einen Blick zu sehen, was bei einem fortgeschrittenen Projekt fehlt, und um einen Release mit dem vorherigen zu vergleichen.

![Die Score-Seite (Demo-Daten)](images/shot-score.png)

## Der Header, auf jeder Seite

Logo, Titel und Version, das Menü, dann eine Zeile unter dem Titel: **Aura** (sechs kleine Würfel, die die Akzentfarbe ändern), **Drift** (die Farbe verblasst von selbst von einer zur nächsten) und **Motion** (zeigt die Bewegung immer, auch wenn dein System Animationseffekte deaktiviert hat). Dann **♪ Music** und ein kleiner Lautstärkeregler: Hintergrundmusik, während du arbeitest (siehe unten). Unter dem Menü der Insel-Streifen: das Projekt, der Insel-Code (`0000-0000-0000` bis die Karte veröffentlicht ist, damit sich der Streifen nicht bewegt) und der Genre-Chip.

## Hintergrundmusik

**♪ Music** im Header spielt die Audiodateien von `Claude/music` in deinem Projekt nacheinander in einer Schleife ab (mp3, m4a, mp4, ogg, wav; alphabetische Reihenfolge, also Namen mit `01 `, `02 `... beginnen, um die Auswahl zu treffen). Der Regler daneben stellt die Lautstärke ein. Der Schalter, die Lautstärke, der Titel und die Position werden von deinem Browser beibehalten, sodass eine andere Konsolenseite die Musik fortsetzt; nach einem Seitenwechsel möchte ein Browser vielleicht einen Klick: der Button heißt dann **Resume**. Das Kit enthält einen Titel, `Nocturnal Focus.mp3`, einmal: lösche ihn oder füge deinen eigenen hinzu, ein Kit-Update rührt diesen Ordner nie wieder an. Anleitungen dazu findest du auch in `Claude/music/README.md`.

## Wie die Seiten aussehen und sich bewegen (1.114)

Jede Seite ist aus denselben Teilen aufgebaut, sodass du eine Seite lernst und sie alle kennst.

- **Farbe bedeutet Status**: Grün ist erledigt und belegt, Gelb bist du dran, Rot ist blockiert, Cyan läuft gerade, Grau ist nicht begonnen. Eine Punktform oder ein Wort begleitet immer die Farbe.
- **Bewegung zeigt Leben und kostet fast nichts**: ein Ring um das, was läuft, ein langsames Atmen bei dem, was wartet, ein Licht, das sich über den laufenden Schritt bewegt. Nichts bewegt sich, wenn nichts läuft. Wenn dein System nach reduzierter Bewegung fragt, stoppt jede Animation.
- **Zahlen richten sich aus** in Tabellen und Zählern, und Textzeilen bleiben kurz genug zum Lesen.
- **Die Panels atmen**, jedes in seinem eigenen Rhythmus (3 bis 6 Sekunden), die Karte, um die es auf einer Seite geht, etwas stärker. Ein dünnes Licht überquert alle paar Sekunden den oberen Rand der Seite, die "live"-Punkte pulsieren, und eine Zahl, die sich ändert, gibt ein kleines Ticken ab.
- **Pixel-Welle**: wenn sich die Daten innerhalb eines Panels wirklich ändern, läuft eine kurze Welle aus kleinen, transparenten Würfeln darüber, schnell oder langsam, in eine zufällige Richtung. Maximal eine Welle pro Panel alle 8 Sekunden. Um sie auszuschalten, führe `localStorage.setItem("kit-pixel-wave","off")` in der Browser-Konsole der Seite aus.
- **Aura**: sechs kleine Würfel unter dem Titel (Cyan, Blau, Violett, Magenta, Teal, Eis) ändern die Akzentfarbe des Leuchtens, der Pixel-Welle und des Titels. Die Statusfarben (grün, gelb, rot) erhalten niemals ein Theme. Die Würfel pulsieren nacheinander, jeder in seiner eigenen Geschwindigkeit. Deine Wahl wird in diesem Browser gespeichert.
- **Aura Auto**: der `Drift`-Button neben den Würfeln lässt die Aura von selbst driften, wobei der Farbverlauf von einer Farbe zur nächsten verblasst (3 bis 8 Sekunden) und dann für eine unregelmäßige Zeit ruht (ein oder zwei Sekunden oder bis zu 15). Klicke auf einen Würfel, um wieder die Kontrolle zu übernehmen.
- **Balken und Ringe**: ein Fortschrittsbalken passt sich sanft an seine neue Breite an (und wächst beim ersten Mal von Null), ein Licht läuft entlang der vollen Balken, die Ringe füllen sich mit einer sanften Kurve und die Prozentsätze zählen hoch.
- **Motion**: der Button neben Drift. Aus folgt deinem System; an (leuchtend) zeigt immer die Bewegung, selbst wenn Windows "Animationseffekte" deaktiviert hat.
- **Hover**: jede Box hebt sich ein wenig, wenn die Maus darüber fährt, und startet ihre eigene Animation: eine Welle aus Würfeln, Balken, die wieder von Null wachsen, Ringe, die sich wieder füllen, und Prozentsätze, die hochzählen. Es funktioniert auf jeder Seite gleich, einschließlich Skills.
- **Reduzierte Bewegung**: wenn Windows "Animationseffekte" deaktiviert hat, stoppt die Seite alles, was sich bewegt (das Licht oben, das Ticken, das Anheben bei Hover); das Atmen und die Punkte, die nur ihre Helligkeit ändern, bleiben.
- **Der ausgewählte Tab hat eine Unterstreichung**, keinen farbigen Balken an der Seite.
- **Tastatur**: jeder Button und jedes Feld zeigt eine klare Kontur, wenn du es mit der Tab-Taste erreichst.

Die Regeln und Gründe findest du im [Konsolendesign](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/DESIGN.md) und wofür jede Seite gedacht ist, in den [Konsolen-Produktnotizen](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/PRODUCT.md). Wenn du eine Seite hinzufügst oder änderst, führe `python Claude/hooks/ui_lint.py` aus: es muss `ui_lint: ok` ausgeben.

**Update-Banner.** Wenn dein Computer eine neuere Kit-Version enthält als das Projekt, in dem du dich befindest, zeigt die Konsole dies an. Führe `/kit-update` aus, öffne eine neue Sitzung und lade die Seite neu.

## Seitentext in deiner Sprache

Seitentext, der für die Übersetzung markiert ist, folgt der Konsolensprache der Settings-Seite. Englische Seiten werden unverändert ausgegeben, und Text ohne Übersetzung bleibt auf Englisch. Wie ein Text markiert wird, steht in `i18n/README.md` des Kits. Der Überprüfungsbildschirm ist die erste Seite, deren gesamter Text, einschließlich der Texte, die sein Skript anzeigt, aus den Sprachdateien stammt. Der Check `python tools/i18n_lint.py` listet die Texte der Konsolenseiten auf, die noch auf Englisch ohne Markierung geschrieben sind; er warnt nur.

## Der Ein-/Ausschalter der automatischen Pipeline

Die Schalter befinden sich auf der Roadmap-Seite, neben den Workflow-Pfeilen.

Ein Schalter schaltet die automatische Pipeline ein und aus. Seine Position zeigt, was wirklich läuft: **on**, **off** oder **stopping**, während der aktuelle Zyklus endet (klicke erneut darauf, um das Stoppen abzubrechen). Das Ausschalten fordert dich auf, dies zu bestätigen.

Der **Lock**-Schalter daneben hält die Sperre der Pipeline absichtlich aufrecht, sodass keine neue startet (eine laufende läuft weiter). Das Ausschalten entfernt eine Sperre, die von Hand gesetzt wurde oder von einem Prozess übrig geblieben ist, der nicht mehr existiert. Bei einem Prozess, der seit über 30 Minuten keinen Zyklus beendet hat, fragt es zuerst nach, und es beendet niemals den Prozess. Die Zeile darunter zeigt, wer die Sperre hält, ihr Alter und den Projektordner, den die Konsole liest.

Das Einschalten erstellt den guardian Befehl selbst (`python tools/pipeline_guardian.py supervise --lab <lab>`) aus dem verwendeten Python und dem tatsächlichen Lab-Ordner. Ein handgeschriebenes `plan/START-KIT-GUARDIAN-LOOP.cmd` wird ignoriert. Wenn innerhalb von 8 Sekunden kein guardian auftaucht, zeigt der Button den Grund an (die letzte guardian Log-Zeile), anstatt rot zu bleiben. `/kit-doctor` listet eine alte Launcher-Datei auf, die auf einen fehlenden Ordner verweist.

Um die Pipeline laufen zu lassen, ohne die Konsole zu öffnen, doppelklicke auf `Claude/start-pipeline.cmd` (Windows). Die Datei startet die Pipeline und den Router für die freien Modelle im Hintergrund: keine Konsolenseite, kein Browser, kein UEFN. Auch wenn du sie zweimal startest, bleibt es bei einer Pipeline pro Projekt. Ist der **Lock**-Schalter eingeschaltet, startet sie keine Pipeline und sagt, wie man die Sperre aufhebt.

## Das Kit reinigt sich selbst

Nach Tagen oder Wochen der Abwesenheit dürfen alte Überreste die Pipeline nicht blockieren. Bei jedem Kit-Start und einmal täglich, während die Pipeline läuft, räumt das Kit das Projekt auf:

- abgelaufene Leases und Pakete, deren Aufgabe bereits Done oder Out of scope ist, werden beiseite geschoben;
- eine Sperre, deren Besitzer weg ist, wird entfernt (eine Sperre, die du von Hand gesetzt hast, niemals);
- eine Bremse für einen Worker (`relay/STOP-cod`), der auf eine Version wartet, die du bereits veröffentlicht hast, wird beiseite geschoben;
- eine Aufgabe, die **In progress** gelassen wurde, ohne dass jemand daran arbeitet, geht zurück auf **To do**;
- ein `after:`, das auf eine fertige Aufgabe zeigt, zählt als erfüllt.

Nichts von dir wird gelöscht. Verschobene Dateien bleiben 30 Tage lang in `Claude/relay/archive/self-clean/` (Einstellung `pipeline.archive_retention_days`, 0 behält sie für immer), dann werden nur die Dateien gelöscht, die das Aufräumen dort abgelegt hat. Die Problems-Seite zeigt, was das letzte Aufräumen getan hat. `Claude/logs/self-clean.log` sagt, was passiert ist. Deine eigenen `STOP`-Dateien werden niemals angerührt. Um zu sehen, was es tun würde, ohne etwas zu ändern: `python tools/cleanup.py --self-clean --lab <lab>`.

Logs werden einmal täglich rotiert und bei Kit-Start, wenn ein Tag verpasst wurde. Die Zeilen vergangener Tage wandern aus jedem Log in `logs/archive/` als komprimierte `.gz`-Dateien, eine pro Log und Tag. Archive der Text-Logs (`*.log`), die älter als 7 Tage sind, werden gelöscht (Einstellung `logs.keep_days`). Archive der `.jsonl`-Datensätze werden niemals gelöscht: Die Konsole liest sie zusammen mit der Live-Datei, sodass sich ihre Nummern nicht ändern. Dies umfasst die `Claude/logs` des Projekts, die eigenen Logs des Kits und die des Routers. Datendateien (Token-Ledger, Modell-Health, Rezepte, MCP-Map) werden niemals angerührt. Ein Log, das ein anderes Programm offen hält, wird erneut versucht und für den nächsten Durchlauf belassen.

Die Settings-Seite hat auch den Schalter "Sub-agents" (standardmäßig an) und die Nummer "Max sub-agents" (1 bis 5): bezahlte Worker dürfen Helfer für ein Paket starten; kostenlose Modelle tun dies niemals.

Die Pipeline endet auch nicht mehr von selbst: ein Fehler in einem Zyklus wird gemeldet und der nächste Zyklus läuft, und nach einem Kit-Update startet es seine neue Version von allein.

## Settings

Settings, ganz unten im Menü, öffnet die Kit-Einstellungen nach Thema in zwei Spalten, mit Suchfeld, einer **Sprachliste** und einer einzigen Schaltfläche **Alle zurücksetzen**, die nachfragt. Die Modell-Einstellungen stehen auf der Seite Models; die Pipeline schaltest du auf der Seite Roadmap ein und aus.

![Die Settings-Seite](images/shot-settings.png)

## Die Problems-Seite

Die Seite listet nur das auf, was noch falsch ist. Gleiche Meldungen sind eine Zeile; die Zeilen mit den meisten Ereignissen kommen zuerst, eine Seite nach der anderen, mit **Previous** und **Next**.

Nichts muss abgehakt werden. Bei jedem Zyklus der Pipeline wird ein Problem, das gelöst ist, entfernt: das Paket ist fertig, der blockierte Branch ist gemergt, die fehlende Datei ist wieder da, der Worker läuft wieder. Ein geparktes Paket bleibt, bis du es aufteilst, reparierst oder verwirfst. Meldungen, die das Kit nicht prüfen kann, werden nach 7 Tagen entfernt (`console.problems_retention_days` in den Einstellungen).

Ein Paket, das nur auf seinen Turn wartet, wird nicht als Problem gemeldet.

![Die Problems-Seite (Demo-Daten)](images/shot-problems.png)

## Welcher Worker die automatische Pipeline startet

Die automatische Pipeline startet ein Worker-Programm für jedes wartende Paket. Es gibt zwei, und keiner davon ist erforderlich: **Cod** (Claude Code läuft headless, `claude -p`, über denselben Router und dieselben kostenlosen Modelle wie der Cod, mit dem du sprichst) und **OpenCode**. Die Einstellung ist `pipeline.worker` in `Claude/config/kit-settings.json`:

- `auto` (der Standard) verwendet das, was installiert ist. Ein Paket geht an den Worker, der in seiner `worker:`-Headerzeile genannt wird (keine Zeile bedeutet Cod). Wenn nur Claude Code installiert ist, warten OpenCode-Pakete einfach.
- `cod` oder `opencode` erzwingt einen Worker.

Das Kit baut den Befehl aus dem Programm, das es findet, also gibt es keinen Pfad, den du von Hand schreiben musst. Ein Worker, der nicht installiert ist, ist niemals ein Fehler der gesamten Pipeline: Es wird einmal in `logs/watchdog.log` und in der Pipeline-Box erwähnt ("opencode: not installed, 0 packages affected", "cod: ready"), und nur seine eigenen Pakete warten. Wenn keines der Programme gefunden wird, sagt die Box "No worker program found: install Claude Code or set pipeline.worker". `pipeline.max_parallel` (Standard 5) begrenzt, wie viele Cod-Pakete gleichzeitig laufen. Der Watchdog behandelt deine interaktive Sitzung, die Pipeline und OpenCode als drei separate Spuren (T-838): Aktuelle Aktivitäten einer interaktiven Sitzung halten die Pipeline nicht mehr davon ab, ihr nächstes Paket zu starten; sie wartet weiterhin, wenn jeder Slot ein Paket in `relay/running` hält, oder nach einem kürzlichen Nutzungslimit oder einer Sperre.

Das Kit fasst nur UEFN-Projekte und nur seine eigene Konsole an. Ein Ordner mit demselben `Claude/`-Layout, aber ohne `.uefnproject`-Datei (daneben oder darüber) und ohne Installer-Markierung wird von der Synchronisierung nicht berührt. Ein Neustart der Konsole stoppt nur den Server, den dieses Projekt gestartet hat, geprüft durch sein Projekt, die Kit-ID, die Prozessnummer und die Befehlszeile; ein Programm, das lediglich den Konsolenport belegt, oder die Konsole eines anderen Projekts, wird niemals gestoppt.
