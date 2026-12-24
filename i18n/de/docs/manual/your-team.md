<!-- i18n: lang=de source=docs/manual/your-team.md reviewed=no srcsha=68ea7e0f12a8 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Dein Team

Fünfunddreißig Agenten, jeder mit einer eng begrenzten Aufgabe, damit die Person, die schreibt, niemals diejenige ist, die freigibt.

Du musst sie dir nicht alle merken. In der täglichen Arbeit sprichst du mit Claude, und es ruft den richtigen Agenten auf. Du kannst auch einen beim Namen anfordern.

## So rufst du einen Agenten auf

- In einfachen Worten: *verwende den coder Agent, um den Respawn-Checkpoint hinzuzufügen*.
- Beim Namen, was die Übergabe garantiert: `@"coder (agent)" add the respawn checkpoint`.
- Oder beschreibe einfach die Aufgabe. Claude kann den Agenten anhand der Beschreibung auswählen.

## Der Pfad einer Aufgabe

Jede Änderung folgt denselben fünf Phasen, die live in der Konsole angezeigt werden:

1. **planner-docs** eröffnet eine Aufgabe in der ROADMAP.md mit ihren Akzeptanzkriterien.
2. **intent-gate** prüft, ob die Aufgabe konkret genug ist, um sie ohne Raten zu erstellen.
3. **coder** schreibt den Code und kompiliert ihn.
4. **intent-reviewer** prüft, ob das Ergebnis Zeile für Zeile den Akzeptanzkriterien entspricht.
5. **compliance-reviewer** prüft die mechanischen Regeln des Kits: Protokollierung, Benennung, Multiplayer-Autorität und so weiter. Erst dann markiert **planner-docs** die Aufgabe als erledigt.

> **Hinweis** Der coder schließt niemals seine eigene Aufgabe. Zwei unabhängige Prüfer müssen sie zuerst absegnen.

## Die Agenten und ihre Modelle

Kosten sind wichtig. Das Kit setzt das günstigere Modell für Aufgaben ein, bei denen es hauptsächlich um Prüfung oder Buchhaltung geht, und das stärkere Modell dort, wo Urteilsvermögen und Code erforderlich sind.

| Agent | Modell | Aufgabe |
|---|---|---|
| project-bootstrap | Sonnet | Einmalige Verwendung zu Projektbeginn: erfasst bestehenden Code oder stellt Fragen für ein neues Projekt. |
| planner-docs | Haiku | Verantwortlich für ROADMAP.md und STATUS.md. Öffnet und schließt Aufgaben. |
| intent-gate | Haiku | Prüft, ob die Aufgabe klar ist, bevor Code geschrieben wird. |
| coder | Sonnet | Schreibt und korrigiert Code in einer Kompilier- und Korrekturschleife. |
| coder-prep | Sonnet | Interner Helfer: schreibt einen unabhängigen Codebereich parallel. |
| intent-reviewer | Sonnet | Erste Prüfungsebene: erfüllt es das, was die Aufgabe verlangte? |
| compliance-reviewer | Haiku | Zweite Prüfungsebene: hält es sich an die Regeln des Kits? |
| qa-regression | Sonnet | Findet Regressionen und unentdeckte Bugs nach Änderungen und Spieltests. |
| release-gate | Sonnet | Freigabe oder Nicht-Freigabe vor einem Release, basierend auf den Dokumenten des Projekts. |
| codebase-auditor | Sonnet | Unabhängige Prüfung der gesamten Codebasis auf Anfrage. |
| skill-reflector | Haiku | Schlägt Lektionen für dein Genre nach einem echten Spieltest vor. |
| piece-orchestrator | Sonnet | Zerlegt eine große Aufgabe in kleine Stücke und führt jedes in einer neuen, kurzen Sitzung aus (`/pieces`); ein fehlgeschlagenes Stück wird erneut zerlegt (bis zu 3 Ebenen), dann auf mindestens 10 anderen freien Modellen versucht, dann übersprungen: der Lauf stoppt niemals bei einem Fehler. |
| learn-slicer | Sonnet | Intern: führt EINEN Ausschnitt des Map-Lernens aus (einen Stapel Code, eine Sammlung von Dokumenten, die Geräte, das Blueprint) mit frischem Kontext; wird nur durch `/learn-map` gestartet. |
| growth-manager | Sonnet | Alles rund um das Finden und Spielen der Map: Titel, Thumbnails, Trailer, Launch-Pläne. |
| materials-expert | Sonnet | Prüft und verwendet Materialien im Projekt wieder. |
| template-reader | Sonnet | Liest ein Epic Template, schreibgeschützt. |
| second-brain-librarian | Sonnet | Optional: führt einen gemeinsamen Obsidian Vault mit wiederverwendbaren Mechaniken. |
| second-brain-trainer | Sonnet | Optional: ein gezielter Durchlauf des Projekts, um diesen Vault zu füllen. |
| Explore | Haiku | Nur-Lese-Suche und Lesen: findet Dateien, liest Protokolle, listet Ordnerinhalte auf, fasst lange Dokumente zusammen. Verwende es anstelle eines Allzweck-Agenten (der auf dem Modell der Sitzung läuft und beim gleichen Lesevorgang etwa zehnmal so viel kostet). Es bearbeitet oder entscheidet niemals. |
| second-brain-scout | Haiku | Interner Helfer des Trainers: analysiert einen Bereich, schreibgeschützt. |

