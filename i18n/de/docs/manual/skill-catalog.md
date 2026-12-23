<!-- i18n: lang=de source=docs/manual/skill-catalog.md reviewed=no srcsha=9ed598475138 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Skill-Katalog

Skills sind kleine Wissensordner, die Claude nur dann liest, wenn die Aufgabe sie erfordert. Jeder hat eine kurze Beschreibung (damit Claude weiß, wann er relevant ist, ohne ihn zu laden), einen kompakten Inhalt und einen `references/`-Ordner für Details, die bei Bedarf geladen werden. Das hält deine Sitzungen kostengünstig. Für die Skills, die von deinen eigenen Maps lernen, lies [Skills and lessons](ch:skills-and-lessons).

## Erstellen der Map

| Skill | Was er dir bietet |
|---|---|
| `verse-patterns` | Wiederverwendbare Verse-Idiome: Zustandsautomaten, Multiplayer-Autorität, zentrales Logging und Timer, Item-Pools, Rundenfortschritt. Der Coder liest die passende Datei, bevor er ein gängiges Muster von Grund auf schreibt. |
| `uefn-device-gotchas` | Besonderheiten einzelner Gerätetypen: DemoDisplay-Größe und -Ausrichtung, Timing bei Elimination Manager und Item Granter, Platzierung von Storm Controller und Player Spawner. |
| `uefn-lessons` | Fehler in Verse, UEFN und MCP, die in all deinen Projekten aufgetreten sind. Vor dem Schreiben oder Debuggen von Verse lesen und erweitern, wenn etwas nicht Offensichtliches gefunden wird. |
| `mcp-tool-contracts` | Eine Tabelle mit "was ich über den MCP-Server tun möchte" und "das exakte Tool, das dafür funktioniert". Der Coder, QA- und Bootstrap-Agents verwenden diese alle, anstatt die Prüfung jeweils in eigenen Worten zu beschreiben. |
| `performance-uefn-checklist` | Die kurze Checkliste, die der Bootstrap bei seiner statischen Prüfung durchläuft und die QA verwendet, wenn sie die Bildrate überwacht. |
| `brand-collections-uefn` | Erkennt, auf welcher offiziellen Fortnite-Kollektion (TMNT, LEGO, Fall Guys und andere) ein Projekt basiert und wie Marker für eine neue aufgezeichnet werden. |
| `game-ui-designer` | Ein Styleguide für In-Game-Bildschirme wie Shops, Missionen oder Teleporter. Noch ein Entwurf, der wächst, während du Referenzbeispiele hinzufügst. |
| `ui-motion-decisions` | Entscheidet, ob ein In-Game-UI-Moment animiert werden soll, und legt dann Zweck, Häufigkeit, Eigenschaften, Kurve und Dauer fest, bevor eine Bewegung erstellt wird. |
| `motion-review` | Überprüft bestehende UI-Bewegungen und liefert bewertete Ergebnisse, konkrete Korrekturen und ein BLOCK, APPROVE WITH CHANGES oder APPROVE Urteil. |
| `motion-performance` | Diagnostiziert ruckelnde UEFN UI-Bewegungen durch Benennung der Ursache, der kleinsten Korrektur und der Messung, die dies auf der Ziel-Hardware belegt. |
| `motion-audit-plan` | Prüft UI-Bewegungen in einem UEFN-Projekt und schreibt priorisierte, in sich geschlossene Korrekturpläne, ohne Quelldateien zu berühren. |
| `ui-stress-test` | Füttert realistische Worst-Case-Daten in einen UEFN-Bildschirm, legt einen Dev-Only-Demo/Worst-Schalter offen und berichtet, was kaputtgeht, bevor es repariert wird. |
| `motion-vocabulary` | Verwandelt eine vage Beschreibung eines Bewegungseffekts in den präzisen Begriff, nahe Alternativen und die wahrscheinliche UEFN-Implementierungsoberfläche. |
| `verse-ui-kit` | Wie man Bildschirme mit Epics kostenlosem Verse UI Kit baut und verkabelt: Fokus, Gamepad, Zurück, geteilte Klick-Ereignisse und was zu tun ist, wenn Epic seinen Guide aktualisiert. Noch ein Entwurf. |
| `console-ui` | Wie man jede Seite der Konsole aus den geteilten Farben und Teilen des Kits baut oder ändert, damit jede Seite gleich aussieht und pulsiert. `Claude/hooks/ui_lint.py` prüft dies. |
| `dream-illustration` | Der handgezeichnete Bildstil der README, des Manifests und der Philosophie, zusammen mit dem Skript, das sie zeichnet, damit neue Bilder zu den alten passen. |
| `project-scoring` | Wie die Score-Seite der Konsole das Projekt anhand seines Plans misst: was jedes Kriterium zählt, wie Aufgaben mit Kriterien verknüpft sind und wie ein neues Kriterium vorgeschlagen und genehmigt wird. |
| `fab-product` | Bereitet ein Fab-Produkt vor: prüft das Paket gegen Epics Regeln, erstellt die Documentation- und FabListing-Texte aus dem Code und schreibt eine saubere Zip-Datei. |
| `economy-sim` | Plant eine Tycoon- oder Arena-Wirtschaft mit Zahlen: wie lange jeder Meilenstein dauert, welcher Generator es nie wert ist, gekauft zu werden. Reine Arithmetik, kein Editor nötig. |
| `genre` | Deine Genre-Skills, gefüllt aus deinen echten Maps. Siehe [Skills and lessons](ch:skills-and-lessons). |
| `uefn-disciplines` | Ein Index: Du nennst ein Konzept (Feedback, Layout, Kamera, Gegner, Wellen, Shop, Quests) oder ein Genre und er sagt dir, welchen Skill oder welches Rezept du lesen sollst. |
| `game-feel-uefn` | Layered Feedback mit Sound, Effekten und Bildschirmtext, im Verhältnis zur Wichtigkeit jedes Ereignisses. |
| `uefn-pcg` | Verteile Props, Bäume und Felsen über einen Bereich mit einem PCG-Graphen, der über den MCP erstellt wurde: die Reihenfolge, die Platzierungsfalle, was man den Besitzer fragen muss. |
| `uefn-profiling` | Performance-Messung über den MCP: Spatial Profiler Metriken und Hotspots, Insights-Traces und Memory Snapshots sowie was zu berichten ist. |
| `uefn-asset-budget` | Das Tor für ein generiertes oder importiertes Prop: Dreiecksband, ein Material, einfache Kollision, Texturgröße, Skalierung in Zentimetern, ein Test im Editor und ein Protokoll. |
| `uefn-quests` | Benutzerdefinierte Quests mit der Verse Progression API, die UEFN 43.00 zu veröffentlichen erlaubt: Teile, Workflow, Compile-Fehler und ihre Korrekturen, ein minimales Beispiel. |
| `uefn-version-upgrade` | Die Routine für jedes neue UEFN-Release (etwa alle 15 Tage): Diff der Verse API und der Tools, Aktualisierung der wenigen Kit-Stellen, die Versionsfakten enthalten, und Prüfung eines Projekts vor einer Veröffentlichung. Release-spezifische Notizen, zuerst für 43.00. |
| `uefn-epic-skills` | Wann Epics eigene Editor-Skills gelesen werden sollten, die vom MCP bereitgestellt werden (PCG, Sequencer, MetaSound, Beleuchtung, generierte Medien), und welcher Skill gewinnt, wenn sowohl die von Epic als auch die des Kits zutreffen. |
| `level-design-uefn` | Zuerst Blockout, Größen mit dem echten Charakter gemessen, ein Rhythmus aus Spannung und Ruhe, Tore, die lehren, bevor sie testen, keine Sackgassen. |
| `camera-audio-uefn` | Wann die Kamera gewechselt werden sollte und wie man sie zurückgibt, sowie ein Audio-Mix, der lesbar bleibt. |
| `game-ai-uefn` | Rollen, Anzahl und Druck für Gegner und Kreaturen und wie man die Map schnell hält. |

