<!-- i18n: lang=de source=docs/manual/how-the-kit-thinks.md reviewed=no srcsha=8ed073c6872a -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# So denkt das Kit

**Mach die Frage nicht besser. Mach den Raum drumherum besser.**

![Erzähl ihm deinen Traum](images/01-tell-it-your-dream.png)

*Hacking* bedeutet in seiner ersten und besten Bedeutung, ein System immer und immer wieder zu verbessern, bis es still und leise perfekt ist. Du findest die kleine, clevere Änderung, die eine ganze Familie von Problemen verschwinden lässt. Dream Bot Team ist genau das, ausgerichtet auf eine Frage:

**Wie kann eine KI eine echte Fortnite Map bauen und ihr dabei vertraut werden?**

Diese Seite ist die vollständige Antwort. Du kannst sie in fünf Minuten lesen.

---

## 1. Vier Schritte, vom Wunsch zur lernenden Werkstatt

Die meisten „selbstfahrenden“ KI-Setups verbergen ein Geheimnis: **Du bist die Schleife.** Sie schreibt, du liest. Sie sagt „fertig“, du prüfst. Sie macht etwas kaputt, du erklärst es. Dann tippst du erneut.

Das Kit verlagert diese Arbeit, Schritt für Schritt, von dir auf das System. Es gibt vier Schritte, und jeder existiert, weil der davor auf eine vorhersehbare Weise scheitert.

| Schritt | Was er liefert | Was fehlschlägt, sodass du den nächsten Schritt brauchst |
|---|---|---|
| 1. Prompt | Ein Versuch: du fragst, sie antwortet. Du bist das gesamte Programm | Du bist der Flaschenhals: du liest, du prüfst, du erklärst |
| 2. Schleife | Versuch, Prüfung, Wiederholung. Ein Test, der fehlschlagen kann, geschrieben vor der Arbeit; und Feedback, das sagt: „Ich habe dies erwartet, ich sah jenes, dies wurde bereits versucht“ | Jede Prüfung ist korrekt, aber der Helfer hat keinen sicheren Ort zum Arbeiten und nichts, woran er sich erinnern kann |
| 3. Harness | Das System um den Helfer herum. **Hände** (jedes Editor-Tool), **Gedächtnis** (Plan, Notizen und Entscheidungen sind Dateien, dazu ein **zweites Gehirn**: ein Wiki, das von jedem Projekt geteilt wird, mit dem, was funktioniert hat, den Lektionen und dem Wissen des Kits), **Wände** (Grenzen, die halten, selbst wenn der Helfer falsch liegt), **Form** (die Arbeit als Pfad mit Stücken nebeneinander) und **Tore** (abgeschlossene Arbeit ist eingefroren; du greifst nur dort ein, wo Rückgängigmachen unmöglich ist) | Der gleiche Fehler kommt nächste Woche wieder |
| 4. Es lernt | Ein Fehler wird zur Regel, am richtigen Schritt. Was funktioniert hat, wird einmal im zweiten Gehirn notiert. Der gleiche Fehler kommt nie wieder | Nichts: dies ist der Schritt, der die anderen drei ehrlich hält |

Im Hintergrund erledigt eine Person im Stillen drei Aufgaben, die das System übernehmen sollte: *ihr einen Arbeitsplatz geben* (das Harness), *ihr sagen, ob sie richtig lag* (die Schleife) und *entscheiden, was als Nächstes passiert* (der Graph). Im Bild hält der dritte Schritt den Arbeitsplatz und das, was als Nächstes kommt.

Ein Wunsch ist „bitte fasse diese Datei nicht an“. Eine **Wand** ist eine Berechtigung, die der Helfer nicht hat. Wir bauen Wände.

Die Prüfung ist die stärkste Idee im Schritt Schleife. Bewerte jeden Nachweis danach, wie schwer er zu fälschen ist: ein Build, der besteht, und ein Wert, der aus dem Editor zurückgelesen wird, sind stark; „Ich bin zuversichtlich“ ist am schwächsten. Und eine Prüfung, die bereits vor der Arbeit besteht, beweist nichts: du musst sie einmal fehlschlagen sehen. Wenn du nicht sagen kannst, was „grün“ bedeutet, *ist* das Aufschreiben dessen die SPEC.

