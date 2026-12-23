<!-- i18n: lang=pt-BR source=docs/manual/skills-and-lessons.md reviewed=no srcsha=ddc6b9267594 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/skills-and-lessons.md">skills-and-lessons.md</a>.</em></p>

# Skills e lições

Todo mapa em que você trabalha ensina algo ao kit. Você aprova o que ele guarda.

Uma **skill de gênero** é a memória do kit sobre um tipo de jogo: sobrevivência, party games, roguelike e assim por diante, usando os próprios gêneros do Discover da Epic. Ela guarda padrões que funcionaram, e o coder os lê antes de escrever código. As skills ficavam vazias até você escrever lições à mão. Agora elas se enchem a partir dos seus mapas reais.

## O que ele lê

Na primeira mensagem de uma sessão, antes de respondê-la, o kit lê três coisas, e somente o que mudou desde a última vez:

1. O seu **código Verse**, por meio de um mapa do projeto montado por um script sem custo de IA.
2. Os seus **documentos de projeto**, comparados com o código. Onde discordam, o kit corrige o documento, com um backup, nunca em silêncio.
3. Os **devices colocados no level**, suas ligações e configurações, e a configuração da ilha, pela conexão com o UEFN. Isso precisa do UEFN aberto; caso contrário, espera a próxima vez.

Ele nunca entrevista você sobre o seu mapa. Se uma sessão para no meio, a próxima continua de onde parou. O aprendizado roda em fatias (1.122): o `/learn-map` só coordena, e um agente `learn-slicer` novo faz cada fatia (gênero, um lote de código, um lote de documentos, os devices, o blueprint), então um mapa grande não faz mais um agente reler toda a própria história a cada retomada; o progresso fica nos arquivos, não na memória de ninguém. Você pode forçá-lo com `/learn-map` e reconstruir só o mapa Verse com `/verse-map`.

## Verificando se o código compila

O `/verse-check` pede ao seu UEFN aberto para compilar o projeto Verse inteiro, o mesmo build de "Build Verse Code" no Visual Studio Code, e responde com um de três estados: **clean** (compilou, sem erros), **errors** (com o log de build: arquivo, linha, mensagem) ou **not analyzed** (o UEFN não está acessível, então nada foi verificado). O coder o roda antes de chamar uma tarefa de Done, e o release gate o roda antes de um veredito; "not analyzed" nunca é relatado como "compila". Ele não muda nada no seu projeto.

Quando um build termina com erros, o kit anota em `Claude/logs/verse-errors.jsonl` (horário, códigos de erro, um trecho curto sem caminhos de arquivo). Se o mesmo erro aparecer em dois builds diferentes, o coder diz a você em uma linha o que foi e o que resolveu, e pergunta se deve adicioná-lo às lições de Verse. Ele escreve a lição somente depois que você disser sim. As mudanças em arquivos Verse são registradas do mesmo modo em `Claude/logs/verse-changes.jsonl` (arquivo, horário, resumo, motivo, resultado) em vez de no cabeçalho do arquivo; `python Claude/hooks/verse_changes.py list` mostra as mais recentes.

## Construindo telas com o Verse UI Kit da Epic

