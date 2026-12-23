<!-- i18n: lang=pt-BR source=docs/manual/how-the-kit-thinks.md reviewed=no srcsha=8ed073c6872a -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/how-the-kit-thinks.md">how-the-kit-thinks.md</a>.</em></p>

# Como o kit pensa

**Não melhore a pergunta. Melhore o lugar em volta dela.**

![Tell it your dream](images/01-tell-it-your-dream.png)

*Hacking*, no seu primeiro e melhor sentido, é deixar um sistema melhor, de novo e de novo, até que ele fique discretamente perfeito. Você encontra a pequena mudança esperta que faz uma família inteira de problemas desaparecer. O Dream Bot Team é isso, apontado para uma única pergunta:

**Como uma IA pode construir um mapa de Fortnite de verdade e ser confiável com ele?**

Esta página é a resposta inteira. Dá para ler em cinco minutos.

---

## 1. Quatro degraus, de um desejo a uma oficina que aprende

A maioria das configurações de IA "autônomas" esconde um segredo: **você é o ciclo.** Ela escreve, você lê. Ela diz "pronto", você confere. Ela quebra algo, você explica. Então você digita de novo.

O kit move esse trabalho, passo a passo, de você para o sistema. São quatro degraus, e cada um existe porque o anterior quebra de uma maneira previsível.

| Degrau | O que dá | O que quebra, e por isso você precisa do próximo |
|---|---|---|
| 1. Prompt | Uma tentativa: você pede, ela responde. Você é o programa inteiro | Você é o gargalo: você lê, confere, explica |
| 2. Ciclo | Tentar, verificar, tentar de novo. Um teste que pode falhar, escrito antes do trabalho; e um retorno que diz "eu esperava isto, vi aquilo, isto já foi tentado" | Cada verificação está certa, mas o ajudante não tem um lugar seguro para trabalhar nem nada para lembrar |
| 3. Harness | O sistema em volta do ajudante. **Mãos** (cada ferramenta do editor), **memória** (plano, notas e decisões são arquivos, mais um **segundo cérebro**: uma wiki compartilhada por todos os projetos, com o que funcionou, as lições e o próprio conhecimento do kit), **paredes** (limites que valem mesmo quando o ajudante erra), **forma** (o trabalho como um caminho com peças lado a lado) e **portões** (o trabalho aprovado fica congelado; você entra só onde desfazer é impossível) | O mesmo erro volta na semana seguinte |
| 4. Ele aprende | Um erro vira regra, no degrau certo. O que funcionou é escrito uma vez no segundo cérebro. O mesmo erro nunca volta | Nada: este é o degrau que mantém os outros três honestos |

Por baixo, uma pessoa faz em silêncio três trabalhos que o sistema deveria fazer: *dar a ele um lugar para trabalhar* (o harness), *dizer se acertou* (o ciclo) e *decidir o que vem depois* (o grafo). Na figura, o terceiro degrau contém o lugar para trabalhar e o que vem depois.

Um desejo é "por favor, não toque nesse arquivo". Uma **parede** é uma permissão que o ajudante não tem. Nós construímos paredes.

A verificação é a ideia mais forte do degrau Ciclo. Classifique cada prova pela dificuldade de falsificá-la: um build que passa e um valor relido do editor são fortes; "tenho confiança" é o mais fraco. E uma verificação que já passa antes do trabalho não prova nada: você precisa vê-la falhar uma vez. Se você não consegue dizer o que "verde" significa, escrever isso *é* a especificação.

![Four steps to magic](images/06-four-steps-to-magic.png)

### Onde o Dream Bot Team está, honestamente

- **1. Prompt:** onde todo mapa começa, nunca onde ele para. O `/spec` transforma um desejo simples em especificação, e nada depois disso depende de você digitar de novo.
- **2. Ciclo:** forte nas verificações (build, releitura no editor, varreduras, dois revisores). Crescendo no retorno: uma falha deve dizer o que era esperado, o que foi visto e o que já foi tentado, e a mesma falha duas vezes significa parar e perguntar a você. Os dois revisores leem o `REVIEW.md` quando o projeto tem um, e o `tools/learn_from_runs.py` (no repositório do próprio kit) redige propostas a partir de falhas que se repetem, sem mudar nenhuma regra.
- **3. Harness:** forte. Cada ferramenta do editor está mapeada; o plano, as notas e as decisões são arquivos; nada é apagado nunca; uma caixa de correio separa o planejador do worker; o caminho da ideia à entrega já é um grafo com um portão humano. Próximo: mais trabalho lado a lado, e portões dimensionados pelo preço de desfazer (veja abaixo).
- **4. Ele aprende:** lições são propostas, aprovadas por você e guardadas. Próximo: cada lição diz qual degrau ela conserta.

**Uma pergunta nova muda uma tentativa. Uma oficina melhor muda toda tentativa.**