## Token-Verbrauch gering halten

| Skill | Was er dir bringt |
|---|---|
| `token-aware-coding` | Gewohnheiten für jeden Agenten: gezielte Suche statt Lesen ganzer Dateien, präzise Dateinennungen, kein erneutes Lesen dessen, was bereits im Kontext ist. |
| `docs-librarian` | One-Pass-Regel für Dokumentationsänderungen: klassifiziere, was sich geändert hat, aktualisiere jede betroffene Datei (Konsole, Handbuch, CHANGELOG, Release-Texte), baue neu, prüfe einmal und berichte dann in fünf Zeilen. |
| `second-brain-query` | Regeln, um das zweite Gehirn präzise zu befragen, damit eine Antwort kurz bleibt, und dessen kostenlose Prüfungen (`status`, `done`, `quotes`, `links`, `hot`), die keine Token kosten. |
| `discover-retention` | Fakten über die Signale, die Discover verwendet (Absprungrate, QPTR und andere), sowie ein Protokoll der ausprobierten Bindungsideen und deren Ergebnisse. |

## Die Map vergrößern

Diese acht Skills betreffen das, was passiert, sobald die Map existiert: gefunden, angeklickt, länger gespielt und erneut besucht werden. Du musst ihre Namen nicht kennen. Sprich mit **growth-manager** in einfachen Worten (*hilf mir beim Planen des Launches*, *warum ist meine CTR niedrig*, *schreibe ein Thumbnail für diese Map*) und es wählt einen Skill aus oder verknüpft mehrere in einer sinnvollen Reihenfolge. Du kannst einen Skill auch selbst benennen: *nutze den fortnite-thumbnail-pro Skill dafür*.

