<!-- i18n: lang=de source=docs/manual/glossary.md reviewed=no srcsha=d761d39a07a4 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Glossar

Kurze Definitionen der Wörter, die dieses Handbuch verwendet.

## ***anonymized***
Das Wort, das das Kit anstelle eines persönlichen Identifikators (ein Windows-Benutzername, eine E-Mail-Adresse, ein lokaler Pfad) in Berichten, Dokumenten und Protokollen schreibt, gemäß dem DSGVO-Prinzip (Verordnung (EU) 2016/679) der Datenminimierung. Bei Binär-Assets wird der Name mit Sternchen gleicher Länge überschrieben. Es gilt nur für deine eigenen Dateien, niemals für von Epic erstellte Assets.

## Agent
Ein Helfer mit einer engen Aufgabe und eigenen Anweisungen, zum Beispiel der Coder- oder der QA-Agent. Agenten sind Dateien in `~/.claude/agents/`. Siehe [Your team](ch:your-team).

## Aura
Die Akzentfarbe der Konsole (sechs Auswahlmöglichkeiten, die mit kleinen Würfeln unter dem Titel ausgewählt werden). Statusfarben sind niemals Teil davon.

## Blueprint
Was das Kit darüber gelernt hat, wie eine Map deiner Art aufgebaut ist: Layout, Spielschleife, Geräte und deren Verkabelung, Regeln mit beobachteten Zahlen, Baureihenfolge. Wird innerhalb der Genre-Skill gespeichert und neu geschrieben, wenn sich deine Map ändert.

## Console
Die lokale Webseite unter `http://127.0.0.1:8765/`, die zeigt, wie die Agenten arbeiten. Siehe [The console](ch:the-console).

## Constitution
Die einseitigen Regeln eines Spiels, geschrieben von `/game-plan` in `CONSTITUTION.md`: Prinzipien mit ihrer Begründung, verbotene Wörter, Namen und Budget sowie der Self-healing-Block. Ein Plan oder eine Aufgabe, die dagegen verstößt, ist ein KRITISCHER Befund. Siehe [From an idea to a playable game](ch:from-idea-to-game).

## Content folder
Der `Content/`-Ordner eines UEFN-Projekts. Claude Code wird hier gestartet, und die Projektdateien des Kits befinden sich darin.

## Curator
Ein Schritt in der Community-Pipeline, der vorschlägt, welche Lektionen befördert werden sollen. Der Maintainer validiert jeden Vorschlag vor einer Veröffentlichung. Siehe [Community](ch:community).

## Doctor
`/kit-doctor`, ein Befehl, der die Integrität der Kit-Dateien eines Projekts überprüft.

## Drift
Der Konsolen-Button, der die Aura von selbst von einer Farbe zur nächsten verblassen lässt.

## Five needs
Was `/kit-doctor` in einem Projekt überprüft: Anweisungen, Status, Verifizierung, Umfang und Übergabe.

## Game spec
`GAME-SPEC.md`, geschrieben von `/spec`: die Idee, die Schleife, die Geschichten, die Erfolgskriterien und die Risiken. Es sagt, was das Spiel ist und warum, niemals wie es gebaut ist. Nicht das Gleiche wie `SPEC.md`, die aus existierendem Code abgeleitet wird.

## Genre
Eines der offiziellen Discover-Genres von Epic. Das Kit bittet dich, das Genre und den Map-Typ zu bestätigen, bevor es irgendetwas speichert.

## Hook
Ein Befehl, den Claude Code von selbst ausführt, wenn ein Ereignis eintritt, wie zum Beispiel das Ende eines Playtests.

## Kit
Dieses gesamte Paket: Agenten, Skills, Regeln, Projekt-Gerüst und Konsole.

## Lesson
Eine kurze, allgemeine Erkenntnis, die aus einer Map gewonnen wurde, mit einem Vertrauensgrad. Du genehmigst, bearbeitest oder lehnst jede einzelne ab. Siehe [Skills and lessons](ch:skills-and-lessons).

## Loop (MVP)
Das spielbare Minimum eines Spiels in fünf Zeilen: Aktion, Regel, Belohnung, Ende, Wiederholung (warum du wieder spielst). Die erste Geschichte der Spec ist die Schleife selbst.

## Map type
Ein freier Name für die Art der Map innerhalb eines Genres, wie zum Beispiel Säulen oder Checkpoint-Rennen.

## MCP
Model Context Protocol, die Art und Weise, wie Claude mit einem laufenden UEFN-Editor spricht. Der Server lauscht auf Port 8000. Siehe [The MCP engine](ch:mcp-engine).

## Pilot demo
Chicken Roundup, ein vollständiges Beispiel (Spec, Constitution, Plan, Aufgaben, Playtest-Checkliste), das mit dem Kit geliefert wird. `/demo` (oder `/demo --auto`) führt es in einem neuen, leeren Testprojekt aus, niemals in deiner echten Map.

## Pixel wave
Eine kurze Welle aus kleinen, durchscheinenden Würfeln, die über ein Panel läuft, wenn sich dessen Daten ändern.

## Plan
`PLAN.md`, geschrieben von `/game-plan`: pro Geschichte die Geräte, Verse-Dateien, Assets, manuelle Schritte, Baureihenfolge und die Aufgabe, die das jeweilige Risiko reduziert.

## Plan first
Die Regel, dass kein Code geschrieben wird, bevor eine Aufgabe mit Akzeptanzkriterien in `ROADMAP.md` offen ist.

## Published map
Eine Map, die einen Insel-Code auf der Seite von Epic hat. Nur Lektionen aus einer veröffentlichten Map können mit der Community geteilt werden.

## Readiness
Eine ehrliche Zahl von 100 auf der Score-Seite: nur bewiesene Arbeit zählt.

## Recipe
Wie man etwas (ein Gerät, eine Mechanik, eine Map-Vorlage, ein Material) Schritt für Schritt neu aufbaut, mit seinem Verse-Code. Nicht dasselbe wie eine Lektion: eine Lektion ist eine kurze Regel. Siehe [Community](ch:community).

## Restore point
Ein Snapshot deines Verse-Codes und deiner Dokumente, der mit `/restore-point` erstellt wurde.

## Second brain
Ein Ordner mit reinen Textdateien (ein Obsidian-Vault) außerhalb eines Projekts, der von `second-brain-librarian` gepflegt wird. Er enthält, was funktioniert hat, was nicht, die Lektionen und das eigene Wissen des Kits, und jedes Projekt liest ihn. Ausgeschaltet, bis du ihm einen Ordner gibst. Siehe [The second brain](ch:the-second-brain).

## Hot cache
`wiki/hot.md` im Second Brain: ein Dutzend Zeilen darüber, woran du arbeitest, was sich zuletzt geändert hat und was noch offen ist. Es ist das Erste, was in jeder Sitzung gelesen wird.

## Self-healing
Das Kit behebt kleine Fehler von selbst, nur solche auf der geschlossenen Liste in der Constitution (3 Versuche pro Fehler, 10 pro Sitzung, mit einem Restore Point und einem Rückgängigmachen). Alles Größere wird zuerst erfragt.

## Skill
Ein Ordner mit Wissen, den Claude nur liest, wenn eine Aufgabe es erfordert. Siehe [Skills catalog](ch:skill-catalog).

## Sources consulted
Der Abschnitt der Spec und des Plans, der auflistet, was der Studienschritt verwendet hat (Second Brain, Genre-Lektionen, Skills, Rezepte). "None found" ist eine ehrliche Antwort.

## UEFN
Unreal Editor for Fortnite.

## Verse
Die Programmiersprache von UEFN.
