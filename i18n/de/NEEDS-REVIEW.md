# de: needs review

Machine translation by free models through the local router; back-translated to English by a second free model and compared by script (numbers, negations, warnings, length). A flag is a reason to read the file, not a proven mistake.

## Files where the back-translation differs

- `README.md`: warnings 8 vs 10
- `docs/manual/spending-fewer-tokens-with-mcp.md`: numbers missing in back-translation: 11,2026,25,26
- `docs/manual/fab-product-project.md`: warnings 13 vs 16
- `docs/manual/mcp-engine.md`: numbers missing in back-translation: 185,086,9,658

## Files not back-translated

- none

## Update of pkg-930 (2026-12-24): what was really compared

For each of these 4 files under `docs/manual/`, the English source it was translated from (found by its
`srcsha`, commit 22375bb2) was compared with the current English source: `install.md`, `the-console.md`,
`the-second-brain.md`, `your-team.md`. Only the lines that differ were translated or corrected.

The rest of these files was **not** re-read against English, and no new back-translation was run. The list
above and the sentence list below are from the earlier run. The source version in each header was written
by hand (no `--stamp`).

## Sentences about keys, privacy, deleting or paying

### `console.json`

- Kostenlos
- Welche Modelle laufen: auto, plan, free, safe oder paid.
- Kostenlose Modelle bearbeiten Dateien
- Erlaubt kostenlosen Modellen Dateiänderungen vorzunehmen.
- Auf kostenlose Modelle verteilen
- Verteilt die Last auf die kostenlosen Modelle.
- Bezahlte Arbeitskräfte können Helfer starten, um früher fertig zu werden.
- Kostenlose Modelle tun das nie.
- Tage bis zur Löschung der durch das Aufräumen archivierten Dateien.
- Skill-Schlüssel, die der Router nicht verwenden darf.
- Wöchentliche Nutzung, bei der bezahlte Arbeit blockiert wird.
- Release-Token-Budget
- Token, die ein Release ausgeben darf (0 = kein Limit).
- Abgelaufene Ansprüche entfernt: {n}
- Alte Stopp-Signale entfernt: {n}
- Überflüssige Arbeitsordner gelöscht: {n}
- Alte archivierte Dateien gelöscht: {n}

### `README.md`

- **Dream Bot Team** ist ein kostenloses Open-Source-Claude Code-Kit, das UEFN (Unreal Editor for Fortnite)-Maps mit einem Team von KI-Agenten erstellt, testet und verbessert.
- Nichts wird hinter deinem Rücken gelöscht und nichts wird veröffentlicht, bis du es sagst.
- **Ein Free-Model-Keeper, standardmäßig aktiviert.** Ein kleiner Hintergrundhelfer prüft nur kostenlose Modelle (eine Runde alle 10 Minuten, höchstens 100 Aufrufe am Tag, niemals ein kostenpflichtiges Modell, in jedem Router-Modus).
- Das Teilen von Lektionen ist optional und standardmäßig privat.
- **Kostenlos, MIT-lizenziert**, für eine Insel oder fünfzig.
- Du willst den günstigstmöglichen Token-Verbrauch.
- Zwei Reviewer und lebendige Dokumente kosten absichtlich Token.
- | Auslieferung | `/delivery` | `DELIVERY-GATE.md` | hake jedes Kästchen selbst ab, erstelle das private Release |
- **Flow**, die Pipeline als Board, mit Token pro Agent:
- Außerdem: **Stats** (Zeit und Token), **Score** (das Spiel gegen seinen Plan, Kriterium für Kriterium), **News** (was sich im Kit geändert hat), **Models** (freies Routing und Keys) und **Fab** (ist das Produktpaket bereit).
- **v1.124.68**: Die What's new-Seite entfernt die Game-Jam-Karte und die Liste der geparkten Dateien startet selbstständig einen erneuten Versuch.
- **v1.124.60**: Drei Kostenmodi (bezahlt/gemischt/kostenlos), die Fortschritts-Sonde behält gestartete Pakete bei, Model Keeper ohne Obergrenze, Hot-Cache pro Worker, Guardian/Watchdog repariert, Entscheidungsweg für ein einzelnes Modell.
- **v1.117, UEFN 43.00.** Neue Tool-Namen, automatische Erkennung neuer, umbenannter und entfernter Tools, Epic's Skills, `uefn-version-upgrade` für jedes Release, Quests, Profiling- und PCG-Skills, die Loop-Leiste jedes Releases auf der Docs-Seite, und die Konsole sieht die Skripte des Workers.
- **v1.114, Studium und Design.** `/spec` und `/game-plan` starten vom Wissen des Kits aus und schreiben ihre Quellen; `/environment` listet auf, was nur du tun kannst; ein Design-System für alle Konsolenseiten (`console-ui` Skill und `ui_lint.py`), hellere Impulse, ausgerichtete Zahlen, keine Seitenstreifen; die Idee und Philosophie in Wort und Bild.
- Bitte befolge den [Code of Conduct](CODE_OF_CONDUCT.md); melde Sicherheitsprobleme privat wie in [`SECURITY.md`](.github/SECURITY.md) beschrieben.

### `docs/manual/welcome.md`

- > **Hinweis** Das Kit ist kostenlos und Open Source unter der MIT-Lizenz.

### `docs/manual/faq.md`

- Das Kit ist kostenlos (MIT-Lizenz).
- Du bezahlst für Claude selbst, wie du es normalerweise tun würdest.
- Das Kit versucht, die Kosten niedrig zu halten: günstigere Modelle für Überprüfungen und Helfer, Aufgabengrößen und das Kürzen des Verlaufs.
- Das „Second Brain“ ist optional, der Klassifikator des Community-Kurators benötigt einen optionalen API-Schlüssel und das Kit funktioniert ohne ihn, und Discord ist nur der Ort, an dem Fragen beantwortet werden.
- Was das Kit über Genres lernt, wird über deine Maps hinweg geteilt; die privaten Notizen jeder Map bleiben in dieser Map.

### `docs/manual/spending-fewer-tokens-with-mcp.md`

- Eine ungefilterte Tag-Liste umfasst 2,87 Millionen Zeichen, etwa 718.000 Token, in einer einzigen Antwort.
- | **Filter rule** | Agenten geben niemals eine Liste aus, die länger als 20 Zeilen ist: Sie filtern im Skript oder fragen mit einem Filter wie einem übergeordneten Tag ab und geben Anzahlen zurück. Drei oder mehr identische Aufrufe hintereinander werden zu einem Skript. |
- Token sind Zeichen geteilt durch 4, eine Schätzung: Die Token-Konsole zählt jede Sitzung des PCs, daher ist deren Delta (934.210 für den Basis-Durchlauf) geteilt und wird nicht für den Wert pro Set verwendet.
- Die Regel lautete: Behalte eine Änderung nur, wenn die Token um mindestens 30% sinken und jeder beantwortete Aufruf weiterhin besteht.
- Recipe search und das Safe set werden behalten, sie kosten keine Aufrufe.
- Der vollständige Bericht mit jeder Zahl und deren Quelle ist `docs/R16-MCP-TOKENS-REPORT.md`.