Haiku ist das leichtere, günstigere Modell; Sonnet ist das stärkere. Kein Agent nutzt Opus.

> **Tipp** Agenten, die nur prüfen, halten ihre Berichte absichtlich kurz: Ihr Bericht landet in deiner Hauptsitzung, dem teuersten Ort, um Wörter auszugeben.

## Die fünf MCP-Unteragenten

Fünf der fünfunddreißig sind Unteragenten (die drei mit „Experimentierlabor“ markierten werden nicht in deinem Profil installiert), die die praktische Arbeit über das MCP von UEFN erledigen. Du rufst sie nicht selbst auf: der `coder` ruft sie für jeweils eine eng begrenzte Aufgabe auf (etwa 15 MCP-Aufrufe, eine Antwort von höchstens 10 Zeilen) und fügt das Ergebnis zusammen. Immer nur einer von ihnen schreibt gleichzeitig, da der Editor eine einzelne gemeinsam genutzte Instanz ist.

| Unteragent | Modell | Aufgabe |
|---|---|---|
| mcp-build | Haiku | Experimentierlabor: Verse-Schreiben, `BuildAll`, Batch-Skripte in einem Wegwerf-Laborprojekt. Wird nicht zum Bau deines Spiels verwendet. |
| mcp-session | Sonnet | Play-in-Editor Rauchtest und das Protokoll-Urteil. |
| mcp-level | Sonnet | Experimentierlabor: Akteure, Geräte, Event-Bindungen, Entitäten, Meshes, Physics Assets in einem Wegwerf-Laborprojekt. Wird nicht zum Bau deines Spiels verwendet. |
| mcp-ui-assets | Haiku | Widget Blueprints, Assets und Datentabellen. |
| mcp-material-vfx | Haiku | Experimentierlabor: Materialien, Material Instances und Niagara in einem Wegwerf-Laborprojekt. Wird nicht zum Bau deines Spiels verwendet. |

## Die zehn Gebiets-Agents

Für dein eigenes Spiel besitzt jeder der zehn weiteren Agents jeweils einen Bereich der UEFN-Tools. Die Hauptsitzung (oder Cod als Koordinator) übergibt einen Schritt an den richtigen Agenten; jeder liest zurück, was er geändert hat, und antwortet in zehn Zeilen. Der Wächter des Kits lehnt ein Tool ab, das einem anderen Agenten gehört, und sagt, wem es gehört, sodass zwei Agents niemals um den Editor streiten. Lesevorgänge auf den Editor-Kern sind für alle offen.