![Vier Schritte zur Magie](images/06-four-steps-to-magic.png)

### Wo Dream Bot Team steht, ehrlich gesagt

- **1. Prompt:** wo jede Map beginnt, niemals wo sie endet. `/spec` macht aus einem einfachen Wunsch eine SPEC, und nichts danach hängt davon ab, dass du erneut tippst.
- **2. Schleife:** stark bei Prüfungen (Build, Rücklesen aus dem Editor, Scans, zwei Reviewer). Wachstum beim Feedback: ein Fehler sollte sagen, was erwartet wurde, was gesehen wurde und was bereits versucht wurde, und derselbe Fehler zweimal bedeutet anhalten und dich fragen. Beide Reviewer lesen `REVIEW.md`, wenn das Projekt eines hat, und `tools/learn_from_runs.py` (im eigenen Repository des Kits) entwirft Vorschläge aus sich wiederholenden Fehlern, ohne eine Regel zu ändern.
- **3. Harness:** stark. Jedes Editor-Tool ist gemappt; Plan, Notizen und Entscheidungen sind Dateien; nichts wird jemals gelöscht; ein Briefkasten trennt den Planer vom Arbeiter; der Pfad von der Idee zur Lieferung ist bereits ein Graph mit einem menschlichen Tor. Nächstes Ziel: mehr Arbeit nebeneinander und Tore, die nach dem Preis des Rückgängigmachens bemessen sind (siehe unten).
- **4. Es lernt:** Lektionen werden vorgeschlagen, von dir genehmigt und behalten. Nächstes Ziel: jede Lektion sagt aus, welchen Schritt sie repariert.

**Eine neue Frage ändert einen Versuch. Eine bessere Werkstatt ändert jeden Versuch.**

---

## 2. Woher es kommt: die Lean UX Startup-Schleife

Startups haben ein Problem, das wir gut kennen: Niemand weiß bisher, was die Leute wirklich wollen. Im Laufe der Jahre wurden vier Ideen übereinander gestapelt, um damit umzugehen. Jede beantwortet eine Frage, und zusammen bilden sie eine Schleife.

- **Verstehen (Design Thinking).** Starte bei einer echten Person und einem echten Problem, noch vor jeder Lösung. Frage, beobachte, schreibe auf, was weh tut. *Für wen ist es? Was stört sie?*
- **Klein ausprobieren (Lean UX und Lean Startup).** Behandle jede Idee wie eine Vermutung. Baue das kleinste Ding, das sie als richtig oder falsch beweisen kann (das *minimum viable product*, das MVP), setze es echten Leuten vor und schaue, was sie tun, nicht was sie sagen. Eric Ries nannte es *build, measure, learn*; Jeff Gothelf und Josh Seiden nennen es *think, make, check*. Wenn die Antwort "nein" lautet, ändere die Richtung (ein *pivot*), anstatt die Idee zu verteidigen.
- **Kurze Schritte (Agile).** Arbeite in kurzen Runden, damit immer etwas Brauchbares existiert und jede Runde ein bisschen besser ist als die letzte.
- **Wachsen (Growth hacking).** Wenn es funktioniert, beobachte, wie Leute es finden, ausprobieren, wiederkommen, es unterstützen und ihren Freunden davon erzählen (die "Piraten-Metriken", AARRR), und verbessere diese Zahlen eine nach der anderen.

![Die Schleife, die wir uns geliehen haben](images/11-the-loop-we-borrowed.png)

Das ist die Schleife. Sie ist keine gerade Linie: Sie dreht sich immer wieder, jedes Mal mit etwas Gelerntem.

### Was wir damit gemacht haben

