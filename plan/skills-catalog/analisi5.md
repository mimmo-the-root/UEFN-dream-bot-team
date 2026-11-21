# Catalogo sorgente — interfaccia e motion (anonimizzato)

## Origine e metodo

- Origine: cartella locale fornita dal proprietario; percorso, nome del progetto, autore, aziende, siti, URL, comandi di installazione e identificativi omessi su richiesta.
- Licenza dichiarata: MIT, senza riportare il titolare del copyright.
- Analisi in sola lettura; nessun file sorgente modificato.
- Contenuto: 31 file totali, 16 `SKILL.md` e 2 cheat sheet di supporto.
- Il filtro richiesto è “solo skill utili per il game”: il materiale è quasi tutto web/nativo/app-specific e non contiene indicazioni UEFN, Fortnite o Verse.

## Contenuto

- 16 entry point: la maggioranza copre animazioni UI, revisione del motion, performance, vocabolario, selezione di librerie, prototipazione, test UI con dati avversari e guide specifiche per piattaforme o librerie di terze parti.
- 2 cheat sheet: riferimenti generali su performance e UI; non sono skill e non vengono importate.
- Nessun codice, reference o esempio copiato: le idee trasferibili vengono riscritte da zero in inglese e adattate a UEFN/Fortnite/Verse.

## Esclusioni

- Guide legate a linguaggi, framework, librerie o sistemi operativi specifici: non sono utili per il kit e porterebbero identificativi estranei.
- Prototipazione UI: duplicata dalla skill `prototype` già presente nel kit.
- Selection di librerie esterne: non applicabile all’ambiente UEFN.
- Suggerimenti estetici generici per progetti web: troppo distanti dal contesto Fortnite e dai vincoli del kit.

## Shortlist — 6 candidati valutati

| # | Candidato | Perché è utile al game |
|---|---|---|
| 1 | `ui-motion-decisions` | Decide se una transizione debba esistere, il suo scopo, la frequenza, le proprietà, la curva e la durata; utile per HUD, menu, feedback e schermate Widget in UEFN. |
| 2 | `motion-review` | Revisione severa del motion già implementato, con finding, priorità e verdetto; utile prima di chiudere un loop UI o un aggiornamento. |
| 3 | `motion-performance` | Diagnostica animazioni che scattano o cadono di frame, con attenzione a budget per frame, proprietà economiche e costi di tick/render in UEFN. |
| 4 | `motion-audit-plan` | Audit in sola lettura di tutta la superficie di motion di un’interfaccia, con finding prioritarie e piani autonomi per chi implementerà. |
| 5 | `ui-stress-test` | Stress-test di una schermata con dati worst-case realistici: nomi lunghi, liste vuote, conteggi enormi, label localizzate; utile per Widget Blueprint e Canvas UI. |
| 6 | `motion-vocabulary` | Glossario inverso che trasforma una descrizione vaga di effetto nel termine corretto, per prompt e comunicazione con designer o agenti. |

**Decisione:** in attesa della scelta Sì/No dell’utente, una proposta alla volta. Nessuna skill creata finché non arriva l’approvazione.

## Privacy

- Nessun nome, URL, autore, prodotto o identificativo della fonte compare in questo catalogo.
- Le eventuali skill approvate saranno originali, in inglese, senza attribuzione e senza citare la sorgente.