| Agent | Modell | Besitzt |
|---|---|---|
| scene-scout | Haiku | Lesen der Szene und Assets; Szenenerfassung. Ändert niemals etwas. |
| env-builder | Sonnet | Actors, Komponenten, Ordner, Datenebenen, Kamera, PCG, Geometrie, Physik-Assets. |
| asset-builder | Sonnet | Materialien, Texturen, Datentabellen, Kollektionen, Meshes, Importe. |
| device-builder | Sonnet | Platzieren von Geräten, Eigenschaften, Event-Bindungen, Gameplay-Tags. |
| entity-builder | Sonnet | Scene Graph Entitäten, Komponenten, Prefabs. |
| verse-dev | Sonnet | Verse Build, Push, Sitzungen, Logs. |
| ui-builder | Sonnet | Widgets, View-Models, Widget-Animationen. |
| fx-audio | Sonnet | Niagara und MetaSound. |
| perf-profiler | Sonnet | Spatial Profiler und Insights-Messungen. |
| cinematics | Sonnet | Sequencer Sequenzen, Tracks, Keys. |

## Was Berichte dir sagen

Die Audit-Agents (`qa-regression`, `release-gate`, `codebase-auditor`) beenden jeden Bericht mit zwei Zeilen: was sie **überprüft** haben und was sie **nicht** überprüft haben. Ein Bestehen ist niemals still darüber, was es nicht geprüft hat.

## Einen Agenten für ein Projekt überschreiben

Erstelle einen Agenten mit demselben Namen im `.claude/agents/`-Ordner dieses Projekts. Er gewinnt dort und nur dort.

## Weniger Token verbrauchen

Die Sitzung, die schreibt, bleibt bei einem Modell (Sonnet 5.5 bei mittlerem Aufwand reicht für gut abgegrenztes Programmieren) und bleibt die einzige, die im Editor schreibt. Die Einsparungen kommen davon, wer das Lesen übernimmt, nicht von einem größeren Modell.

- **Lesen geht an `Explore` (Haiku).** Dateien finden, Logs lesen, einen Ordner oder das Level auflisten, lange Dokumente zusammenfassen: frage nach `Explore`, nicht nach einem Allzweck-Agenten. Das Lesen auf Haiku kostet etwa ein Zehntel des Lesens auf Sonnet. `coder`, die Reviewer und der Auditor behalten ihre eigenen Modelle.
- **Setze nicht `CLAUDE_CODE_SUBAGENT_MODEL`.** Abhängig von der Claude Code Version kann es jeden Agenten, inklusive dem Coder, ohne Warnung auf das kleine Modell zwingen.
- **Lernen läuft in Slices** (`/learn-map`): ein frischer `learn-slicer` pro Slice. Der alte einzelne Agent, immer wieder fortgesetzt, las bei jeder Fortsetzung 136k bis 425k Token neu und war der größte einzelne Kostenfaktor im gemessenen Projekt.
- **Halte die erste Nachricht einer Aufgabe kurz und exakt**, mit Dateinamen, damit kein Agent das Projekt scannen muss.

### Messen während eines echten Jobs

Bevor du etwas anderes änderst, nimm Messungen an echter Arbeit vor (ein Game Jam ist gut dafür). Füge für jede abgeschlossene Aufgabe eine Zeile zu `Claude/logs/token-notes.md` hinzu: Datum, Aufgaben-ID, Modell und Aufwand der Sitzung, welche Sub-Agents liefen (Typ und Modell) und die Zahlen aus `/usage` (und `/context` zu Beginn der Sitzung). Vergleiche nur Aufgaben derselben Größe.

Was danach nacheinander getestet werden soll, eine Änderung nach der anderen, gegen diese Zeilen:
1. Aufgaben mit einer automatischen Prüfung (`/verse-check`, die Tests, die Fab-Checkliste): bei geringem Aufwand ausführen und nur bei Scheitern der Prüfung bei hohem Aufwand wiederholen.
2. `learn-slicer` auf Haiku statt Sonnet: behalte es nur, wenn die Vorschläge, die er in die Warteschlange stellt, genauso gut bleiben.
3. `CLAUDE_CODE_SUBAGENT_EFFORT` (Claude Code 2.1.316 oder neuer) für Sub-Agents, zuerst in einem Testprojekt.
4. Verschieben der situativen Teile der beiden `CLAUDE.md`-Dateien in Referenzen, die bei Bedarf gelesen werden, nachdem `/context` zeigt, wie groß der feste Teil wirklich ist.
Ein Koordinator, der Writer-Agents startet, wird nur übernommen, wenn er pro abgeschlossener Aufgabe gleich viel oder weniger kostet als der einzelne Writer, bei gleicher abschließender Prüfung.