### `docs/manual/community.md`

- Jedes Element durchläuft die gleichen Zustände: *Collected* (wartet, der Grund wird angezeigt) → *Ready* → *Shared*; **Keep private** nimmt es jederzeit heraus, bevor es geteilt wird (**Make shareable** bringt es zurück).
- Nichts wird gelöscht.
- Ein Rezept geht von selbst ins Kit (öffentlich, mit seinem Code, unter der Repository-Lizenz), es sei denn, du drückst **Keep private** in **To share**.
- `publish.ps1` nimmt sie direkt aus seinem Profil: die Rezepte, die er nicht privat gehalten hat, schließen sich den offiziellen Rezepten an, und die Lektionen, die er nicht privat gehalten hat, werden zu Community-Packs des Repos (`genre/<skill>/community/`).
- Beide werden auf Datenschutz geprüft, und eine Datei mit Funden wird übersprungen und gemeldet.

### `docs/manual/glossary.md`

- Das Wort, das das Kit anstelle eines persönlichen Identifikators (ein Windows-Benutzername, eine E-Mail-Adresse, ein lokaler Pfad) in Berichten, Dokumenten und Protokollen schreibt, gemäß dem DSGVO-Prinzip (Verordnung (EU) 2016/679) der Datenminimierung.
- Was das Kit darüber gelernt hat, wie eine Map deiner Art aufgebaut ist: Layout, Spielschleife, Geräte und deren Verkabelung, Regeln mit beobachteten Zahlen, Baureihenfolge.

### `docs/manual/commands.md`

- | `/delivery` | Vor der Auslieferung: die Liste dessen, was nur der Besitzer tun kann, das private Release, die Speicherprüfung mit den Flags des Besitzers, dann der Playtest | Vor dem privaten Release. |

### `docs/manual/the-second-brain.md`

- | `output/` | Antworten und Entwürfe, die gelöscht werden können | Jeder Helfer |
- Das kostet keine KI-Token.
- Ein Helfer liest das Archiv nie für eine allgemeine Programmierfrage, was es kostengünstig hält.
- **Nach jeder unter `wiki/` geschriebenen Seite** führt ein Hook die unten stehenden kostenlosen Prüfungen aus.
- Es ist keine KI beteiligt, sie kosten also nichts und man kann sie nicht dazu überreden, einem Fehler zuzustimmen.
- | `status` | Welche Rohdateien seit der letzten Aufnahme neu, geändert oder gelöscht wurden (nach Inhalt, nicht nach Datum) und welche Seiten veraltet sind. Beispiel: `status: 2 pending (1 new, 1 changed, 0 deleted)` |
- Es zahlt sich über viele Karten hinweg aus.
- **Es ist nur so gut wie das, was du hineinfütterst.** Halte private Dateien, Insel-Codes und Schlüssel aus `raw/` heraus.
- | Eine Seite besteht `quotes` nicht | Das Zitat steht nicht wortwörtlich in der Rohdatei: kopiere es exakt oder entferne die Zitatzeile |

### `docs/manual/install.md`

- Bevor du eine neue Version kopierst, vergleiche die Dateiliste mit dem, was sich in `~/.claude/agents/` befindet, und lösche alles, was nicht einer der 35 Agenten ist, die unter [Dein Team](ch:your-team) aufgelistet sind.
- Ab der nächsten Sitzung gibt ein Hook `wiki/hot.md` und die Anzahl der noch aufzunehmenden Rohquellen aus, und ein weiterer führt die kostenlosen Prüfungen (kaputte Links, in `raw/` nicht gefundene Zitate) nach jeder Seite aus, die der Bibliothekar schreibt.
- Das Drittanbieter-Plugin `caveman` macht Claudes Antworten deutlich kürzer und spart Output-Token.
- Die eigenen Kostenregeln des Kits (günstige Modelle, kleine/mittlere/große Aufgaben-Dimensionierung, Historien-Kürzung) erledigen bereits den Großteil der Einsparungen.
- | Enthält | Deine persönlichen Einstellungen (Theme, Update-Kanal) | Den Post-Playtest-Hook und die Berechtigungen dieses Projekts |

### `docs/manual/epic-ai-megajam.md`

- **Das UEFN MCP, gemappt, mit Rezepten, die in einem früheren UEFN bewiesen wurden** (noch keine im aktuellen Build), mit einem Schutz gegen Aufrufe, die zu viel speichern oder löschen.
- Ein **privater Versionscode** deiner Insel, erstellt während des Wettbewerbszeitraums: der finale Build, der bewertet werden soll.
- Es kann nicht den privaten Versionscode, das Video, die Lizenzen oder ob deine Idee das Thema würdigt, kennen, daher listet `/jam-check` diese aus den Regeln für dich auf, damit du sie abhaken kannst.

### `docs/manual/your-team.md`

- Kosten sind wichtig.
- | cinematics | Sonnet | Sequencer Sequenzen, Tracks, Keys. |
- Der alte einzelne Agent, immer wieder fortgesetzt, las bei jeder Fortsetzung 136k bis 425k Token neu und war der größte einzelne Kostenfaktor im gemessenen Projekt.
- Füge für jede abgeschlossene Aufgabe eine Zeile zu `Claude/logs/token-notes.md` hinzu: Datum, Aufgaben-ID, Modell und Aufwand der Sitzung, welche Sub-Agents liefen (Typ und Modell) und die Zahlen aus `/usage` (und `/context` zu Beginn der Sitzung).

### `docs/manual/from-idea-to-game.md`

- | 9. Bereitstellung | `/delivery` | `DELIVERY-GATE.md` | du hakst jedes Kästchen ab, schreibst die Speicher-% auf, veröffentlichst privat | Tab **Status** |
- `/delivery` schreibt `DELIVERY-GATE.md`: was Claude nicht kann (Beta Access, Python Scripting, Island Einstellungen, die manuellen Schritte), das private Release und den Speicher, den du aus UEFN liest: `Memory used: NNN MB` (UEFN 43.00 prüft dies bei jedem Cook, Limit 300 MB) oder den älteren Prozentsatz.
- Sie stoppt vor dem privaten Release und dem Veröffentlichen, die bei dir liegen.
- Sie startet niemals UEFN und löscht niemals etwas.

### `docs/manual/skills-and-lessons.md`

