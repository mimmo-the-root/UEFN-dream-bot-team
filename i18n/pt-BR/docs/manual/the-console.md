<!-- i18n: lang=pt-BR source=docs/manual/the-console.md reviewed=no srcsha=c14787c90493 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/the-console.md">the-console.md</a>.</em></p>

# O console

Uma página web local que mostra o que a sua equipe está fazendo, o que o kit aprendeu e o que mudou.

O console roda no seu próprio computador. Ele inicia sozinho quando você abre uma sessão em um projeto, em `http://127.0.0.1:8765/`. Nada nele é enviado para lugar nenhum. O menu no topo tem Console, Stats, Roadmap, Flow, Knowledge, What's new, Score e Models, depois Problems e Settings. Um produto Fab também tem Checklist.

> **Dica** Abra-o por esse endereço web, não como um arquivo do disco, e recarregue a página depois de uma atualização do kit.

## Console

A visão ao vivo, desenhada como um pequeno sistema solar. O chefe de gabinete, que é a sua sessão principal do Claude, é o sol. Seis **planetas** o orbitam, um por grupo: BUILD (coder), CONTROL (intent-reviewer), RELEASE (release-gate), MEMORY (o cofre do Obsidian), UEFN MCP (o servidor MCP) e UEFN AREAS (os dez agentes que são donos cada um de uma área das ferramentas do editor, veja [Sua equipe](ch:your-team)). Os outros agentes são as **luas** do seu planeta: giram em volta dele no sentido contrário e mais devagar. Um agente acende enquanto trabalha, e um pulso viaja de um para outro em uma passagem de bastão. Você é o pequeno cartão vermelho perto do sol. O servidor MCP pulsa a cada chamada ao editor, venha ela de uma sessão ou de um script que passa pelo wrapper do laboratório (o pulso leva o nome de quem chamou: o chefe de gabinete, `cod` ou um agente de área), e as linhas entre o agente que trabalha, o planeta dele e o sol se movem enquanto ele trabalha. Um agente que espera por você tem um selo amarelo.

- **Sessão rodando há** e **tokens nesta sessão** em uma linha compacta no topo, para que o sistema inteiro fique visível sem rolar. A contagem de tokens é uma aproximação, somada a partir da transcrição da sessão; os detalhes (entrada, saída, cache) ficam ao lado do total. Quando um provedor de modelos não envia contagens de cache, o detalhe de cache diz "not reported by this provider" em vez de mostrar um zero enganoso.
- **Linha de resumo** (1.114): uma linha abaixo do menu diz onde o trabalho está (tarefas concluídas, o que o Claude está construindo, o que está construído e espera o seu playtest, bugs abertos) e, quando só você pode avançar, a frase âmbar "Your turn: play one round and tell Claude what you saw". Ela é lida do roadmap e da lista de bugs do projeto, nunca digitada.
- **Aparência e tamanho de tela.** A aparência padrão é índigo profundo com um destaque violeta; os cubos Aura continuam oferecendo as outras cinco cores. Toda página cabe em um celular (390px) e em um tablet (820px): o cabeçalho quebra linha, a barra de abas rola dentro de si e as tabelas rolam dentro da própria caixa.
- **Os números do kit** (1.114): no cartão ao lado dos tokens, selos de **AI agents**, **skills**, **genre lessons** e **recipes proven on an earlier UEFN**, com o estado dos agentes (parado, trabalhando, quebrado, esperando) abaixo. Abaixo dos cartões, uma faixa de selos mostra as **UEFN MCP tools mapped** e os selos públicos do kit (licença, release, downloads, estrelas, UEFN, Verse, Claude Code, mapas do Fortnite). Os números são lidos do kit, não digitados à mão: se a faixa sumir, recarregue a página depois de reiniciar o servidor do console. Um selo com um ícone de cérebro mostra o [segundo cérebro](ch:the-second-brain): `off` em cinza, ou o número de páginas da wiki, em âmbar com quantas fontes brutas ainda esperam ser ingeridas.
- O **trilho de cinco estágios** acompanha a tarefa atual do intent-gate ao planner-docs.
- O **log de atividades** à direita lista o que cada agente começou e terminou.
- Um arco colorido em volta do sistema inteiro, um por grupo, do tamanho dos tokens que o grupo usou (últimos 30 dias). Os números nos arcos são esses tokens.
- Uma pequena luz em cada cartão: cinza quando parado, verde quando trabalhando, amarela enquanto espera um ajudante, vermelha quando roda há tempo suspeitamente longo.