| Skill | Wann er verwendet wird |
|---|---|
| `fortnite-analytics-coach` | Du fügst Creator Portal Zahlen ein (CTR, Spielzeit, Tag 1 und Tag 7 Bindung, CCU) oder fragst nach einer Performance-Analyse. Es gibt einen priorisierten Plan zurück. |
| `fortnite-competitor-analyzer` | Du fragst, was in deinem Genre funktioniert. Es untersucht Top-Maps von öffentlichen Trackern und findet heraus, wo du dich abheben kannst. |
| `fortnite-marketing-launch` | Du stehst kurz vor einem Launch oder möchtest eine Live-Map pushen. Ein Plan für Vor-Launch, Launch und Nach-Launch mit Inhaltskalender. |
| `fortnite-retention-gamedesign` | Spieler gehen zu früh. Design-Anpassungen für das Onboarding, den Core Loop, Progression und Pacing. |
| `fortnite-social-trailer` | Trailer-Skripte, Short-Video-Hooks und Captions, die auf einer starken ersten Sekunde aufbauen. |
| `fortnite-thumbnail-pro` | Thumbnail-Konzepte und Generierungs-Prompts, die die Regeln von Epic respektieren (1920x1080, kein Clickbait). |
| `fortnite-title-description` | Das komplette Publishing-Paket: Titel, Beschreibung, Genre, vier Tags und drei Spielanleitungs-Zeilen mit geprüfter Zeichenanzahl, plus ein Community-Blogtext. |
| `fortnite-update-writer` | Patch Notes, kurze Discord-Versionen und Ankündigungen, die Spieler dazu bringen, zurückzukehren. |
| `fortnite-growth-lessons` | Das gemeinsame Protokoll darüber, was bei der Wachstumsarbeit wirklich funktioniert hat oder gefloppt ist. Lies dies vor den acht oben genannten; es wird erweitert, wenn ein echtes Ergebnis bekannt ist. |

> **Hinweis** `growth-manager` fasst Verse oder Geräte nicht an und schreibt niemals `STATUS.md`, `ROADMAP.md` oder `BUGS.md`.

## UEFN MCP Skills

Vierzehn Skills, die aus den 388 Tools von Epics MCP erstellt und in einem Lab-Projekt getestet wurden. Details pro Bereich, Rezepte (jeweils mit einem `verified` oder `unverified` Status) und der Abdeckungsbericht befinden sich in den `mcp-tool-contracts` Referenzen.

