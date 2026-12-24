<!-- i18n: lang=pt-BR source=README.md reviewed=no srcsha=29957bda1ecc -->
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../it/README.md) &#183; [Espa&#241;ol](../es-419/README.md) &#183; [Portugu&#234;s (BR)](README.md) &#183; [Fran&#231;ais](../fr/README.md) &#183; [Deutsch](../de/README.md) &#183; [&#26085;&#26412;&#35486;](../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../README.md">README.md</a>.</em></p>

<p align="center"><img src="../../docs/images/logo.jpg" alt="Dream Bot Team for UEFN: agentes de IA para mapas do Fortnite" width="640"></p>

# UEFN Dream Bot Team: agentes de IA e ferramentas MCP para mapas do Fortnite

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases) [![Tests](https://img.shields.io/github/actions/workflow/status/mimmo-the-root/UEFN-dream-bot-team/tests.yml?branch=main&label=tests&style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/actions/workflows/tests.yml) [![GitHub stars](https://img.shields.io/github/stars/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/stargazers)
![UEFN: Unreal Editor for Fortnite](https://img.shields.io/badge/UEFN-Unreal_Editor_for_Fortnite-blueviolet?style=flat-square&logo=fortnite&logoColor=white) ![Verse code](https://img.shields.io/badge/Verse-code-informational?style=flat-square) ![format: Agent Skills](https://img.shields.io/badge/format-Agent_Skills-0A7BBF?style=flat-square) ![last commit](https://img.shields.io/github/last-commit/mimmo-the-root/UEFN-dream-bot-team?style=flat-square) ![Claude Code kit](https://img.shields.io/badge/Claude_Code-kit-orange?style=flat-square) ![Fortnite maps](https://img.shields.io/badge/Fortnite-maps-blue?style=flat-square) [![Sitemap](https://img.shields.io/badge/sitemap-xml-lightgrey?style=flat-square)](https://mimmo-the-root.github.io/UEFN-dream-bot-team/sitemap.xml) [![Downloads](https://img.shields.io/github/downloads/mimmo-the-root/UEFN-dream-bot-team/total?style=flat-square&label=kit%20downloads&color=success)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases)
![UEFN MCP tools mapped](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.mcp_tools&label=UEFN%20MCP%20tools%20known%20%2843.00%20list%29&color=informational&style=flat-square) ![proven UEFN MCP recipes](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.recipes_earlier_uefn&label=MCP%20recipes%20proven%20on%20an%20earlier%20UEFN&color=informational&style=flat-square) ![AI agents](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.agents&label=AI%20agents&color=success&style=flat-square) ![skills](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.skills&label=skills&color=informational&style=flat-square) ![lessons](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.lessons&label=genre%20lessons&color=success&style=flat-square)


O **Dream Bot Team** é um kit gratuito e de código aberto para o Claude Code que cria, testa e melhora mapas de **UEFN** (Unreal Editor for Fortnite) com uma equipe de agentes de IA. Você descreve o jogo; a equipe planeja, constrói por meio do **UEFN MCP**, escreve o código **Verse**, confere o próprio trabalho com dois revisores independentes e para para perguntar a você sempre que um passo for seu. Nada é apagado pelas suas costas e nada é publicado até você mandar.

**[A ideia por trás](docs/PHILOSOPHY.md)** (cinco minutos) | **[A história](docs/MANIFESTO.md)** | **[O manual](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**

A v1.114 é o **primeiro marco**, não o fim: o ciclo completo de uma ideia até um MVP jogável, e uma base para continuar melhorando. Não vamos parar por aqui.

## O que você recebe

- **Trinta e cinco agentes, um trabalho para cada** (vinte agentes da equipe, cinco subagentes UEFN MCP para o laboratório e dez agentes de área, cada um dono de uma fatia das ferramentas do editor). Quem escreve o código nunca o revisa.
- **Um ciclo que começa pelo plano.** Ideia, especificação, plano, tarefas, ambiente, build, auditoria, entrega. Uma tarefa só está concluída quando dois revisores independentes concordam, e um passo que é seu aparece como "sua vez", nunca como verde.
- **Todo o UEFN MCP mapeado e acompanhado.** 109 toolsets e 1676 ferramentas no UEFN 6.0.0 (668 de leitura, 905 de escrita, 103 de execução, conforme o servidor as declara; 807 no 43.00, 388 no 42.40), encontrados e comparados automaticamente, para que uma atualização silenciosa ou uma ferramenta renomeada seja notada; cada ferramenta está em um de cinco estados (comprovada neste UEFN, comprovada em um UEFN anterior e a repetir aqui, respondeu, não testada, a repetir) e as que sabidamente travam o editor são recusadas.
- **Um guardião de modelos grátis, ligado por padrão.** Um pequeno ajudante em segundo plano verifica somente modelos grátis (uma rodada a cada 10 minutos, no máximo 100 chamadas por dia, nunca um modelo pago, em qualquer modo do roteador). Para desligá-lo, use o botão Keeper na página Models do console ou crie o arquivo `Claude/KEEPER-STOP`; ele não custa nada.
- **Um catálogo de 223 mecânicas de jogo** (`/mechanic`): o que cada uma precisa, seus casos-limite e bugs comuns, e como o UEFN faz.
- **Um Agent Console.** Um painel local: quem está trabalhando, em que ponto o jogo está, o que precisa de você, quanto custou, e uma página Score que compara o jogo com o próprio plano.
- **Ele aprende com os seus mapas** e mantém os seus dados no seu computador. Compartilhar lições é opcional e privado por padrão.
- **Um modo Fab** para produtos que você vende: o kit verifica o pacote segundo as regras da Epic, escreve o anúncio e o manual do usuário, e não instala nada no produto.
- **Gratuito, licença MIT**, para uma ilha ou cinquenta.

## O que está comprovado e o que não está

Separamos o que rodou em um editor real do que foi apenas verificado offline. Toda release repete esta tabela.

| Parte | Status |
|---|---|
| Receitas do UEFN MCP (599 de 614) | Cada uma rodou e foi relida em um editor real de um UEFN anterior (43.00 e antes). Nenhuma está comprovada ainda na build atual do UEFN (6.0.0): a prova só é contada quando a build do UEFN é registrada com ela, por isso aparecem como comprovadas em um UEFN anterior, a repetir aqui |
| Mapa piloto Chicken Roundup (construído pelo MCP, Verse compila, referências relidas) | Construído e relido em um editor real; uma partida completa com jogadores está sendo validada e esta linha muda quando ela tiver sido jogada |
| Páginas do console, regras de design, testes do kit | Verificados offline por testes e `ui_lint.py`; `tools/shoot_consoles.py` abre cada página em um navegador real |
| Verificações Fab, simulador de economia, verificações de jam, verificação estática de Verse | Verificados offline em projetos de exemplo |

## Quando você NÃO precisa deste kit

- Você vai mudar um device ou uma linha de Verse. Peça direto ao Claude Code; o plano, a revisão e os documentos do kit são sobrecarga para um conserto de dez minutos.
- Você já escreve Verse com facilidade e um assistente basta. O kit compensa quando você cuida de muitos mapas ou quer uma trilha de auditoria.
- Seu projeto não é de UEFN. As receitas, o mapa do MCP e os agentes são todos sobre o Unreal Editor for Fortnite.
- Você não usa o Claude Code, ou não quer arquivos extras no seu projeto. Um projeto de mapa recebe uma pasta `Claude/` e regras de projeto (um produto Fab não recebe nenhuma).
- Você quer gastar o mínimo possível de tokens. Dois revisores e documentos vivos custam tokens de propósito.

## Da ideia a um jogo jogável

| Passo | Você digita | O Claude escreve | Você decide |
|---|---|---|---|
| Ideia, gênero, especificação | `/spec "your idea"` | `GAME-SPEC.md` (ciclo em 5 linhas, histórias, critérios de sucesso, riscos, fontes) | o gênero, uma aprovação |
| Princípios e plano | `/game-plan` | `CONSTITUTION.md`, `PLAN.md` | uma aprovação |
| Tarefas | `/task-list` | a tabela Tasks em `ROADMAP.md` | nada |
| Verificação | `/consistency` | um relatório somente leitura | o que corrigir primeiro |
| Ambiente e playtest | `/environment`, `/environment --playtest` | o retrato do ambiente, `PLAYTEST.md` | os passos que só você pode fazer |
| Auditoria | `/audit` | `AUDIT.md`: bugs pequenos corrigidos, os sérios listados | o que fazer com cada um dos sérios |
| Entrega | `/delivery` | `DELIVERY-GATE.md` | marcar cada item você mesmo, fazer a release privada |

### Experimente a demo piloto

O kit traz o Chicken Roundup: especificação, plano, tarefas e uma lista de playtest. **Não use o seu mapa de verdade.** Crie um projeto UEFN novo e vazio, abra o Claude Code na pasta `Content` dele, rode `/kit-update` e depois `/demo` (com você) ou `/demo --auto` (a IA aprova cada passo). Um cronômetro na página Docs mede a execução. Se parar no vermelho, faça apenas o que ele disser e continue.

## O Agent Console

Um único sistema de design para todas as páginas: a cor significa status (verde concluído, âmbar sua vez, vermelho bloqueado, ciano em execução, cinza não iniciado), só movimento discreto, contraste legível, palavras simples. Veja [design do console](docs/console/DESIGN.md) e [produto do console](docs/console/PRODUCT.md).

**Console**, a equipe trabalhando (dados de demonstração):

![Agent Console](docs/images/agent-console.png)

**Docs**, da ideia à entrega, com a próxima ação e o que é a sua vez:

![Docs page, Plan tab](docs/images/agent-console-docs-plan.png)

**Skills**, o que espera por você e o que o kit aprendeu:

![Knowledge page](docs/images/agent-console-skills.png)

**Flow**, o pipeline como um quadro, com tokens por agente:

![Flow page](docs/images/agent-console-flow-of-flows.png)

Também há: **Stats** (tempo e tokens), **Score** (o jogo contra o plano, critério por critério), **News** (o que mudou no kit), **Models** (roteamento grátis e chaves) e **Fab** (o pacote do produto está pronto?).

## Novidades (v1.108 - v1.124.150)

- **v1.124.108 a v1.124.150**: o pipeline automático tem um botão liga/desliga e um botão por tarefa ou release, limpa a si mesmo e rotaciona os logs; a página Problems lista apenas o que ainda está errado; a página Flow sempre mostra o que o pipeline está fazendo; o console e o manual estão disponíveis em mais idiomas (`i18n/`).
- **v1.124.107**: os testes do watchdog passam em uma máquina sem Claude Code nem OpenCode instalados (runners do GitHub).
- **v1.124.95**: o kit age somente em projetos UEFN e para apenas o console que ele iniciou, nunca um programa que só está ocupando a porta.
- **v1.124.94**: o pipeline automático inicia o próprio worker (Claude Code headless ou OpenCode, o que estiver instalado; configuração `pipeline.worker`) e avisa claramente quando falta um programa de worker.
- **v1.124.92**: o Cod reivindica cada pacote do relay por script (pasta running, lease ativo, HEARTBEAT, tarefa do roadmap), para que a página Tasks fique correta enquanto ele trabalha.
- **v1.124.68**: a página What's new remove o cartão da game jam e a lista de arquivos guardados tenta de novo sozinha.
- **v1.124.67**: `exit` fecha o servidor do console e o guardião do pipeline, e o erro do hook Stop depois de uma atualização do kit sumiu.
- **v1.124.66**: as verificações de release passam no GitHub: um teste travado não derruba mais o runner, e o teste de reset-lab, exclusivo do Windows, é pulado nos outros sistemas.

- **v1.124.61**: correções de segurança no roteador: valores de cabeçalho não podem mais dividir uma resposta, a redução da transcrição lê o texto em uma única passada, a verificação de Origin recusa uma quebra de linha no final.

- **v1.124.60**: três modos de custo (pago/misto/grátis), a sonda de progresso mantém os pacotes iniciados, guardião de modelos sem limite, hot cache por worker, guardian/watchdog consertados, uma única rota de decisão de modelo.

- **v1.119, um agente por área.** Dez agentes, cada um dono de uma fatia das 807 ferramentas do editor (leituras, level e PCG, assets, devices, Scene Graph, Verse e sessões, UI, efeitos e áudio, profiling, Sequencer); o guard mantém cada um na sua área.
- **v1.118, mecânicas.** Um catálogo de 223 mecânicas com `/mechanic find`, `show` e `check`; 90 lições de referência para nove gêneros; verificações de acessibilidade no gate de entrega; "Approve all" para pacotes de lições; os números de Knowledge seguem o laboratório.
- **v1.117, UEFN 43.00.** Novos nomes de ferramentas, descoberta automática de ferramentas novas, renomeadas e removidas, skills da Epic, `uefn-version-upgrade` para cada release, skills de quests, profiling e PCG, a barra de ciclo de cada release na página Docs, e o console enxerga os scripts do worker.
- **v1.116, verificações honestas.** Uma verificação que não conseguiu olhar é relatada como não avaliada e nunca como aprovada (gate de entrega, Score, `/kit-doctor`), e um documento com mais de 40 KB é lido por partes, não inteiro.
- **v1.115, guias de gênero e regras de design.** Guias iniciais para estratégia (tower defense), tiro, deathrun e plataforma, aventura e RPG, simulação e tycoon, além de sobrevivência e roguelike; sete receitas de mecânicas (loot box, ondas, loja, níveis, necessidades, passos ordenados, checkpoints); regras curtas de design para sensação, layout, câmera e som, e inimigos; o botão Motion e a luz no topo voltaram a funcionar.
- **v1.114, estudo e design.** `/spec` e `/game-plan` partem do conhecimento do kit e registram suas fontes; `/environment` lista o que só você pode fazer; um único sistema de design para todas as páginas do console (skill `console-ui` e `ui_lint.py`), pulsos mais leves, números alinhados, sem faixas laterais; a ideia e a filosofia em palavras e imagens.
- **v1.113, da especificação às tarefas.** `/game-plan`, `/task-list`, `/consistency`.
- **v1.112, comece de uma ideia.** `/spec` com gênero, três variantes e critérios mensuráveis.
- **v1.111, um único fluxo para tudo o que você compartilha.** Lições, receitas, skills e prova de MCP compartilham estados e botões.
- **v1.110, página Knowledge em abas, LEARN, Fab Checklist.**
- **v1.109, produtos Fab, simulador de economia, edição segura** (trava do editor, plano de desfazer, verificação estática de Verse).
- **v1.108, pronto para a jam e página Score**; o kit se atualiza sozinho a partir do GitHub.

Todas as versões estão no [CHANGELOG.md](CHANGELOG.md).

## Primeiros passos

Leia **[o manual](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**: um início rápido de 15 minutos, a configuração completa (uma vez por máquina e depois uma vez por projeto), a equipe, o console página por página e a solução de problemas. O mesmo manual roda dentro do kit em `http://127.0.0.1:8765/manual/` enquanto o servidor do console está ligado. A configuração tem alguns passos manuais de propósito, para você ver o que está sendo instalado.

## Estrutura do repositório

```
project-template/       Files copied into each map project's Content/ folder (hooks, document
                         templates, the Agent Console, the project rules)
user-level-agents/       The 35 agent definitions, installed once into ~/.claude/agents/
user-level-memory/       Base rules loaded in every session
user-level-skills/       Shared skills, installed once into ~/.claude/skills/
second-brain-template/   Optional Obsidian vault for reusable mechanics
docs/                    The manual, the console design, the philosophy and manifesto, decisions
CHANGELOG.md             Version history
```

## Como contribuir

Issues e pull requests são bem-vindos, veja [`CONTRIBUTING.md`](CONTRIBUTING.md). Se encontrar um bug no próprio kit, abra uma issue com o agente ou hook envolvido e o que você esperava em comparação com o que aconteceu. Siga o [Código de Conduta](CODE_OF_CONDUCT.md); relate problemas de segurança em particular, como descrito em [`SECURITY.md`](.github/SECURITY.md). As ideias de design para as mecânicas de Skills foram adaptadas de um projeto de terceiros (MIT, veja `THIRD-PARTY-NOTICES.md`).

## Licença

MIT, veja [`LICENSE`](LICENSE). Use, faça um fork, publique na configuração da sua própria equipe.
