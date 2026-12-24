<!-- i18n: lang=it source=docs/manual/uefn-map-project.md reviewed=no srcsha=ea79b8d67359 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../../docs/manual/uefn-map-project.md">docs/manual/uefn-map-project.md</a>.</em></p>

# Un progetto mappa UEFN

Che cosa mette il kit in un progetto che è una **mappa** (un island che giocherai e pubblicherai), e quali documenti produce.

## Configurazione

Apri una sessione dalla cartella `Content` del progetto. Se il progetto non ha ancora il kit, il kit chiede se è una mappa o un prodotto Fab. Rispondi **mappa** e mostra quanti file copierebbe, chiede il tuo sì, copia il contenuto di `project-template/` dentro `Content/` (senza mai sovrascrivere un file che esiste già) ed esegue i passaggi di configurazione. Gli hook iniziano a funzionare dalla sessione successiva. Il modo manuale è nella *Guida rapida*.

## Imparare dalla mappa

Il kit legge il codice Verse, i documenti e i device a ogni avvio di sessione. Per farlo subito premi **Learn from this map** nella pagina Knowledge: il kit prepara da solo le ricette dei tuoi device e delle tue meccaniche, e l'agente completa l'apprendimento alla fine della sua prossima risposta (blueprint e lezioni su come fare). Approvi il risultato nella scheda *To approve*.

## Che cosa c'è nel progetto

| Dove | Che cosa |
|---|---|
| `CLAUDE.md` | L'identità del progetto e le regole che gli agenti seguono. |
| `.claude/` | Comandi (`/verse-check`, `/handoff`, `/devlog`, `/jam-check`, `/concept-card` e altri) e i comandi sicuri già approvati. |
| `Claude/hooks/` | Gli script e le pagine della console. Aggiornati dal kit stesso. |
| `Claude/docs/` | I documenti propri del progetto, elencati qui sotto. Sono i TUOI dati: il kit non li sovrascrive mai. |
| `Claude/logs/` | Log: modifiche Verse, errori di build, eventi della console. |

## I documenti prodotti dal kit

- **`SPEC.md`**: che cos'è la mappa e come funziona.
- **`ROADMAP.md`** e **`STATUS.md`**: il piano e a che punto sei.
- **`BUGS.md`**: problemi noti, con quelli risolti riassunti.
- **`RETENTION-NOTES.md`**, **`RELEASE-READINESS.md`**, **`TEST-PLAN.md`**, **`DESIGN-SYSTEM.md`**, **`DEPENDENCY-MAP.md`**: compilati man mano che il lavoro ne ha bisogno.
- **`map/`**: una mappa del tuo codice Verse e dei tuoi device che gli agenti leggono al posto dell'intero progetto.
- **`HANDOFF.md`**: scritto da `/handoff` per la sessione successiva.
- **`concept-card.md`** e **`devlog.md`**: scritti da `/concept-card` e `/devlog`, utili soprattutto per una jam.
- **`archive/`**: vecchie voci di stato e vecchio storico delle intestazioni spostati fuori dai file che gli agenti leggono.

## I file Verse

Ogni file Verse inizia con il suo nome, un riepilogo in inglese sempre aggiornato, e la data e la versione reali. Nel file non vive alcuno storico delle modifiche: ogni modifica è una riga in `Claude/logs/verse-changes.jsonl`.

## Perché il kit sta dentro il progetto

`Content` è la cartella che UEFN sincronizza, quindi documenti e log viaggiano con il progetto quando cambi computer. Una mappa è tua da pubblicare, quindi avere i file del kit al suo interno è innocuo. È esattamente ciò che NON è vero per un prodotto Fab: vedi il capitolo successivo.
