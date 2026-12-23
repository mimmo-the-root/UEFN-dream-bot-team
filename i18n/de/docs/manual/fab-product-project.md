<!-- i18n: lang=de source=docs/manual/fab-product-project.md reviewed=no srcsha=a26631848833 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Ein Fab product Projekt

Ein **Fab product** ist ein kleines UEFN-Projekt, dessen Komponenten der Kunde zu seinem eigenen Projekt hinzufügt. Das ändert, was das Kit darin ablegen darf.

## Die Regel: das Kit installiert nichts

Die eigenen Dateien des Kits (`Claude/`, `.claude/`, `CLAUDE.md`) dürfen niemals innerhalb eines Fab product liegen. Epics Regeln für einen "UEFN Source"-Upload erlauben keine Python-Skripte (`.py`) im Archiv, und die Hooks des Kits sind Python. Selbst ohne diese Regel sollte der Kunde deine Komponenten erhalten, nicht unsere Tooling-Dateien.

Antworte also in einem neuen Projekt mit **Fab product**, wenn das Kit dich fragt. Es installiert nichts und merkt sich deine Antwort auf deinem Computer (außerhalb des Projekts), sodass es nur einmal fragt.

## Was noch funktioniert und was nicht

Funktioniert: die Agenten, Skills und die Verbindung zum offenen Editor, da sie in deinem Benutzerprofil leben, nicht im Projekt.

Funktioniert auch: **Lernen**. Ein Ordner, dessen Name das Wort FAB enthält (zum Beispiel `root_FAB_rainbow`), ist von sich aus ein Fab product, ohne Frage. Drücke auf der Knowledge-Seite auf *Learn from this product*: Der Agent schlägt Lektionen vor (meistens wie Dinge gemacht werden, nicht nur Fehler) und bereitet die Rezepte deiner Geräte und Mechaniken vor, und du genehmigst sie unter *To approve*. Fab Rezepte gelten sofort als bestätigt, da du sie im Editor prüfst. Das Kit installiert nichts im Projekt, daher zeichnet es deine Editor-Arbeit stattdessen in deinem Profil auf (`~/.claude/fab-lab/<Product>/`): jeden MCP Aufruf, erfolgreich oder fehlgeschlagen, wie in einer Map. `fab_lab.py status <project>` zeigt, was aufgezeichnet wurde, `fab_lab.py card <project>` schreibt eine Entwurfs-Abschlusskarte für ein fertiges Material oder eine Mechanik (was hat sich geändert, was ist fehlgeschlagen, TODO für das finale Rezept und Drittanbieter-Assets), und `fab_lab.py console <project> --foreground` öffnet die Agent Console für diese Daten (Port 8766, damit sie nicht mit einer Map-Konsole kollidiert; führe sie in deinem eigenen PowerShell-Fenster aus und lass das Fenster offen, schließe es, um die Konsole zu beenden). Die Konsole zeigt auch die Agenten (zum Beispiel `materials-expert`) während ihrer Arbeit. Eine Karte wird nur mit deinem Ja zu einem Skill oder Rezept. Auf der Knowledge-Seite der Fab Konsole hat der Bereich **FAB LAB** einen Button "Learn from this product": Er sammelt Kandidaten aus den fehlgeschlagenen Aufrufen und fragt den Agenten (am Ende seiner nächsten Antwort) nach Lektionen; du bearbeitest, genehmigst oder lehnst sie dort ab, und genehmigte Lektionen werden von jedem Fab product beim Start gelesen. Rezepte, die aus einem Fab product gespeichert wurden, gelten sofort als bestätigt. Neben Materialien gibt es einen Rezepttyp **mechanics** für eigenständige Geräte, Spielmechaniken und ganze Map-Templates: `fab_lab.py draft-recipe <project> "<name>"` entwirft es aus dem Produkt (Verse-Dateien mit ihrem Code, die Editor-Aufrufe, die funktioniert haben), der Agent fügt Geräte, Einstellungen, Verkabelung, Assets und die Verifizierung hinzu und speichert es mit `skills_lib.py recipe-add mechanics`. Um eines neu zu erstellen, frage danach beim Namen oder führe `skills_lib.py recipes mechanics <keyword>` aus. Das Kit bereitet diese Rezepte selbst aus dem Verse-Code vor (für ein Fab product, wenn die Konsole es liest, für eine Map bei jedem Sitzungsstart). Auf der Knowledge-Seite hat jedes gelernte Rezept **Share in the kit** oder **Keep private**: nur die, die du teilst, werden von `publish.ps1` (`tools/collect_recipes.py`, Privatsphäre geprüft) in die offiziellen Rezepte des Kits aufgenommen, sodass jeder Benutzer sie mit dem nächsten Update erhält. Ein geteiltes Rezept ist öffentlich, inklusive seines Verse-Code, unter der MIT-Lizenz des Kits. Rezepte wandern auch wie Lektionen durch die Community: **Send to the community** öffnet einen GitHub-Vorschlag, den du selbst fertigstellst; was andere geteilt haben, kommt mit einem Kit-Update in einem Posteingang auf der Knowledge-Seite an, wird erneut geprüft und erst nach deiner Genehmigung verwendet. Erfordert das Profil-Update (`update-my-profile.cmd`) und eine neue Sitzung.