---

## 2. De onde vem: o ciclo de startup do Lean UX

Startups têm um problema que conhecemos bem: ninguém sabe ainda o que as pessoas realmente querem. Ao longo dos anos, quatro ideias foram empilhadas umas sobre as outras para lidar com isso. Cada uma responde a uma pergunta, e juntas formam um ciclo.

- **Entender (Design Thinking).** Comece por uma pessoa real e uma dor real, antes de qualquer solução. Pergunte, observe, anote o que dói. *Para quem é? O que incomoda essa pessoa?*
- **Testar pequeno (Lean UX e Lean Startup).** Trate cada ideia como um palpite. Construa a menor coisa capaz de provar se ele está certo ou errado (o *produto mínimo viável*, o MVP), ponha-a na frente de pessoas reais e olhe o que elas fazem, não o que dizem. Eric Ries chamou isso de *build, measure, learn*; Jeff Gothelf e Josh Seiden chamam de *think, make, check*. Se a resposta for "não", mude de direção (um *pivot*) em vez de defender a ideia.
- **Passos curtos (Agile).** Trabalhe em rodadas curtas, para que sempre exista algo utilizável e cada rodada seja um pouco melhor que a anterior.
- **Crescer (Growth hacking).** Quando funcionar, observe como as pessoas encontram, testam, voltam, apoiam e contam aos amigos (as "métricas pirata", AARRR) e melhore esses números um por vez.

![The loop we borrowed](images/11-the-loop-we-borrowed.png)

Esse é o ciclo. Não é uma linha reta: ele dá a volta de novo, sempre com algo aprendido.

### O que fizemos com isso

Não copiamos um método. Durante quatro meses lemos, estudamos e comparamos outros projetos e métodos, testamos as ideias em mapas reais, medimos o que aconteceu, jogamos fora o que não funcionou e adaptamos o que funcionou. Muitas peças vêm do bom trabalho de outras pessoas; onde adaptamos algo diretamente, os avisos de terceiros dizem isso. O que é nosso é a adaptação: o ciclo acima, reconstruído para um trabalho muito específico, **construir um mapa de Fortnite com IA e poder confiar nele**. Cada passo do ciclo tem uma ferramenta, uma verificação e um lugar onde você diz sim. Até onde sabemos, nada mais coloca o ciclo inteiro em um só lugar para mapas UEFN.

---

## 3. O que o kit dá a você, da ideia ao MVP e além

![What the kit gives you](images/12-from-idea-to-mvp-and-beyond.png)

| Etapa | O que o kit faz | O que você faz |
|---|---|---|
| **1. Ideia** (entender) | O `/spec` propõe três ideias (ou parte da sua), dá nota a elas, pergunta o mínimo, escreve o ciclo do jogo em cinco linhas e os critérios mensuráveis. Lições de gênero de mapas anteriores, e o seu segundo cérebro se você mantiver um, moldam as perguntas. | Escolher a ideia, confirmar o gênero, uma aprovação |
| **2. Plano** (testar pequeno, no papel) | O `/game-plan` escreve os princípios e o plano, o `/task-list` o corta em tarefas pequenas, cada uma com uma verificação, e o `/consistency` encontra contradições antes de existir qualquer código. | Uma aprovação |
| **3. Construir** (testar pequeno, de verdade) | Um ajudante escreve o código, dois tentam quebrá-lo. Cada ferramenta do editor está mapeada e as receitas foram comprovadas em um editor ao vivo de um UEFN anterior; nenhuma está comprovada ainda na build atual, então são repetidas aqui. O `/environment` constrói o cenário e lista o que só uma pessoa pode fazer. | Ligar as poucas coisas que as ferramentas não alcançam |
| **4. Jogar: o MVP** (verificar) | O `/demo` roda o caminho inteiro em um jogo piloto. A checklist de playtest vem da sua própria especificação, com uma parte "Break the game" (ninguém na rodada, um jogador que sai, um empate, o último segundo). O `/delivery` é o último portão. | Jogar uma rodada, dizer o que viu, marcar o portão você mesmo |
| **5. Melhorar** (passos curtos, de novo e de novo) | O `/audit` corrige sozinho os bugs pequenos e traz a você os sérios. A página Score compara o jogo com o próprio plano e termina em um número honesto, Prontidão. O `/kit-doctor` verifica as cinco necessidades do projeto. Cada erro vira uma lição que você aprova, e o que funcionou vai para o segundo cérebro. | Decidir sobre os achados sérios, aprovar as lições |
| **6. Crescer** | Skills para o que vem depois do lançamento: analytics, retenção e game design, concorrentes, títulos e descrições, miniaturas, notas de atualização, trailers, um plano de lançamento. A página Stats lê dados públicos quando o mapa é publicado. Um modo Fab verifica e documenta produtos que você vende. | Publicar e decidir o que mudar a seguir |

