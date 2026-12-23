<!-- i18n: lang=pt-BR source=docs/manual/daily-work.md reviewed=no srcsha=bb9195e5483f -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/daily-work.md">daily-work.md</a>.</em></p>

# Um dia de trabalho

Como falar com a equipe, como uma tarefa vai da ideia até a conclusão e o que roda sozinho depois de um playtest.

## Chamando um agente

Dentro de uma sessão aberta na pasta `Content/` do projeto, você pode:

- pedir em palavras simples: *use the coder agent to implement the respawn checkpoint*;
- citar o agente pelo nome para ter certeza de que é ele quem responde: `@"coder (agent)" implement the respawn checkpoint`;
- ou apenas descrever a tarefa e deixar o Claude escolher o agente pela descrição de cada um.

## Começando um jogo novo: a partir da ideia

Quer ver o caminho inteiro primeiro? Rode `/demo` (com você) ou `/demo --auto` (sem perguntas) em um projeto de teste novo e vazio (nunca no seu mapa de verdade): ele constrói um exemplo completo, o Chicken Roundup, e cronometra. Os detalhes estão em *Da ideia a um jogo jogável*.

Um jogo novo começa com uma ideia, sua ou do Claude. Você não precisa de um documento de design: algumas frases bastam.

1. **Crie um projeto UEFN novo e vazio.** Abra uma sessão pela pasta `Content` dele. O kit pergunta se é um mapa ou um produto Fab; responda **map**, dê o seu sim e espere a configuração terminar.
2. **Dê a ideia ao Claude.** Há duas maneiras, e você pode misturá-las.
   - *Você tem uma ideia.* Diga em palavras simples: o que o jogador faz, onde e por que é divertido. Por exemplo: "uma corrida de 4 jogadores por um templo desabando, o último de pé vence, rodadas de três minutos".
   - *Você ainda não tem.* Peça algumas: "me dê 5 ideias de jogo para UEFN que duas pessoas consigam terminar em 4 dias" e acrescente o que importa para você (um gênero, um tema, solo ou equipe, mobile ou não). O Claude usa as skills de gênero e o que o kit sabe sobre retenção e sobre o que o UEFN consegue de fato fazer. Não aceite a primeira resposta: peça variações, uma versão menor ou uma mistura de duas.
3. **Rode `/spec`.** Ele parte da sua ideia (ou propõe três), pergunta o mínimo (ideia, jogadores, duração da rodada, tema, dias restantes) e dá o gênero para você confirmar: o gênero é decisão sua e, em uma jam, é proposto a partir do tema. Depois dá nota a três variantes, de 0 a 100, com o cartão de conceito (sete critérios de qualidade, mais se o UEFN consegue fazer e se cabe no tempo que você tem). Abaixo de 60, ele diz como subir a nota; você ainda pode seguir em frente, e a decisão é sua.
4. **Escreva o ciclo e aprove a especificação.** Com a vencedora, o `/spec` escreve o ciclo jogável em cinco linhas (ação, regra, recompensa, fim, por que você joga de novo) e depois o `Claude/docs/GAME-SPEC.md`: uma primeira história que é o ciclo inteiro, de três a cinco critérios de sucesso mensuráveis, cada escolha que ele fez por você (suposições), o que foi cortado e uma tabela de riscos técnicos (o que a API não consegue fazer, passos que você precisa fazer à mão, como referências `@editable`, assets, desempenho). `python Claude/hooks/spec_check.py` é a lista de testes da especificação: ele precisa dizer *Spec is ready*. Você aprova uma vez, especificação e nota juntas. Uma mecânica nova depois é uma história nova, e uma mudança em uma especificação aprovada pergunta a você de novo.
5. **Rode `/game-plan`.** Somente com uma especificação aprovada. Ele escreve o `CONSTITUTION.md` (as regras que nunca mudam: nomes, orçamento, o que é proibido, quais bugs pequenos o kit pode corrigir sozinho) e o `PLAN.md`: uma seção por história com os devices (uma receita comprovada, uma skill documentada ou algo a testar primeiro em um projeto de teste), os assets que realmente existem, os passos que só você pode fazer e a ordem de construção em duas passadas. Você aprova uma vez.
6. **Rode `/task-list`.** Ele divide o plano em tarefas no `ROADMAP.md`, cada uma com um teste que você consegue fazer jogando, a história a que pertence, o que ela espera e o que pode rodar em paralelo. As três primeiras tarefas reduzem as partes mais arriscadas. O `/consistency` é a verificação somente leitura de especificação, plano e tarefas a qualquer momento; uma tarefa ou plano que vá contra a constituição é um achado CRITICAL e nunca é contornado com argumentos.
7. **Rode `/environment` antes de construir.** Ele lê o plano e diz, sem mudar nada, quais assets ainda precisam ser importados ou criados, quais passos manuais são seus e o que só você pode fazer (Beta Access, Python scripting, o MCP toolset). Consertos seguros são feitos na hora; fechar ou reabrir o UEFN é perguntado antes, e um checkpoint do Lore é salvo antes do primeiro playtest.
8. **Construa a primeira versão jogável e faça um playtest.** Peça ao coder a primeira tarefa do plano e deixe as verificações rodarem (`/verse-check`). O `/environment --playtest` escreve o `PLAYTEST.md` a partir da especificação: por história, o que você espera e o que observa; por critério de sucesso, uma caixa. Uma linha reprovada vira uma tarefa de regressão; bugs menores seguem o bloco de autocorreção da constituição. Depois o fluxo normal abaixo assume.