Wir haben keine Methode kopiert. Vier Monate lang haben wir gelesen, studiert und andere Projekte und Methoden verglichen, die Ideen an echten Maps ausprobiert, gemessen, was passiert ist, weggeworfen, was nicht funktionierte, und angepasst, was funktionierte. Viele Teile stammen aus der guten Arbeit anderer Leute; wo wir etwas direkt angepasst haben, weisen die Hinweise auf Dritte darauf hin. Was uns gehört, ist die Anpassung: die obige Schleife, neu aufgebaut für eine ganz spezifische Aufgabe: **eine Fortnite Map mit KI bauen und ihr vertrauen können**. Jeder Schritt der Schleife hat ein Werkzeug, eine Überprüfung und einen Ort, an dem du Ja sagst. Soweit wir wissen, stellt nichts anderes die ganze Schleife für UEFN Maps an einen Ort.

---

## 3. Was dir das Kit gibt, von der Idee bis zum MVP und darüber hinaus

![Was dir das Kit gibt](images/12-from-idea-to-mvp-and-beyond.png)

| Phase | Was das Kit tut | Was du tust |
|---|---|---|
| **1. Idee** (verstehen) | `/spec` schlägt drei Ideen vor (oder startet mit deiner), bewertet sie, fragt nach dem Minimum, schreibt den Ablauf des Spiels in fünf Zeilen und die messbaren Kriterien. Genre-Lektionen früherer Maps und dein zweites Gehirn, falls du eines führst, formen die Fragen. | Wähle die Idee, bestätige das Genre, eine Freigabe |
| **2. Plan** (klein ausprobieren, auf Papier) | `/game-plan` schreibt die Prinzipien und den Plan, `/task-list` schneidet ihn in kleine Aufgaben, von denen jede eine Überprüfung enthält, `/consistency` findet Widersprüche, bevor irgendein Code existiert. | Eine Freigabe |
| **3. Bauen** (klein ausprobieren, echt) | Ein Helfer schreibt den Code, zwei versuchen ihn kaputtzumachen. Jedes Editor-Werkzeug ist kartiert und die Rezepte wurden in einem Live-Editor eines früheren UEFN erprobt; keines ist bisher am aktuellen Build erprobt, daher werden sie hier erneut abgespielt. `/environment` baut die Szenerie und listet auf, was nur eine Person tun kann. | Verknüpfe die wenigen Dinge, die die Werkzeuge nicht erreichen können |
| **4. Spielen: das MVP** (überprüfen) | `/demo` lässt den gesamten Pfad auf einem Testspiel laufen. Die Playtest-Checkliste stammt aus deiner eigenen Spec, mit einem "Break the game"-Teil (niemand in der Runde, ein Spieler der geht, ein Unentschieden, die letzte Sekunde). `/delivery` ist das letzte Tor. | Spiele eine Runde, sage was du gesehen hast, hake das Tor selbst ab |
| **5. Verbessern** (kurze Schritte, immer und immer wieder) | `/audit` behebt kleine Bugs alleine und bringt dir die schwerwiegenden. Die Score-Seite vergleicht das Spiel mit seinem eigenen Plan und endet in einer ehrlichen Zahl, Readiness. `/kit-doctor` prüft die fünf Bedürfnisse des Projekts. Jeder Fehler wird zu einer Lektion, die du freigibst, und was funktioniert hat, kommt in das zweite Gehirn. | Entscheide über die schwerwiegenden Erkenntnisse, gib die Lektionen frei |
| **6. Wachsen** | Fähigkeiten für die Zeit nach dem Launch: Analysen, Retention und Game Design, Wettbewerber, Titel und Beschreibungen, Thumbnails, Update-Notizen, Trailer, ein Launch-Plan. Die Stats-Seite liest öffentliche Daten, sobald die Map veröffentlicht ist. Ein Fab-Modus prüft und dokumentiert Produkte, die du verkaufst. | Veröffentliche und entscheide, was als Nächstes geändert werden soll |

Schritt 1 bis 4 sind der Weg zum MVP. Schritt 5 und 6 sind die Schleife, die sich erneut dreht, so oft wie das Spiel es verdient.