| Skill | Was es dir bietet |
|---|---|
| `uefn-mcp-lab-guard` | Wie ein Agent MCP-Tools sicher im Lab-Projekt testet: GUID-Pfad-Form, was der Guard ablehnt und warum; arbeite niemals eine Ablehnung um. |
| `uefn-validation-failure-diagnosis` | Was zu tun ist, wenn `StartSession` mit `Validation failed` fehlschlägt (zum Beispiel durch einen verwaisten TargetPoint-Actor) und wie man das Validierungsprotokoll liest. |
| `uefn-create-use-remove-one-script` | Erstelle, verwende und entferne ein Testobjekt in EINEM Skriptaufruf, damit ein Fehler niemals Datenmüll im Level hinterlässt. |
| `uefn-mcp-heavy-calls` | Kostenlimits für schwere MCP-Lese- und Schreibvorgänge: welche Aufrufe langsam oder groß sind und wie man sie stapelt oder filtert. Die schlimmsten zwei werden zudem von einem Hook abgelehnt. |
| `uefn-ui-widgets` | Widget Blueprints durch das MCP: Widget-Baum, Text, Verse-Felder, MVVM-Bindings, Animationen. |
| `uefn-assets-data` | Erstelle, finde, kopiere, verschiebe und lösche Assets sowie Datentabellen durch das MCP. |
| `uefn-editor-logs` | Lies nur die NEUEN Editor-Protokollzeilen nach einer Aktion; Protokollfilter und die Client-Protokoll-Limits. |
| `uefn-level-devices` | Platziere und bearbeite Akteure und Geräte, Tags, Ordner, Event-Bindings, Entitäten und Geräteeigenschaften. |
| `uefn-editor-dispatch` | Ein geprüftes Tor für Editor-Schreibvorgänge: prüfe die Insel, benenne die betroffene Ressource, serialisiere Konflikte, lies zurück. |
| `uefn-plan-verify` | Kleine Aufgabenblätter mit einem schriftlichen Done.when-Check, dann Diagnose, Korrektur, Verifizierung mit unabhängigen Beweisen. |
| `uefn-private-publish` | Lade einen privaten Insel-Build hoch, behalte den Zugangscode und verifiziere ihn auf einem Client, bevor du ihn als veröffentlichungsfähig bezeichnest. |
| `uefn-safe-verification` | Verifiziere einen Build oder ein Skript in einem wegwerfbaren Zustand; lies das Ergebnis zurück und hinterlasse keine Spur im Projekt des Eigentümers. |
| `uefn-agent-discipline` | Effizienz- und Beweisregeln: Lesevorgänge stapeln, einmal suchen, bei deinem Bereich bleiben, zuerst gemappte Tools verwenden, das Ergebnis beweisen. |
| `uefn-verse-build` | Lies, schreibe, erstelle und korrigiere Verse durch das MCP: der Schreibvorgang, BuildAll, Lesefehler, Korrekturschleife. |
| `uefn-session-regression` | Play-in-Editor Smoke-Test: StartSession, StartGame-Bereitschaft, Protokoll-Urteil, StopGame, StopSession. |
| `uefn-scripting-batch` | Führe fünf oder mehr MCP-Aufrufe in einem serverseitigen Skript aus, sowie die Fallen (kein Rollback, Guard ist innerhalb von Skripten blind). |
| `uefn-materials` | Materialien und Materialinstanzen: erstellen, Parameter, Elternteil, Nutzungs-Flags. |
| `uefn-vfx-niagara` | Niagara-Systeme und Emitter: erstellen, Module hinzufügen und setzen, lesen und wiederherstellen. |
| `uefn-physics-mesh` | Statische und Skelett-Meshes, Physik-Assets und Texturen durch das MCP, mit den Tools, die bekanntermaßen abgelehnt werden oder zum Absturz führen. |
| `scenegraph` | Scene Graph Entitäten, Komponenten und Entity Prefabs aus Verse: spawnen, abfragen, Inventar-Zuweisungen, Kameras und Rücklesen unter Server-Autorität. |
| `virtualpointer` | Plattformübergreifende Pointer-Eingabe: TouchMapping, PointerSelect/PointerZoom, Tipp- und Wischgesten, Bildschirm-Deprojektion und Welt-Traces. |
| `localization` | Projektlokalisierung, PO-Export, geprüfte automatische und manuelle Übersetzung, L10N-Assets und lokalisierbare Verse- oder UMG-Kopien. |
| `animation` | Importiere, retargete, bake und spiele Skelettanimationen ab: Mixamo/FBX, IK Rig, AnimSequence, Animated Mesh Gerät und Spieler-Animationscontroller. |
| `playtester` | Kurze beobachtete Spieltests mit Schritt-Skripten, Beweisen pro Schritt und gleichzeitigen Testern, um zu beurteilen, was Spieler tatsächlich sehen und tun. |
| `asset-authoring` | Integrierter 3D-Authoring-Pfad: Modellieren, Sculpting, UV, PBR, Rigging und QA für ein Asset, dann Prüfung gegen das UEFN-Budget und Export. |
| `blender` | Blender via MCP: Szene inspizieren, bpy-Edits ausführen, UVs, Materialien und Kollisionen bereinigen, Export mit expliziten Achsen und Skalierung für UEFN. |
| `asset-optimization` | Budget-Gate vor dem Import: Dreiecke, ein Material, einfache Kollision, Texturgröße, Zentimeter-Skalierung, LODs und ein Editor-Urteil. |
| `unreal-export` | Blender-zu-UEFN-Export: UCX-Kollisionsbenennung, angewendete Transformationen, stabile Sockets und Knochen, LODs, Material-Slots und Post-Import-Checks. |
| `islandsettings` | Sitzungs-Kern-Setup: MaxPlayers, Startklasse, Teams und Spawn-Regeln, mit einem Player Spawn Pad pro Slot und einem Full-Lobby-Check. |
| `metahuman` | MetaHuman-Pipeline für UEFN: Creator, Mesh to MetaHuman, UEFN Export, NPC Spawner-Verkabelung, Gesichts-/Körperanimation und Groom-Budget. |
| `tester` | Wiederholbare UEFN-Tests: Device-Graph-Simulation, Verse-Harness-Asserts und Sitzungs-Probes mit Bereinigung und aufgezeichneten Urteilen. |
| `game-design-review` | Disziplinübergreifende Design-Triage: Verwandle flaches, träges oder unfaeres Feedback in drei priorisierte Korrekturen mit Eigentümer-Skills und Beweisen. |
| `balance-check` | Findet übermächtige Optionen, kaputte Progressionspfade und dominante Strategien, liefert dann Ein-Regler-Korrekturen mit wiederholbaren Checks. |
| `art-bible` | Einseitiger visueller Vertrag für eine Insel: Gameplay-Lesart, Formensprache, Palette, Oberflächen, UI-Tonalität und Akzeptanzkriterien. |
| `asset-audit` | Projektweites Asset-Inventar: Benennungsabweichungen, Duplikate, Waisen, fehlende Referenzen und ein bewerteter, überprüfbarer Bereinigungsplan. |
| `content-audit` | Design-zu-Insel-Lücken-Tabelle: versprochene Features vs. gelieferte, teilweise umgesetzte, Platzhalter- oder undokumentierte Inhalte, bewertet nach Spieler-Auswirkung. |
| `playtest-report` | Strukturierte Spieltest-Beweise: Ergebnis pro Schritt, Schweregrad, System, eine Korrektur und ein Beweisschritt für den nächsten Durchlauf. |
| `soak-test` | Langsitzungs-UEFN-Protokoll für Lecks, FPS-Abfall, Bugs beim wiederholten Spawnen, späte Beitritte und Ermüdung durch Spielschleifen. |
| `security-audit` | Überprüfung von Missbrauchspfaden für Belohnungen, Inventare und verborgene Zustände: Client-Vertrauen, wiederholte Trigger, Autoritäts- und Validierungskorrekturen. |
| `vertical-slice` | Kleinste spielbare Insel: eine Schleife, ein Bereich, eine Begegnung, eine Belohnung und ein klares "Fortfahren/Korrigieren/Stoppen"-Urteil. |
| `review-all-gdds` | Konfliktmatrix über Dokumente hinweg: gegensätzliche Regeln, dominante Strategien, Abhängigkeitslücken und Pillar-Abweichungen mit Entscheidungen der Eigentümer. |
| `prototype` | Billigster Testlauf für eine Design-Hypothese mit einem vorab geschriebenen Signal und einem PROCEED / PIVOT / KILL Urteil. |
| `uefn-editor-automation` | Sichere Karte der installierten Python Editor-Automatisierung: Massenbearbeitungen, Level-Gesundheit, Arenen, Verse-Brücke und Macken, wobei offizielles MCP Vorrang hat. |