O Verse UI Kit da Epic é um download gratuito no Fab com widgets prontos (botões, interruptores, sliders, abas, toasts, diálogos, menus) e o código Verse que os comanda. Vem em duas partes: o próprio kit, que vai em cada projeto que o usa, e um download separado na mesma página do Fab, um guia `AGENTS.md` para assistentes de IA. O guia é guardado uma vez no seu computador para todos os projetos, em `.claude\skills\verse-ui-kit\references\epic\` dentro da sua pasta de usuário, então você não o copia em cada projeto (`py -3 Claude/hooks/ui_kit_check.py --store <the downloaded file>` o coloca lá).

O `/ui-kit-check` diz onde você está, em uma linha: **ok**, **package missing** (o kit é opcional; o coder constrói a tela sem ele e menciona que o kit gratuito pode economizar tempo), **guide missing** (baixe o `AGENTS.md` na página do Fab e guarde-o uma vez) ou **guide changed** (a Epic o atualizou). O coder o roda antes de qualquer trabalho de UI e segue a skill `verse-ui-kit`, que contém as regras para foco, gamepad, Back e ligação de cliques, além de trechos curtos de código.

O kit nunca contém o guia da Epic: a licença do Fab não permite repassá-lo, então só é guardada uma impressão digital da versão contra a qual ele foi escrito. Quando a Epic muda o guia, o kit avisa você e se oferece para analisar o que mudou; nada na skill muda até você dizer sim. Os trechos ficam marcados como "not compiled" até o `/verse-check` compilá-los em um projeto com o kit.

O `/mcp-snapshot` mapeia todas as ferramentas que o servidor MCP do UEFN oferece e, em execuções posteriores, mostra o que há de novo. Precisa do UEFN aberto. Veja [O motor MCP](ch:mcp-engine).

## Conferindo textos de publicação

O `/text-scan` examina os textos que você está prestes a publicar (título da ilha, descrição, tags, notas de atualização, posts em redes sociais) em busca de emoji, letras em falso negrito, setas e símbolos de caixa, e caracteres invisíveis, como espaços de largura zero. Ele lê a pasta `Claude/docs/publish/` por padrão, ou os arquivos que você indicar. A skill de título e descrição e o redator de atualizações salvam os textos ali e o rodam. Funciona offline, apenas relata e nunca edita o seu texto. Acentos normais, aspas curvas e travessões são aceitos.

## Você confirma o gênero e o tipo de mapa

O kit apenas **propõe** o gênero e o tipo de mapa (um nome livre como pillars, red-vs-blue ou checkpoint-race). Até você confirmá-los na página Knowledge, nada é escrito nas suas skills. Confirmar salva sozinho o blueprint e as lições em espera.

> **Nota** Um mapa que é o mesmo jogo base vestido para outra franquia é um tipo do mesmo gênero. O kit lê a franquia nos seus documentos; a base compartilhada é o tipo `base`.

## O blueprint

O que ele aprendeu vira um blueprint dentro da skill de gênero: o layout com contagens, o ciclo de jogo, os devices e como estão ligados, as regras com os números observados e a ordem de construção. Ele é marcado como desatualizado quando o código, os documentos ou os devices mudam, e reescrito na próxima oportunidade. O que ele não conseguiu ler fica marcado como `unknown` e é tentado de novo, nunca inventado.

## Lições e quanto confiar nelas

Cada mapa analisado também coloca na fila de três a cinco lições gerais. Você as aprova, edita ou rejeita na página Knowledge, ou usa **Approve all**. Uma lição ganha confiança à medida que mais mapas seus a sustentam:

| Nível | Significado |
|---|---|
| Hipótese | Um mapa. Apenas uma sugestão; o coder é informado de que não está comprovada. |
| Confirmada | Dois mapas. |
| Comprovada | Três ou mais mapas, ou dois mais uma métrica de retenção. Uma regra a seguir. |
| Referência | Orientação escrita que vem com o kit (a documentação da Epic, os guias de design do próprio kit e os casos-limite e bugs do catálogo de mecânicas, dez lições para cada um de nove gêneros). Ainda não comprovada nos seus mapas: é o ponto de partida, e as suas próprias lições a superam. |
| Contestada | Algo a contradiz. |

## Guias de design que vêm com o kit

Além do que você aprende, o kit traz guias iniciais para que um gênero novo não fique vazio. Eles aparecem na página Knowledge como uma proposta para cada gênero, e nada muda até você aprovar.

- **Guias de gênero**: Estratégia (tower defense e ondas), Tiro, Deathrun e plataforma, Aventura e RPG (quests e escape rooms), Simulação e tycoon, além de itens extras para Sobrevivência e Roguelike. Cada um dá o ciclo, os sistemas de que o gênero precisa, os números a ajustar e os erros que aparecem no jogo.
- **Receitas de mecânicas** na skill `mechanics`: loot box ponderada, diretor de ondas, moeda e loja, níveis persistentes, fome e necessidades, objetivos ordenados, checkpoints de percurso. Cada uma vem com os passos, os devices e o Verse. Uma receita que ainda não foi construída em um editor diz isso, e o `BuildAll` precisa estar limpo antes de você confiar nela.
- **Regras de design** para sensação, layout de level, câmera e som, e inimigos, encontradas pelo índice `uefn-disciplines`.

## O que fica no seu computador

Os nomes dos seus mapas, ids de tarefas, notas e evidências ficam em uma camada privada chamada `local/` e nunca saem. Somente padrões generalizados podem ser compartilhados, depois de uma verificação de privacidade, e só se você escolher. Veja [Comunidade](ch:community).

## Onde encontrar

Na página **Skills** do [console](ch:the-console). A aba Knowledge de toda página do console mostra um contador enquanto lições ou atualizações de pacotes esperam o seu sim, ou uma confirmação de gênero espera por você.

![The Knowledge page (demo data)](images/shot-skills.png)

### Como a página é organizada

No topo, quatro cartões: o que **espera por você** (duas linhas em que você pode clicar), as **lições**, as **receitas** e os **projetos** com os quais o kit aprende, cada um com um anel que diz quanto é confiável, decidido ou aprendido. Abaixo deles, o bloco **LEARN**, o mesmo para um mapa e para um produto Fab: um botão pede ao agente que leia o projeto e proponha lições, e a barra mostra quanto do aprendizado foi feito.

Depois vêm as abas, em grupos. **Filas**: *To approve* (lições do seu trabalho, pacotes de lições e receitas que voltaram da comunidade, lições Fab; uma única lista, cinco por página, com *Approve all*, que inclui os pacotes de lições sem conflito e pergunta uma vez; um pacote com conflito é revisado à mão) e *To share* (cada lição, receita e a prova UEFN MCP, com o seu estado). **Conhecimento**: *Lessons*, *Recipes* e *Skills*. Toda lista tem a mesma coluna *State* e os mesmos botões: um item está *Collected* (aprendido, esperando algo, o motivo é mostrado), *Ready*, *Shared* (enviado à comunidade ou publicado com o kit) ou *Private*. **Keep private** retira um item e **Make shareable** o traz de volta; **Promote all** e **Keep all private** agem sobre a lista na tela, e os filtros são os estados. Ninguém escolhe uma seção nem decide receita por receita: uma receita sai a menos que você a mantenha privada. **Fontes**: *Maps & products* (cada projeto com o qual o kit aprende, com uma barra) e *This map* ou *This product*. **Motor**: *UEFN MCP*. **Configurações**: *Community*. Um item que você aprova ou envia sai da fila, e os números nas abas sempre batem com as listas.

Uma **lição** é uma regra curta. Uma **receita** é como reconstruir algo, passo a passo, com o seu código Verse. São coisas diferentes e têm abas diferentes.
