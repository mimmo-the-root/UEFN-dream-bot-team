<!-- i18n: lang=de source=docs/manual/epic-ai-megajam.md reviewed=no srcsha=38138f06b6ff -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# 2026 Epic AI MegaJam

Wie das Kit bei [dem 2026 Epic AI MegaJam](https://itch.io/jam/2026-epic-ai-megajam) hilft, was wir dafür in Version 1.108 hinzugefügt haben und was Epics offizielle Regeln von dir verlangen. Epics Ankündigung findest du auf [unrealengine.com](https://www.unrealengine.com/news/2026-epic-ai-megajam). Dieses Kapitel fasst die am 22. Oktober 2026 veröffentlichten offiziellen Regeln zusammen; die Regeln selbst haben immer Vorrang, lies sie also, bevor du beginnst.

## Die Termine in deiner Ortszeit

Der Wettbewerb läuft vom 12. November 2026, 12:00 Uhr Eastern Time, bis zum 15. November 2026, 20:59 Uhr Eastern Time. In Rom entspricht das dem 12. November um 6:00 Uhr bis zum 16. November um 2:59 Uhr. Das Thema wird zu Beginn im Livestream von Epic und auf X bekannt gegeben. Die **What's new**-Seite der Agent Console enthält einen Live-Countdown in deiner Ortszeit: zuerst bis zum Start, dann bis zur Deadline. Die Termine stehen in einer Zeile (`JAM`) oben im Skript der Seite.

## Was die Regeln über AI sagen und wo das Kit hineinpasst

AI ist erlaubt, sowohl für die Entwicklung des Spiels als auch innerhalb des Spiels. Die wichtige Zeile betrifft das Timing:

- **Vor dem Jam erlaubt:** AI-Tools, Agenten-Konfigurationen, MCP-Einstellungen, Prompt-Bibliotheken und Skripte. Genau das ist das Kit: installiere es, lerne es und teste es vor dem 12. November auf einer Test-Map.
- **Muss während des Jam erstellt werden:** alle Spielinhalte, d. h. Gameplay, Level und Art (zugekaufte Assets, die du deklarierst, sind die Ausnahme). Epic kann nach deinen vorbereiteten AI-Materialien oder deinem Versionsverlauf fragen, um dies zu prüfen.
- **Eine Person reicht ein.** Der Beitrag muss von einem Teilnehmer eingereicht werden, nicht von einem AI-Agenten.
- **Die Nutzung von AI ändert die Bewertung nicht.** Wie viel AI du genutzt hast, wird nur zum Kontext gelesen.

Also: Starte das Spiel, wenn der Jam beginnt. Bringe keine bestehende Map oder deren Gameplay mit.

## Wobei das Kit hilft

- **Ein Team von Agenten**, das zuerst plant, Verse schreibt und zwei Überprüfungen besteht, bevor eine Änderung als erledigt gilt. Siehe *Your team*.
- **Das UEFN MCP, gemappt, mit Rezepten, die in einem früheren UEFN bewiesen wurden** (noch keine im aktuellen Build), mit einem Schutz gegen Aufrufe, die zu viel speichern oder löschen. Siehe *The UEFN MCP engine*.
- **`/verse-check`** kompiliert das Projekt und meldet: sauber, Fehler oder nicht analysiert.
- **Speicher zwischen Sitzungen** in `Claude/docs/` und `/handoff` für eine frische Sitzung.
- **Skills** für Verse, Devices, UI, Niagara, Materialien und Retention. Siehe *Skill catalog*.

## Was wir für den Jam hinzugefügt haben (Version 1.108)

| Was | Was es für dich tut |
|---|---|
| Neues Projekt-Frage | Ein neues Projekt fragt: Map oder Fab-Produkt? Eine Map erhält das Kit mit wenigen Klicks. Siehe *A UEFN map project* und *A Fab product project*. |
| Verse-Header ohne Historie | Jeder Header behält eine aktuelle englische Zusammenfassung, das echte Datum und die Version. Änderungen gehen in ein Log. |
| `verse-changes.jsonl` | Eine Zeile pro Änderung: Datei, Zusammenfassung, Grund, Ergebnis. Sie speist das Dev-Log und ist eine Aufzeichnung, wie das Spiel während des Jam gewachsen ist. |
| `/concept-card` | Bewertet eine Idee mit Epics sieben Bewertungskriterien sowie Machbarkeit und Umfang. Siehe unten. |
| `/devlog` | Erstellt das Dev-Log aus den Logs. Es ist das, wonach der Glass Box-Preis fragt. |
| `/jam-check` | Überprüft Verse-Header, Asset-Namen, Pfadlänge, Dev-Log und Concept-Card, dann listet es auf, was nur du bestätigen kannst, basierend auf den Regeln. |
| Jam-Countdown | Auf der What's new-Seite, in deiner Ortszeit, mit einem Link zur Jam-Seite. |

## Wie die Jury bewertet und wie `/concept-card` dem folgt

Qualifizierte Beiträge werden nach sieben Kriterien mit bis zu 5 Punkten bewertet: Ambition und Innovation, Nutzung des Wettbewerbsthemas, Spaßfaktor, Gameplay, Grafik, Level-Design und Audio. Ambition und Innovation wird am Beitrag selbst beurteilt, und der Umfang der offengelegten AI erhöht oder verringert dies nicht. Bei einem Gleichstand werden die punktgleichen Beiträge erneut bewertet, wobei der Spaßfaktor doppelt zählt.

`/concept-card` verwendet dieselben sieben, jeweils mit 1 bis 5 Punkten bewertet, als **70 seiner 100 Punkte**. Bewerte, was die Idee realistisch erreichen kann, nicht einen Traum. Das Thema wird am 12. November bekannt gegeben, also lässt du es vorher weg: Die Karte skaliert die anderen sechs und sagt, dass das Thema noch nicht bewertet wird. Ein Themen-Score von 1 bedeutet, dass die Idee das Thema ignoriert, was die Regeln nicht erlauben, also lautet das Urteil "wähle eine andere Idee".

Die anderen **30 Punkte sind unsere zwei eigenen Prüfungen**, je 15: **Machbarkeit** (können UEFN und Verse das wirklich leisten) und **Umfang** (5 bedeutet klein, einfach in den verbleibenden Tagen fertigzustellen). Die Jury bewertet diese nicht, aber eine Idee, die nicht fertiggestellt werden kann, erzielt nichts. Eine 1 in einem der beiden ergibt niemals ein schlichtes "baue es". Urteil: 75 oder mehr, baue es; 55 bis 74, baue es nur mit einem kleineren Umfang; unter 55, wähle eine andere Idee.

## Preise, die du anstreben kannst

Pro Kategorie ein Hauptpreis und ein Modifikatorpreis pro Beitrag. Die UEFN-Hauptpreise sind $7.500, $5.000 und $2.500 für die ersten drei Plätze. Modifikatorpreise von jeweils $2.500 (Best Team $5.000) umfassen **Solo Driver** (bestes Spiel von einem Entwickler), **Best Team** (zwei oder mehr), **Render Royalty** (beste Grafik), **Pocket Powerhouse** (bestes Mobile-Spiel), **Glass Box** (bestes Dev-Log, mit dem Beitrag eingereicht) und **Walkie-Talkie** (bestes narratives UEFN-Spiel mit LLM-gesteuerten Charakteren, die mit der UEFN-Konversationsfunktion erstellt wurden). Zuschüsse zur Fortführung der Entwicklung von bis zu $50.000 können danach nach Epics Ermessen angeboten werden und sind keine Wettbewerbspreise. Die Gewinner werden um den 29. Januar 2027 benachrichtigt.

## Was einzureichen ist, laut den Regeln

- Ein **privater Versionscode** deiner Insel, erstellt während des Wettbewerbszeitraums: der finale Build, der bewertet werden soll. Live-Inselcodes und Playtest-Codes werden nicht akzeptiert, und spätere Updates werden nicht bewertet.
- Ein **Video** von 30 bis 60 Sekunden aufgenommenem Gameplay, 1920x1080 oder höher.
- Alles in **Englisch**: In-Game-Text, Audio, das Video und die Informationen zur Einreichung.
- Ein Spiel, das **das Thema nutzt**, geeignet für Spieler ab 13 Jahren (Teen), ohne Marken oder Logos außer dem Developed in Fortnite Logo.
- Ein **Team von 1 bis 5 Personen**, mit Namen und E-Mails und einem Teambesitzer, sowie eine Einreichung pro Team. Teilnehmende müssen 18 Jahre oder älter sein, ein Epic-Konto besitzen und in einem teilnahmeberechtigten Land leben.
- **Beschaffte (nicht-originale) Assets**, die bei der Einreichung vermerkt sind, mit Lizenzen, die du selbst geklärt hast. Diese werden nicht bewertet, und KI-generierte Inhalte zählen nicht als beschafft.

## Deine ersten Stunden am Thementag

Die Schritte sind dieselben wie unter *Ein Arbeitstag*, Abschnitt "Starting a new game: from the idea", mit den zusätzlichen Regeln des Jams.

1. **Vor dem 12. November**: Installiere das Kit und teste es auf einer Test-Map zum Wegwerfen. Wenn du das leere Projekt erstellst, das du für den Jam verwenden wirst, lass es leer: kein Gameplay, Level oder Art, da alle Spielinhalte während des Wettbewerbs erstellt werden müssen. Wenn du unsicher bist, lies die Regeln.
2. **Wenn das Thema bekannt gegeben wird**, öffne das leere Projekt aus seinem `Content` Ordner, antworte **map** und lass das Setup abschließen.
3. **Sammle Ideen** und gib Claude das Thema dazu: entweder deine eigenen ("ein Rhythmusspiel in einem lebendigen Museum") oder "gib mir 5 Ideen, die das Thema '...' nutzen, klein genug für ein Zweierteam in drei Tagen". Frage nach Variationen, bis zwei oder drei sich richtig anfühlen.
4. **Bewerte sie** mit `/concept-card`. Jetzt zählt das Thema. Wähle eine aus, die 75 oder mehr Punkte erreicht, oder kürze die beste, bis sie es tut.
5. **Erstelle den Plan**: Frage nach **project-bootstrap**, beantworte die Fragen in wenigen Zeilen, lies dann `ROADMAP.md` und behalte nur das, was die erste spielbare Version benötigt. Setze den Rest unter "out of scope".
6. **Baue**, mit häufigem `/verse-check`. Verbringe maximal eine Stunde mit den Schritten 3 bis 5: Die Tage, die du hast, sind für das Spiel gedacht.

## Ein empfohlener Weg durch den Jam

1. **Vor dem Thema** (jetzt bis 11. November). Installiere das Kit, führe `/kit-doctor` aus, teste es auf einer Test-Map zum Wegwerfen, damit du weißt, wie sich die Agents und die Konsole verhalten. Starte das Spiel nicht.
2. **Thementag.** Führe `/concept-card` für zwei oder drei Ideen aus, jetzt mit bewertetem Thema, und wähle eine aus, die 75 oder mehr Punkte erreicht.
3. **Bautage.** Plane in `ROADMAP`, baue, führe häufig `/verse-check` aus. Jede Änderung landet ohne zusätzlichen Aufwand im Log.
4. **Vor der Einreichung.** Führe `/devlog` aus, dann `/jam-check`, und gehe die Liste, die es ausgibt, selbst durch.

## Was nur du bestätigen kannst

Das Kit prüft, was es in deinen Dateien sehen kann. Es kann nicht den privaten Versionscode, das Video, die Lizenzen oder ob deine Idee das Thema würdigt, kennen, daher listet `/jam-check` diese aus den Regeln für dich auf, damit du sie abhaken kannst. Der Teil "How AI was used" im Dev Log ist dein eigener Bericht darüber, was du entschieden hast: Das Kit schlägt einen Entwurf vor und du korrigierst ihn.