- Deinen **Verse code**, durch eine Map des Projekts, die von einem Skript ohne KI-Kosten erstellt wurde.
- Epics Verse UI Kit ist ein kostenloser Fab-Download mit vorgefertigten Widgets (Buttons, Switches, Slider, Tabs, Toasts, Dialogs, Menüs) und dem Verse Code, der sie steuert.
- `/ui-kit-check` zeigt dir in einer Zeile, wo du stehst: **ok**, **package missing** (das Kit ist optional; der Coder baut den Screen ohne es und erwähnt, dass das kostenlose Kit Zeit sparen kann), **guide missing** (lade die `AGENTS.md` von der Fab-Seite herunter und speichere sie einmalig) oder **guide changed** (Epic hat es aktualisiert).
- Was gelernt wurde, wird zu einem Blueprint innerhalb des Genre-Skills: das Layout mit Anzahlen, der Spiel-Loop, die Geräte und wie sie verkabelt sind, die Regeln mit den beobachteten Zahlen und die Build-Reihenfolge.
- Deine Map-Namen, Aufgaben-IDs, Notizen und Nachweise bleiben in einer privaten Ebene namens `local/` und verlassen diese niemals.
- Nur verallgemeinerte Muster können geteilt werden, nach einer Prüfung des Datenschutzes und nur, wenn du dich dafür entscheidest.
- Jede Liste hat die gleiche *State*-Spalte und die gleichen Buttons: ein Element ist *Collected* (gelernt, wartet auf etwas, der Grund wird angezeigt), *Ready*, *Shared* (an die Community gesendet oder mit dem Kit veröffentlicht) oder *Private*.
- **Keep private** nimmt ein Element heraus und **Make shareable** bringt es zurück; **Promote all** und **Keep all private** wirken auf die Liste auf dem Bildschirm, und die Filter sind die Zustände.
- Niemand wählt einen Bereich aus oder entscheidet Rezept für Rezept: Ein Rezept geht raus, es sei denn, du hältst es privat.
- Ein Element, das du genehmigst oder sendest, verlässt seine Warteschlange, und die Zahlen auf den Tabs stimmen immer mit den Listen überein.

### `docs/manual/fab-product-project.md`

- Auf der Knowledge-Seite hat jedes gelernte Rezept **Share in the kit** oder **Keep private**: nur die, die du teilst, werden von `publish.ps1` (`tools/collect_recipes.py`, Privatsphäre geprüft) in die offiziellen Rezepte des Kits aufgenommen, sodass jeder Benutzer sie mit dem nächsten Update erhält.
- **Datenschutzregel (DSGVO).** Die Verordnung (EU) 2016/679 (die DSGVO, in Kraft in der Europäischen Union) verlangt, nur die personenbezogenen Daten zu verarbeiten, die benötigt werden (Datenminimierung, Artikel 5(1)(c)); ein Windows-Benutzername, eine E-Mail-Adresse oder ein Pfad zum Heimatordner in einer Datei, die du teilst, sind personenbezogene Daten.
- In jedem Text, den das Kit schreibt (Berichte, Auflistungen, Dokumente, Logs, Commit-Nachrichten), wird ein persönlicher Bezeichner als `***anonymized***` geschrieben.
- Er gruppiert jede Prüfung in acht Stationen: Project, Content, Build (Verse-Build, UEFN-Validierung und die mit `/performance` in einer Spielsitzung gemessene Performance), Listing, Docs (README, AUTHOR, SETTINGS, Listing- und Drittanbieter-Erklärung, jeweils mit TODO-Anzahl), Extra (Speicherberechnung und ein privater Release, eine weitere Validierungsrunde), Zip und Submit.

### `docs/manual/mcp-toolsets.md`

- **Woher die Zahlen stammen.** Der Live-Editor wurde am 2026-12-20 durch `/mcp-snapshot` erfasst (UEFN 6.0.0-61568780): **109 Toolsets und 1676 Werkzeuge** (668 lesen, 905 schreiben, 103 ausführen, gemäß dem eigenen accessMode des Servers).
- Die Karte ist privat für den Computer, der sie erstellt hat, und dieses Kapitel wird daraus durch `tools/build_toolset_manual.py` generiert; nichts hier wurde ohne den Editor erneut gemessen.
- | BYOKGenericProvider.BYOKAuthoringLibrary | Bring-your-own-key provider authoring | 12 | 7 | 2 | 3 | 3 |
- | EditorToolset.CurveTableToolset | Curve tables: keys | 10 | 3 | 7 | 0 | 8 |
- | LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary | Level sequences: tracks, sections, keys, playback | 36 | 21 | 15 | 0 | 19 |
- | LevelSequenceEditor.LevelSequenceEditorSubsystem | Level sequences: tracks, sections, keys, playback | 130 | 50 | 80 | 0 | 1 |

### `docs/manual/daily-work.md`

- **Eine Datei, die nicht gelöscht werden kann, wird geparkt, nicht erzwungen:** wenn eine Datei weg muss (durch ein Update ersetzt, obsolet, ein Test-Überbleibsel) und das Team sie nicht löschen darf, wird sie in einen `_to_delete`-Ordner im Projektstammverzeichnis in einem datierten Unterordner verschoben und dir mitgeteilt.
- Der Skill `uefn-version-upgrade` ist die Routine: Speichere die Verse Digests vor dem Update, vergleiche sie danach (`digest_diff.py`), lies, was die Tools von selbst gelernt haben (Knowledge, *Editor tools*: neue, umbenannte, neu formulierte und entfernte Tools, auch aus stillen Updates), behalte aus den Release Notes nur das, was das Kit betrifft, und schreibe eine kurze Datei pro Release.
- Alles, was schreibt, löscht oder veröffentlicht, fragt dich weiterhin.

### `docs/manual/troubleshooting.md`

- Beim ersten Start nach einem Update zeigt dir das Kit, was sich geändert hat, in Zahlen: zum Beispiel "Updated to v1.119.0.
- Die Zahlen stammen aus den Release-Notes (`CHANGELOG.md`); eine Notiz, die mit `[feature]`, `[fix]` oder `[other]` beginnt, wird als solche gezählt, andere werden nach ihrem Wortlaut sortiert.
- Sie führt jede Testdatei in einem eigenen Prozess aus, dann die Datenschutz-, Skill- und Token-Prüfungen und endet mit einer Zeile wie `247/247 steps passed`.
- Ein Schritt, der besteht, hinterlässt keine temporären Dateien und ein grüner Lauf behält nur seine Zusammenfassung; nach einem Fehler sagt das Log in `_private/test-runs/`, welcher temporäre Ordner behalten wurde.
- Eine Wiederherstellung zeigt immer, was sich ändern würde, bevor sie etwas tut, und löscht niemals Dateien.
- `/editor-changes` listet auf, was die Agenten in den geöffneten Editor geschrieben haben, Sitzung für Sitzung (erstellt, gesetzt, verschoben, gelöscht; Leseaufrufe werden weggelassen).
- Es fasst den Editor niemals an: Eine Erstellung kann durch Löschen dessen, was erstellt wurde, rückgängig gemacht werden, aber ein geänderter Wert, eine Verschiebung oder eine Umbenennung kann das nicht, weil der alte Wert nicht aufgezeichnet wurde.
- Das Löschen in einem echten Projekt wartet immer auf dein Ja.
- `python Claude/hooks/editor_lock.py status` zeigt, wer sie hält, `release` entfernt sie und `UEFN_KIT_LOCK=0` schaltet sie für eine Sitzung aus.
- Wenn ein Agent versucht, ein ganzes Dokument über 40 KB zu lesen (ein langes Changelog, eine große Handbuchseite, ein großes JSON), verweigert das Kit dies und antwortet mit den Überschriften oder Schlüsseln und den Zeilennummern.
- Dies spart Tokens und ist kein Fehler.
- Die erlaubten Ordner stehen in einer Datei, `Claude/config/path-roots.json` (Tokens, keine Maschinenpfade); um einen weiteren Ordner zu erlauben, füge ihn zu `permissions.additionalDirectories` in `.claude/settings.json` hinzu.
- Sieh dir den Unterschied jederzeit mit `python tools\auto_mode_block.py show` an und entferne den Block mit `python tools\auto_mode_block.py remove`.

