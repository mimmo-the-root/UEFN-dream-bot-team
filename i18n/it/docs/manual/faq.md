<!-- i18n: lang=it source=docs/manual/faq.md reviewed=no srcsha=3b44443c072b -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../../docs/manual/faq.md">docs/manual/faq.md</a>.</em></p>

# Domande e risposte

## Il kit modifica la mia mappa?

Solo quando chiedi al coder una modifica, e solo tramite gli strumenti propri dell'editor. Il kit scrive anche i propri file: documenti in `Claude/docs/`, log in `Claude/logs/`, e i file che gestisce in `Claude/hooks/`.

## Costa denaro?

Il kit è gratuito (licenza MIT). Paghi Claude stesso, come faresti normalmente. Il kit cerca di tenere basso questo costo: model più economici per i controlli e gli aiutanti, dimensioni dei task, e accorciamento della cronologia. Il [capitolo sul team](ch:your-team) elenca quale model usa ogni agente.

## Mi servono Obsidian, una chiave API o un account Discord?

No, per tutti e tre. Il second brain è facoltativo, il classificatore del curatore della community richiede una chiave API facoltativa e il kit funziona anche senza, e Discord è solo il posto dove si risponde alle domande.

## Posso usarlo su più mappe?

Sì, è per questo che è stato costruito. Fai la fase 1 una volta sola e la fase 2 per ogni progetto. Ciò che il kit impara sui generi è condiviso tra le tue mappe; le note private di ogni mappa restano dentro quella mappa.

## Che cosa esce dal mio computer?

Nulla, a meno che tu non attivi la condivisione con la community e premi Contribute su una lezione, dopo aver visto il testo esatto. I nomi delle mappe, il codice, i blueprint e le note non escono mai. Vedi [Community](ch:community).

## Funziona su macOS o Linux?

I comandi di questo manuale sono scritti prima per Windows, perché è lì che gira UEFN. Gli script del kit sono in Python e shell, e il server della console esiste sia in Python sia in PowerShell.

## Claude dice che non vede il mio progetto in UEFN.

Il server MCP serve il progetto aperto in UEFN. Apri prima il progetto giusto, poi controlla [Claude perde UEFN](ch:troubleshooting#claude-loses-uefn).

## La console è vuota.

Aprila come `http://127.0.0.1:8765/`, non come file. Se il puntino in alto è rosso, vedi [La console mostra uno stato rosso](ch:troubleshooting#the-console-shows-a-red-status).

## What's new è vuota.

Vedi [La pagina What's new è vuota](ch:troubleshooting#the-what-s-new-page-is-empty).

## Come mi aggiorno?

Esegui `/kit-update --fetch` in una sessione, poi apri una nuova sessione. Vedi [Risoluzione dei problemi](ch:troubleshooting).

## Posso cambiare un agente?

Sì. Metti un agente con lo stesso nome nella cartella `.claude/agents/` del progetto. Sostituisce quello a livello utente solo in quel progetto.

## Dove segnalo un errore o chiedo una funzione?

Apri una issue su [GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose), oppure chiedi su [Discord](https://discord.gg/WXF9UgzvRX).

## È ufficiale?

No. Il kit non è affiliato a Epic Games. Fortnite e UEFN sono marchi di Epic Games.