Funktioniert nicht: die Befehle, die mit dem Projekt-Grundgerüst kommen (`/verse-check`, `/handoff`, `/devlog`, `/jam-check`, `/concept-card`) und der `Claude/docs/` Speicher zwischen Sitzungen. Diese gehören zu einer Map.

## Namen innerhalb der Assets

Der Editor merkt sich, von wo eine Datei importiert wurde, daher kann eine Textur einen Windows-Benutzernamen oder den Namen eines deiner anderen Projekte enthalten. Vor jedem `check` und `zip` ersetzt das Kit diese Namen durch Sternchen gleicher Länge (die Dateigröße ändert sich nicht), bewahrt das Original in deinem Profil außerhalb des Projekts auf und sagt, was es bereinigt hat; in seinen eigenen Berichten wird der Name als `***anonymized***` geschrieben. Nichts anderes in einem Asset wird berührt.

**Datenschutzregel (DSGVO).** Die Verordnung (EU) 2016/679 (die DSGVO, in Kraft in der Europäischen Union) verlangt, nur die personenbezogenen Daten zu verarbeiten, die benötigt werden (Datenminimierung, Artikel 5(1)(c)); ein Windows-Benutzername, eine E-Mail-Adresse oder ein Pfad zum Heimatordner in einer Datei, die du teilst, sind personenbezogene Daten. In jedem Text, den das Kit schreibt (Berichte, Auflistungen, Dokumente, Logs, Commit-Nachrichten), wird ein persönlicher Bezeichner als `***anonymized***` geschrieben. In deinen eigenen Binär-Assets, wo die Länge des Textes sich nicht ändern darf, wird der Name mit Sternchen derselben Länge überschrieben (die Datei behält ihre Größe). Die Regel gilt NUR für deine eigenen Dateien: Assets, die von Epic erstellt wurden (Bibliotheken, Vorlagen, Fortnite- und Engine-Inhalte), werden niemals berührt, um Probleme mit dem Editor und mit der Validierung von Epic zu vermeiden. Anonymisierte Daten fallen nicht unter die DSGVO (Erwägungsgrund 26). Dies ist keine Rechtsberatung.

## Was Epic bei einem Fab Upload verlangt

Aus der Fab-Dokumentation von Epic: keine Python-Skripte im Archiv; Asset- und Ordnernamen nur mit Buchstaben, Ziffern und Unterstrich; Pfade nicht länger als 140 Zeichen, unter Einbeziehung des obersten Projektordners; keine `Saved` oder `Intermediate` Ordner; teste das Paket in einem sauberen Projekt; Software und Assets von Drittanbietern müssen in der Auflistung deklariert sein; ein Titel von etwa 30 Zeichen oder weniger. Epic gibt keine Bildgrößen für die Auflistung vor, prüfe also die aktuellen Fab-Seiten, bevor du Bilder erstellst.

## Ordnerstruktur, der der Agent folgen muss

Innerhalb von `Content/<Product>/` hat jeder Asset-Typ einen eigenen Ordner, und das Kit prüft dies selbst (Station 1, kein manuelles Abhaken). Beispiel aus einem fertigen Produkt:

```
CurrencySystem/
  Documentation/  FabListing/
  Material/  (CustomizableMaterial, Glint, MaterialInstance, UI_C, ui_Font)
  Texture/  Widget_ui/  Player_ui/  Verse_device/  custom_popups/  Custom_mat/
```