### `docs/manual/how-the-kit-thinks.md`

- Jedes Editor-Tool ist gemappt; Plan, Notizen und Entscheidungen sind Dateien; nichts wird jemals gelöscht; ein Briefkasten trennt den Planer vom Arbeiter; der Pfad von der Idee zur Lieferung ist bereits ein Graph mit einem menschlichen Tor.
- **Wachsen (Growth hacking).** Wenn es funktioniert, beobachte, wie Leute es finden, ausprobieren, wiederkommen, es unterstützen und ihren Freunden davon erzählen (die "Piraten-Metriken", AARRR), und verbessere diese Zahlen eine nach der anderen.
- Löschen passiert niemals: Dinge werden in einem sicheren Ordner geparkt, und du entscheidest.
- | Kein Rückgängigmachen (veröffentlichen, löschen, senden, Geld) | nur Entscheidung des Eigentümers | explizites Ja, vermerkt in DECISIONS.md oder im Relay-Postausgang |
- Sie bleibt standardmäßig privat.
- Ein Hook stellt den kurzen Cache `wiki/hot.md` zu Beginn einer Sitzung vor die Helfer, sie lesen in einer festen Reihenfolge (hot, index, topic, page) und niemals für eine einfache Programmierfrage, und einfache Skripte, die keine Token kosten, prüfen jede Seite: defekte Links, Quellen, die nach ihrer Aufnahme bearbeitet wurden, und jeder zitierte Anspruch muss Wort für Wort in seiner Quelle existieren.
- Die ganze Geschichte, mit den fünf Schritten zum Einschalten und den kostenlosen Prüfungen, steht in [The second brain](ch:the-second-brain).

### `docs/manual/free-models.md`

