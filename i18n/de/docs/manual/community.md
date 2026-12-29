<!-- i18n: lang=de source=docs/manual/community.md reviewed=no srcsha=598b2c152be1 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Community

Teile, was deine Maps dich gelehrt haben, und erhalte, was die Maps aller anderen gelehrt haben. Freiwillig, standardmäßig aktiviert (nichts wird gesendet, bevor du einen Button drückst), nur Lektionen.

## Was geteilt wird und was niemals

Geteilt, eine Lektion nach der anderen und nur nachdem du **Contribute** drückst: das Genre, der Map-Typ, der Abschnitt und die drei Zeilen der Lektion (Aussage, Bedingung, Aktion). Dein GitHub Name erscheint im Pull Request.

Niemals geteilt: Map-Namen, Verse Code, Geräte, Blueprints, Insel-Codes, Notizen, Beweise und Aufgaben-IDs. Sie bleiben auf deinem Computer. Das Kit sendet von sich aus nichts.

## Nur Lektionen aus einer veröffentlichten Map

Eine Lektion kann nur geteilt werden, wenn sie auf einer **veröffentlichten** Map gelernt wurde. Das Kit prüft, ob das Projekt einen Insel-Code hat und ob Epic öffentliche Daten dazu bereitstellt. Eine Lektion aus einer Map, die nicht veröffentlicht ist, bleibt auf deinem Computer, und der Contribute Button erklärt, warum. Wenn die Map veröffentlicht wird, werden die Lektionen teilbar. Die Prüfung wird für einen Tag zwischengespeichert und läuft beim Start einer Sitzung; die Knowledge Seite und die What's new Seite zeigen die Antwort und den Grund an.

## So trägst du bei

1. Auf der Knowledge Seite, Tab **Community**, prüfe, ob *Contribute to the community* aktiviert ist und speichere einmalig deinen GitHub Namen (er kommt in den Dateinamen, du musst also nie etwas umbenennen).
2. Öffne den Tab **To share** und drücke **Contribute** neben einer Lektion oder einem Rezept, das *Ready* ist. Du siehst das exakte JSON, das deinen Computer verlassen würde, und GitHub öffnet sich mit dem bereits ausgefüllten Dateinamen, Titel und der Beschreibung: du klickst nur noch. Jedes Element durchläuft die gleichen Zustände: *Collected* (wartet, der Grund wird angezeigt) → *Ready* → *Shared*; **Keep private** nimmt es jederzeit heraus, bevor es geteilt wird (**Make shareable** bringt es zurück).
3. Drücke **Open GitHub**. Die Seite für neue Dateien öffnet sich mit der ausgefüllten Lektion. Drücke auf GitHub *Propose new file*. GitHub öffnet einen Pull Request von deinem eigenen Account.

> **Note** Mit dem Vorschlagen der Datei stimmst du zu, dass die anonymisierte Lektion unter der Repository-Lizenz Teil des Kits wird und dass dein Handle genannt wird.

## Was als Nächstes passiert

Eine automatische Prüfung liest den Pull Request: nur deine Lektionsdatei, ein gültiges Format und eine Überprüfung auf alles, was versucht, einen Assistenten anzuweisen. Nichts wird gelöscht. Eine Lektion durchläuft vier Ebenen: geprüft (screened), Hypothese, bestätigt, archiviert. Eine einzelne Lektion wird als Hypothese veröffentlicht, markiert mit "to verify". Zwei verschiedene Entwickler, die dieselbe Lektion senden, oder die Entscheidung des Maintainers, führen zur Bestätigung. Ein Kurator-Agent bereitet einen wöchentlichen Vorschlag vor, und der Maintainer validiert ihn vor einem Release.

Du erhältst Community-Lektionen und Rezepte mit den Kit-Updates. Sie warten auf dem Tab **To approve** deiner Knowledge Seite, genau wie deine eigenen: nichts wird verwendet, bevor du es genehmigst, und ein genehmigtes Element verlässt die Liste. Ein Rezept enthält Verse Code, der von anderen Leuten geschrieben wurde, also lies es, bevor du es genehmigst.

## Rezepte

Ein **recipe** ist die Anleitung, wie man etwas neu erstellt (ein Gerät, eine Mechanik, eine Map-Vorlage, ein Material), Schritt für Schritt, mit dem zugehörigen Verse Code. Das Kit bereitet deine Rezepte selbstständig aus dem Verse Code deiner Maps und Fab Produkte vor. Ein Rezept geht von selbst ins Kit (öffentlich, mit seinem Code, unter der Repository-Lizenz), es sei denn, du drückst **Keep private** in **To share**. Ein Rezept, das du geteilt hast, kann auf die gleiche Weise wie eine Lektion an die Community gesendet werden, und eines, das aus der Community eintrifft, wird auf Links, Geheimnisse und alles, was einen Assistenten anweist, geprüft.

## Für den Maintainer

Der Maintainer sendet seine eigenen Lektionen und Rezepte nicht über GitHub. `publish.ps1` nimmt sie direkt aus seinem Profil: die Rezepte, die er nicht privat gehalten hat, schließen sich den offiziellen Rezepten an, und die Lektionen, die er nicht privat gehalten hat, werden zu Community-Packs des Repos (`genre/<skill>/community/`). Beide werden auf Datenschutz geprüft, und eine Datei mit Funden wird übersprungen und gemeldet. Ein Skill von dir, der noch nicht im Kit ist, wird beim Release als Ganzes aufgenommen (der Knowledge Tab markiert ihn als *new*); einer, der bereits vorhanden ist, erhält nur seine Lektionen. Nach dem Release erhalten die Benutzer sie unter **To approve**. Auf dem Lessons Tab zeigen die Spalte *In the kit* und der Filter *Not in the kit yet*, was bereits veröffentlicht wurde.

## Reputation

Dein Handle wird bei deinen Lektionen angezeigt. Der Punktestand wächst, wenn deine Lektionen bestätigt werden (3 Punkte, und 1 weiterer für jeden anderen Ersteller, der dieselbe Lektion gesendet hat), und sinkt, wenn eine widerrufen wird (5 Punkte). Neue Handles beginnen bei Null und erhalten die strengeren Prüfungen. Es gibt keine Level oder Abzeichen, nur den Punktestand.

## Eine falsche Lektion melden

Verwende **Submit an issue** auf der What's new Seite oder das *Wrong community lesson* Formular auf GitHub. Eine Lektion, die falsch oder unsicher ist, wird widerrufen und verlässt beim nächsten Update die Skills aller Benutzer.

## Eine Übersetzung korrigieren

Auf der Seite Skills, Abschnitt **Community**, schlägt **Einen Text korrigieren** eine bessere Formulierung für eine Beschriftung der Oberfläche oder einen Handbuchtext vor, in jeder Sprache des Kits. Du siehst genau, was gesendet wird, und öffnest dann GitHub mit deinem Konto; nichts geht von selbst hinaus, und der Betreuer gibt es vor der Veröffentlichung frei.
