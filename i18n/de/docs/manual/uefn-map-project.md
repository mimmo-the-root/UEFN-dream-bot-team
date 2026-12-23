<!-- i18n: lang=de source=docs/manual/uefn-map-project.md reviewed=no srcsha=ea79b8d67359 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Ein UEFN Kartenprojekt

Was das Kit in ein Projekt einfügt, das eine **map** ist (eine Insel, die du spielen und veröffentlichen wirst), und welche Dokumente es erstellt.

## Einrichtung

Öffne eine Session aus dem `Content` Ordner des Projekts. Wenn das Projekt noch kein Kit hat, fragt das Kit, ob es eine map oder ein Fab Produkt ist. Antworte mit **map** und es zeigt an, wie viele Dateien kopiert werden, fragt nach deiner Bestätigung, kopiert die Inhalte von `project-template/` in `Content/` (überschreibt niemals eine Datei, die bereits existiert) und führt die Einrichtungsschritte aus. Die Hooks funktionieren ab der nächsten Session. Der manuelle Weg steht im *Quick start*.

## Von der map lernen

Das Kit liest den Verse Code, die Dokumente und die Geräte bei jedem Session-Start. Um es sofort zu tun, drücke **Learn from this map** auf der Knowledge-Seite: Das Kit bereitet die Rezepte deiner Geräte und Mechaniken selbstständig vor, und der Agent schließt das Lernen am Ende seiner nächsten Antwort ab (Blueprint und Anleitungslektionen). Du bestätigst das Ergebnis im Tab *To approve*.

## Was im Projekt enthalten ist

| Wo | Was |
|---|---|
| `CLAUDE.md` | Die Identität des Projekts und die Regeln, denen die Agenten folgen. |
| `.claude/` | Befehle (`/verse-check`, `/handoff`, `/devlog`, `/jam-check`, `/concept-card` und mehr) und die vorab genehmigten sicheren Befehle. |
| `Claude/hooks/` | Die Skripte und die Konsolenseiten. Wird vom Kit selbst aktualisiert. |
| `Claude/docs/` | Die eigenen Dokumente des Projekts, unten aufgelistet. Das sind DEINE Daten: Das Kit überschreibt sie niemals. |
| `Claude/logs/` | Protokolle: Verse Änderungen, Build-Fehler, Konsolenereignisse. |

## Die Dokumente, die das Kit erstellt

- **`SPEC.md`**: was die map ist und wie sie funktioniert.
- **`ROADMAP.md`** und **`STATUS.md`**: der Plan und wo du dich darin befindest.
- **`BUGS.md`**: bekannte Probleme, mit den gelösten zusammengefasst.
- **`RETENTION-NOTES.md`**, **`RELEASE-READINESS.md`**, **`TEST-PLAN.md`**, **`DESIGN-SYSTEM.md`**, **`DEPENDENCY-MAP.md`**: werden ausgefüllt, wenn die Arbeit sie erfordert.
- **`map/`**: eine map deines Verse Codes und deiner Geräte, die die Agenten lesen, anstatt das gesamte Projekt zu durchsuchen.
- **`HANDOFF.md`**: geschrieben von `/handoff` für die nächste Session.
- **`concept-card.md`** und **`devlog.md`**: geschrieben von `/concept-card` und `/devlog`, meist nützlich für einen Jam.
- **`archive/`**: alte Statuseinträge und alter Header-Verlauf, die aus den von Agenten gelesenen Dateien verschoben wurden.

## Die Verse Dateien

Jede Verse Datei beginnt mit ihrem Namen, einer englischen Zusammenfassung, die immer aktuell ist, sowie dem tatsächlichen Datum und der Version. Kein Änderungsverlauf befindet sich in der Datei: jede Änderung ist eine Zeile in `Claude/logs/verse-changes.jsonl`.

## Warum das Kit im Projekt lebt

`Content` ist der Ordner, den UEFN synchronisiert, daher reisen Dokumente und Protokolle mit dem Projekt, wenn du den Computer wechselst. Eine map gehört dir zur Veröffentlichung, daher ist es harmlos, die Dateien des Kits darin zu haben. Das ist genau das, was für ein Fab Produkt NICHT zutrifft: siehe das nächste Kapitel.