Abaixo dos cartões, **Tokens per agent (last 30 days)** abre uma tabela com, para cada agente, quantas vezes rodou, quantos tokens usou (entrada, saída, leitura de cache, escrita de cache, total) e em qual modelo. Ela é lida das transcrições que o Claude Code guarda para cada ajudante, então mostra somente o que existe neste computador: se nada for encontrado, diz "not available" em vez de zero. Conta tokens, não dinheiro, porque os preços mudam, e deixa de fora a sua sessão principal, que a caixa acima já mostra. A primeira abertura pode levar alguns segundos enquanto execuções antigas são lidas.

Abaixo do mapa há uma fileira de seis botões redondos. Cada um mostra ou esconde uma coisa, e a escolha é lembrada neste navegador:

- **Token**: os arcos coloridos em volta do sistema.
- **Queue**: um rótulo vermelho `⏳ n` em um grupo quando alguns dos agentes dele esperam um ajudante.
- **Chain**: números 1, 2, 3 nas linhas dos agentes que estão trabalhando, na ordem em que começaram.
- **Detail**: clique em qualquer cartão para ver o que ele está fazendo, quantas vezes rodou nesta sessão e os tokens, em um cartão abaixo do mapa.
- **Pins**: aperte Pin nesse cartão e o agente fica em uma fileira de pequenos cartões abaixo do mapa.
- **Needs you**: uma linha vermelha abaixo do mapa quando um agente está esperando a sua aprovação.

A explicação longa de cada animação fica recolhida em **How to read this page**.

**Por que existe.** Para responder a uma pergunta sem ler um log: a minha equipe está trabalhando, em quê, e algo está travado? O anel mostra quem está ocupado, o trilho mostra até onde a tarefa chegou, e a luz vermelha avisa sobre um agente rodando há tempo suspeitamente longo.

![The Console page while a task runs (demo data)](images/shot-console.png)

A caixa **Your turn** lista os passos que só você pode fazer.

- **Profundidade da fila** (1.124.60): os cartões do Cod e do OpenCode mostram cada um quantos comandos esperam, quantos rodam, quantos estão prontos para começar e quantos terminaram hoje. Quando há comandos esperando e nada roda, o cartão também diz desde quando, para que uma fila travada se veja de relance.
- **Backlog na linha de resumo** (1.124.60): quando o resumo conta o plano inteiro, tarefas já concluídas que estão no Backlog são contadas como `+N in Backlog` em vez de se perderem do total.

## Stats

Números reais dos dados públicos da Epic sobre a sua ilha: partidas, jogadores únicos, minutos jogados, minutos por jogador, favoritos, recomendações, pico de jogadores e retenção do dia 1 e do dia 7, nos últimos 7 dias. Cada bloco tem um pequeno chip com a mudança desde o dia anterior (`+26.3%`, verde para alta, vermelho para queda). Clique em um bloco para ver o gráfico: uma barra grossa em degradê por dia, com o melhor dia mais claro. Um dia sem dados da Epic é um ponto, nunca uma barra inventada.

A Epic geralmente só mostra números depois que o mapa é publicado e teve visitantes, então um mapa novo mostra uma única mensagem em vez de blocos vazios. A página precisa do código da ilha salvo no projeto.

**Por que existe.** Os números da Epic dizem se as pessoas vêm, ficam e voltam. A retenção do dia 1 e do dia 7 são as que se deve observar: mostram se os primeiros minutos funcionam e se vale a pena voltar ao mapa. O coach de analytics trabalha com os mesmos números quando propõe mudanças.

![The Stats page (demo data)](images/shot-stats.png)

## Roadmap

Os documentos do próprio projeto, lidos de `Claude/docs/`: a ideia do jogo, a especificação e o plano, o roadmap, bugs, status e prontidão de release. É uma visão somente leitura do que os agentes mantêm atualizado. O caminho completo de um jogo está no capítulo *Da ideia a um jogo jogável*.

**O que você vê**