Se mudar de ideia, diga isso no chat e peça ao planner para atualizar o `ROADMAP.md`: o plano segue você, e não o contrário.

## A primeira sessão em um projeto

Peça o **project-bootstrap**. Com código já existente, ele escreve em poucos minutos um mapa do projeto (`SPEC.md`), uma lista de bugs com uma ordem de correção (`BUGS.md`) e ideias de retenção (`RETENTION-NOTES.md`). Com um projeto vazio, ele faz perguntas e escreve as respostas no `ROADMAP.md` e no `STATUS.md`. Ele nunca inventa o que você não disse. Use-o uma vez; as sessões seguintes usam o fluxo normal abaixo.

## O fluxo normal

1. Abra o projeto no UEFN e inicie o `claude` na pasta `Content/` dele.
2. Peça ao **coder** o que você precisa.
3. Deixe o **qa-regression** conferir os logs, ou deixe-o rodar sozinho depois de um playtest.
4. Antes de fechar, peça ao **planner-docs** para atualizar o `STATUS.md`.
5. Na próxima vez, diga *read the project status* e o Claude sabe onde você parou.

## Plano primeiro: ROADMAP e STATUS

A equipe toda segue uma ordem: **pedido, tarefa aberta, código, revisão, tarefa fechada.** Ninguém escreve código antes de existir uma tarefa.

A tabela `Tasks` no `ROADMAP.md` é a única fonte da verdade.

| ID | Funcionalidade | Status | Critérios de aceitação | Prioridade |
|---|---|---|---|---|
| T-014 | Pulo duplo | Done | O jogador pode pular uma segunda vez no ar, uma vez por queda | MVP |
| T-015 | Tempestade, fase 2 de encolhimento | In progress | O raio da tempestade é 50% aos 3 minutos | MVP |
| T-016 | UI do ranking | To do | Os 5 melhores jogadores mostrados no fim da rodada | Depois |

Somente o **planner-docs** adiciona uma linha, edita ou marca como **Done**, e somente depois que o coder tiver dois vereditos PASS. O coder pode mover uma linha entre To do, In progress e Blocked, nada mais.

Um pedido de funcionalidade, passo a passo:

1. Você diz *add a double jump*. Nenhuma tarefa corresponde ainda.
2. O coder para e pede uma linha de critérios de aceitação em vez de adivinhar.
3. O planner abre a tarefa T-014.
4. O coder a marca como In progress e pergunta ao **intent-gate** se os critérios são concretos o bastante. Se não forem, a pergunta vem para você, não para o melhor palpite do coder.
5. O coder escreve o código e o compila.
6. O **intent-reviewer** verifica se o resultado corresponde aos critérios e depois o **compliance-reviewer** verifica as regras mecânicas do kit. Qualquer um pode devolver o trabalho.
7. O planner marca a tarefa como Done e atualiza o `STATUS.md`. Antes de uma release, o **release-gate** verifica se toda tarefa MVP está Done.

> **Nota** `growth-manager`, `second-brain-librarian` e consertos pequenos que vivem no `BUGS.md` não precisam de tarefa. A regra 13 no `~/.claude/CLAUDE.md` traça a linha exata.