- **Kein Asset liegt lose** im Produktordner, und **kein Ordner vermischt Typen** (ein Widget zwischen Materialien). Der Typ wird anhand des Epic-Präfixes gelesen: `M_`, `MI_`, `MF_` für Materialien, `WBP_` für Widgets, `T_` für Texturen, `SM_` für Meshes, `BP_` für Blueprints. Namen ohne bekanntes Präfix werden nicht beurteilt.
- **Jedes Verschieben oder Umbenennen hinterlässt einen Redirector.** Der Agent führt direkt danach *Fix Up Redirectors* auf dem Produktordner aus. Das Kit findet Überreste in den Dateien und lässt den Punkt "No redirectors left in the folders" fehlschlagen, wobei es jeden einzelnen benennt.
- Beide Regeln stehen auch im Starttext der Agentensitzung und im `fab-product` Skill (Regeln 12 und 13).

## Dokumente: Map und Fab im Vergleich

| | Map-Projekt | Fab-Produkt |
|---|---|---|
| Kit im Projekt installiert | Ja | **Nein, niemals** |
| Projektdokumente | `Claude/docs/` (spec, status, roadmap, bugs, map, handoff, dev log) | `Documentation/` und `FabListing/` (erstellt durch `fab_pack.py docs`) |
| Zielgruppe der Dokumente | Du und die Agenten | Der Kunde und das Fab Listing |
| Verse-Header | Zusammenfassung, Datum, Version; Änderungen im Log | Gleiche Regel für den Code, den du schreibst |
| Python- und Kit-Dateien im Paket | Harmlos | **Verboten** |

## Die Status-Seite eines Fab-Produkts (1.123)

Bei einem Fab-Produkt zeigt die Docs-Seite nicht den Verlauf einer Map. Ihre Pfeile sind die acht Stationen der unten stehenden Checkliste, jeweils mit der Anzahl der grünen Häkchen; der Balken darunter ist das Urteil (Prozentsatz, Bestanden, Fehlgeschlagen, Zu erledigen, deine Prüfungen); ein Klick auf eine Station listet deren Prüfungen mit dem Status, dem Zuständigen, dem Nachweis und dem zu tun. Eine fehlgeschlagene Prüfung färbt die Station rot. Um eine eigene Prüfung abzuhaken oder die UEFN-Validierung einzufügen, verwende die Checklist-Seite.

## Die Checklist-Seite

In der Konsole eines Fab-Produkts erscheint ein Tab **Checklist** (andere Projekte haben diesen nicht). Er gruppiert jede Prüfung in acht Stationen: Project, Content, Build (Verse-Build, UEFN-Validierung und die mit `/performance` in einer Spielsitzung gemessene Performance), Listing, Docs (README, AUTHOR, SETTINGS, Listing- und Drittanbieter-Erklärung, jeweils mit TODO-Anzahl), Extra (Speicherberechnung und ein privater Release, eine weitere Validierungsrunde), Zip und Submit. Texturen werden vom Kit aus dem geöffneten Editor gelesen; Prüfungen, die nicht zutreffen (Audio ohne Sound, Geräte und Spielschleife ohne Verse-Code), überspringen sich selbst. Jede Zeile sagt, was das Kit geprüft hat und was zu tun ist; das Label gibt an, wer es prüft: das Kit, der Editor (ein Protokoll von UEFN), du oder "extra" (eine Prüfung, die nach einer Ablehnung hinzugefügt wurde). Das Urteil zeigt NOT READY, solange etwas den Upload blockiert, zusammen mit einem Balken und dem Prozentsatz der bestandenen Prüfungen.

Zeilen, die nur du beurteilen kannst, haben ein Kästchen: Hake es ab, wenn du die Prüfung durchgeführt hast. Für die UEFN-Validierung führe sie in UEFN mit **Skip Fix-up** aus, kopiere die Ausgabe und füge sie in das Kästchen von Station 3 ein; das Kit zählt Fehler und Warnungen und behält das Protokoll. Starte die Seite mit `fab_lab.py console <project>`, wie bei den Lektionen. Im Projekt wird nichts geschrieben.

![Die Checklist-Seite eines Fab-Produkts (Demodaten)](images/shot-fab.png)

## Der Fab-Helfer (Version 1.109)

Frag im Chat nach dem **fab-product** skill, oder führe den Helfer selbst aus. Er liegt in deinem Profil (`~/.claude/hooks/fab_pack.py`), niemals im Projekt, und benötigt kein kit im Projekt.