Os passos 1 a 4 são o caminho até o MVP. Os passos 5 e 6 são o ciclo dando a volta de novo, quantas vezes o jogo merecer.

> **Este é o primeiro marco, não o fim.** Hoje o kit leva uma ideia a um MVP jogável e dá a você o que precisa para continuar melhorando. Não paramos aqui: cada mapa ensina algo ao kit, cada release diz o que de fato foi rodado em um editor ao vivo e o que foi apenas verificado offline, e continuamos melhorando.

---

## 4. A ideia inteira em uma imagem

1. **Você** traz o sonho, as escolhas e o que só uma pessoa pode fazer.
2. **O plano** diz o que "pronto" significa, escrito primeiro.
3. **A equipe** de 35 ajudantes faz o trabalho, um serviço cada.
4. **O editor** é o lugar onde cada ferramenta é conhecida e cada truque foi testado de verdade.
5. **A prova** vem do editor: construído, relido, verificado, jogado.
6. **O seu sim**: só você marca a caixa.
7. **As lições** são guardadas para o próximo mapa, e o próximo plano começa delas.

Em uma frase: **você diz o que "pronto" significa, a equipe constrói, o editor prova, você diz sim e o kit se lembra.**

![Meet your dream team](images/02-meet-your-dream-team.png)

---

## 5. As escolhas, e por que cada uma é simples

Cada escolha abaixo elimina um problema. Não apenas o administra.

### "Pronto" precisa ser mostrado, não dito

Um ajudante pode dizer "terminei" e estar errado. Então nada conta como pronto até o próprio editor mostrar: o código compila, o valor é relido, a verificação não encontra nada de errado. A equipe propõe. O editor decide.

![Done is not proof](images/08-done-is-not-proof.png)

### Quem constrói nunca verifica

O ajudante que escreve o trabalho nunca o revisa. Outros dois tentam achar o que há de errado. Verificar é uma tentativa honesta de quebrar o trabalho, não uma segunda olhada amigável.

### Você continua no comando, só onde importa

O portão depende do **preço de desfazer**, não de quão seguro o ajudante se sente. Ler é de graça. Mudar é mostrado a você. Publicar precisa do seu sim. Apagar nunca acontece: as coisas são estacionadas em uma pasta segura e você decide. A tabela é a regra:

| Preço de desfazer | Condição para entregar | Prova |
|---|---|---|
| Um clique | verificações verdes bastam | aceitação PASS e releitura do arquivo alterado |
| Exige limpeza | verificações verdes, mais rastro e uma segunda opinião | esperado / visto / becos sem saída, hash do artefato congelado, PASS de um revisor independente |
| Sem desfazer (publicar, apagar, enviar, dinheiro) | somente decisão do dono | um sim explícito registrado em DECISIONS.md ou na outbox do relay |

Você é a parte mais lenta e mais valiosa do sistema, então colocamos você só onde um erro não pode ser desfeito.

![You stay in charge](images/09-you-stay-in-charge.png)

### Tudo é um arquivo

O plano, as notas, a checklist, as decisões são arquivos de texto simples. Você pode abrir cada um deles. Não há memória escondida e nada importante vive só em um chat. O que a equipe sabe, você pode ler. O que você marca, a equipe lê.

![Everything is a file](images/07-everything-is-a-file.png)

### Uma caixa de correio entre dois lugares

O planejador pode ficar longe. O worker fica ao lado do editor. Entre eles há uma pasta, como uma caixa de correio: um lado deixa uma carta, o outro responde. É a coisa mais simples que funciona em uma rede, um laptop e um celular.

![A mailbox between two worlds](images/10-a-mailbox-between-two-worlds.png)

### O mesmo erro nunca duas vezes

Quando algo dá errado, o kit propõe uma lição. Você a aprova. Ela fica privada por padrão. Uma resposta corrigida ajuda uma execução. Um sistema corrigido ajuda toda execução.

![It grows with you](images/05-it-grows-with-you.png)

### O segundo cérebro: onde o kit guarda o que sabe

Todo chat novo começa em branco. A resposta do kit é um **segundo cérebro**: uma pasta de arquivos de texto simples, fora de qualquer projeto, que os ajudantes leem e também escrevem. A próxima sessão, e o próximo mapa, começam onde o último parou.

![The second brain](images/13-the-second-brain.png)