## As regras de base

Algumas regras vivem no `~/.claude/CLAUDE.md` e valem para todos os projetos sem serem repetidas em cada um:

- **Nomes:** conteúdo novo em pastas `custom_*`, pastas do Outliner nomeadas pelas áreas do mapa, devices nomeados `<DeviceType>_<Function>`.
- **Um único logger:** um único padrão `DebugLoggingEnabled`. Quando os logs não bastam, o primeiro passo é adicionar logging, não adivinhar.
- **Sempre multiplayer:** o coder e o agente de QA raciocinam sobre autoridade e vários jogadores, não só a prévia solo.
- **Desempenho:** o bootstrap sinaliza trabalho por tick, loops sem limite e chamadas de API obsoletas; o QA sinaliza quedas de quadros no playtest.
- **Máquinas de estado** para lógica baseada em fases.
- **Um comentário de cabeçalho** em todo arquivo Verse, com uma descrição em inglês atualizada, a data real e a versão. Ele não guarda histórico de mudanças: cada mudança é escrita como uma linha em `Claude/logs/verse-changes.jsonl` (o que mudou, por quê, o resultado), ao lado do `verse-errors.jsonl`. Na primeira sessão depois da atualização, o kit move as linhas antigas de histórico dos cabeçalhos existentes para `Claude/docs/archive/`; o código nunca é tocado.
- **Um estande DemoDisplay** para cada device Verse personalizado, com os devices dele colocados nele. Devices cuja posição importa para a jogabilidade ficam onde estão.
- **Um arquivo que não pode ser apagado é estacionado, não forçado:** quando um arquivo precisa sair (substituído em uma atualização, obsoleto, sobra de teste) e a equipe não tem permissão para apagá-lo, ele vai para uma pasta `_to_delete` na raiz do projeto, em uma subpasta datada, e avisa você. Você esvazia essa pasta quando tiver certeza. O mesmo vale para o kit quando ele se atualiza.
- **Devices de apoio fora da área de jogo,** agrupados no estande deles, para que os jogadores nunca os vejam nem os alcancem.

## Depois de cada playtest

O Claude Code tem hooks: comandos que rodam quando um evento acontece. O kit usa um que dispara depois que um playtest termina. O servidor MCP expõe uma única ferramenta genérica, então o hook não consegue distinguir uma parada de qualquer outra chamada pelo nome. Um script pequeno lê a chamada e age somente quando é realmente uma parada de jogo. Então, sozinho:

1. o **qa-regression** lê os logs e adiciona qualquer problema ao `BUGS.md`, em "Newly reported";
2. o **planner-docs** atualiza o `STATUS.md` e organiza os bugs novos;
3. tudo também é escrito em `Claude/logs/`.

Qualquer outra chamada MCP sai na hora e não custa nada.

> **Dica** Uma vez por projeto, faça um playtest e confira se um log aparece em `Claude/logs/` somente quando você o **para**. Nas primeiras semanas, leia o `BUGS.md` e os logs de vez em quando, para poder corrigir um relatório que estava errado.

## Sessões longas e passagem de bastão

Uma sessão longa fica lenta e cara porque a conversa enche. Três hábitos a mantêm saudável:

- O **`/handoff`** escreve uma nota curta, `Claude/docs/HANDOFF.md` (objetivo, o que está feito e verificado, arquivos tocados, o que falhou, próximos passos). Depois rode `/clear` (ou troque de modelo com `/model`) e inicie a sessão nova com "read Claude/docs/HANDOFF.md and continue". A sessão nova lê uma página, não a conversa antiga inteira.
- **`/compact` com instruções**, por exemplo `/compact keep the plan, the failing builds and the files we changed; drop the exploration`. Sem instruções, o resumo guarda o que ele acha que importa.
- O **`/rewind`** (ou Esc duas vezes) volta a um ponto anterior, no código, na conversa ou nos dois. Ele só desfaz edições que o Claude fez com as próprias ferramentas de arquivo: mudanças feitas por comandos de shell, por agentes ajudantes ou por você fora do Claude Code não são desfeitas. Os pontos de restauração do seu projeto (`/restore-point`) e o Git cobrem essas.

