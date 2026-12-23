<!-- i18n: lang=pt-BR source=docs/manual/from-idea-to-game.md reviewed=no srcsha=fff83aa9cc5f -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/from-idea-to-game.md">from-idea-to-game.md</a>.</em></p>

# Da ideia a um jogo jogável

O caminho inteiro de um jogo novo no kit, passo a passo: o que você digita, o que o Claude escreve, o que você decide e o que você vê na página Docs. É o mesmo caminho em um projeto normal e em uma game jam.

## O caminho em resumo

| Passo | Você digita | O Claude escreve | Você decide | A página Docs mostra |
|---|---|---|---|---|
| 1. Ideia e gênero | `/spec "a farm game: round up the chickens"` | o cartão de ideia, três variantes com nota | o gênero, a variante | aba **Idea**, com a nota e o selo de gênero |
| 2. Especificação | (mesmo comando) | `GAME-SPEC.md`: ciclo em cinco linhas, histórias, critérios de sucesso, riscos | uma aprovação para especificação e nota juntas | aba **Spec**, com as histórias e os níveis de risco |
| 3. Princípios e plano | `/game-plan` | `CONSTITUTION.md` e `PLAN.md` | uma aprovação do plano | aba **Plan**, um bloco por história |
| 4. Tarefas | `/task-list` | a tabela Tasks em `ROADMAP.md` | nada, a menos que queira reordenar | aba **Roadmap**, a próxima tarefa no topo |
| 5. Verificação | `/consistency` | um relatório somente leitura, de CRITICAL a LOW | o que corrigir primeiro | o banner da próxima ação |
| 6. Ambiente | `/environment` | um retrato somente leitura, depois os consertos seguros | fechar ou reabrir o UEFN, os passos que só você pode fazer | aba **Status** |
| 7. Construir e testar | `/environment --playtest`, depois o coder | `PLAYTEST.md`, tarefas de regressão | o que é bug, o que está bom | abas **Bugs** e **Roadmap** |
| 8. Auditoria | `/audit` | `AUDIT.md`: bugs menores corrigidos sozinhos, o resto listado | cada achado sério | aba **Bugs** |
| 9. Entrega | `/delivery` | `DELIVERY-GATE.md` | você marca cada caixa, escreve a % de memória, publica em particular | aba **Status** |

Você pode parar depois de qualquer passo. Cada arquivo é texto simples em `Claude/docs/`, então você pode ler ou editar com qualquer editor.

## Passos 1 e 2: `/spec`

O `/spec` parte de uma ideia: a sua, ou três que o Claude propõe a partir das skills de gênero e, em uma jam, do tema. **Antes de propor qualquer coisa, ele estuda**: o segundo cérebro, as lições de gênero que o kit aprendeu, as skills de retenção e de concorrentes, as skills de viabilidade (pegadinhas de devices, level devices, contratos MCP) e as receitas comprovadas. O que ele achou é escrito em *Sources consulted* na especificação; "none found" é uma resposta honesta, e a verificação avisa quando a seção está vazia.

Depois ele pergunta o mínimo (ideia, **quantos jogadores**, duração da rodada, tema, dias restantes), pede que você confirme o gênero, dá nota a três variantes (os 70 pontos de julgamento mais 30 de construtibilidade) e escreve o ciclo: **Action, Rule, Reward, End, Replay**. A especificação diz o quê e por quê, nunca como. A lista de qualidade, `spec_check.py`, é o teste dela: uma primeira história que é o ciclo inteiro, com um teste que você consegue fazer jogando, critérios de sucesso mensuráveis, uma tabela de riscos, nenhuma pergunta em aberto. Abaixo de 60 pontos você ainda pode seguir: você força, e isso fica registrado.

![Idea tab](images/shot-docs-idea.png)

![Spec tab](images/shot-docs-spec.png)

## Passo 3: `/game-plan`

Somente com uma especificação aprovada (`python spec_check.py --gate`). Ele escreve a **constituição** (princípios com o motivo e a fonte, palavras proibidas, nomes e orçamento, e o bloco **Self-healing**: quais bugs pequenos o kit pode corrigir sozinho, com 3 tentativas por bug e 10 consertos por sessão) e o **plano**: por história, os devices (uma receita comprovada, uma skill documentada ou "explore": testar primeiro), os arquivos Verse, os assets (presentes, importar, criar), os passos manuais que só você pode fazer, a ordem de construção em duas passadas com uma amostra testada sozinha primeiro, e a primeira tarefa que reduz cada risco. O estudo vem primeiro aqui também.

![Plan tab](images/shot-docs-plan.png)

## Passos 4 e 5: `/task-list` e `/consistency`

O `/task-list` transforma o plano em tarefas, cada uma com um teste que você consegue fazer jogando, a história que atende, o que ela espera e o que pode rodar em paralelo. As três primeiras tarefas cobrem os riscos altos. O `/consistency` pode ser rodado a qualquer momento: nunca muda um arquivo, lista o que não encaixa (uma história sem tarefa, uma tarefa sem teste, uma palavra que a constituição proíbe). Um conflito com a constituição é sempre CRITICAL.

![Roadmap tab](images/shot-docs-road.png)

## Passos 6 e 7: `/environment` e o playtest

O `/environment` lê o plano e diz, sem tocar em nada, quais assets ainda precisam ser importados ou criados e o que só você pode fazer (Beta Access, Python scripting, o MCP toolset). O cenário do mapa (a tabela `## Environment` do plano: chão, céu e luz, objetos, som, limite) faz parte do jogo: depois do retrato, ele é construído no mapa linha por linha, e cada linha é marcada como `built` somente depois de relida. Um checkpoint do Lore é salvo antes do primeiro playtest. O `/environment --playtest` escreve o `PLAYTEST.md` a partir da especificação: por história, o que você espera e o que observa; por critério de sucesso, uma caixa. Uma linha reprovada vira uma tarefa de regressão; um bug pequeno segue o bloco de autocorreção.