## Design-Review, Testing, Art und Motion

| Skill | Was es dir bringt |
|---|---|
| `art-bible` | Definiert die visuellen Regeln für eine UEFN oder Fortnite Insel vor der Asset-Produktion: Silhouette, Palette, Formensprache, Oberflächenbehandlung, UI-Ton und Abnahmekriterien. |
| `asset-audit` | Überprüft den Asset-Bestand eines UEFN Projekts auf Namensabweichungen, doppelte oder verwaiste Inhalte, fehlende Referenzen, falsche Ordner und defekte Abhängigkeiten. |
| `asset-authoring` | Erstellt und exportiert 3D-Assets mit einer integrierten Blender-basierten Authoring-Engine: Hard-Surface, Sculpt, Retopo, UV, PBR, Rig, Animation, QA und Export für UEFN, UE, Unity, Godot, Roblox oder Druck. |
| `asset-optimization` | Prüft ein Prop oder Material vor dem Import gegen das UEFN Budget: Dreiecksanzahl, ein Material, einfache Kollision, Texturgröße, Zentimeter-Skalierung, LOD und einen Editor-Test. |
| `balance-check` | Findet Balance-Fehler in einem UEFN oder Fortnite Spiel — übermächtige oder nutzlose Optionen, defekte Progressionen, dominante Strategien und unfaire Belohnungen — und liefert eine kurze, bewertete Liste von Korrekturen mit einem wiederholbaren Check. |
| `blender` | Steuert Blender über MCP für UEFN Asset-Arbeiten: Inspiziere die Szene, führe bpy-Operationen aus, importiere und exportiere FBX oder glTF, lege Materialien, UVs und Kollisionen fest und steuere die vielen künstlerischen Sub-Skills, die von einer sauberen Blender-Szene abhängen. |
| `content-audit` | Vergleicht, was ein Spieldesign-Dokument verspricht, mit dem, was ein UEFN Projekt tatsächlich enthält, und findet angekündigte Modi, Level, Charaktere, Items oder Mechaniken, die fehlen oder nur teilweise gebaut wurden. |
| `game-design-review` | Führt eine disziplinübergreifende Überprüfung einer UEFN oder Fortnite Spielidee, eines Prototyps oder Design-Doks durch und macht aus vagem Feedback wie flach, träge oder unfair eine kurze, priorisierte Liste von Korrekturen. |
| `islandsettings` | Legt den Kern der UEFN Insel-Session fest: MaxPlayers, Startklasse, Teams und Spawn-Regeln, mit der festen Kopplung von einem Player Spawn Pad pro Spielerplatz. |
| `localization` | Lokalisiert UEFN Inseln: Projekteinstellungen, Export von Localization PO-Dateien, automatische und manuelle Übersetzung, L10N-Asset-Ordner sowie Verse oder UMG-Text, der tatsächlich übersetzt werden kann. |
| `metahuman` | Erstellt und montiert MetaHuman Charaktere für UEFN: MetaHuman Creator, Mesh to MetaHuman, UEFN Export, NPC Spawner-Verkabelung, Gesichts- und Körperanimation sowie Groom-Performance. |
| `motion-audit-plan` | Prüft alle UI-Bewegungen in einem UEFN Projekt und schreibt priorisierte, in sich geschlossene Korrekturpläne, ohne Quelldateien zu ändern. |
| `motion-performance` | Diagnostiziert ruckelige oder bildrateneinbrechende UI-Bewegungen in UEFN und liefert die benannte Ursache, eine begrenzte Korrektur und die Messung, die diese belegt. |
| `motion-review` | Überprüft bestehende UI-Bewegungen in UEFN Projekten und liefert bewertete Ergebnisse, konkrete Korrekturen und ein klares Urteil. |
| `motion-vocabulary` | Macht aus einer vagen Beschreibung eines Bewegungseffekts den präzisen Begriff und nahe Alternativen und ordnet diese einer UEFN Implementierungsoberfläche zu. |
| `playtest-report` | Macht aus rohen Playtest-Notizen, Aufzeichnungen oder Beobachtungen einen strukturierten UEFN Bericht mit Belegen für jeden Schritt, Schweregrad, betroffenem Prinzip, konkreter Korrektur und einem Nachweisschritt für den nächsten Durchlauf. |
| `playtester` | Führt echte, beobachtbare Playtests mit einem oder mehreren Testern durch: ein kurzes Schritt-Skript, etwa eine Aktion pro Sekunde und aufgezeichnete Reaktionen aus Fortnite, UEFN, UE oder Godot Builds. |
| `prototype` | Testet eine Spielidee mit dem billigsten Wegwerf-Build, der eine Design-Frage beantworten kann, und liefert dann ein explizites PROCEED, PIVOT oder KILL Urteil. |
| `review-all-gdds` | Überprüft mehrere UEFN Design-Dokumente auf Widersprüche, in Konflikt stehende Regeln, dominante Strategien, Abhängigkeitslücken und Abweichungen von den Kernpfeilern der Insel. |
| `scenegraph` | Erstellt und verkabelt UEFN Scene Graph Entitäten, Komponenten und Entity Prefabs aus Verse, mit Read-back und Autoritätsprüfungen. |
| `security-audit` | Überprüft eine UEFN Insel auf Cheats, Client-seitiges Vertrauen, Exploit-Pfade, Speicher- oder Score-Manipulation und Informationslecks zwischen Spielern, mit Server-Autoritäts-Korrekturen. |
| `soak-test` | Führt eine längere UEFN Session durch, um Fehler zu finden, die ein kurzer Smoke-Test übersieht: Speicherwachstum, FPS-Abfall, Fehler beim wiederholten Spawn, Ermüdung in der Loop und Edge-Cases am Ende der Session. |
| `tester` | Führt die UEFN Test-Suite aus: Device-Graph Simulation, Verse Harness Asserts und Session Probes, die Geräte und Logik ohne manuellen Playtest verifizieren. |
| `uefn-editor-automation` | Ordnet ein installiertes Python Automatisierungspaket für UEFN sicheren Aufgaben zur Spielentwicklung zu — Level-Integrität, prozedurale Arenen, Asset-Organisation, eine Verse-Brücke und dokumentierte Editor-Eigenheiten — während Epics offizielles MCP an erster Stelle bleibt. |
| `ui-motion-decisions` | Entscheidet, ob ein UI-Moment im Spiel überhaupt animieren sollte, und legt dann Zweck, Häufigkeit, Eigenschaften, Kurve und Dauer für UEFN Bildschirme fest. |
| `ui-stress-test` | Stresst UI-Bildschirme in UEFN mit realistischen Worst-Case-Daten und meldet jeden Fehler, bevor irgendetwas korrigiert wird. |
| `unreal-export` | Exportiert Blender-Assets nach Unreal und UEFN mit den wichtigen Kompatibilitätsdetails: UCX-Kollisionsbenennung, LODs, Sockets, Skeletal Meshes, Material-Slots und ein Post-Import-Check. |
| `vertical-slice` | Baut das kleinste vollständige spielbare Stück einer UEFN Insel — Kern-Loop, ein Bereich, eine Begegnung, minimales UI und eine Belohnung —, damit das Team das echte Spiel beurteilen kann, bevor Inhalte erweitert werden. |
| `virtualpointer` | Fügt plattformübergreifende Pointer-Eingabe zu UEFN mit Verse Enhanced Input hinzu: TouchMapping, PointerSelect, PointerZoom, Wisch- und Tipp-Gesten, Bildschirm-Deprojektion und World-Traces. |

## Wo sie leben

User-Level Skills sind in `~/.claude/skills/<name>/` installiert. Das Kit löscht keine Skills, die du selbst hinzugefügt hast. Ein Projekt kann jeden Agenten überschreiben, indem es einen Agenten mit dem gleichen Namen in seinen eigenen `.claude/agents/` Ordner legt; die Version des Projekts gewinnt, aber nur dort.
