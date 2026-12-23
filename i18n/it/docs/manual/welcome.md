<!-- i18n: lang=it source=docs/manual/welcome.md reviewed=no srcsha=1dab45037533 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../docs/manual/welcome.md">docs/manual/welcome.md</a>.</em></p>

# Cos'è questo kit

Un team di 35 agenti AI per le tue mappe UEFN, una console per guardarli lavorare, e un kit che impara da ogni mappa che costruisci.

Dream Bot Team è un setup per [Claude Code](https://claude.com/claude-code) pensato per UEFN (Unreal Editor for Fortnite). Invece di un solo assistente che fa tutto, hai specialisti con un solo compito ciascuno: uno scrive il codice Verse, altri lo controllano, uno tiene il tuo piano e i documenti onesti, uno dà un via libera o un no prima di una release. È stato costruito da un creatore che gestisce circa 50 isole, per non farle confondere tra loro.

## Cosa fa per te

- **Scrive e corregge il codice Verse in un ciclo sicuro.** L'agente coder segue un ciclo di compilazione e correzione, e due revisori indipendenti controllano ogni task prima che conti come completato.
- **Tiene un piano.** Ogni modifica parte da un task in `Claude/docs/ROADMAP.md`. L'agente che scrive il codice non apre né chiude mai task di sua iniziativa.
- **Trova le regressioni dopo ogni playtest,** in automatico, e aggiorna i tuoi documenti.
- **Impara dalle tue mappe.** Legge il tuo codice Verse, i tuoi documenti e i tuoi dispositivi, e propone lezioni per il tuo genere. Le approvi tu. Vedi [Skill e lezioni](ch:skills-and-lessons).
- **Ti mostra cosa sta succedendo.** Una console locale accende ogni agente mentre lavora. Vedi [La console](ch:the-console).
- **Aiuta la mappa a farsi trovare,** con otto skill di crescita per titoli, miniature, trailer, piani di lancio e note di patch.

## Cosa non fa

- Non sostituisce UEFN né Claude Code. Gira dentro Claude Code, in un terminale aperto nella cartella `Content/` del tuo progetto.
- Non invia nulla a nessuno da solo. Condividere lezioni con la community è attivo di default, ma non esce nulla finché non premi un pulsante, solo lezioni, e solo dopo che hai premuto un pulsante. Vedi [Community](ch:community).
- Ogni modifica reale passa comunque da te. La console lo dice chiaramente: *ogni modifica reale aspetta ancora te*.

> **Note** Il kit è gratuito e open source con licenza MIT. Non è affiliato a Epic Games.

## Cosa ti serve

- UEFN installato, con il progetto su cui vuoi lavorare.
- Claude Code, con l'accesso effettuato.
- Python 3, usato dal server della console e dagli script di apprendimento. Windows è la piattaforma principale; esistono versioni `.sh` degli hook per macOS e Linux.

Pronto? Vai alla [guida rapida](ch:quick-start).