> **Dies ist der erste Meilenstein, nicht das Ende.** Heute bringt das Kit eine Idee zu einem spielbaren MVP und gibt dir, was du brauchst, um es weiter zu verbessern. Wir hören hier nicht auf: Jede Map lehrt das Kit etwas, jedes Release sagt, was wirklich auf einem Live-Editor lief und was nur offline geprüft wurde, und wir verbessern es weiter.

---

## 4. Die ganze Idee in einem Bild

1. **Du** bringst den Traum, die Entscheidungen und das, was nur eine Person tun kann.
2. **Der Plan** sagt, was "fertig" bedeutet, zuerst geschrieben.
3. **Das Team** aus 35 Helfern erledigt die Arbeit, jede eine Aufgabe.
4. **Der Editor** ist der Ort, an dem jedes Werkzeug bekannt ist und jeder Trick in der Realität ausprobiert wurde.
5. **Beweis** kommt vom Editor: gebaut, zurückgelesen, geprüft, gespielt.
6. **Dein Ja**: nur du setzt den Haken.
7. **Lektionen** werden für die nächste Map aufbewahrt, und der nächste Plan beginnt bei ihnen.

In einem Satz: **Du sagst, was "fertig" bedeutet, das Team baut, der Editor beweist es, du sagst ja, und das Kit erinnert sich.**

![Triff dein Traumteam](images/02-meet-your-dream-team.png)

---

## 5. Die Entscheidungen, und warum jede einzelne davon einfach ist

Jede Entscheidung hier unten beseitigt ein Problem. Sie verwaltet es nicht nur.

### „Erledigt“ muss gezeigt werden, nicht gesagt

Ein Helfer kann „fertig“ sagen und sich irren. Also zählt nichts als erledigt, bis der Editor es selbst anzeigt: Der Code baut, der Wert wird zurückgelesen, der Check findet nichts Falsches. Das Team schlägt vor. Der Editor entscheidet.

![Done is not proof](images/08-done-is-not-proof.png)

### Wer baut, prüft niemals

Der Helfer, der die Arbeit schreibt, prüft sie niemals selbst. Zwei andere versuchen herauszufinden, was daran falsch ist. Prüfen ist ein ehrlicher Versuch, die Arbeit zu zerlegen, kein freundlicher zweiter Blick.

### Du bleibst verantwortlich, nur dort, wo es zählt

Das Tor hängt vom **Preis des Rückgängigmachens** ab, nicht davon, wie sicher sich der Helfer fühlt. Lesen kostet nichts. Änderungen werden dir gezeigt. Veröffentlichen braucht dein Ja. Löschen passiert niemals: Dinge werden in einem sicheren Ordner geparkt, und du entscheidest. Die Tabelle ist die Regel:

| Preis des Rückgängigmachens | Bedingung für den Versand | Nachweis |
|---|---|---|
| Ein Klick | grüne Häkchen genügen | Abnahme PASS und Rücklesen der geänderten Datei |
| Bereinigung nötig | grüne Häkchen plus Trace und eine zweite Meinung | erwartet / gesehen / Sackgassen, eingefrorener Artefakt-Hash, unabhängiger Prüfer PASS |
| Kein Rückgängigmachen (veröffentlichen, löschen, senden, Geld) | nur Entscheidung des Eigentümers | explizites Ja, vermerkt in DECISIONS.md oder im Relay-Postausgang |

Du bist der langsamste und wertvollste Teil des Systems, also setzen wir dich nur dort ein, wo ein Fehler nicht mehr rückgängig gemacht werden kann.

![You stay in charge](images/09-you-stay-in-charge.png)

### Alles ist eine Datei

Der Plan, die Notizen, die Checkliste, die Entscheidungen sind reine Textdateien. Du kannst jede einzelne öffnen. Es gibt keinen versteckten Speicher und nichts Wichtiges existiert nur in einem Chat. Was das Team weiß, kannst du lesen. Was du abhakt, liest das Team.

![Everything is a file](images/07-everything-is-a-file.png)

### Ein Briefkasten zwischen zwei Orten

