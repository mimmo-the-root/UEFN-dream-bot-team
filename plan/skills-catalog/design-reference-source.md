# Catalogo sorgente — riferimenti di game design (anonimizzato)

## Origine e metodo

- Origine: cartella locale fornita dal proprietario; percorso, nome del progetto e identificativi omessi su richiesta.
- Natura: raccolta non ufficiale di sintesi AI da sottotitoli di video di game design.
- Il materiale dichiara di non essere affiliato all'autore originale e di non essere una citazione letterale; l'accuratezza andrebbe verificata sulle fonti originali, che non sono state consultate.
- Nessun file LICENSE/NOTICE/COPYING. Materia terza con copyright: non copiare testo, numeri di episodio, esempi, struttura dei reference o file del repo.
- Analisi in sola lettura; nessun file sorgente modificato.

## Contenuto

- Un unico entry point in giapponese, 191 righe, circa 10.099 caratteri, con 14 capitoli tematici: fondamento, rischio/ricompensa, difficoltà, ricompense, onboarding/tempo, feel/controlli, motion, effetti, grafica, UI, audio, tuning/tech, team, GDD/presentazione.
- 14 file di reference tematici, circa 58.383 caratteri totali.
- 2 script Python per convertire sottotitoli e ricostruire i reference; non sono skill e non sono portabili nel kit.
- Un esempio dimostrativo con README e 8 immagini/GIF; esempio terzo, da non copiare.
- Totale: 28 file, circa 1,27 MB, quasi tutto nelle immagini dell'esempio.

## Valutazione per il kit

- Duplicato esatto: no. Sovrapposizione concettuale: alta con retention, game feel, level design, UI, camera/audio, economia, titoli e trailer.
- Valore potenziale: una checklist compatta di review trasversale del game design per quando un gioco sembra piatto, soprattutto su hitstop, ricompense, onboarding, difficoltà, motion/effetti, parametri e team/GDD.
- Rischio principale: licenza assente e origine derivata da materiale audio/video di terzi. Non è possibile importare testo, reference, numeri o esempi.
- Se ricreata: deve essere una skill originale in inglese, senza attribuzione, senza numeri di episodio, senza esempi tratti dal repo e senza citare la pagina o il canale; solo principi generali riscritti e adattati a UEFN/Fortnite/Verse.

## Decisione ed esito

L'utente ha scelto **Sì** per la sola proposta `game-design-review`. La skill è stata scritta da zero in inglese, adattata a UEFN/Fortnite/Verse, senza copiare testo, numeri, esempi o struttura; non cita l'autore né la fonte.

- Skill: `user-level-skills/game-design-review/SKILL.md`, commit `b864ffd`.
- Indice aggiornato; manuale, stats e wiki kit ricostruiti.
- `validate_skills`: 80 skill, 0 errori, con un warning di soft cap accettato.
- `privacy_scan`: clean.

## Growth / token budget

`skill entry points 248667 chars (~62166 tokens), baseline 195729`: limite +10% = 215302, quindi `token_budget` resta OVER anche dopo questa skill. Baseline NON aggiornata; la crescita è deliberata e registrata qui.

Suite finale: 188/189 passi, solo `token_budget` FAIL come previsto. File toccati dai test ripristinati. Nessun push.
