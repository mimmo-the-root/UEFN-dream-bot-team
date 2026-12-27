<!-- i18n: lang=de source=docs/manual/spending-fewer-tokens-with-mcp.md reviewed=no srcsha=ae4d4c98d2bc -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Weniger Token verbrauchen mit MCP

Die MCP-Antworten von UEFN können riesig sein. Eine ungefilterte Tag-Liste umfasst 2,87 Millionen Zeichen, etwa 718.000 Token, in einer einzigen Antwort. Dieses Kapitel beschreibt, wie das Kit die Antworten klein hält und was dies bei einer Messung in einem Live-Editor (Release R16) eingespart hat.

## Was das Kit tut

| Änderung | Was es für dich tut |
|---|---|
| **Safe set** | 30 schreibgeschützte Aufrufe, die live in UEFN 43.00 erprobt wurden, sind in `data/mcp-golden.json` fixiert; `tools/mcp_golden.py` spielt sie erneut ab, sodass eine Änderung immer mit demselben Maßstab verglichen werden kann. |
| **Recipe search** | `tools/mcp_recipe.py find`, `show` und `schema` geben zuerst Namen aus (maximal 10 Zeilen), damit ein Agent niemals die komplette Rezeptdatei lädt. |
| **Script library** | `Claude/mcp-scripts/` enthält 5 Skripte (Akteur-Zusammenfassung, Verse-Dateiliste, Geräte-Inventar, Widget-Klassen-Info, Assets vorhanden). Ein Aufruf ersetzt viele und liefert kompaktes JSON zurück. `tools/mcp_script.py NAME --arg ...` gibt eines aus, das bereit für `execute_tool_script` ist. Diese Dateien befinden sich im Repository des Kits. |
| **Filter rule** | Agenten geben niemals eine Liste aus, die länger als 20 Zeilen ist: Sie filtern im Skript oder fragen mit einem Filter wie einem übergeordneten Tag ab und geben Anzahlen zurück. Drei oder mehr identische Aufrufe hintereinander werden zu einem Skript. |
| **Pre-flight and retry brake** | Vor einem MCP-Aufruf prüft der Hook die erforderlichen Argumente und lehnt lokal mit einer kurzen Korrekturzeile ab, zudem blockiert er denselben Aufruf nach einer Ablehnung. |

## Was gemessen wurde (Live-Editor, Projekt root_example_lab, 25.11. und 26.11.2026)

| Messwert | Vorher | Nachher | Änderung |
|---|---|---|---|
| Golden set, Antwort-Zeichen | 3.070.008 | 33.574 | -98,9% |
| Golden set, Aufrufe | 30 | 27 | 3 weniger |
| Fünf Skripte gegen dieselben Fragen: Aufrufe | 52 | 5 | 47 weniger |
| Fünf Skripte, Zeichen (Antworten plus gesendeter Skripttext) | 185.086 | 9.658 | -94,8% |
| 15 Akteure zusammenfassen (echte Aufgabe), Aufrufe | 46 | 1 | 45 weniger |
| 15 Akteure zusammenfassen, Zeichen | 96.062 | 4.095 | -95,7% |
| Eine Tag-Liste, gefiltert nach übergeordnetem Tag | 2.871.529 | 8.056 | -99,7% |

Token sind Zeichen geteilt durch 4, eine Schätzung: Die Token-Konsole zählt jede Sitzung des PCs, daher ist deren Delta (934.210 für den Basis-Durchlauf) geteilt und wird nicht für den Wert pro Set verwendet. Der Pre-flight-Hook und die Agenten-Regeln wurden nicht gemessen: Sie wurden nach dem Live-Durchlauf zusammengeführt, daher ist deren eigene Einsparung **nicht gemessen**.

## Behalten oder verwerfen

Die Regel lautete: Behalte eine Änderung nur, wenn die Token um mindestens 30% sinken und jeder beantwortete Aufruf weiterhin besteht. Skripte und die Filter-Regel bestehen (-94,8% und -98,9%, 0 abgelehnt im Vergleich). Recipe search und das Safe set werden behalten, sie kosten keine Aufrufe. Pre-flight und die Retry-Bremse werden vorerst behalten, ihre Anzahl ist **nicht gemessen**; die 10 Aufrufe des Golden set, die der Server immer noch ablehnt, benötigen Korrektur-Assets im Labor.

Der vollständige Bericht mit jeder Zahl und deren Quelle ist `docs/R16-MCP-TOKENS-REPORT.md`.