- Der Dream Router ist ein kleines Programm auf deinem PC, mit dem Cod kostenlose KI-Modelle nutzen kann: entweder die ganze Zeit oder nur, wenn dein Claude-Tarif sein Limit erreicht hat.
- | **Mixed (plan then free)** (Standard) | Cod arbeitet mit deinem Tarif; am Limit wechselt er in derselben Sitzung zu kostenlosen Modellen. Tier 3 Aufgaben warten (geparkt) | Wird zuerst verwendet; der Router leitet die eigene Anfrage und das Login von Claude Code unverändert an Claude weiter |
- | **Paid (plan)** | Nur dein Claude-Tarif; keine kostenlosen Modelle | Wird immer verwendet |
- | **Safe** | Arbeitet mit kostenlosen Modellen; nur der Sicherheitscheck nutzt deinen Tarif, sonst ein lokales Urteil | Nur für den Sicherheitscheck |
- | **Free** | Nur kostenlose Modelle | Wird nie verwendet |
- Jede Änderung des Modus und jeder Fallback wird zeilenweise in `mode-changes.jsonl` im Router-Ordner protokolliert (Zeit, alt, neu, Grund, wer hat gefragt; niemals ein Schlüssel oder ein Prompt).
- Kostenlose Konten bei einigen Anbietern.
- Jeder gibt dir einen **API key**: ein langes Passwort, das der Router verwendet, um deren kostenlose Modelle aufzurufen.
- | Anbieter | Wo du den Schlüssel bekommst | Hinweise |
- | Google Gemini | https://aistudio.google.com/apikey | Schlüssel beginnt mit `AIza`; ein tägliches Kontingent |
- | Z.ai | https://z.ai/manage-apikey/apikey-list | nur die kostenlosen GLM Flash Modelle werden genutzt |
- | NVIDIA | https://build.nvidia.com/settings/api-keys | Schlüssel beginnt mit `nvapi-`; kostenlose Nutzung ist für die Evaluierung; langsam bei großen Anfragen |
- | OpenRouter | https://openrouter.ai/keys | `:free` Modelle, 50 Anfragen pro Tag |
- | Kilo Gateway | kein Schlüssel nötig | kostenlose Modelle; Prompts können protokolliert werden |
- | LLM7.io | https://dash.llm7.io (kostenloser Token, nötig seit 2026) | |
- | DeepSeek (kostenpflichtig, günstig) | https://platform.deepseek.com/api_keys | nicht kostenlos: ca. 0,30 USD pro Million Eingabe-Tokens; nicht in der kostenlosen Kette, daher nutzen die kostenlosen Modi ihn nie |
- | Groq | https://console.groq.com/keys | nur kleine Anfragen passen in dessen kostenloses Limit |
- | Ollama Cloud | https://ollama.com/settings/keys | der Letzte in der Reihenfolge: dessen kostenloser Tarif antwortete in unserem Test bei jedem Modell mit „Credits hinzufügen“ |
- | Cohere | https://dashboard.cohere.com/api-keys | Testschlüssel: ca. 20 Anfragen pro Minute und 1.000 im Monat; nur Command Modelle |
- | Cloudflare Workers AI | https://dash.cloudflare.com/profile/api-tokens | der Token allein reicht (das Konto wird automatisch gefunden); `ACCOUNT_ID:TOKEN` funktioniert auch |
- | ZenMux (kostenpflichtig) | https://zenmux.ai | pay-as-you-go pro Token; nicht in der kostenlosen Kette, wie DeepSeek |
- Öffne die Konsole, Seite **Models**, füge jeden Schlüssel in sein Feld ein und drücke **Save** (Schlüssel werden nur auf diesem PC gespeichert, in `%USERPROFILE%\.dream-router\keys.env`, angezeigt mit den letzten 4 Zeichen).
- Der Router testet jeden Schlüssel beim Start, alle 30 Minuten und nachdem du einen gespeichert hast; **Test keys** testet sie sofort.
- Ein Anbieter ist grün, wenn sein Schlüssel funktioniert, grau während er geprüft wird, und rot mit dem Grund, wenn er nicht funktioniert.
- **Providers and keys**: welche Anbieter bereit sind, pausiert (und wann sie zurückkommen) oder nicht funktionieren, das Modell, das jeder verwendet, und die Schlüsselfelder.
- **Kilo Gateway ist immer die erste Karte** (die Modellanzahl jeder Karte setzt sich aus den Modellen zusammen, die der Anbieter jetzt auflistet: funktionierend, nicht funktionierend und ungetestet summieren sich zur aufgeführten Zahl; ein Modell, das die Liste verlassen hat, wird nicht gezählt), mit einem cyanfarbenen Rand und dem Label "No key needed - start here": es funktioniert ohne Schlüssel und seine kostenlosen Modelle werden automatisch gefunden; solange kein anderer Anbieter einen Schlüssel hat, zeigt die Karte auch "Add a provider key to unlock more models."
- **Models used in the last 72 hours** (8 pro Seite): jedes Modell erscheint, sobald es funktioniert, mit einem Balken seiner Tokens, das meistgenutzte zuerst.
- **Where the tokens go**: für jede Claude Code Anfrage, wie viel auf Anweisungen, tools und Unterhaltung entfällt, und für die letzte Anfrage, wie viele UEFN tools gesendet wurden und welche tool search geladen hat.
- **Model health** (1.124.60): eine Tabelle mit einer Zeile pro kostenlosem Modell: funktionierend, fehlerhaft oder noch nicht getestet, Grund des Fehlers (Limit erreicht, nicht kostenlos, verschwunden, Serverprobleme, zu langsam), wann es als Nächstes getestet wird und wie oft es gut geantwortet hat.
- **Test keys** zeichnet seine Ergebnisse hier ebenfalls auf.
- Ein Modell, das sich als kostenpflichtig herausgestellt hat, wird permanent markiert und nie wieder versucht.
- **The totals** (1.124.120): die Chips über der Tabelle addieren die Anzahl der in der obersten Zeile angebotenen Modelle: funktionierend + fehlerhaft + kostenpflichtig + benötigt Schlüssel + ungetestet.
- Ein kleiner Helfer, der **model keeper**, prüft die kostenlosen Modelle langsam im Hintergrund, eines nach dem anderen, mit Pausen zwischen den Anbietern.
- Er lehnt ein kostenpflichtiges oder Modell mit unbekanntem Preis ab, bevor eine Anfrage gestellt wird, sodass der Test nie Geld kostet.
- Die Liste der erlaubten kostenlosen Anbieter (Adressen und Preise) befindet sich in einer Katalogdatei.
- Wenn das Team Arbeit an ein kostenloses Modell sendet, wählt es eines aus, das gesund ist, und verteilt parallele Jobs auf verschiedene Anbieter, damit sie nicht alle dasselbe Limit erreichen.
- Der **Keeper**-Schalter oben unter *Providers and keys* schaltet den model keeper ein oder aus.
- Er ist **standardmäßig an**, in jedem Router-Modus (free, mixed und paid), und er verwendet nur kostenlose Modelle.
- Wenn er an ist, prüft ein kleiner separater Prozess (`python tools/model_keeper.py loop --lab <Claude folder>`) alle 10 Minuten ein kostenloses Modell, ohne etwas anderes: kein Paket, keine Pipeline, keine Arbeit, sodass er weiterläuft, wenn die Pipeline gestoppt ist.
- Was er niemals tun wird: einen kostenpflichtigen Anbieter oder ein Modell, das nicht kostenlos ist, aufrufen (`is_free` und die Liste der kostenpflichtigen Anbieter entscheiden dies vor jeder Anfrage), mehr als 100 Aufrufe am Tag tätigen (die Zahl steht im Code; der Befehl kann sie nur verringern), denselben Anbieter zweimal innerhalb von 2 Minuten aufrufen oder einen Anbieter weiter aufrufen, der nicht mehr antwortet.
- Er läuft in jedem Router-Modus (paid, mixed, free), da er immer nur kostenlose Modelle aufruft, und er ignoriert `Claude/STOP`, das zur Pipeline gehört: nur `Claude/KEEPER-STOP` stoppt ihn (der Schalter erstellt und entfernt diese Datei).
- Beim Start löscht er auch die Einträge aus `lockout.json` und `pauses.json`, deren Zeit bereits abgelaufen ist.
- **Um ihn auszuschalten:** drücke den Keeper-Schalter auf der Seite Models oder erstelle die Datei `Claude/KEEPER-STOP` (er stoppt die Schleife innerhalb von Sekunden; lösche die Datei und er startet beim nächsten Sitzungsstart erneut).
- **Was er kostet:** nichts; er macht nur kostenlose Tests, eine Runde alle 10 Minuten und maximal 100 Aufrufe am Tag.
- **Er findet kostenlose Modelle von selbst** (1.124.81): einmal am Tag und beim Start, wenn nichts funktioniert, liest der Keeper die Modellliste jedes verwendbaren Anbieters (Kilo benötigt keinen Schlüssel; die anderen, sobald ihr Schlüssel in `keys.env` steht, und ein Schlüssel, den du hinzufügst, wird in der nächsten Runde aufgenommen).
- Ein Modell wird nur als "nie getestet" hinzugefügt, wenn es kostenlos ist (Preis null, ein `:free`-Name oder eine kostenlose Regel im Katalog) und die Liste sagt, dass es nur Text antwortet.
- Ein Modell, dessen Liste sich widerspricht (Preis null, aber als nicht kostenlos markiert, oder umgekehrt), wird ebenfalls ausgelassen, es sei denn, sein Name endet auf `:free` oder der Katalog hat eine kostenlose Regel dafür.
- Die Seite Models zeigt "Discovering free models: X of Y checked, Z working" und "Add a provider key to find more", wenn du noch keinen Schlüssel hast.
- **Kostenlos oder kostenpflichtig** wird jedes Mal aus dem Katalog und der eigenen Auflistung des Anbieters ermittelt, niemals aus einem gespeicherten Flag; ein Modell ohne Preisinformation ist unbekannt und wird nicht aufgerufen.
- **Die freie Kette** (1.124.77): DeepSeek und ZenMux (Zahlung pro Token) sind nicht mehr in der Kette der kostenlosen Anbieter des Routers und die kostenlosen Modi verwenden sie nie; sie bleiben für den Modus paid definiert.
- Die Kette besteht nun aus den zwölf kostenlosen Anbietern.
- **Wenn jedes kostenlose Modell gleichzeitig ausgelastet ist** (alle Kontingente für eine Weile aufgebraucht), gibt der Router nicht auf: Er behält die Anfrage bei und versucht es alle 3 Minuten erneut bei jedem Anbieter (früher, wenn eine Pause endet).
- **Ein festes Modell ist nur die erste Wahl.** Ein Job, der an ein Modell gebunden ist (`--model dream:provider/model`), wechselt zum nächsten freien Modell, wenn das aktuelle pausiert oder fehlschlägt, und niemals zu einem kostenpflichtigen.
- Tool-Ausgaben, die an ein kostenloses Modell gehen, werden jedes Mal auf dieselbe Weise verkleinert: Farben und wiederholte Zeilen werden entfernt, sehr lange Ausgaben auf ihren Anfang und ihr Ende mit einem Hinweis gekürzt.
- **Alte Tool-Ergebnisse löschen** (standardmäßig an): In einem langen Gespräch ersetzt der Router Tool-Ergebnisse, die älter als die letzten 5 sind, durch einen einzeiligen Hinweis (der Name des Tools und wie viel gekürzt wurde) und behält nur die letzte Kopie eines langen Textes, der zweimal erscheint.
- Die UEFN-Tools erreichen die kostenlosen Modelle: Der Router lädt sie so, wie Claude es tut, nur wenn die Tool-Suche danach fragt, und kürzt Tool-Namen, die länger sind, als kostenlose Anbieter akzeptieren (64 Zeichen), und gibt dann den echten Namen zurück.
- **Auslastung verteilen** (standardmäßig an): Die Anbieter, die in den letzten 30 Minuten geantwortet haben, wechseln sich ab, sodass kein einzelnes kostenloses Kontingent zuerst erschöpft ist.
- Der Auto-Berechtigungsmodus funktioniert bei kostenlosen Modellen: Seine Sicherheitsüberprüfung wird als normale Anfrage durch den Router gesendet.
- Diese Überprüfung sendet die gesamte Sitzung für jede Aktion erneut (etwa 45k Token): Mit **Safety check on free models: Short** (Standard) sendet der Router nur deine Nachrichten und den aktuellen Teil der Sitzung, nur einen Bruchteil der Token.
- | Paid (plan) | Immer; die eigene Ablehnung des Tarifs ist der Stopp |
- Eine lange Sitzung liest ihr gesamtes Gespräch bei jeder Anfrage neu ein, und das macht die meisten Token (und Minuten bei kostenlosen Modellen) aus.
- Ein Stück, das immer noch fehlschlägt, wird bei mindestens 10 anderen kostenlosen Modellen nacheinander versucht und erst dann übersprungen; die nächsten Stücke werden benachrichtigt und arbeiten darum herum.
- Kostenlose Modelle sind schwächer als Claude bei Verse und den Editor-Tools: Erwarte mehr Korrekturrunden.
- Kostenlose Anbieter könnten das, was du sendest, nutzen, um ihre Modelle zu trainieren.
- Kostenlose Kontingente enden tagsüber: Mit nur wenigen Schlüsseln kann Cod jeden Anbieter finden, der für eine Weile pausiert.
- Der Router führt eine tägliche Historie über jedes kostenlose Modell, das er verwendet, sowie eine wöchentliche Übersichtsseite im Second Brain.
- `tokens_in`, `tokens_out` (Summen an diesem Tag)
- Dateien, die älter als 12 Monate sind, bleiben unberührt (kein automatisches Löschen).
- | `cod.cmd --plan` verwendet immer noch kostenlose Modelle | Korrigiert in 1.124.21: Aktualisiere dein Profil (`update-my-profile.cmd`) |
- | Ein Provider ist rot | Lies den Grund daneben: ein falscher Schlüssel, eine Firewall, ein Modell, das nicht kostenlos ist. Füge einen neuen Schlüssel ein oder lass es |
- | LLM7 zeigt "no key" | LLM7 benötigt jetzt einen kostenlosen Token von dash.llm7.io: füge ihn ein oder lass LLM7 weg |
- | Jeder Provider pausiert | Die kostenlosen Kontingente sind aufgebraucht; sie kommen von alleine zurück (die Seite sagt, wann) |
- | Bei Mixed (Plan dann frei) besagt eine rote Zeile, dass dein Plan-Login den Router nicht erreicht | Dein Plan kann den Router auf diesem PC nicht passieren: wähle Paid (Plan) oder Free |

