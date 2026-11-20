# Catalogo skill — UEFN-Ducky installato (app locale)

- **Percorso analizzato:** `AppData/Local/UEFN-Ducky/` (sola lettura, nessun file toccato).
- **Data analisi:** 2026-11-20. **Ramo kit:** `r1/oc-skills`.
- **Autorizzazione:** analisi completa di tutte le sottocartelle e i file presenti.
- **Che cos'è:** dati installati dell'app desktop UEFN-Ducky: skill pack first-party, plugin con skills UEFN/3D/media/account, cache, DB locale, versioni parziali e webview.
- **Duplicati ignorati:** `versions/app-1.2.50{2..6}.partial/_internal/frontend/skill_packs/` contiene 10 `SKILL.md` duplicati (5 `ducky` + 5 `ponytail`), non inventariati.
- **Conteggi:** radice 19 cartelle + 10 file; `versions/` 12.262 file / 1.272 sottocartelle; `uefn_plugins/` 1.545 file / 378 sottocartelle; `skill_packs/` 30 file; `uefn_plugins/` 122 `SKILL.md` in 11 plugin con skills; totale `SKILL.md` utili: 124.

## Licenze e provenienza

- **Ducky Source-Available License v1.0** (`LicenseRef-Ducky-SAL-1.0`), first-party: `skill_packs/ducky` e, per la regola dell'art. 5a, i skill pack ufficiali `skills/` dei plugin Ducky restano SAL anche quando il codice del plugin è MIT.
- **MIT di terzi:** `skill_packs/ponytail` (Dietrich Gebert); le 93 skill `blender/skills/*` (github.com/arjun988); script vendored Adobe.
- **GPL-3.0-or-later:** plugin `forge`; add-on Blender MCP vendored nei plugin. Da verificare prima di riutilizzare idee o testi.
- **Proprietary:** plugin `account`, `allow_redistribute: false`: non riutilizzabile.
- **Servizi esterni a pagamento:** `meshy-api` e `tripo-api` (MIT, ma chiavi API e crediti esterni).
- **Regola FASE 3:** da zero, in inglese, adattate a UEFN/Verse/Fortnite, senza riprendere testi, strutture o nomi di file di queste skill e senza citarne la provenienza.

## Inventario — skill pack e plugin non-Blender