| Befehl | Was er macht |
|---|---|
| `python fab_pack.py check "<project>"` | Prüft das Paket gegen die Regeln von Epic und listet auf, was den Upload blockiert, sowie Warnungen und Notizen. Pfade werden als `<ProjectName>/Content/<path>` gezählt. |
| `python fab_pack.py docs "<project>"` | Zeigt, welche Dokumente er erstellen würde. Füge `--apply` hinzu, um sie zu schreiben. |
| `python fab_pack.py grid "<images folder>" [out.png]` | Legt die Bilder eines Ordners (die Aufnahmen für das Listing) in ein Panorama-Raster auf einem einfarbigen Hintergrund. Optionen `--cols`, `--size`, `--bg`. Benötigt Pillow. |
| `python fab_pack.py zip "<project>"` | Schreibt `<ProjectName>.zip` neben das Projekt, ein oberster Ordner, ohne `.py`, `Saved`, `Intermediate` oder kit Dateien. Er verweigert dies, während Namen oder Pfade falsch sind. |

### Verse Dateistil

In einem Fab Produkt beginnt jede Verse Datei mit einem manuellen Header (was sie macht, warum sie nützlich ist, schnelles Setup, gut zu wissen, Version und Datum) und beendet den Header mit deinem Signaturblock: Autor, ASCII-Art und Links. Speichere den Block einmal aus einer fertigen Datei mit `python fab_pack.py signature save <file>` (er wird in deinem Profil gehalten, niemals in einem Projekt); `python fab_pack.py header <Name>` druckt einen neuen Header damit, und `check` warnt, wenn ein Header einen Teil oder die Signatur vermisst. Dies gilt nur für Fab Produkte, nicht für Maps.

### Wo die Dateien hinkommen

Fab will das **ganze Projekt gezippt**, also liegt jede generierte Datei innerhalb von `Content`, in dem Ordner, der die Assets des Produkts enthält (`Content/<Product>/`). Der Helfer wählt den Content-Ordner mit den meisten Dateien (niemals `Collections`, `Developers` oder eine Drittanbieter-Bibliothek wie `VerseUIKit`); verwende `--product NAME`, um einen anderen zu wählen. Falls eine ältere Version `Documentation/` oder `FabListing/` neben `Content` hinterlassen hat, verschiebt `docs --apply` diese hinein (nichts wird überschrieben) und benennt `third-party.md` in `third_party.md` um, da Namen innerhalb des Archivs keinen Bindestrich enthalten dürfen.

### Die zwei Ordner

- **`Documentation/`** (innerhalb von `Content/<Product>/`, reist mit dem Produkt): `README.md` (Setup und Nutzung, mit TODO Feldern für dich), `SETTINGS.md` (generiert aus den `@editable` Einstellungen, ihren Standardwerten und der `#` Notiz darüber, plus der Zusammenfassung jeder Verse Datei; wird nur regeneriert, solange sie noch die generierte Markierung trägt, damit deine manuellen Bearbeitungen erhalten bleiben).
- **`FabListing/`** (ebenfalls innerhalb von `Content/<Product>/`: Fab nimmt das ganze Projekt, also reisen die Listing-Texte im Archiv mit; kopiere sie in das Portal): `listing.md` (Titel, Beschreibung, Tags, technische Details), `third_party.md` (Assets und Bibliotheken zur Deklaration, zum Beispiel Epics Verse UI Kit). Die Listing-Bilder werden von Hand gemacht.

Existierende Dokumente werden niemals überschrieben. Nichts wird ohne `--apply` geschrieben.

### Bilder für das Listing

Mache die Aufnahmen im Editor (der skill nutzt die Rezepte (bewährt auf einem früheren UEFN) und den Lab-Guard), behalte sie als PNG in `FabListing/images/`, dann führe `grid` aus, um das Panoramabild zu erstellen. Epic gibt keine Bildgrößen vor: prüfe die aktuellen Fab-Seiten, bevor du `--size` wählst.

### Nicht Teil des kits

Das Kürzen von zu langen Pfaden und das Prüfen von Drittanbieter-Lizenzen erfolgt von Hand: `check` listet die Pfade über dem Limit und die Drittanbieter-Inhalte auf, und du entscheidest, was umbenannt oder deklariert werden muss.