Se você deixar uma sessão rodando à noite com o UEFN aberto, o Claude Code pode esperar passar os erros "overloaded" em vez de parar. Defina `CLAUDE_CODE_RETRY_WATCHDOG=1` (precisa de um Claude Code recente, 2.1.186 ou posterior) e, para limitar a espera, `CLAUDE_CODE_RETRY_WATCHDOG_MAX_WAIT_MS=1800000` (30 minutos; 2.1.295 ou posterior). O computador e o UEFN precisam ficar acordados e abertos, e um erro de limite de gasto ainda para a execução.

## Mudanças arriscadas: os testes de "pronto" vêm antes do código

Para uma mudança que pode quebrar alguma coisa, peça os testes de "pronto" antes do código: eles são escritos em `tests/acceptance/`, rodados uma vez
e mostrados falhando, e só então o trabalho começa. O worker não pode editá-los depois (uma regra de negação), então não consegue fazer a mudança
passar mudando o que "passar" significa. Um teste errado é mudado pelo planner, não por quem está fazendo o trabalho.

Para conferir o resultado rodando o kit de verdade, use a skill `verify`: um clone novo, uma instalação em uma pasta descartável, o console
iniciado, cada página carregada e dois casos que precisam falhar.

## Um pacote só está terminado quando o arquivo dele está em `relay/done`

Workers em modelos grátis podem esquecer o que fizeram. O kit dá a cada worker as mesmas quatro linhas: escrever pacote, objetivo e passos restantes no topo do log noturno; marcar commit, resultado em `relay/outbox`, mover para `relay/done`, linha do roadmap Done, nessa ordem; escrever `STOPPED AT <step>` antes de parar; no início, ler as últimas 20 linhas do log noturno e `relay/running` primeiro. O watchdog reforça isso: um pacote em execução que já tem o resultado e um commit é fechado, não reiniciado; com resultado mas sem commit, ele é retido e registrado até você ou o Cod olharem.

## Consultando uma mecânica antes de construí-la

Antes de o coder escrever uma mecânica, `/mechanic find WORDS` e `/mechanic show ID` imprimem o cartão dela: o que precisa, os intervalos usuais de parâmetros, os casos-limite, os bugs que as pessoas encontram, notas de equilíbrio e acessibilidade e a linha sobre como o UEFN faz (um device, Verse ou nenhum caminho direto; cada linha diz se foi verificada no editor). `/mechanic check ID ID ...` pega o conjunto que você escolheu e lista o que você esqueceu (uma mecânica que precisa de outra), o que entra em conflito, os sistemas que você constrói uma vez para várias mecânicas, um custo aproximado e a primeira fatia a construir. O catálogo tem 223 mecânicas de um conjunto de dados aberto (domínio público) e uma coluna UEFN que cresce conforme os devices são verificados.

## Quando a Epic lança um UEFN novo

Cerca de a cada 15 dias. A skill `uefn-version-upgrade` é a rotina: salve os digests de Verse antes de atualizar, compare-os depois (`digest_diff.py`), leia o que as ferramentas aprenderam sozinhas (Knowledge, *Editor tools*: ferramentas novas, renomeadas, reescritas e removidas, também de atualizações silenciosas), guarde das notas de release só o que afeta o kit e escreva um arquivo curto por release. Um projeto feito em uma versão antiga é compilado primeiro, e se lê o primeiro erro, não o último.

## Comandos que rodam sem perguntar

Projetos novos vêm com uma lista curta de comandos pré-aprovados em `.claude/settings.json`: as verificações somente leitura do kit (`verse_check`, `verse_map`, `text_scan`, `agent_cost` e `ui_kit_check` com `--check` ou `--diff`, rodadas com `py -3`, `python` ou `python3`) e os comandos Git somente leitura `git status`, `git diff` e `git log`. Tudo o que escreve, apaga ou publica ainda pergunta a você. Projetos feitos antes da 1.105.0 mantêm as próprias configurações intocadas: para ter a mesma comodidade, copie a lista `allow` do `project-template/.claude/settings.json` do kit para o arquivo do seu projeto, ou adicione as regras uma a uma com `/permissions`.

## Muitos projetos ao mesmo tempo

O `STATUS.md` de todo projeto tem o mesmo formato, então um script curto pode varrer todas as suas pastas de projeto e montar uma tabela com a última atualização, o próximo passo e as pendências abertas. O kit não o inclui porque depende de como você organiza o seu disco.