### `docs/manual/skill-catalog.md`

- Das hält deine Sitzungen kostengünstig.
- | `verse-ui-kit` | Wie man Bildschirme mit Epics kostenlosem Verse UI Kit baut und verkabelt: Fokus, Gamepad, Zurück, geteilte Klick-Ereignisse und was zu tun ist, wenn Epic seinen Guide aktualisiert. Noch ein Entwurf. |
- | `economy-sim` | Plant eine Tycoon- oder Arena-Wirtschaft mit Zahlen: wie lange jeder Meilenstein dauert, welcher Generator es nie wert ist, gekauft zu werden. Reine Arithmetik, kein Editor nötig. |
- | `token-aware-coding` | Gewohnheiten für jeden Agenten: gezielte Suche statt Lesen ganzer Dateien, präzise Dateinennungen, kein erneutes Lesen dessen, was bereits im Kontext ist. |
- | `second-brain-query` | Regeln, um das zweite Gehirn präzise zu befragen, damit eine Antwort kurz bleibt, und dessen kostenlose Prüfungen (`status`, `done`, `quotes`, `links`, `hot`), die keine Token kosten. |
- | `fortnite-analytics-coach` | Du fügst Creator Portal Zahlen ein (CTR, Spielzeit, Tag 1 und Tag 7 Bindung, CCU) oder fragst nach einer Performance-Analyse. Es gibt einen priorisierten Plan zurück. |
- | `uefn-create-use-remove-one-script` | Erstelle, verwende und entferne ein Testobjekt in EINEM Skriptaufruf, damit ein Fehler niemals Datenmüll im Level hinterlässt. |
- | `uefn-mcp-heavy-calls` | Kostenlimits für schwere MCP-Lese- und Schreibvorgänge: welche Aufrufe langsam oder groß sind und wie man sie stapelt oder filtert. Die schlimmsten zwei werden zudem von einem Hook abgelehnt. |
- | `uefn-assets-data` | Erstelle, finde, kopiere, verschiebe und lösche Assets sowie Datentabellen durch das MCP. |
- | `uefn-private-publish` | Lade einen privaten Insel-Build hoch, behalte den Zugangscode und verifiziere ihn auf einem Client, bevor du ihn als veröffentlichungsfähig bezeichnest. |
- Das Kit löscht keine Skills, die du selbst hinzugefügt hast.

### `docs/manual/mcp-engine.md`