| Nome | Cartella relativa | Scopo | Trigger | Target | Match kit | Utilità | Nota |
|---|---|---|---|---|---|---|---|
| `ducky` | `skill_packs/ducky/` | Pannello app, hook IDE, Skills studio, chat, publish privato | setup/app | Ducky UI | nessuno | bassa | specifico app |
| `ponytail` | `skill_packs/ponytail/` | YAGNI, scala della pigrizia, review e trimming codice | scrivere/rivedere | generico | parziale `token-aware-coding`, `uefn-agent-discipline` | media | MIT terzi |
| `animation` | `uefn_plugins/uefn/skills/animation/` | Animazioni scheletriche, Mixamo/FBX, IK retarget, Sequencer | animare/retarget | UEFN | nessuno | alta | nuova |
| `conversations` | `uefn_plugins/uefn/skills/conversations/` | NPC LLM parlanti via Persona Modifier | NPC parlanti | UEFN/Verse | parziale `genre/llm-npc-conversations`, `game-ai-uefn` | media | arricchisce tecnica esistente |
| `datatables` | `uefn_plugins/uefn/skills/datatables/` | DataTable: struct, JSON/CSV, capability-guarded | tabelle dati | UEFN | duplicato `uefn-assets-data` | bassa | sovrapposizione |
| `islandsettings` | `uefn_plugins/uefn/skills/islandsettings/` | MaxPlayers, team, spawn pad, starting class | setup sessione | UEFN | parziale `uefn-level-devices` | media | regola pratica utile |
| `leveldesign` | `uefn_plugins/uefn/skills/leveldesign/` | Blockout, flusso, spawns, lighting, worldgen | level design | UEFN | duplicato `level-design-uefn` | bassa | — |
| `localization` | `uefn_plugins/uefn/skills/localization/` | PO export, auto/manual translation, L10N, UI localizzata | tradurre isola | UEFN | nessuno | alta | nuova |
| `materials` | `uefn_plugins/uefn/skills/materials/` | Materiali, MF_, acqua/starfield, validatori publish | materiali | UEFN | duplicato `uefn-materials`, `genre/materials` | bassa | — |
| `metahuman` | `uefn_plugins/uefn/skills/metahuman/` | MetaHuman Creator, Mesh-to-MetaHuman, NPC spawner | metahuman | UEFN | nessuno | media | nuova |
| `modeling` | `uefn_plugins/uefn/skills/modeling/` | Import FBX/glTF, LOD, collision, Nanite, Geometry Scripting | mesh processing | UEFN | parziale `uefn-physics-mesh` | media | — |
| `npc-ai` | `uefn_plugins/uefn/skills/npc-ai/` | Ricette NPC/enemy, armi, attributi, projectili | enemy AI | UEFN/Verse | duplicato `game-ai-uefn` | bassa | — |
| `pcg` | `uefn_plugins/uefn/skills/pcg/` | PCG Mode Shift+7, tool e impostazioni | scatter | UEFN | duplicato `uefn-pcg` | bassa | — |
| `physics` | `uefn_plugins/uefn/skills/physics/` | Physics Beta, FortPhysics, impulse, volume event | fisica | UEFN | parziale `uefn-physics-mesh` | media | — |
| `scenegraph` | `uefn_plugins/uefn/skills/scenegraph/` | Entità, componenti, Entity Prefab, Verse API | entities/prefab | UEFN | nessuno | alta | nuova |
| `tester` | `uefn_plugins/uefn/skills/tester/` | Device-graph simulation, harness Verse, session probe | testing | UEFN | parziale `uefn-session-regression` | media | — |
| `uefn` | `uefn_plugins/uefn/skills/uefn/` | Dispositivi piazzati, DeviceToolset, wiring `@editable` | dispositivi | UEFN | parziale `uefn-level-devices` | media | — |
| `uefn-logs` | `uefn_plugins/uefn/skills/uefn-logs/` | Output Log reale Verse/Fortnite | debugging log | UEFN | duplicato `uefn-editor-logs` | bassa | — |
| `unreal-engine` | `uefn_plugins/uefn/skills/unreal-engine/` | unreal-mcp ufficiale, discover→describe→call_tool | UE5 generico | UE5 | parziale `mcp-tool-contracts` | media | — |
| `verse` | `uefn_plugins/uefn/skills/verse/` | Sintassi Verse, effects, task, fix compile, lag-free | scrivere Verse | Verse | duplicato `verse-patterns`, `uefn-verse-build` | bassa | — |
| `vfx` | `uefn_plugins/uefn/skills/vfx/` | Niagara da stock module, user params, publish-safe | VFX Niagara | UEFN | duplicato `uefn-vfx-niagara` | bassa | — |
| `virtualpointer` | `uefn_plugins/uefn/skills/virtualpointer/` | TouchMapping/PointerSelect/Zoom, swipe, pinch, world trace | pointer/touch | UEFN/Verse | parziale `uefn-ui-widgets`, `console-ui` | alta | nuova |
| `account` | `uefn_plugins/account/skills/account/` | Sign-in, publish plugin Store, team, Ducky AI | account/store | account Ducky | nessuno | bassa | proprietario, non riutilizzabile |
| `adobe` | `uefn_plugins/adobe/skills/adobe/` | Illustrator/Photoshop/AE/Premiere via MCP | grafica Adobe | Adobe desktop | nessuno | media | script vendored MIT |
| `browser` | `uefn_plugins/browser/skills/browser/` | Browser Chromium in-app + CDP/DOM automation | web/CDP | browser Ducky | nessuno | media | nuova |
| `forge` | `uefn_plugins/forge/skills/forge/` | Model/sculpt/rig/anim in Ducky, recipe, QA, send UEFN | modeling 3D | Forge/Blender | nessuno | alta | nuova, GPL da verificare |
| `island-media-kit` | `uefn_plugins/island-media-kit/skills/island-media-kit/` | Video/trailer/thumbnail con `imk_*`, timeline, export | media | media Ducky | parziale `fortnite-social-trailer`, `fortnite-thumbnail-pro` | media | tool-driven |
| `meshy-api` | `uefn_plugins/meshy/skills/meshy-api/` | Discover gratuito poi text/image-to-3D, rig, import | 3D AI | servizio Meshy | nessuno | bassa | API esterna |
| `playtester` | `uefn_plugins/playtester/skills/playtester/` | Playtest reale con visione, multi-tester, ~1s/step | playtest | multi-target | parziale `uefn-session-regression` | alta | nuova |
| `tripo-api` | `uefn_plugins/tripo/skills/tripo-api/` | Text/image-to-3D, retopo, UV, rig, spend lock | 3D AI | servizio Tripo | nessuno | bassa | crediti esterni |
| `typesafe` | `uefn_plugins/typesafe/skills/typesafe/` | Giudice tipizzato noul/choice/score, routing ducky | decisioni/QA | servizio TypeSafe | nessuno | media | nuova |