Der Planer kann weit weg sitzen. Der Arbeiter sitzt neben dem Editor. Dazwischen liegt ein Ordner, wie ein Briefkasten: eine Seite wirft einen Brief ein, die andere antwortet. Es ist das Einfachste, das über ein Netzwerk, einen Laptop und ein Telefon funktioniert.

![A mailbox between two worlds](images/10-a-mailbox-between-two-worlds.png)

### Der gleiche Fehler niemals zweimal

Wenn etwas schiefgeht, schlägt das Kit eine Lektion vor. Du genehmigst sie. Sie bleibt standardmäßig privat. Eine korrigierte Antwort hilft bei einem Durchlauf. Ein korrigiertes System hilft bei jedem Durchlauf.

![It grows with you](images/05-it-grows-with-you.png)

### Das zweite Gehirn: wo das Kit sein Wissen bewahrt

Jeder neue Chat beginnt leer. Die Antwort des Kits ist ein **zweites Gehirn**: ein Ordner mit reinen Textdateien, außerhalb jedes Projekts, die die Helfer lesen und auch schreiben. Die nächste Sitzung und die nächste Map beginnen dort, wo die letzte aufgehört hat.

![The second brain](images/13-the-second-brain.png)

Es enthält, was funktioniert hat (ein Aufsammler, ein Runden-Timer, ein Punktetafel-Panel in Verse), was nicht (als Gegenbeweis aufbewahrt), die Lektionen jeder Map und **das eigene Wissen des Kits**, sodass das zweite Gehirn, das Cod liest, bereits weiß, wie das Kit funktioniert. Ein Hook stellt den kurzen Cache `wiki/hot.md` zu Beginn einer Sitzung vor die Helfer, sie lesen in einer festen Reihenfolge (hot, index, topic, page) und niemals für eine einfache Programmierfrage, und einfache Skripte, die keine Token kosten, prüfen jede Seite: defekte Links, Quellen, die nach ihrer Aufnahme bearbeitet wurden, und jeder zitierte Anspruch muss Wort für Wort in seiner Quelle existieren. Diese Prüfungen beweisen, dass eine Seite ihre Quelle kopiert, nicht dass die Quelle richtig ist, also werden Meinungsverschiedenheiten aufgeschrieben, anstatt sie zu vertuschen. Es ist ausgeschaltet, bis du ihm einen Ordner gibst, und das Kit arbeitet ohne es. Die ganze Geschichte, mit den fünf Schritten zum Einschalten und den kostenlosen Prüfungen, steht in [The second brain](ch:the-second-brain).

### Der Bildschirm ist lebendig

Ein stiller Bildschirm kann dir nicht sagen, ob das System arbeitet oder feststeckt. Deshalb *pulsieren* die Bildschirme. Jeder Helfer leuchtet auf, während er arbeitet, die Pfeile atmen, ein erledigter Schritt wird von selbst grün. Du vertraust dem, was du lebendig sehen kannst. Der Puls ist billig und sanft: für jeden, der weniger Bewegung verlangt, hält alles, was sich bewegt, an und nur das Licht bleibt, und ein Schalter in der Kopfzeile bringt die Bewegung zurück.

![A system that breathes](images/03-a-system-that-breathes.png)

---

## 6. Die Art, wie wir arbeiten

Wir schreiben keinen gigantischen Plan und bauen monatelang. Wir arbeiten in kurzen Schleifen an einer echten Map und lassen die Map das Kit lehren.

1. **Lass es auf einer echten Map laufen.** Die Farm-Map ist unser Experiment.
2. **Beobachte, wo es wehtut.** Wenn der Eigentümer nicht sagen kann, wie man spielt, hat das Spiel einen Fehler. Wenn der Eigentümer ein Wort liest, das er nicht versteht, hat das Kit einen Fehler.
3. **Repariere die Werkstatt, nicht das Symptom.** Die Reparatur wird zu einer Regel, einem Check oder einer Lektion, damit sie nicht zurückkehren kann.
4. **Halte es klein.** Was seinen Platz nicht mehr verdient, verschwindet. Die beste Werkstatt ist die kleinste, die die Lücke zwischen dem, was du meintest, und dem, was bewiesen wurde, schließt.