- Três barras de progresso no topo: **Roadmap progress**, **Bug fixing progress** e **Release status**.
- **Próxima ação** (1.114): o cartão tem uma ordem fixa: **Found** (onde estamos), **Advice** (o que o Claude faz), **Then** e por último, em uma caixa âmbar, a **Question for you**. Tem um botão **Copy text**: nada roda sozinho, você cola o texto no Claude Code e toda mudança continua esperando a sua aprovação. Uma tarefa construída que só espera o seu playtest aparece como "Your turn", nunca como "Claude is building". O nome do projeto aparece ao lado e na linha de conexão (para um projeto UEFN, o nome da pasta acima de `Content`).
- **A barra de ciclo** (1.117): abaixo dos passos de Release até Play and confirm, uma barra mostra as tarefas da release em andamento (por exemplo `P1-R1: 6/11 tasks`). Esses passos se repetem a cada release, por isso têm a própria cor. Quando você confirma a release em *Play and confirm*, a barra passa para a próxima release da coluna Release do `ROADMAP.md`; *Later* é o backlog e não é contado. O mesmo passo mostra um contador de tarefas concluídas.
- **Running significa In progress** (1.124.117): assim que um worker pega um pacote, toda tarefa que ele cobre mostra **In progress**; se o pacote é devolvido, cada tarefa recupera o status anterior.
- **Um botão por tarefa, por release ou seção inteira, e Fix all** (1.124.116): cada release, e as seções Tasks, Bugs, Audit e Performance, têm **Put in pipeline** e **Take out**. Funcionam como o botão, uma vez por tarefa, depois de uma lista do que será enfileirado e do que é pulado (concluído, esperando você, já na fila, rodando). **Fix all** também move as tarefas que ativa para a release ativa no `ROADMAP.md` (a release mais baixa com uma tarefa em andamento), guardando uma cópia do arquivo em `Claude/backup`. Toda linha de tarefa aberta tem um botão, *in the pipeline* ou *off*. Ligar pergunta antes e enfileira só aquela tarefa: o pacote em espera dela volta para a fila, ou um comando é criado a partir de um texto fixo. Desligar tira uma tarefa somente enquanto ela não começou: o pacote volta para a espera e as rotinas do planner o deixam ali, ou um comando criado pelo botão é estacionado em `Claude/relay/withdrawn`. Uma tarefa rodando, ou enfileirada em um comando compartilhado com outras tarefas, tem o botão travado ligado com o motivo. O banner e a coluna de status mostram **Scheduled**, **In progress** e depois **Done**. A aba Audit mostra, para cada achado, a tarefa e a release que o carregam (a coluna Source do `ROADMAP.md`: `AUDIT #4`). Se nenhuma sessão do Claude Code está consultando a caixa de correio, o banner diz **Nobody is listening**; desde a 1.121.6 uma sessão nova inicia o `/relay` sozinha (desligue com um arquivo vazio `Claude/relay/NO-AUTOSTART`).
- **A coluna Pipeline** (1.124.119): nas tabelas de tarefas, o botão fica na própria coluna logo depois do ID. A palavra ao lado é o estado real: **running** (um worker está trabalhando na tarefa agora), **blocked**, **no worker** (o pacote foi reivindicado, mas nenhum worker está ativo nele), **shared command**, **in pipeline** (na fila) ou **off**.
- **A aba Roadmap** (1.122): as releases em andamento ou na fila ficam em uma grade de no máximo quatro por linha, as concluídas são uma linha fina cada abaixo: sem barra de rolagem horizontal. Todo trabalho é uma tarefa com um *Kind* (feature, bug, audit, perf) e uma *Source* (`B-033`, `AUDIT #7`, `PERF #2`).
- **Abas Audit e Performance** (1.117): na segunda fileira de abas (Roadmap, Tasks, Bugs, Audit, Performance, Documents), *Audit* mostra a última auditoria (bugs por severidade, o que foi verificado e o que não foi) e *Performance* mostra o `PERFORMANCE.md` (métricas contra o orçamento, memória em MB, as piores áreas). A segunda fileira tem a mesma aparência do menu de cima.
- **O fluxo como setas** (1.114): Idea, Spec, Genre, Plan, Release, Environment, Build, Your turn, Learn, Audit, Delivery, Play and confirm. A seta do passo em andamento fica acesa e pulsa; um passo concluído fica totalmente verde; os não iniciados ficam cinza. Quando um passo termina, a página abre o próximo sozinha, então enquanto o Claude Code trabalha você não precisa clicar: Build mostra cada linha de tarefa acendendo conforme muda, Environment cada linha de cenário. Uma tarefa bloqueada em algo que só você pode fazer deixa a seta Build vermelha, e o fluxo para ali até você agir. Roadmap, Tasks, Bugs, Audit, Performance e Documents são as pequenas abas abaixo. Todo passo mostra a própria página mesmo antes de haver dados (acinzentada, com o comando que a preenche), para você ver o que vem.
- **Your turn e Play and confirm** (1.115): dois passos em que só você age. O passo "Your turn" lista o que o build espera (um campo de device que as ferramentas não conseguem preencher, uma escolha), cada um com um botão **Done**; o agente espera e segue sozinho quando todos estão feitos. O último passo lista as principais coisas que o jogador faz (a partir do ciclo de jogo); você joga e aperta **Gameplay works: confirm** somente se viu funcionar. O que o agente verificou sozinho durante o build aparece no painel Build e não é pedido a você de novo.
- **Ideas** (passo Idea): uma aba por ideia, até 5, cada uma com nota, veredito, pontos fracos e histórico de notas, e uma aba **Compare**. Com `/spec --improve N` você retrabalha uma ideia para subir a nota; `/spec --new-idea` adiciona outra. Se você tem material próprio (notas, uma especificação pela metade), entregue ao `/spec`: é o ponto de partida; sem nada, o Claude Code propõe três ideias e trabalha com você.
- **Um mapa novo** mostra outra coisa de propósito: os três cartões de cima viram a jornada (0 de 8 passos), bugs 0 e a release não iniciada, e o cartão de próxima ação oferece apenas dois caminhos: o seu próprio jogo (`/spec`) ou a demo (`/demo`, `/demo --auto`), cada um com um botão de copiar.
- **O relógio da demo** é uma caixa ao lado da próxima ação, visível a menos que você aperte **Hide next action and demo**: horas, minutos e segundos em blocos, em 00:00:00 até uma demo começar. Enquanto roda, mostra a fase em execução; quando termina, diz "Last demo finished in ..." com a data, para que uma execução antiga nunca seja confundida com a atual.
- **O mesmo cabeçalho em toda página**: a faixa da ilha (com uma nota enquanto o mapa não é publicado) e depois o detalhe da página. Os cartões de sessão, tokens e projeto ficam só na página Console, então as outras páginas guardam o espaço para dados. Abaixo da faixa, uma linha mostra os comandos úteis naquela página, e o rodapé de cada página tem um link para **All commands**, a lista de todos os comandos do kit (capítulo `/commands`, escrito a partir dos arquivos de comando, então é sempre o verdadeiro).
- **Demo piloto** (a caixa de demo acima dos passos): **Copy text** ao lado de `/demo` (com você) e `/demo --auto` (sozinho). Eles rodam o exemplo completo Chicken Roundup em um projeto de teste; o **Demo timer** mostra o tempo total em cima e, menor embaixo, a fase em execução com o tempo dela; ele para quando tudo está pronto.
- **Arquivos estacionados para limpeza** (páginas What's new e Models): o kit nunca apaga os seus arquivos; os substituídos ou antigos esperam na pasta `_to_delete` do projeto. **Open the folder to inspect** a mostra no gerenciador de arquivos; **Delete everything** ou **Delete this one** (uma pasta estacionada por vez, com um segundo clique para confirmar) a limpa quando você decidir. Projetos antigos são migrados automaticamente no `/kit-update`: a antiga pasta de cópia da demo é movida para lá.
- **Roadmap, tarefas abertas por release**: o que ainda falta fazer, agrupado pela release a que pertence.
- **Bugs abertos, ordenados por severidade**: os piores primeiro, com status.
- **Status recente**: as prioridades e as ações que esperam por você, tiradas do `STATUS.md`.
- **Documentação**: um cartão por documento (`GAME-SPEC`, `CONSTITUTION`, `PLAN`, `STATUS`, `ROADMAP`, `SPEC`, `BUGS`, `RETENTION-NOTES`, `RELEASE-READINESS`; os três primeiros levam um selo NEW). Clique em um para lê-lo, formatado ou como texto bruto. Um documento que ainda não existe diz "not created yet" em vez de falhar ao abrir.
- **Ao vivo, quem está trabalhando agora**: os agentes ativos neste momento.

A página acompanha os arquivos: quando um agente salva um documento, a página redesenha em cerca de cinco segundos, então você pode manter a aba aberta.

**Por que existe.** Para você ver em que ponto o projeto está sem abrir arquivos e conferir o que os agentes escreveram. O `planner-docs` é o único que edita o roadmap e o status; você lê e aprova o que pede a sua decisão.

![The Roadmap page, Roadmap tab (demo data)](images/shot-docs-road.png)

![The Roadmap page, Idea tab](images/shot-docs-idea.png)

## Flow

Um mapa ao vivo de como o kit funciona, em seis colunas: Actors, Control, Hooks and guards, Orchestration, Router and skills, e MCP, UEFN and kit.

**O que você vê**

- Números no topo: trilhas ativas, relay, roadmap, agentes e tarefas concluídas.
- Uma linha do tempo (15 min, 1 h, 6 h, 24 h, **Live**) para rever o passado.
- À direita, Parallel tracks, Flows (escolha um e o caminho dele acende) e Steps.
- Abas abaixo listam agentes, skills, hooks, MCP, provedores, comandos e o segundo cérebro.

**Por que existe.** Para ver onde uma tarefa está, o que está fazendo e por que espera.

![The Flow page (demo data)](images/shot-flow.png)

**O que está rodando agora.** Cada pacote que um worker segura tem a própria linha: quem o tem, a tarefa, o subagente (a partir do momento em que começa), o modelo, e se está trabalhando, esperando o modelo, pausado porque os modelos grátis estão ocupados, bloqueado ou parado, com o motivo. Um triângulo vermelho em uma caixa mostra o que falhou ali: um guardião do pipeline parado, uma etapa que falhou, um roadmap travado ou um lease vencido. Um worker que só está esperando não acende o mapa.

## Knowledge

**Knowledge** mostra o que o kit aprendeu e o que espera por você. No topo, quatro cartões (o que espera por você, lições, receitas, os projetos com os quais o kit aprende), cada um com um anel, e um bloco **LEARN** com um botão: *Learn from this map* ou *Learn from this product*. Abaixo deles, as abas:

- **To approve**: lições do seu trabalho, pacotes de lições e receitas que voltaram da comunidade, e as lições de um produto Fab. Uma única lista, cinco por página, com *Approve all*. O que você aprova sai da lista.
- **To share**: tudo o que pode sair do seu computador (lições, receitas, a prova UEFN MCP) em uma lista, com o estado (collected, ready, shared, private) e um botão **Keep private**. No computador do mantenedor, os itens prontos saem com a próxima release; a aba Community tem um seletor *View* (Maintainer / Contributor) para ver o que um usuário vê.
- **Lessons**, **Recipes**, **Skills**: tudo o que o kit sabe, com filtros e uma busca.
- **Maps & products**: cada projeto com o qual o kit aprende, com uma barra de quanto foi aprendido.
- **This map** (ou **This product** em um produto Fab): o gênero e tipo, os passos do aprendizado, o blueprint e as receitas do projeto em que você está.
- **Editor tools** (antes da 43.00: UEFN MCP): todo o conjunto de ferramentas nos mesmos cinco estados, para ferramentas e para receitas: **proven on this UEFN** (a chamada exata funcionou durante trabalho real, na build do UEFN aberta agora), **proven on an earlier UEFN, replay here** (funcionou antes, no 43.00 ou anterior, ou a build não foi registrada (linhas antes da 1.124.76): não comprovada aqui até uma chamada do mesmo formato funcionar nesta build), **answered** (a ferramenta respondeu uma vez), **not tried** e **to replay** (uma chamada que falhou, ou uma ferramenta que a Epic mudou, renomeou os argumentos ou removeu). A linha *By area* vem fechada por padrão (diz quantas áreas há, quantas têm uma ferramenta comprovada e as três maiores); abra-a para ver uma barra com as mesmas quatro cores por área, em duas colunas. A página lembra se você a deixou aberta, e um nome de área longo é encurtado com uma dica que mostra o nome completo. Ao lado, *Autodiscovery* mostra o que foi encontrado sozinho (ferramentas novas, renomeadas, reescritas, removidas; datas de primeira aparição; as skills da Epic) e uma lista compacta *Not in the kit yet*. Abaixo da linha de receitas, *Checked against the editor tools* diz quantas receitas estão inalteradas, renomeadas (nome novo), com argumentos mudados, com a ferramenta sumida ou ambíguas, e quantas usam uma ferramenta que o servidor marca como de escrita ou execução. A linha *Validation* conta toda ferramenta como **ok** (respondeu), **failed** (uma chamada que deu erro, em vermelho, só quando existe) ou **not tried** (ninguém a chamou ainda, em cinza): uma ferramenta nunca chamada nunca é contada como falha. Os números acompanham o laboratório: toda chamada respondida no registro dele move uma ferramenta para *answered*. Preenche-se sozinho, veja [O motor MCP](ch:mcp-engine).
- **Community**: o botão para compartilhar, tratado em [Comunidade](ch:community).

Em um produto Fab, o console também tem uma aba **Checklist** (veja [Um projeto de produto Fab](ch:fab-product-project)).

As abas levam pequenos contadores com números reais, escondidos quando zero: **Knowledge** mostra as lições ou atualizações de pacotes esperando o seu sim (mais um gênero a confirmar), **Roadmap** mostra as tarefas que esperam por você (o seu playtest ou a sua decisão). A aba atual é uma pílula preenchida com um degradê suave. Mais em [Skills e lições](ch:skills-and-lessons).

**Por que existe.** O kit aprende com os seus mapas, e você decide o que ele guarda. Esta página é onde você aprova ou rejeita uma lição, vê quanto do conjunto de ferramentas do UEFN o kit realmente usa e escolhe se compartilha algo com a comunidade.

![The Knowledge page (demo data)](images/shot-skills.png)

## What's new

A última release em palavras simples, as skills que melhoraram, os principais colaboradores, os agradecimentos e um link para abrir uma issue no GitHub. Logo abaixo dos números, um pequeno cartão pede que você dê uma estrela no repositório e siga para atualizações no X. Ele também mostra a sua própria parte: se o compartilhamento está ligado, quantas lições você compartilhou e se o seu mapa está publicado.

**Por que existe.** Depois de uma atualização, para saber o que mudou e se isso te afeta, e para ver a parte da comunidade nisso.

![The What's new page (demo data)](images/shot-news.png)

## Models

Roteamento grátis ligado ou desligado, como o Cod trabalha (Free, Paid (plan), Mixed (plan then free), Safe), as suas chaves de provedores com **Test keys**, o Keeper, os modelos usados nas últimas 72 horas e os últimos erros. Precisa do roteador grátis rodando: veja [Modelos grátis e 24/7](ch:free-models).

**Por que existe.** Para você escolher quanto uma sessão custa e ver quais modelos grátis realmente respondem.

![A página Models (dados de exemplo)](images/shot-models.png)

## Score

Quão longe o projeto está em relação ao próprio plano, release por release. Um gráfico mostra o plano, o que foi construído e o que foi comprovado, com uma previsão no ritmo atual. Abaixo, cada critério tem um semáforo (vermelho agir já, amarelo observar, verde bom) e um número dizendo onde trabalhar primeiro. Os critérios principais são os critérios de qualidade do concurso ou do gênero (70 pontos); os adicionais são os nossos (viabilidade, escopo, retenção, prontidão para publicar, documentação; 30 pontos); uma faixa de bônus é mostrada, mas não contada.

Nada é digitado à mão. A página lê ROADMAP, BUGS e o veredito de prontidão de release do projeto, então fechar uma tarefa ou um bug nos docs move a nota sozinho. Tarefas que a página não consegue ligar a um critério são listadas, e a equipe as classifica. Critérios novos são propostos na página Knowledge e precisam da sua aprovação.

**Prontidão** (1.114): abaixo dos quatro blocos, um número honesto de 0 a 100. Só conta trabalho comprovado (bugs abertos já a reduzem); um critério alimentado por uma única tarefa conta metade, porque uma amostra pequena prova pouco; uma tarefa marcada Done sem prova escrita depois da palavra conta metade, e a página a nomeia. O critério **Escopo** compara o plano com o número de tarefas quando o trabalho começou: enquanto o plano ainda está sendo escrito, isso não conta como inchaço de escopo.

**Por que existe.** Para ver de relance o que falta em um projeto avançado e comparar uma release com a anterior.

![The Score page (demo data)](images/shot-score.png)

## O cabeçalho, em toda página

Logo, título e versão, o menu, depois uma fileira abaixo do título: **Aura** (seis pequenos cubos que mudam a cor de destaque), **Drift** (a cor passa sozinha, aos poucos, de uma para a outra) e **Motion** (sempre mostrar o movimento, mesmo quando o seu sistema tem os efeitos de animação desligados). Depois **♪ Music** e um pequeno controle de volume: música de fundo enquanto você trabalha (veja abaixo). Abaixo do menu, a faixa da ilha: o projeto, o código da ilha (`0000-0000-0000` até o mapa ser publicado, para a faixa não se mexer) e o chip de gênero.

## Música de fundo

**♪ Music** no cabeçalho toca os arquivos de áudio de `Claude/music` no seu projeto um depois do outro, em ciclo (mp3, m4a, mp4, ogg, wav; em ordem alfabética, então comece os nomes com `01 `, `02 `... para escolhê-la). O controle ao lado ajusta o volume. O botão, o volume, a faixa e a posição são guardados pelo navegador, então outra página do console continua a música; depois de uma troca de página, o navegador pode querer um clique: o botão então diz **Resume**. O kit entrega uma faixa, `Nocturnal Focus.mp3`, uma única vez: apague-a ou adicione a sua; uma atualização do kit nunca mais toca nessa pasta. As instruções também estão em `Claude/music/README.md`.

## Como as páginas se parecem e se movem (1.114)

Toda página é montada com as mesmas peças, então você aprende uma e conhece todas.

- **Cor significa status**: verde é concluído e comprovado, âmbar é a sua vez, vermelho é bloqueado, ciano está rodando agora, cinza não foi iniciado. Uma forma de ponto ou uma palavra sempre acompanha a cor.
- **O movimento mostra vida e quase não custa nada**: um anel em volta do que está rodando, uma respiração lenta no que espera, uma luz passando pelo passo em andamento. Nada se move quando nada roda. Se o seu sistema pede movimento reduzido, toda animação para.
- **Os números se alinham** em tabelas e contadores, e as linhas de texto ficam curtas o bastante para ler.
- **Os painéis respiram**, cada um no próprio ritmo (3 a 6 segundos), com o cartão principal de cada página um pouco mais forte. Uma luz fina cruza o topo da página a cada poucos segundos, os pontos "live" pulsam e um número que muda dá um pequeno tique.
- **Onda de pixels**: quando os dados dentro de um painel realmente mudam, uma onda curta de pequenos cubos translúcidos passa sobre ele, rápida ou lenta, em uma direção aleatória. No máximo uma onda por painel a cada 8 segundos. Para desligá-la, rode `localStorage.setItem("kit-pixel-wave","off")` no console do navegador da página.
- **Aura**: seis pequenos cubos abaixo do título (Cyan, Blue, Violet, Magenta, Teal, Ice) mudam a cor de destaque do brilho, da onda de pixels e do título. As cores de status (verde, âmbar, vermelho) nunca entram no tema. Os cubos pulsam um após o outro, cada um na própria velocidade. A sua escolha é guardada neste navegador.
- **Aura Auto**: o botão `Drift` ao lado dos cubos deixa a aura passar sozinha, desvanecendo o degradê de uma cor para a próxima (3 a 8 segundos) e depois descansando por um tempo irregular (um ou dois segundos, ou até 15). Clique em um cubo para retomar o controle.
- **Barras e anéis**: uma barra de progresso desliza até a nova largura (e cresce do zero na primeira vez), uma luz corre pelas barras cheias, os anéis se enchem com uma curva suave e as porcentagens sobem contando.
- **Motion**: o botão ao lado de Drift. Desligado segue o seu sistema; ligado (aceso) sempre mostra o movimento, mesmo quando o Windows tem "Efeitos de animação" desligado.
- **Hover**: toda caixa se eleva um pouco quando o mouse passa por cima e começa a própria animação: uma onda de cubos, barras crescendo de novo do zero, anéis se enchendo de novo e porcentagens subindo. Funciona igual em toda página, inclusive Skills.
- **Movimento reduzido**: se o Windows tem "Efeitos de animação" desligado, a página para tudo o que se move (a luz no topo, o tique, a elevação no hover); a respiração e os pontos, que só mudam o brilho, ficam.
- **A aba selecionada tem um sublinhado**, não uma barra colorida na lateral.
- **Teclado**: todo botão e campo mostra um contorno claro quando você chega a ele com a tecla Tab.

As regras e os motivos estão em [o design do console](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/DESIGN.md), e para que serve cada página em [as notas de produto do console](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/PRODUCT.md). Se você adicionar ou mudar uma página, rode `python Claude/hooks/ui_lint.py`: ele deve imprimir `ui_lint: ok`.

**Banner de atualização.** Quando o seu computador tem uma versão do kit mais nova que a do projeto em que você está, o console avisa. Rode `/kit-update`, abra uma nova sessão e recarregue a página.

## Texto das páginas no seu idioma

O texto de página marcado para tradução segue o idioma do console da página Settings. Páginas em inglês são servidas como estão, e um texto sem tradução continua em inglês. Como um texto é marcado está no `i18n/README.md` do kit. A tela de revisão é a primeira página cujo texto inteiro, incluindo os textos que o script mostra, vem dos arquivos de idioma. A verificação `python tools/i18n_lint.py` lista os textos das páginas do console que ainda estão escritos em inglês sem marcador; ela só avisa.

## O botão liga/desliga do pipeline automático

Os botões ficam na página Roadmap, ao lado das setas do fluxo.

Um botão liga e desliga o pipeline automático. A posição dele mostra o que está realmente rodando: **on**, **off** ou **stopping** enquanto o ciclo atual termina (clique de novo para cancelar a parada). Desligar pede que você confirme.

O botão **Lock** ao lado segura a trava do pipeline de propósito, para que nenhum novo inicie (um que está rodando continua). Desligá-lo remove uma trava definida à mão ou deixada por um processo que sumiu. Para um processo que não termina um ciclo há mais de 30 minutos, ele pergunta antes, e nunca mata o processo. A linha abaixo mostra quem segura a trava, a idade dela e a pasta do projeto que o console está lendo.

Ligá-lo monta sozinho o comando do guardião (`python tools/pipeline_guardian.py supervise --lab <lab>`) a partir do Python em uso e da pasta real do laboratório. Um `plan/START-KIT-GUARDIAN-LOOP.cmd` escrito à mão é ignorado. Se nenhum guardião aparecer em 8 segundos, o botão mostra o motivo (a última linha do log do guardião) em vez de ficar vermelho. O `/kit-doctor` lista um arquivo de inicialização antigo que aponte para uma pasta inexistente.

Para rodar o pipeline sem abrir o console, dê um duplo clique em `Claude/start-pipeline.cmd` (Windows). Ele inicia o pipeline e o roteador de modelos grátis em segundo plano: sem página do console, sem navegador, sem UEFN. Iniciá-lo duas vezes mantém um só pipeline por projeto. Com o botão **Lock** ligado, ele não inicia nenhum pipeline e diz como destravar.

## O kit se limpa sozinho

Depois de dias ou semanas fora, sobras antigas não podem bloquear o pipeline. A cada início do kit, e uma vez por dia enquanto o pipeline roda, o kit arruma o projeto:

- leases vencidos, e pacotes cuja tarefa já está Done ou Out of scope, são postos de lado;
- uma trava cujo dono sumiu é removida (uma trava que você definiu à mão nunca é);
- um freio para um worker (`relay/STOP-cod`) que espera uma versão que você já publicou é posto de lado;
- uma tarefa deixada **In progress** sem ninguém trabalhando nela volta para **To do**;
- um `after:` apontando para uma tarefa concluída conta como atendido.

Nada seu é apagado. Os arquivos movidos ficam em `Claude/relay/archive/self-clean/` por 30 dias (configuração `pipeline.archive_retention_days`, 0 os guarda para sempre), e depois somente os arquivos que a limpeza colocou ali são apagados. A página Problems mostra o que a última limpeza fez. O `Claude/logs/self-clean.log` diz o que aconteceu. Os seus próprios arquivos `STOP` nunca são tocados. Para ver o que ela faria sem mudar nada: `python tools/cleanup.py --self-clean --lab <lab>`.

Os logs são rotacionados uma vez por dia, e no início do kit quando um dia foi perdido. As linhas de dias passados saem de cada log para `logs/archive/` como arquivos `.gz` compactados, um por log e por dia. Os arquivos dos logs de texto (`*.log`) com mais de 7 dias são apagados (configuração `logs.keep_days`). Os arquivos dos registros `.jsonl` nunca são apagados: o console os lê junto com o arquivo atual, então os números não mudam. Isso vale para `Claude/logs` do projeto, os logs do próprio kit e os do roteador. Os arquivos de dados (livro de tokens, saúde dos modelos, receitas, mapa MCP) nunca são tocados. Um log que outro programa mantém aberto é tentado de novo e deixado para a próxima execução.

A página Settings também tem o botão "Sub-agents" (ligado por padrão) e o número "Max sub-agents" (1 a 5): workers pagos podem iniciar ajudantes em um pacote; modelos grátis nunca fazem isso.

O pipeline também não termina mais sozinho: um erro em um ciclo é relatado e o próximo ciclo roda, e depois de uma atualização do kit ele inicia a nova versão por conta própria.

## Settings

Settings, por último no menu, abre as configurações do kit por tema em duas colunas, com uma caixa de busca, uma lista de **idiomas** e um único botão **Redefinir tudo** que pede confirmação. As configurações de modelos ficam na página Models; ligar e desligar o pipeline fica na página Roadmap.

![Settings](images/shot-settings.png)

## A página Problems

A página lista somente o que ainda está errado. Mensagens iguais são uma linha; as linhas com mais eventos vêm primeiro, uma página por vez, com **Previous** e **Next**.

Nada precisa ser marcado como resolvido. A cada ciclo do pipeline, um problema resolvido é removido: o pacote terminou, o branch bloqueado foi mesclado, o arquivo que faltava voltou, o worker está de pé de novo. Um pacote estacionado fica até você dividi-lo, consertá-lo ou descartá-lo. Mensagens que o kit não consegue verificar são removidas depois de 7 dias (`console.problems_retention_days` nas configurações).

Um pacote que só espera a sua vez não é relatado como problema.

![A página Problems (dados de exemplo)](images/shot-problems.png)

## Qual worker o pipeline automático inicia

O pipeline automático inicia um programa worker para cada pacote em espera. Há dois, e nenhum é obrigatório: o **Cod** (Claude Code rodando headless, `claude -p`, pelo mesmo roteador e modelos grátis do Cod com quem você fala) e o **OpenCode**. A configuração é `pipeline.worker` em `Claude/config/kit-settings.json`:

- `auto` (o padrão) usa o que está instalado. Um pacote vai para o worker nomeado na linha de cabeçalho `worker:` dele (sem linha significa Cod). Com só o Claude Code instalado, pacotes do OpenCode simplesmente esperam.
- `cod` ou `opencode` força um worker.

O kit monta o comando a partir do programa que encontra, então não há caminho a escrever à mão. Um worker não instalado nunca é um erro do pipeline inteiro: é dito uma vez em `logs/watchdog.log` e na caixa do pipeline ("opencode: not installed, 0 packages affected", "cod: ready"), e só os pacotes dele esperam. Quando nenhum dos programas é encontrado, a caixa diz "No worker program found: install Claude Code or set pipeline.worker". `pipeline.max_parallel` (padrão 5) limita quantos pacotes do Cod rodam ao mesmo tempo. O watchdog trata a sua sessão interativa, o pipeline e o OpenCode como três faixas separadas (T-838): a atividade recente de uma sessão interativa não impede mais o pipeline de iniciar o próximo pacote; ele ainda espera quando toda vaga segura um pacote em `relay/running`, ou depois de um limite de uso ou bloqueio recente.

O kit toca somente projetos UEFN e somente o próprio console. Uma pasta com a mesma estrutura `Claude/` mas sem arquivo `.uefnproject` (ao lado ou acima dela) e sem marcador do instalador é deixada intocada pela sincronização. Reiniciar o console para somente o servidor que este projeto iniciou, verificado pelo projeto, id do kit, número do processo e linha de comando; um programa que só ocupa a porta do console, ou o console de outro projeto, nunca é parado.