## Inventario — pack Blender (93 skill)

Tutte in `uefn_plugins/blender/skills/<nome>/`, target Blender 5.1+ via MCP, licenza MIT di terzi, nessun match diretto nel kit (il kit ha UEFN/materiali/VFX, non authority Blender).

- **Direttore (1):** `blender` — controllo `bpy`, import/export UEFN. Utilità alta come disciplina.
- **Workflow/export/materiali/UV/texture/QA (20):** `asset-optimization`, `blender-materials`, `camera-cinematography`, `collision-proxy`, `compositing`, `export-pipeline`, `geometry-nodes`, `godot-export`, `lighting`, `lod-pipeline`, `lookdev`, `procedural-modeling`, `qa-review`, `rendering`, `retopology`, `scene-assembly`, `texture-workflow`, `unity-export`, `unreal-export`, `uv-workflow`. Utilità media: da tradurre in checklist game-ready per UEFN.
- **Personaggi/ambienti/animazione/VFX (23):** `archviz`, `biome-worlds`, `blender-animation`, `character-archetypes`, `character-artist`, `chibi-style`, `cloth-sim`, `creature-artist`, `environment-artist`, `hair-groom`, `hard-surface`, `historical-worlds`, `physics-sim`, `prop-artist`, `rigging`, `sculpting`, `set-dressing`, `vehicle-artist`, `vegetation-artist`, `vfx-fx`, `fantasy-worlds`, `sci-fi-punk-worlds`, `apocalypse-worlds`. Utilità media/bassa: profondità artistica fuori scope kit.
- **Generi (13):** `genre-action-combat`, `genre-card-party-idle`, `genre-metroidvania-roguelike`, `genre-narrative-vn`, `genre-open-world-sandbox`, `genre-puzzle-platformer`, `genre-racing-sports`, `genre-rpg`, `genre-shooter`, `genre-soulslike`, `genre-stealth`, `genre-strategy-sim`, `genre-survival`. Utilità bassa: qui è art direction 3D, non genre skill UEFN.
- **Stili/mood/horror (36):** `analog-found-footage-horror`, `anime-style`, `body-horror-style`, `brutalist-mood`, `cartoon-style`, `comic-book-style`, `cosmic-eldritch-horror`, `cozy-wholesome-mood`, `dark-gritty-mood`, `dream-surreal-mood`, `dream-weirdcore-style`, `folk-horror-style`, `frutiger-aero-style`, `hd-2d-style`, `horror-style`, `indie-horror-aesthetics`, `isometric-style`, `liminal-space-style`, `lowpoly-style`, `manga-style`, `mascot-puppet-horror`, `minimalist-style`, `neon-retrofuturism`, `noir-style`, `painterly-style`, `pixel-art-style`, `psx-horror-style`, `realistic-style`, `retro-16bit-style`, `retro-8bit-style`, `stop-motion-craft-style`, `stylized-style`, `vector-style`, `visual-console-eras`, `voxel-style`, `hand-painted-style`. Utilità bassa: solo se il kit aggiunge una pipeline visiva.

## Duplicati e parziali

- **Duplicati diretti:** `datatables`, `leveldesign`, `materials`, `npc-ai`, `pcg`, `uefn-logs`, `verse`, `vfx`; i `genre-*` Blender per art direction, non per gameplay UEFN.
- **Parziali:** `conversations`, `islandsettings`, `modeling`, `physics`, `tester`, `uefn`, `unreal-engine`, `virtualpointer`, `playtester`, `island-media-kit`, `ponytail`.
- **Nuovi:** `animation`, `localization`, `metahuman`, `scenegraph`, `account`, `adobe`, `browser`, `forge`, `meshy-api`, `tripo-api`, `typesafe`, `ducky` e quasi tutto il pack Blender.

## Shortlist — 15 candidati da valutare