Ele guarda o que funcionou (um item coletável, um cronômetro de rodada, um painel de pontuação em Verse), o que não funcionou (guardado como contraprova), as lições de cada mapa e **o próprio conhecimento do kit**, para que o segundo cérebro que o Cod lê já saiba como o kit funciona. Um hook coloca o cache curto `wiki/hot.md` na frente dos ajudantes no início de uma sessão, eles leem em uma ordem fixa (hot, índice, tema, página) e nunca para uma pergunta simples de programação, e scripts simples que não custam tokens conferem cada página: links quebrados, fontes editadas depois de ingeridas, e toda afirmação citada precisa existir palavra por palavra na fonte. Essas verificações provam que uma página copia a fonte, não que a fonte está certa, então as discordâncias são anotadas em vez de suavizadas. Fica desligado até você informar uma pasta, e o kit funciona sem ele. A história completa, com os cinco passos para ligá-lo e as verificações gratuitas, está em [O segundo cérebro](ch:the-second-brain).

### A tela está viva

Uma tela parada não diz se o sistema está trabalhando ou travado. Então as telas *pulsam*. Cada ajudante acende enquanto trabalha, as setas respiram, um passo concluído fica verde sozinho. Você confia no que consegue ver vivendo. O pulso é barato e suave: para quem pede menos movimento, tudo o que se mexe para e só a luz fica, e um botão no cabeçalho traz o movimento de volta.

![A system that breathes](images/03-a-system-that-breathes.png)

---

## 6. O jeito como trabalhamos

Não escrevemos um plano gigante e construímos por meses. Trabalhamos em ciclos curtos em um mapa de verdade e deixamos o mapa ensinar o kit.

1. **Rode em um mapa de verdade.** O mapa da fazenda é o nosso experimento.
2. **Observe onde dói.** Se o dono não consegue saber como jogar, o jogo tem uma falha. Se o dono lê uma palavra que não entende, o kit tem uma falha.
3. **Conserte a oficina, não o sintoma.** O conserto vira uma regra, uma verificação ou uma lição, para não voltar.
4. **Mantenha pequeno.** O que não justifica mais o seu lugar vai embora. A melhor oficina é a menor que fecha a distância entre o que você quis dizer e o que foi provado.

Isso é *lean*, um nível acima. A Lean Startup constrói, mede e aprende sobre o **produto**. Aqui o mesmo ciclo roda sobre a **fábrica que constrói o produto**: cada mapa é um experimento sobre a oficina. Da linha da Toyota guardamos o hábito de parar no primeiro defeito e construir a qualidade dentro, em vez de conferir no final. Do mundo hacker guardamos o gosto: um bom conserto é pequeno, claro e mata uma família inteira de problemas.

Uma demo é a menor prova honesta: uma execução limpa por todas as fases, sem nada sobrando para você consertar.

---

### Uma verificação que não conseguiu olhar não é uma aprovação

Todo portão, nota e revisão do kit tem uma terceira resposta ao lado de "aprovado" e "reprovado": **não avaliado**. Significa que a verificação não pôde rodar (sem varredura, sem entrada, nada mede aquilo), e pesa mais que uma aprovação, porque uma parte que ninguém olhou não foi mostrada como boa. Um passo pulado diz isso na saída, um valor ausente nunca vira o valor confortável, e uma afirmação sem fonte é escrita como lacuna em vez de preenchida de memória. A mesma ideia está por trás de "pronto não é prova" e "construído, não jogado".

## 7. O que somos e o que não somos

Outros pegaram uma fatia desta ideia e foram fundo: uma camada que escreve as próprias skills a partir de sessões reais, um método que mede antes de simplificar uma equipe de agentes, uma biblioteca de gosto de design transformado em skills. Bom trabalho. Aprendemos com todos.

O Dream Bot Team é **o ciclo inteiro, em um só lugar, com uma pessoa no ciclo**: combinar o que significa pronto, construir, provar, perguntar a você, aprender. Para mapas de Fortnite.

Também somos honestos sobre os limites. Ele ainda não dá nota a si mesmo em um conjunto fixo de testes. O aprendizado precisa da sua aprovação. Algumas configurações do editor não podem ser alcançadas pelas ferramentas, então uma pessoa as define à mão. Cada release diz o que de fato foi rodado em um editor ao vivo e o que foi apenas verificado offline.

---

## 8. Para onde ir agora

- **Leia a história:** [o manifesto](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/MANIFESTO.md).
- **Experimente em dez minutos:** [início rápido](ch:quick-start).
- **Da ideia a um jogo jogável:** [o passo a passo](ch:from-idea-to-game).
- **Veja-o trabalhar:** [o console](ch:the-console).
- **Como ele aprende:** [skills e lições](ch:skills-and-lessons).
- **Por que uma regra existe:** [registros de decisão](https://github.com/mimmo-the-root/UEFN-dream-bot-team/tree/main/docs/adr).

**Este é o primeiro marco, não o fim.** O kit cresce com cada mapa, e nós também. Continuamos a melhorá-lo.

O objetivo nunca foi um sistema que não precisa de você. É um sistema que precisa de você uma vez, no lugar certo.

*O modelo traz a inteligência. A oficina traz a estrutura. Juntos, eles constroem mapas em que você pode confiar.*