Das ist *Lean*, eine Stufe höher. Lean Startup baut, misst und lernt am **Produkt**. Hier läuft die gleiche Schleife in der **Fabrik, die das Produkt baut**: jede Map ist ein Experiment an der Werkstatt. Von der Toyota-Linie behalten wir die Gewohnheit bei, beim ersten Defekt zu stoppen und Qualität einzubauen, anstatt am Ende zu prüfen. Aus der Hacker-Welt behalten wir den Geschmack bei: eine gute Reparatur ist klein, klar und tötet eine ganze Familie von Problemen.

Eine Demo ist der kleinste ehrliche Nachweis: ein sauberer Durchlauf durch jede Phase, ohne dass etwas für dich übrig bleibt, das du reparieren müsstest.

---

### Ein Check, der nicht hinschauen konnte, ist kein Bestehen

Jedes Tor, jede Punktzahl und jede Überprüfung des Kits hat eine dritte Antwort neben „bestehen“ und „nicht bestehen“: **nicht bewertet**. Das bedeutet, der Check konnte nicht laufen (kein Scan, keine Eingabe, nichts misst es), und es zählt mehr als ein Bestehen, weil ein Teil, den niemand angesehen hat, nicht als gut erwiesen wurde. Ein übersprungener Schritt sagt dies in der Ausgabe, ein fehlender Wert wird niemals zu dem bequemen, und ein Anspruch, den das Kit nicht belegen kann, wird als Lücke notiert und nicht aus dem Gedächtnis gefüllt. Die gleiche Idee steckt hinter „Done is not proof“ und „built, not played“.

---END---

---BEGIN---
## 7. Was wir sind und was wir nicht sind

Andere haben sich einen Teil dieser Idee genommen und sind tief eingestiegen: eine Ebene, die ihre eigenen Skills aus echten Sitzungen schreibt, eine Methode, die misst, bevor sie ein Team von Agents vereinfacht, eine Bibliothek für Design-Geschmack, der in Skills umgewandelt wurde. Gute Arbeit. Wir haben von all dem gelernt.

Dream Bot Team ist **der gesamte Loop an einem Ort, mit einer Person im Loop**: Einigen, was fertig bedeutet, bauen, beweisen, dich fragen, lernen. Für Fortnite-Maps.

Wir sind auch ehrlich bezüglich der Grenzen. Es bewertet sich noch nicht selbst anhand einer festgelegten Reihe von Tests. Lernen braucht deine Zustimmung. Einige Einstellungen im Editor können von den Tools nicht erreicht werden, also stellt eine Person sie von Hand ein. Jedes Release gibt an, was wirklich in einem Live-Editor ausgeführt wurde und was nur offline geprüft wurde.

---

## 8. Was kommt als Nächstes

- **Lies die Geschichte:** [das Manifest](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/MANIFESTO.md).
- **Probiere es in zehn Minuten aus:** [Schnellstart](ch:quick-start).
- **Von der Idee zum spielbaren Spiel:** [die Anleitung](ch:from-idea-to-game).
- **Sieh zu, wie es funktioniert:** [die Konsole](ch:the-console).
- **Wie es lernt:** [Skills und Lektionen](ch:skills-and-lessons).
- **Warum eine Regel existiert:** [Entscheidungsprotokolle](https://github.com/mimmo-the-root/UEFN-dream-bot-team/tree/main/docs/adr).

**Dies ist der erste Meilenstein, nicht das Ende.** Das Kit wächst mit jeder Map, und wir wachsen mit. Wir verbessern es ständig weiter.

Das Ziel war nie ein System, das dich nicht braucht. Es ist ein System, das dich einmal braucht, an der richtigen Stelle.

*Das Modell liefert die Intelligenz. Der Workshop liefert die Struktur. Zusammen bauen sie Maps, denen du vertrauen kannst.*

---END---
