# Catalogo skill installate — sakurai-skill-main

## Origine e license

- Origine: `Downloads/ROUTING/sakurai-skill-main/sakurai-skill-main/`.
- Natura: repo GitHub non ufficiale, fan-made, con una sola Agent Skill in giapponese costruita dai sottotitoli automatici di 257 video di un canale YouTube di game design.
- README: dichiara esplicitamente che non è affiliato all'autore, che il contenuto è una sintesi AI e non una citazione letterale, e che l'accuratezza va verificata sui video originali.
- **Nessun file LICENSE/NOTICE/COPYING** nel repo. Materia terza con copyright: non copiare testo, numeri di episodio, esempi, struttura dei reference o file del repo.
- Questa analisi è stata fatta in sola lettura; nessun file della cartella sorgente è stato modificato.

## Contenuto

- `skills/sakurai/SKILL.md`: unico entry point, 191 righe, ~10.099 char, giapponese. Frontmatter con `name` e `description` lunga.
- 14 chapter tematici nel SKILL.md: fondamento, game design come rischio/ricompensa, difficoltà, ricompense, onboarding/tempo, feel/controlli, motion, effetti, grafica, UI, audio, tuning/tech, team, GDD/presentazione/PR.
- `skills/sakurai/references/`: 14 file, ~58.383 char totali, divisi per categoria (`gameplay`, `planning`, `concepts`, `specs`, `motion`, `effects`, `graphics`, `ui`, `sound`, `tech`, `team`, `mindset`, `pr`, `misc`). Ogni punto riporta numero e titolo del video sorgente.
- `tools/`: 2 script Python per convertire sottotitoli e ricostruire i reference per categoria; non sono skill e non sono portabili nel kit.
- `examples/hajiki/`: README e 8 immagini/GIF di un prototipo Godot usato come dimostrazione; esempio terzo, da non copiare.
- Totale repo: 28 file, ~1,27 MB (quasi tutto nelle immagini dell'esempio).

## Valutazione per il kit

- **Duplicato esatto:** no. **Sovrapposizione concettuale:** alta con `fortnite-retention-gamedesign`, `game-feel-uefn`, `level-design-uefn`, `game-ui-designer`, `camera-audio-uefn`, `economy-sim`, `fortnite-title-description`, `fortnite-social-trailer`.
- **Valore potenziale:** una checklist compatta di review del game design, soprattutto su hitstop, ricompense, onboarding, difficoltà, motion/effects, parametri e team/GDD. Il kit ha già molte di queste discipline, ma non una skill unica di review trasversale in stile "cosa controllo quando un gioco sembra piatto".
- **Rischio principale:** licenza assente e origine derivata da materiale audio/video di terzi. Non è possibile importare il testo, i reference, i numeri dei video o gli esempi.
- **Se ricreata:** deve essere una skill originale in inglese, con nome diverso da `sakurai`, senza attribuzione all'autore, senza numeri di episodi, senza esempi tratti dal repo e senza citare la pagina YouTube; solo principi generali riscritti e adattati a UEFN/Fortnite/Verse. Deve richiamare esplicitamente le skill del kit già esistenti invece di duplicarle.

## Decisione ed esito

L'utente ha scelto **Sì** per la sola proposta `game-design-review`. La skill è stata scritta da zero in inglese, adattata a UEFN/Fortnite/Verse, senza copiare testo, numeri di episodio, esempi o struttura dal repo sorgente; non cita l'autore né il canale YouTube.

- Skill: `user-level-skills/game-design-review/SKILL.md`, commit `b864ffd`.
- Indice aggiornato in `docs/manual/skill-catalog.md`; manuale, stats e wiki kit ricostruiti (skills 68).
- `validate_skills`: 80 skill, 0 errori; un warning per `SKILL.md is 4665 chars (soft cap 3000)`, accettato perché il testo è originale e il contenuto è una checklist trasversale.
- `privacy_scan`: clean.

## Growth / token budget

`skill entry points 248667 chars (~62166 tokens), baseline 195729`: limite +10% = 215302, quindi `token_budget` resta OVER anche dopo questa skill. Baseline NON aggiornata, come da regola del proprietario; la crescita è deliberata e registrata qui. Un eventuale assorbimento richiede un cambio dedicato con `--update` e motivazione nel CHANGELOG.

Suite finale: `python tests/run_all.py` → `188/189 steps passed`, solo `token_budget` FAIL come previsto; log `AppData/Local/Temp/opencode/run_all_sakurai.log`. File toccati dai test `plan/telemetry/t-023-pinning.json` e `project-template/Claude/logs/token-ledger.json` ripristinati. Nessun push.