- Zwischen den vollständigen Karten führt es eine kostengünstigere Prüfung durch (nur die Liste der Tools, höchstens alle zehn Minuten) und vergleicht einen Fingerabdruck des gesamten Katalogs mit dem gespeicherten: Wenn Epic ohne Release oder Versionsnummer etwas geändert hat, läuft die vollständige Erfassung sofort.
- Das kostet keine KI-Tokens und verzögert die Sitzung nie.
- Das Kit testet nicht bei jedem Release die gesamte Batterie erneut: Die sicheren Nur-Lese-Tools werden bei jeder vollständigen Karte erneut aufgerufen (kostengünstig), Tools, die umformuliert wurden oder deren Argumente sich geändert haben, werden für eine erneute Prüfung markiert, bevor ihnen vertraut wird, neue Tools starten als noch nie versucht, und Schreib-Tools werden niemals in Massen aufgerufen; sie gelten als bewiesen, wenn echte Arbeit sie aufruft.
- die **Neuigkeiten**: die Tools, die seit der letzten Karte hinzugefügt, entfernt oder geändert wurden, mit einer Zeile dazu, was jedes neue Tool tut;
- Du kannst die Zahlen auf der **Knowledge**-Seite der Konsole im Bereich UEFN MCP sehen: wie viele Tools ein Rezept von der Gesamtzahl haben und wie viele davon bewiesen sind (bei jeder Karte neu berechnet, du siehst es also wachsen, wenn Rezepte hinzugefügt werden), was die Tests gefunden haben und die neuesten Nachrichten.
- `python Claude/hooks/recipes_status.py --stale` listet die Rezepte auf, deren Tool sich seit dem letzten Retest geändert hat oder entfernt wurde, basierend auf der gespeicherten Kartenhistorie.
- **In einem echten Projekt** schreibt das Labor nur innerhalb eines `KitTest`-Ordners, benötigt einen Schalter für Level- und Play-Session-Tools und löscht niemals.
- Dann kann es löschen, Geräte platzieren, Spiel-Sessions ausführen, Verse bearbeiten und Python ausführen.
- Drei weitere Suiten wiederholen Dinge, um zu finden, was ein einzelner Aufruf verbirgt: `soak` wiederholt Erstellen, Bearbeiten, Kompilieren, Speichern und Löschen viele Male und warnt, wenn der Editor langsamer wird; `session` führt die Spiel-Session-Schleife mehrmals mit Zeitmessungen aus und stoppt die Session immer; `mapcheck` bestätigt, dass die gespeicherte Map noch mit dem Server übereinstimmt.
- Starte es in einem zweiten Terminal und es wartet, ohne Tokens zu verbrauchen, bis die Exploration beendet ist, führt dann die vier Suiten aus und schreibt `QUEUE-REPORT.md`.
- **Proven** bedeutet, dass genau diese Art von Aufruf (gleiches Tool, gleiche Argumentnamen, gleiche Ein-/Ausschalter; der Text und die Zahlen spielen keine Rolle) funktioniert hat, während jemand wirklich gearbeitet hat.
- Der Nachweis wird auch in deinem Profil gespeichert (`~/.claude/mcp-evidence.json`, nur die Namen der Argumentfelder), sodass das Löschen eines Projekts von der Festplatte ihn nicht löscht.
- Im *UEFN MCP*-Tab listet die Box *Not in the kit yet* die Rezepte auf, die deine Arbeit nachgewiesen hat, mit ihrem Status und den gleichen **Keep private** / **Promote all**-Buttons.
- Der Maintainer führt die Anzahlen vieler Leute zusammen und markiert die Rezepte mit `--apply --write` im nächsten Release als nachgewiesen.
- **Ein stilles Update wird bemerkt.** Der 43.00-Server meldet gar keine Version, daher vergleicht das Kit einen Fingerabdruck des gesamten Katalogs und findet Umbenennungen (gleiche Beschreibung oder derselbe Name mit anderer Groß-/Kleinschreibung oder Unterstrichen), neue Werkzeuge mit ihrem Erstelldatum, umformulierte Werkzeuge und entfernte Werkzeuge, selbst zwischen zwei UEFN-Releases.
- Ein kostengünstiger Blick auf die Werkzeugliste erfolgt höchstens alle zehn Minuten; die vollständige Karte und die Tests nur dann, wenn sich der Fingerabdruck geändert hat.
- Der Guard verweigert es, die sicheren Tests überspringen es, und nur du kannst es entfernen, nachdem du es in einem Wegwerf-Projekt ausprobiert hast.
- `tests/test_guard_names.py` prüft offline gegen die gespeicherte Karte, ob jeder Werkzeugname in der Avoid-Liste, die Ablehnungshinweise und die Rezepte noch existieren; ein Name, der weg ist, wird aus den Guard-Dateien gelöscht oder mit einem Grund in `guard-names-allowlist.json` aufgeführt.
- **Mesh-Zahlen ohne den Absturz:** Lies das asset-registry-Tag `Triangles`, `static_materials`, die Bounding Box oder die Nanite-Einstellungen anstelle der abstürzenden Reader.

### `docs/manual/the-console.md`

