<!-- i18n: lang=de source=docs/manual/welcome.md reviewed=no srcsha=ef272dc5da78 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Was dieses Kit ist

Ein Team von 35 KI-Agenten für deine UEFN-Maps, eine Konsole, um sie bei der Arbeit zu beobachten, und ein Kit, das aus jeder Map lernt, die du erstellst.

Dream Bot Team ist ein Setup für [Claude Code](https://claude.com/claude-code), das für UEFN (Unreal Editor for Fortnite) entwickelt wurde. Anstatt eines Assistenten, der alles macht, erhältst du Spezialisten, von denen jeder eine eng begrenzte Aufgabe hat: Einer schreibt den Verse Code, andere prüfen ihn, einer hält deinen Plan und deine Dokumente akkurat, einer gibt vor einer Veröffentlichung grünes Licht oder stoppt den Prozess. Es wurde von einem Creator entwickelt, der etwa 50 Inseln gleichzeitig verwaltet, um zu verhindern, dass sie durcheinandergeraten.

## Was es für dich tut

- **Schreibt und repariert Verse Code in einer sicheren Schleife.** Der Coder-Agent folgt einem Kompilier-und-Reparier-Zyklus, und zwei unabhängige Prüfer kontrollieren jede Aufgabe, bevor sie als erledigt gilt.
- **Hält einen Plan ein.** Jede Änderung beginnt mit einer Aufgabe in `Claude/docs/ROADMAP.md`. Der Agent, der Code schreibt, öffnet oder schließt niemals Aufgaben auf eigene Faust.
- **Findet Regressionen nach jedem Playtest,** automatisch, und aktualisiert deine Dokumente.
- **Lernt aus deinen Maps.** Es liest deinen Verse Code, deine Dokumente und deine Devices und schlägt Lektionen für dein Genre vor. Du genehmigst sie. Siehe [Skills and lessons](ch:skills-and-lessons).
- **Zeigt dir, was passiert.** Eine lokale Konsole lässt jeden Agenten aufleuchten, während er arbeitet. Siehe [The console](ch:the-console).
- **Hilft dabei, dass die Map gefunden wird,** mit acht Wachstumsskills für Titel, Thumbnails, Trailer, Launch-Pläne und Patch Notes.

## Was es nicht tut

- Es ersetzt nicht UEFN oder Claude Code. Es läuft innerhalb von Claude Code, in einem Terminal, das im `Content/`-Ordner deines Projekts geöffnet ist.
- Es sendet von sich aus nichts an irgendjemanden. Das Teilen von Lektionen mit der Community ist standardmäßig aktiviert, aber nichts verlässt das System, bis du einen Knopf drückst, und nur Lektionen. Siehe [Community](ch:community).
- Jede echte Änderung läuft immer noch über dich. Die Konsole sagt es deutlich: *every real change still waits on you*.

> **Hinweis** Das Kit ist kostenlos und Open Source unter der MIT-Lizenz. Es ist nicht mit Epic Games verbunden.

## Was du brauchst

- UEFN installiert, mit dem Projekt, an dem du arbeiten möchtest.
- Claude Code, angemeldet.
- Python 3, verwendet vom Konsolen-Server und den Lern-Skripten. Windows ist die Hauptplattform; `.sh`-Versionen der Hooks existieren für macOS und Linux.

Bereit? Gehe zum [quick start](ch:quick-start).
