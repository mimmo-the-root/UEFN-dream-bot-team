<!-- i18n: lang=de source=docs/manual/the-second-brain.md reviewed=no srcsha=c57e00169212 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Das zweite Gehirn

Ein Ordner mit Textdateien, den jedes Projekt liest und den die Helfer aktuell halten. Die nächste Sitzung beginnt dort, wo die letzte aufgehört hat.

![Das zweite Gehirn](images/13-the-second-brain.png)

Jeder neue Chat beginnt leer. Pläne, Entscheidungen und das, was letzte Woche funktioniert hat, sind weg, es sei denn, sie befinden sich an einem Ort, den die Helfer lesen können. Das zweite Gehirn ist dieser Ort. Es liegt **außerhalb jedes Projekts**, sodass eine Karte dort ansetzt, wo die vorherige aufgehört hat, ihr Wissen zu vermitteln. Es ist inaktiv, bis du ihm einen Ordner gibst, und das Kit funktioniert ohne es. Mit ihm beginnt jede Karte mit dem, was das Kit bereits weiß.

## Was es enthält

| Teil | Inhalt | Wer schreibt es |
| --- | --- | --- |
| `raw/` | Quellen: Spezifikationen und Fehler eines Projekts, ein Verse-Schnipsel, Notizen. Nur zum Lesen, nie bearbeiten | Du oder ein fertiges Projekt |
| `wiki/` | Seiten, die aufeinander verlinken: eine Seite pro Mechanik, Gerät, Lektion oder Kapitel des Kits | Ein Helfer, der Bibliothekar (`second-brain-librarian`) |
| `wiki/hot.md` | Ein Dutzend Zeilen: woran du gerade arbeitest, was zuletzt geändert wurde, was offen ist | Der Bibliothekar, nach jedem Kompilieren |
| `wiki/kit/` | Dieses Handbuch, geschrieben als Wiki-Seiten, damit das Kit die Frage „Wie macht das Kit das?“ beantworten kann | Wird bei jedem Release vom Kit erstellt |
| `output/` | Antworten und Entwürfe, die gelöscht werden können | Jeder Helfer |
| `CLAUDE.md` | Die Regeln des Archivs: Seitenformat, die „Update-in-Place“-Regel, die Arbeitsabläufe | Du, einmalig (das Kit gibt dir die Vorlage) |

Die ersten Dinge, die es enthält, sind **Mechaniken**, die funktioniert haben (ein Pickup, ein Rundentimer, ein Punktefeld in Verse), das, was **nicht** funktioniert hat (als Gegenbeweis aufbewahrt), die **Lektionen** jeder Karte und das **eigene Wissen des Kits**. Eine Mechanik hat eine Seite, nicht eine Seite pro Projekt: Wenn etwas Besseres gebaut wird, wandert die alte Version in eine datierte Historie und ein anderer, aber gültiger Ansatz bleibt als Variante bestehen.

## Einschalten

Fünf Schritte, einmalig. Sie stehen auch unter [Install](ch:install).

1. Erstelle einen Ordner irgendwo außerhalb deiner UEFN-Projekte, zum Beispiel `C:\UEFN_Progetti\second-brain`, mit `raw`, `wiki` und `output` darin.
2. Kopiere die `second-brain-template/CLAUDE.md` des Kits in das Stammverzeichnis dieses Ordners. Überprüfe den echten Dateinamen in einem Terminal (`dir CLAUDE*`): er muss exakt `CLAUDE.md` lauten.
3. Kopiere `second-brain-template/wiki/kit/` in den `wiki/`-Ordner des Archivs und erstelle `wiki/index.md` mit einer Zeile dafür.
4. Führe `update-my-profile.cmd` des Kits aus und trage dann den vollständigen Pfad des Archivs in Regel 11 („Second brain path“) von `~/.claude/CLAUDE.md` ein. Das Update fügt auch Regel 15 hinzu, die kurze Regel, die jeder Sitzung sagt, wie sie es benutzen soll.
5. Starte deine Claude-Sitzung neu und führe dann `/kit-doctor` aus. Es sagt dir, ob das Archiv gefunden wurde und was noch fehlt (normalerweise nur `wiki/hot.md`, das der Bibliothekar nach seinem ersten Kompilieren schreibt).

> **Tipp** Du kannst Cod bitten, all dies zu erledigen: Der Relay-Befehl „turn the second brain on“ führt die fünf Schritte aus und bestätigt jeden mit einer echten Ausgabe.

## Was in einer Sitzung passiert