## Jogadores e Island settings

O número de jogadores é perguntado no passo 1 e escrito na especificação (`Players:`, `Teams:`): um jogo multiplayer não pode ser ajustado depois. Então o `/game-plan` escreve uma tabela **Island settings** (máximo de jogadores, mínimo para começar, times, rodada, respawn, entrar com a partida em andamento). A maior parte é definida à mão nas Island Settings do UEFN: o `/environment` as lê para você uma por uma, e a checklist de playtest tem os casos com 1 jogador e com todos. A verificação bloqueia um plano cujo máximo de jogadores seja menor que o da especificação.

## Revisão depois de cada passo

Cada passo é verificado pelo script dele e depois lido com olhos frescos por um segundo agente (`intent-reviewer`, `qa-regression`) antes de você decidir. Qualquer coisa que precise de uma decisão chega a você como pergunta. Se você mudar a especificação, o plano e as tarefas são listados como a refazer.

## Passos 8 e 9: `/audit` e `/delivery`

Quando o build termina, o `/audit` procura bugs. Os pequenos da lista da constituição são corrigidos pelo kit (3 tentativas por bug, 10 por auditoria, com um ponto de restauração); um bug que quebre um critério de sucesso ou toque na especificação **nunca** é corrigido sozinho: ele chega a você com uma recomendação. O `/delivery` escreve o `DELIVERY-GATE.md`: o que o Claude não pode fazer (Beta Access, Python scripting, Island settings, os passos manuais), a release privada e a memória que você lê no UEFN: `Memory used: NNN MB` (o UEFN 43.00 verifica isso a cada cook, limite de 300 MB) ou a porcentagem antiga. **Somente você marca as caixas.** No limite ele bloqueia; em 85% do limite ele avisa. O gate tem uma sexta seção com dez verificações simples de acessibilidade (texto legível, nada só por cor, sem piscadas rápidas, nenhuma ação apenas por pressionar e segurar, tempo suficiente, um começo que perdoa, e assim por diante). O `/performance` mede o mapa aberto com o profiler primeiro e escreve o `PERFORMANCE.md`. Depois de um bom playtest o jogo é entregue e o ciclo recomeça: novas ideias, `/spec`, `/game-plan`, `/task-list`.

## Lendo a página Docs

A página mantém o cabeçalho e os três anéis de progresso (Roadmap, Bug fixing, Release status). Abaixo deles:

- **Próxima ação**: a única coisa a fazer agora, em uma ordem fixa (Found, Advice, Then e por último a Question para você), com um botão **Copy command** (cole no chat). Quando tudo o que o Claude podia construir está construído e só espera o seu playtest, ela diz "Your turn".
- **Abas** Idea, Spec, Plan, depois Roadmap, Bugs, Status, Documents. Um ponto diz onde cada passo está: cinza = não iniciado, âmbar = este agora, verde = concluído. Projetos antigos que já têm tarefas e nenhuma game spec não veem as três primeiras abas.
- **Documents** tem um cartão por arquivo; os arquivos novos levam um selo NEW, e um arquivo que ainda não existe diz "not created yet".
- A página acompanha os arquivos e redesenha em cerca de cinco segundos.

![Documents tab with the pilot demo card](images/shot-docs-docs.png)

## A demo piloto: Chicken Roundup

A demo é o kit inteiro em ação, em um jogo pequeno construído a partir do exemplo de fazenda da Epic. Ela faz a **rodada completa**: ideia, especificação (com o número de jogadores perguntado primeiro), plano com as Island settings, tarefas, a verificação de ambiente, o mapa construído no UEFN tarefa por tarefa, a auditoria com a varredura de conformidade Fab e da ilha, a lista de entrega e a checklist de playtest. Ela para antes da release privada e da publicação, que são suas.

Há duas maneiras de rodá-la, e o trabalho é exatamente o mesmo: **`/demo`** pergunta a você em cada aprovação, **`/demo --auto`** nunca para para perguntar (a IA aprova cada ponto em seu nome e escreve isso ao lado da aprovação). Um cronômetro roda do início até o momento em que tudo está pronto; a página Docs mostra o total em destaque e, menor, a fase que está rodando com o tempo dela. Útil para cronometrar um vídeo promocional.

**Não a rode no seu mapa de verdade.** A demo precisa de um projeto de teste:

1. No UEFN, crie um **projeto novo e vazio** só para testes (Fortnite > Create).
2. Abra o Claude Code na pasta `Content` dele e responda **map** quando o kit perguntar se deve instalar.
3. Na página Docs, aba **Documents**, aperte **Copy /demo** ou **Copy /demo --auto** e cole no chat. É só isso.


A demo se recusa quando o projeto já tem a sua própria especificação, um plano ou tarefas, e nunca sobrescreve um arquivo. Para rodá-la de novo no mesmo projeto de teste, é só rodar de novo: os arquivos da demo anterior são movidos para `_to_delete`. Ela nunca inicia o UEFN e nunca apaga nada.

## Quando algo não está claro

- A especificação diz "not ready": rode `python spec_check.py` a partir de `Claude/hooks` e leia as linhas BLOCK.
- O `/game-plan` para no gate: a especificação não tem aprovação ou tem uma pergunta em aberto. Resolva com `/spec`.
- Falta uma aba: o projeto tem tarefas e nenhum `GAME-SPEC.md`; rode `/spec` ou a demo em um projeto de teste.
