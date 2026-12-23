<!-- i18n: lang=pt-BR source=docs/manual/commands.md reviewed=no srcsha=ac2551dad030 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/commands.md">commands.md</a>.</em></p>

# Todos os comandos

Digite um comando no chat do Claude Code. Um comando nunca roda sozinho: você o digita, e toda mudança continua esperando a sua aprovação. Esta lista é escrita a partir dos arquivos de comando, então é sempre a verdadeira.

## Da ideia ao jogo, em ordem

| Comando | O que faz | Quando |
|---|---|---|
| `/spec [idea or material] [--new-idea] [--improve N] [--jam] [--days N] [--theme "..."]` | Começa um jogo a partir de uma ideia, ou itera a especificação: gênero, ideia pontuada, ciclo de 5 linhas, spec v0, riscos técnicos, uma aprovação | Você tem uma ideia, ou nenhuma: comece aqui. |
| `/mechanic find WORDS | show ID | check ID ID ...` | Consulta uma mecânica de jogo (o que precisa, parâmetros, casos-limite, bugs, como o UEFN faz) ou verifica um conjunto de mecânicas antes de você construí-las | Você está escolhendo o que o jogo faz: consulte uma mecânica ou verifique um conjunto antes de construir. |
| `/game-plan [--jam]` | Transforma a especificação aprovada nos princípios (CONSTITUTION.md) e no plano técnico (PLAN.md), com uma aprovação | A especificação está aprovada. |
| `/task-list` | Divide o plano aprovado em tarefas (T-xxx) com critérios verificáveis, histórias, dependências e marcas de paralelismo, prontas para o coder | O plano está aprovado. |
| `/consistency` | Verificação de coerência somente leitura de especificação, plano e tarefas, com uma severidade por achado, antes de construir ou depois de uma mudança | Antes de construir: especificação, plano e tarefas concordam? |
| `/environment [--playtest]` | Verifica o ambiente para o jogo planejado (somente leitura), corrige coisas seguras, lista o que só o dono pode fazer e então a lista de playtest | Antes de construir e antes do playtest. |
| `/audit [fix]` | Audita o jogo pronto em busca de bugs: corrige os menores sozinho dentro dos limites, lista os sérios para o dono | Há um build pronto: confira-o contra as regras, o Fab e a conformidade da ilha. |
| `/delivery` | Antes da entrega: a lista do que só o dono pode fazer, a release privada, a verificação de memória com as flags do dono e então o playtest | Antes da release privada. |

## Veja o kit trabalhar

| Comando | O que faz | Quando |
|---|---|---|
| `/demo [--auto]` | O fluxo inteiro do kit em um jogo piloto, da ideia ao playtest, cronometrado: /demo com você, /demo --auto sem nenhuma pergunta | Você quer ver o fluxo inteiro em um jogo piloto, em um projeto de teste novo e vazio. |

## Fab e jam

| Comando | O que faz | Quando |
|---|---|---|
| `/fab-check` | Roda todas as verificações Fab neste produto, propõe uma correção para cada problema e aplica as que o dono escolher |  |
| `/concept-card` | Dá nota a uma ideia de jogo nos sete critérios de jam da Epic mais viabilidade e escopo (de 0 a 100) e escreve o cartão de conceito |  |
| `/jam-check` | Verifica uma inscrição na jam antes de entregar (cabeçalhos Verse, nomes de assets e tamanho de caminho, dev log, cartão de conceito) mais a lista manual |  |
| `/devlog` | Escreve o dev log da jam (o que foi construído, dia a dia, e como a IA foi usada) a partir dos logs do kit |  |
| `/text-scan` | Examina textos de publicação em busca de emoji, Unicode decorativo e caracteres invisíveis |  |
| `/ui-kit-check` | Verifica se o Verse UI Kit da Epic e o AGENTS.md dele estão instalados e se a Epic mudou o guia |  |

## Verse e o editor

| Comando | O que faz | Quando |
|---|---|---|
| `/verse-check` | Pede ao UEFN aberto para compilar o projeto Verse e informa limpo / erros / não analisado |  |
| `/verse-map` | Cria ou atualiza o mapa Verse (índice, cartões de componentes, símbolos, ligações) para que nada precise ser relido |  |
| `/editor-changes` | O que os agentes mudaram no editor aberto, sessão por sessão, e um plano para desfazer a sessão mais nova |  |
| `/mcp-snapshot` | Mapeia o MCP do UEFN agora (o kit também faz isso sozinho) e mostra o que há de novo |  |
| `/learn-map` | Aprende agora com o código Verse, os documentos do projeto e os devices no level, uma fatia por vez com um agente novo por fatia; coloca propostas de skill na fila; informa onde os documentos discordam do código |  |
| `/performance [memory | spatial | trace]` | Mede o mapa aberto com o profiler durante uma sessão de jogo e escreve Claude/docs/PERFORMANCE.md (métricas contra o orçamento, piores áreas, correções); nunca muda o mapa | O mapa está com lag ou pesado: meça em uma sessão de jogo (novo, ainda não testado em um mapa real). |

## Segurança e continuidade

| Comando | O que faz | Quando |
|---|---|---|
| `/restore-point` | Pontos de restauração para código Verse e documentos: crie um, veja o que mudou desde então, ou desfaça |  |
| `/handoff` | Escreve um HANDOFF.md curto para que uma sessão nova (ou outro modelo) continue sem reler tudo |  |

## O próprio kit

| Comando | O que faz | Quando |
|---|---|---|
| `/kit-update` | Atualiza este projeto para a versão mais nova do kit agora; com --fetch primeiro baixa a release mais recente do GitHub |  |
| `/kit-doctor` | Verifica a saúde do kit neste projeto e conserta problemas comuns (versões, hooks, backups .verse, caminho do segundo cérebro) |  |
| `/riavvia-server` | Reinicia o servidor do Agent Console deste projeto (depois de uma atualização do kit, ou quando uma página diz que o servidor ainda não tem a rota) |  |

## Outros

| Comando | O que faz |
|---|---|
| `/learn-slice` | Uma fatia do aprendizado (gênero, um lote de código, um lote de documentos, os devices ou o blueprint); rodado pelo /learn-map, um agente novo por fatia |
| `/pieces` | Divide uma tarefa grande em pedaços pequenos, cada um rodado em uma sessão nova e curta; as falhas são divididas de novo ou tentadas em outros modelos, nunca uma parada |
| `/relay` | Ser o worker da caixa de correio: consultar Claude/relay/inbox, rodar até 5 comandos em paralelo (relay_plan.py), responder em outbox (ou mostrar o estado com `status`) |
| `/release-run` | Roda uma release de ponta a ponta a partir das linhas do ROADMAP: cria pacotes de relay, ciclo pm_routine/integrate/gate/task_status, para com um resumo |
| `/verse-test` | Fluxo de testes Verse no jogo — escrever testes, rodá-los em uma sessão, ler os resultados |

## Duas maneiras de ver o fluxo funcionar

- `/demo`: a rodada inteira em um jogo piloto (ideia, especificação, plano, tarefas, ambiente, build, auditoria, entrega), perguntando a você em cada aprovação.
- `/demo --auto`: a mesma rodada, sem perguntas: a IA aprova por você e registra isso. A página Docs mostra o relógio.