| # | Candidato | Perché |
|---|---|---|
| 1 | `scenegraph` | Colma entità/componenti/prefab Verse, distinto dai dispositivi piazzati. |
| 2 | `virtualpointer` | Input cross-platform touch/mouse/pad con API verificate. |
| 3 | `localization` | Nessuna skill kit dedicata a PO/L10N e UI localizzata. |
| 4 | `animation` | Retarget, Mixamo, Sequencer e playback: tema assente nel kit. |
| 5 | `playtester` | Playtest visivo automatico multi-target, complementare a session regression. |
| 6 | `forge` | Authoring 3D integrato con recipe, QA e send UEFN (verificare GPL). |
| 7 | `blender` | Porta l'authoring Blender come disciplina esplicita, oggi assente. |
| 8 | `asset-optimization` | Budget, topology, naming, gate pre-export da tradurre in check UEFN. |
| 9 | `unreal-export` | UCX/LOD/socket/skeletal mesh utili all'asset pipeline UEFN. |
| 10 | `browser` | Automazione DOM/CDP in-app, nessun equivalente nel kit. |
| 11 | `typesafe` | Decisioni tipizzate e routing agenti: pattern nuovo per review automatiche. |
| 12 | `islandsettings` | Regola concreta MaxPlayers ↔ spawn pad, utile al planning. |
| 13 | `metahuman` | NPC umanoidi realistici non trattati dal kit. |
| 14 | `ponytail` | Disciplina YAGNI più forte di `token-aware-coding`, con eccezioni esplicite. |
| 15 | `tester` | Harness Verse e device-graph simulation da integrare nel collaudo. |

## Decisione dell'utente e ricreazione

Sì per 12 skill, No per 3. Le 12 skill sono state riscritte da zero in inglese, adattate a UEFN/Verse/Fortnite, con frontmatter solo `name`/`description`, sezioni Result / When to use / When not to use / Workflow / Errors / See also e un commit ciascuna.

| Skill creata | Cartella | Commit | Validazione |
|---|---|---|---|
| `scenegraph` | `user-level-skills/scenegraph/SKILL.md` | `bb2370f` | 0 errori |
| `virtualpointer` | `user-level-skills/virtualpointer/SKILL.md` | `47ac729` | 0 errori |
| `localization` | `user-level-skills/localization/SKILL.md` | `c66e562` | 0 errori |
| `animation` | `user-level-skills/animation/SKILL.md` | `afafc48` | 0 errori |
| `playtester` | `user-level-skills/playtester/SKILL.md` | `5d1b60d` | 0 errori |
| `forge` | `user-level-skills/forge/SKILL.md` | `ce81206` | 0 errori |
| `blender` | `user-level-skills/blender/SKILL.md` | `ed88bdd` | 0 errori |
| `asset-optimization` | `user-level-skills/asset-optimization/SKILL.md` | `9fb3d5f` | 0 errori |
| `unreal-export` | `user-level-skills/unreal-export/SKILL.md` | `78fa78f` | 0 errori |
| `islandsettings` | `user-level-skills/islandsettings/SKILL.md` | `e588251` | 0 errori |
| `metahuman` | `user-level-skills/metahuman/SKILL.md` | `e668624` | 0 errori |
| `tester` | `user-level-skills/tester/SKILL.md` | `b2bdf46` | 0 errori |

Non ricreate su richiesta: `browser`, `typesafe`, `ponytail`. I duplicati già presenti nel kit non sono stati riscritti. `validate_skills`: 79 skill, 0 errori. `privacy_scan`: clean. `build_manual`: 23 capitoli up to date; stats e wiki kit ricostruiti (skills 67).

Suite finale: `python tests/run_all.py` → `188/189 steps passed`, solo `token_budget` FAIL come previsto; log `AppData/Local/Temp/opencode/run_all_installed.log`. File toccati dai test `plan/telemetry/t-023-pinning.json` e `project-template/Claude/logs/token-ledger.json` ripristinati. Nessun push.

## Growth / token budget

Il budget non rientra nella tolleranza: `skill entry points 244002 chars (~61000 tokens), baseline 195729`, limite +/-10% = 215302. Con le 5 skill della tornata precedente l'occupazione era 211871; le 12 nuove skill aggiungono 32131 char. Baseline NON aggiornata, come richiesto: il fallimento di `token_budget.py` è atteso e va registrato qui come crescita deliberata del kit, non risolto alzando il numero. Se il proprietario vorrà assorbirlo andrà fatto in un cambio dedicato con `--update` e motivazione nel CHANGELOG.

**Stop:** lavorazione delle 12 skill selezionate completata; nessuna delle 3 skill rifiutate è stata creata.
