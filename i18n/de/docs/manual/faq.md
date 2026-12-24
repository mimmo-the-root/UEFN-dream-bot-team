<!-- i18n: lang=de source=docs/manual/faq.md reviewed=no srcsha=3b44443c072b -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Fragen und Antworten

## Ändert das Kit meine Map?

Nur wenn du den Coder um eine Änderung bittest, und nur über die eigenen Tools des Editors. Das Kit schreibt auch eigene Dateien: Dokumente in `Claude/docs/`, Logs in `Claude/logs/` und die Dateien, die es verwaltet, in `Claude/hooks/`.

## Kostet es Geld?

Das Kit ist kostenlos (MIT-Lizenz). Du bezahlst für Claude selbst, wie du es normalerweise tun würdest. Das Kit versucht, die Kosten niedrig zu halten: günstigere Modelle für Überprüfungen und Helfer, Aufgabengrößen und das Kürzen des Verlaufs. Das [Team-Kapitel](ch:your-team) listet auf, mit welchem Modell jeder Agent läuft.

## Brauche ich Obsidian, einen API-Schlüssel oder ein Discord-Konto?

Nein zu allen dreien. Das „Second Brain“ ist optional, der Klassifikator des Community-Kurators benötigt einen optionalen API-Schlüssel und das Kit funktioniert ohne ihn, und Discord ist nur der Ort, an dem Fragen beantwortet werden.

## Kann ich es auf mehreren Maps verwenden?

Ja, genau dafür wurde es gebaut. Führe Phase 1 einmal durch und Phase 2 für jedes Projekt. Was das Kit über Genres lernt, wird über deine Maps hinweg geteilt; die privaten Notizen jeder Map bleiben in dieser Map.

## Was verlässt meinen Computer?

Nichts, es sei denn, du schaltest das Community-Sharing ein und drückst bei einer Lektion auf Contribute, nachdem du den genauen Text gesehen hast. Map-Namen, Code, Blueprints und Notizen verlassen niemals den Computer. Siehe [Community](ch:community).

## Funktioniert es auf macOS oder Linux?

Die Befehle in diesem Handbuch sind zuerst für Windows angegeben, da UEFN dort läuft. Die Skripte des Kits sind Python und Shell, und der Console Server existiert sowohl in Python als auch in PowerShell.

## Claude sagt, es kann mein Projekt in UEFN nicht sehen.

Der MCP Server bedient das Projekt, das in UEFN geöffnet ist. Öffne zuerst das richtige Projekt, dann prüfe [Claude verliert UEFN](ch:troubleshooting#claude-loses-uefn).

## Die Konsole ist leer.

Öffne sie als `http://127.0.0.1:8765/`, nicht als Datei. Wenn der Punkt oben rot ist, siehe [Die Konsole zeigt einen roten Status](ch:troubleshooting#the-console-shows-a-red-status).

## „What's new“ ist leer.

Siehe [Die What's new-Seite ist leer](ch:troubleshooting#the-what-s-new-page-is-empty).

## Wie aktualisiere ich?

Führe `/kit-update --fetch` in einer Sitzung aus und öffne dann eine neue Sitzung. Siehe [Troubleshooting](ch:troubleshooting).

## Kann ich einen Agenten ändern?

Ja. Lege einen Agenten mit demselben Namen in den `.claude/agents/` Ordner des Projekts. Er überschreibt den auf Benutzerebene nur in diesem Projekt.

## Wo melde ich einen Fehler oder frage nach einem Feature?

Eröffne ein Issue auf [GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose) oder frage auf [Discord](https://discord.gg/WXF9UgzvRX).

## Ist das offiziell?

Nein. Das Kit ist nicht mit Epic Games verbunden. Fortnite und UEFN sind Marken von Epic Games.