- **Am Anfang** druckt ein Hook `wiki/hot.md`, die Lesereihenfolge und wie viele Rohquellen darauf warten, aufgenommen zu werden. Das kostet keine KI-Token.
- **Bevor dir ein Helfer eine Frage stellt**, sucht er in dem Archiv (und in den Genre-Lektionen) nach der Antwort. Wenn er eine findet, schlägt er sie vor und bittet nur um ein Ja.
- **Die Lesereihenfolge ist immer:** `hot.md`, dann `wiki/index.md`, dann der Index des Themas, dann die Seite. Ein Helfer liest das Archiv nie für eine allgemeine Programmierfrage, was es kostengünstig hält.
- **Wenn ein Helfer etwas Wiederverwendbares baut**, übergibt er es mit einem kurzen Briefing an den Bibliothekar. Der Bibliothekar aktualisiert die eine Seite für diese Mechanik und schreibt `hot.md` neu.
- **Nach jeder unter `wiki/` geschriebenen Seite** führt ein Hook die unten stehenden kostenlosen Prüfungen aus. Wenn ein Link defekt ist oder ein Zitat nicht in seiner Quelle steht, kommt das Problem in derselben Runde zurück und die Seite wird korrigiert, bevor die Arbeit fortgesetzt wird.

## Die kostenlosen Prüfungen

Das sind einfache Skripte (`vault_check.py` im Skill `second-brain-query`). Es ist keine KI beteiligt, sie kosten also nichts und man kann sie nicht dazu überreden, einem Fehler zuzustimmen.

| Befehl | Was er dir sagt |
| --- | --- |
| `status` | Welche Rohdateien seit der letzten Aufnahme neu, geändert oder gelöscht wurden (nach Inhalt, nicht nach Datum) und welche Seiten veraltet sind. Beispiel: `status: 2 pending (1 new, 1 changed, 0 deleted)` |
| `done raw/<file> wiki/<page>...` | Protokolliert, dass eine Quelle in diese Seiten aufgenommen wurde |
| `quotes` | Jede zitierte Behauptung `> "exact text" - raw/<file>` muss wortwörtlich in dieser Rohdatei existieren. Beispiel: `quotes: 3 checked, 0 problem(s)` |
| `links` | Defekte Links zwischen Seiten. Beispiel: `links: 22 article file(s), 0 broken link(s)` |
| `stats`, `dups`, `names` | Fehlende Felder oder Abschnitte, mögliche doppelte Seiten, Ordnernamen (englische und italienische Archive funktionieren beide) |
| `hot` | Druckt `wiki/hot.md` |

## Ehrlichkeit bewahren

Der Helfer, der eine Seite schreibt, darf nicht der einzige sein, der sie prüft: Ein Modell, das seine eigene Arbeit überprüft, neigt dazu, sich selbst zuzustimmen. Deshalb sind die Prüfungen Skripte. Eine harte Behauptung enthält eine Zitierzeile, und das Skript beweist, dass das Zitat in der Quelle vorhanden ist. Eine Quelle, die nach der Aufnahme bearbeitet wurde, wird zusammen mit den Seiten, die von ihr abhängen, markiert.

Die Prüfungen beweisen, dass eine Seite ihre Quelle kopiert, nicht dass die Quelle korrekt ist. Eine falsche Quelle macht eine treu falsche Seite. Wenn Quellen sich widersprechen, schreibt der Bibliothekar also beides unter *Gegenbeweise*, anstatt es zu glätten, und der Befehl `audit` sucht nach Widersprüchen, Waisen und veralteten Seiten, wenn du ihn dazu aufforderst.

## Wo es schwach ist

- **Es ist anfangs leer.** Mit weniger als etwa fünfzig Seiten verhält es sich wie eine gute Suche. Es zahlt sich über viele Karten hinweg aus.
- **Seiten veralten.** Führe gelegentlich das Audit aus. Ein Wiki, das nur wächst, endet damit, sich selbst zu widersprechen.
- **Es ist nur so gut wie das, was du hineinfütterst.** Halte private Dateien, Insel-Codes und Schlüssel aus `raw/` heraus. Was die Helfer lesen, wird an das Modell gesendet.
- **Es gehört dir.** Einfache Dateien: Öffne sie in Obsidian, bearbeite sie, verschiebe sie. Nichts ist eingeschlossen.

## Falls etwas nicht funktioniert

| Du siehst | Was es bedeutet |
| --- | --- |
| `/kit-doctor`: "second brain: off (placeholder)" | Regel 11 hat noch `<SECOND_BRAIN_PATH>`. Lege den Pfad fest (Schritt 4) |
| "not a valid vault" | Der Ordner benötigt `CLAUDE.md` und `wiki/` im Stammverzeichnis |
| "the kit's own knowledge is not in the vault yet" | Kopiere `wiki/kit/` (Schritt 3) |
| Am Anfang einer Sitzung wird nichts ausgegeben | Das Projekt hat noch keinen `brain_brief.py` Hook: führe `/kit-update` aus und starte die Sitzung neu |
| Eine Seite besteht `quotes` nicht | Das Zitat steht nicht wortwörtlich in der Rohdatei: kopiere es exakt oder entferne die Zitatzeile |