- **Session running for** und **tokens this session** in einer kompakten Zeile oben, damit das gesamte System ohne Scrollen sichtbar bleibt.
- Die Token-Anzahl ist eine Näherung, summiert aus dem Session-Transkript; ihre Details (in, out, cache) stehen neben der Gesamtsumme.
- Wenn ein Modell-Anbieter keine Cache-Zahlen sendet, steht bei den Cache-Details "not reported by this provider" anstatt einer irreführenden Null.
- **The kit's numbers** (1.114): in der Karte neben den Token finden sich Badges für **AI agents**, **skills**, **genre lessons** und **recipes proven on an earlier UEFN**, mit dem Status der Agents (idle, working, broken, waiting) darunter.
- Die Zahlen werden aus dem Kit gelesen, nicht von Hand getippt: falls der Streifen fehlt, lade die Seite neu, nachdem der Konsolen-Server neu gestartet wurde.
- Ein farbiger Bogen um das gesamte System, einer pro Gruppe, so lang wie die Token, die diese Gruppe verwendet hat (letzte 30 Tage).
- Die Zahlen auf den Bögen sind diese Token.
- Unter den Karten öffnet **Tokens per agent (last 30 days)** eine Tabelle, die für jeden Agent anzeigt, wie oft er lief und wie viele Token er verbrauchte (input, output, cache read, cache write, total) und auf welchem Modell.
- Sie zählt Token, nicht Geld, da sich Preise ändern, und lässt deine Haupt-Session aus, die das obere Feld bereits zeigt.
- **Token**: die farbigen Bögen um das System.
- **Detail**: klicke auf eine beliebige Karte, um zu sehen, was sie tut, wie oft sie in dieser Session lief und ihre Token, in einer Karte unter der Karte.
- Echte Zahlen aus Epics öffentlichen Daten zu deiner Insel: Plays, Unique Players, gespielte Minuten, Minuten pro Spieler, Favoriten, Empfehlungen, Peak Players sowie Day-1- und Day-7-Retention über die letzten 7 Tage.
- Epic zeigt Zahlen normalerweise erst, nachdem die Map veröffentlicht wurde und Besucher hatte; daher zeigt eine neue Map eine Nachricht statt leerer Kacheln.
- **Warum das hier ist.** Epics Zahlen sagen dir, ob Leute kommen, bleiben und wiederkommen.
- Day-1- und Day-7-Retention sind die wichtigsten Kennzahlen: Sie zeigen, ob die ersten Minuten funktionieren und ob es sich lohnt, zur Map zurückzukehren.
- Der Analytics-Coach arbeitet mit denselben Zahlen, wenn er Änderungen vorschlägt.
- Die Sitzungs-, Token- und Projektkarten bleiben nur auf der Console-Seite, damit die anderen Seiten ihren Platz für Daten behalten.
- **Files parked for cleaning** (What's new und Models-Seiten): das Kit löscht niemals deine Dateien; ersetzte oder alte warten im `_to_delete`-Ordner des Projekts.
- Zahlen oben: aktive Tracks, Relay, Roadmap, Agents und erledigte Aufgaben.
- **Was gerade läuft.** Jedes Paket, das ein Worker hält, hat eine eigene Zeile: wer es hat, die Aufgabe, den Sub-Agent (ab dem Moment des Starts), das Modell und ob es arbeitet, auf das Modell wartet, pausiert ist, weil die kostenlosen Modelle beschäftigt sind, blockiert oder gestoppt ist, mit dem jeweiligen Grund.
- **To share**: Alles, was deinen Computer verlassen kann (Lessons, Rezepte, der UEFN MCP Nachweis) in einer Liste, mit Status (collected, ready, shared, private) und einem **Keep private** Button.
- **Editor tools** (vor 43.00: UEFN MCP): das gesamte Toolset in denselben fünf Zuständen, für Tools und für Rezepte: **proven on this UEFN** (der exakte Aufruf funktionierte während der echten Arbeit, auf dem UEFN Build, der jetzt offen ist), **proven on an earlier UEFN, replay here** (es funktionierte früher, auf 43.00 oder davor, oder der Build wurde nicht aufgezeichnet (Zeilen vor 1.124.76): nicht bewiesen hier, bis ein Aufruf derselben Form auf diesem Build funktioniert), **answered** (das Tool hat einmal geantwortet), **not tried** und **to replay** (ein Aufruf, der fehlgeschlagen ist, oder ein Tool, das Epic geändert, umbenannt oder entfernt hat).
- Daneben zeigt *Autodiscovery*, was von selbst gefunden wurde (neue, umbenannte, umformulierte, entfernte Tools; Daten der ersten Sichtung; Skills von Epic) und eine kompakte *Not in the kit yet* Liste.
- Die Zahlen folgen dem Lab: jeder beantwortete Aufruf in seinem Ledger verschiebt ein Tool zu *answered*.
- Die Tabs tragen kleine Zähler mit echten Zahlen, die bei Null ausgeblendet werden: **Knowledge** zeigt die Lessons oder Pack-Updates, die auf dein Ja warten (plus ein zu bestätigendes Genre), **Roadmap** zeigt die Aufgaben, die auf dich warten (dein Playtest oder deine Entscheidung).
- Direkt unter den Zahlen bittet dich eine kleine Karte, dem Repo einen Stern zu geben und für Updates auf X zu folgen.
- Freies Routing ein oder aus, wie Cod funktioniert (Free, Paid (plan), Mixed (plan then free), Safe), deine Provider-Keys mit **Test keys**, der Keeper, die in den letzten 72 Stunden verwendeten Modelle und die letzten Fehler.
- **Warum es hier ist.** Damit du wählen kannst, was eine Sitzung kostet, und sehen kannst, welche kostenlosen Modelle wirklich antworten.
- Das Kit enthält einen Titel, `Nocturnal Focus.mp3`, einmal: lösche ihn oder füge deinen eigenen hinzu, ein Kit-Update rührt diesen Ordner nie wieder an.
- **Zahlen richten sich aus** in Tabellen und Zählern, und Textzeilen bleiben kurz genug zum Lesen.
- Das Ausschalten entfernt eine Sperre, die von Hand gesetzt wurde oder von einem Prozess übrig geblieben ist, der nicht mehr existiert.
- eine Sperre, deren Besitzer weg ist, wird entfernt (eine Sperre, die du von Hand gesetzt hast, niemals);
- Nichts von dir wird gelöscht.
- Verschobene Dateien bleiben 30 Tage lang in `Claude/relay/archive/self-clean/` (Einstellung `pipeline.archive_retention_days`, 0 behält sie für immer), dann werden nur die Dateien gelöscht, die das Aufräumen dort abgelegt hat.
- Archive der Text-Logs (`*.log`), die älter als 7 Tage sind, werden gelöscht (Einstellung `logs.keep_days`).
- Archive der `.jsonl`-Datensätze werden niemals gelöscht: Die Konsole liest sie zusammen mit der Live-Datei, sodass sich ihre Nummern nicht ändern.
- Datendateien (Token-Ledger, Modell-Health, Rezepte, MCP-Map) werden niemals angerührt.
- Die Settings-Seite hat auch den Schalter "Sub-agents" (standardmäßig an) und die Nummer "Max sub-agents" (1 bis 5): bezahlte Worker dürfen Helfer für ein Paket starten; kostenlose Modelle tun dies niemals.
- Bei jedem Zyklus der Pipeline wird ein Problem, das gelöst ist, entfernt: das Paket ist fertig, der blockierte Branch ist gemergt, die fehlende Datei ist wieder da, der Worker läuft wieder.
- Ein geparktes Paket bleibt, bis du es aufteilst, reparierst oder verwirfst.
- Meldungen, die das Kit nicht prüfen kann, werden nach 7 Tagen entfernt (`console.problems_retention_days` in den Einstellungen).
- Es gibt zwei, und keiner davon ist erforderlich: **Cod** (Claude Code läuft headless, `claude -p`, über denselben Router und dieselben kostenlosen Modelle wie der Cod, mit dem du sprichst) und **OpenCode**.

## What was really compared (pkg-982, 2026-12-24)

A second model (Claude Sonnet, read only) compared with the English, by sample: README.md and the manual pages quick-start, faq, community, free-models, how-the-kit-thinks; all of the three JSON catalogs.

Every other page was NOT read. It was only checked by script: i18n_check (placeholders, code blocks, links, headings, keys), i18n_fresh and a search for code spans and numbers lost against the English.

Not checked: the console layout at three widths (postponed by the owner), the fonts on screen, a native speaker. Known open: in README.md some relative links (LICENSE, docs/...) do not resolve from this folder.

## Update of 2026-12-29: what was really checked

Only the English changes since the last translation were applied (README.md, install.md, epic-ai-megajam.md, fab-product-project.md, how-the-kit-thinks.md, messages.json, log and tier labels in console.json). The newly written passages were read back into English by the same model that wrote them (not an independent back-translation) and compared for facts, numbers, negations and warnings; one wording in install.md ("never reorders yours") was corrected. README.md "What's new" still said v1.124.150 instead of v1.124.162 and was corrected.

mcp-engine.md, mcp-tool-reference.md, spending-fewer-tokens-with-mcp.md, the-console.md, the-second-brain.md, troubleshooting.md and console.skills.json already matched the changed passages and only got a new srcsha. Files were not re-read in full. Log prefixes and key=value lines in messages.json were left in English on purpose.
