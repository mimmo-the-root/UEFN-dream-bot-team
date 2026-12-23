<!-- i18n: lang=pt-BR source=docs/manual/epic-ai-megajam.md reviewed=no srcsha=38138f06b6ff -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/epic-ai-megajam.md">epic-ai-megajam.md</a>.</em></p>

# 2026 Epic AI MegaJam

Como o kit ajuda na [2026 Epic AI MegaJam](https://itch.io/jam/2026-epic-ai-megajam), o que adicionamos para ela na versão 1.108 e o que as regras oficiais da Epic pedem de você. O anúncio da Epic está em [unrealengine.com](https://www.unrealengine.com/news/2026-epic-ai-megajam). Este capítulo resume as Regras Oficiais publicadas em 22 de outubro de 2026; as próprias regras sempre prevalecem, então leia-as antes de começar.

## As datas, no seu horário local

O concurso vai das 12:00 AM (horário do leste dos EUA) de 12 de novembro de 2026 às 8:59 PM (horário do leste dos EUA) de 15 de novembro de 2026. Em Roma, isso é de 12 de novembro às 6:00 até 16 de novembro às 2:59. O tema é anunciado no início, na transmissão ao vivo da Epic e no X. A página **What's new** do console tem uma contagem regressiva ao vivo no seu próprio horário local: primeiro até o início, depois até o prazo final. As datas ficam em uma única linha (`JAM`) no topo do script dessa página.

## O que as regras dizem sobre IA e onde o kit se encaixa

A IA é permitida, tanto para construir o jogo quanto dentro dele. A linha importante é sobre o momento:

- **Permitido antes da jam:** ferramentas de IA, configurações de agentes, configurações de MCP, bibliotecas de prompts e scripts. É exatamente isso que o kit é: instale, aprenda e teste em um mapa de teste antes de 12 de novembro.
- **Precisa ser feito durante a jam:** todo o conteúdo do jogo, ou seja, jogabilidade, levels e arte (assets obtidos de terceiros, que você declara, são a exceção). A Epic pode pedir os seus materiais de IA preparados ou o seu histórico de versões para verificar isso.
- **Uma pessoa envia.** A inscrição precisa ser enviada por um participante, não por um agente de IA.
- **O uso de IA não muda a nota.** O quanto de IA você usou é lido apenas como contexto.

Então: comece o jogo quando a jam começar. Não traga um mapa existente nem a jogabilidade dele.

## No que o kit ajuda

- **Uma equipe de agentes** que planeja primeiro, escreve Verse e passa por duas revisões antes de uma mudança contar como concluída. Veja *Sua equipe*.
- **O UEFN MCP, mapeado, com receitas comprovadas em um UEFN anterior** (nenhuma ainda na build atual), com uma proteção contra chamadas que salvam ou apagam demais. Veja *O motor UEFN MCP*.
- **`/verse-check`** compila o projeto e informa limpo, erros ou não analisado.
- **Memória entre sessões** em `Claude/docs/`, e `/handoff` para uma sessão nova.
- **Skills** para Verse, devices, UI, Niagara, materiais e retenção. Veja *Catálogo de skills*.

## O que adicionamos para a jam (versão 1.108)

| O quê | O que faz por você |
|---|---|
| Pergunta de novo projeto | Um projeto novo pergunta: mapa ou produto Fab? Um mapa recebe o kit em poucos cliques. Veja *Um projeto de mapa UEFN* e *Um projeto de produto Fab*. |
| Cabeçalhos Verse sem histórico | Cada cabeçalho mantém um resumo em inglês atualizado, a data real e a versão. As mudanças vão para um log. |
| `verse-changes.jsonl` | Uma linha por mudança: arquivo, resumo, motivo, resultado. Alimenta o dev log e é um registro de como o jogo cresceu durante a jam. |
| `/concept-card` | Dá nota a uma ideia com os sete critérios de julgamento da Epic mais viabilidade e escopo. Veja abaixo. |
| `/devlog` | Monta o dev log a partir dos logs. É o que o prêmio Glass Box pede. |
| `/jam-check` | Verifica cabeçalhos Verse, nomes de assets, tamanho de caminho, dev log e cartão de conceito, e então lista o que só você pode confirmar, tirado das regras. |
| Contagem regressiva da jam | Na página What's new, no seu horário local, com um link para a página da jam. |

## Como os jurados dão nota e como o `/concept-card` segue isso

As inscrições qualificadas são avaliadas em sete critérios, até 5 pontos cada: Ambition and Innovation, Use of Contest Theme, Fun Factor, Gameplay, Visuals, Level Design and Audio. Ambition and Innovation é julgado pela própria inscrição, e a quantidade de IA que você declarou não a aumenta nem a diminui. Em caso de empate, as inscrições empatadas são avaliadas de novo com o Fun Factor contando em dobro.

O `/concept-card` usa os mesmos sete, cada um com nota de 1 a 5, como **70 dos seus 100 pontos**. Dê a nota do que a ideia pode realisticamente alcançar, não de um sonho. O tema é anunciado em 12 de novembro, então antes disso você o deixa de fora: o cartão escala os outros seis e diz que o tema ainda não foi avaliado. Uma nota de tema 1 significa que a ideia ignora o tema, o que as regras não permitem, então o veredito é "escolha outra ideia".

Os outros **30 pontos são as nossas duas próprias verificações**, 15 cada: **viabilidade** (o UEFN e o Verse conseguem mesmo fazer) e **escopo** (5 significa pequeno, fácil de terminar nos dias restantes). Os jurados não avaliam isso, mas uma ideia que não pode ser terminada não ganha nada. Um 1 em qualquer das duas nunca dá um simples "construa". Veredito: 75 ou mais, construa; 55 a 74, construa somente com um escopo menor; abaixo de 55, escolha outra ideia.

## Prêmios que você pode mirar

Por categoria, um prêmio principal e um prêmio modificador por inscrição. Os prêmios principais de UEFN são $7,500, $5,000 e $2,500 para os três primeiros lugares. Os prêmios modificadores de $2,500 cada (Best Team $5,000) incluem **Solo Driver** (melhor jogo de um único desenvolvedor), **Best Team** (dois ou mais), **Render Royalty** (melhor visual), **Pocket Powerhouse** (melhor jogo mobile), **Glass Box** (melhor dev log, enviado com a inscrição) e **Walkie-Talkie** (melhor jogo narrativo de UEFN com personagens movidos por LLM feitos com o recurso de conversas do UEFN). Verbas de continuação de desenvolvimento de até $50,000 podem ser oferecidas depois, a critério da Epic, e não são prêmios do concurso. Os vencedores são avisados por volta de 29 de janeiro de 2027.

## O que entregar, segundo as regras

- Um **código de versão privada** da sua ilha, criado durante o período do concurso: a build final que você quer que seja julgada. Códigos de ilha publicada e códigos de playtest não são aceitos, e atualizações posteriores não são julgadas.
- Um **vídeo** de 30 a 60 segundos de gameplay gravado, 1920x1080 ou superior.
- Tudo em **inglês**: texto no jogo, áudio, o vídeo e as informações da inscrição.
- Um jogo que **use o tema**, adequado para jogadores de 13 anos ou mais (Teen), sem marcas ou logotipos, exceto o logotipo Developed in Fortnite.
- Uma **equipe de 1 a 5**, com nomes e e-mails e um dono da equipe, e uma inscrição por equipe. Os participantes precisam ter 18 anos ou mais, ter conta Epic e morar em um país elegível.
- **Assets obtidos de terceiros (não originais)** informados na inscrição, com licenças que você mesmo conferiu. Eles não são avaliados, e conteúdo gerado por IA não conta como obtido de terceiros.

## Suas primeiras horas no dia do tema

Os passos são os de *Um dia de trabalho*, seção "Começando um jogo novo: a partir da ideia", com as regras da própria jam por cima.

1. **Antes de 12 de novembro**: instale o kit e teste-o em um mapa de teste descartável. Se criar o projeto vazio que vai usar na jam, mantenha-o vazio: nenhuma jogabilidade, level ou arte, porque todo o conteúdo do jogo precisa ser feito durante o concurso. Se tiver dúvida, leia as regras.
2. **Quando o tema for anunciado**, abra o projeto vazio pela pasta `Content`, responda **map** e deixe a configuração terminar.
3. **Busque ideias** e passe o tema ao Claude junto com elas: a sua ("um jogo de ritmo dentro de um museu vivo") ou "me dê 5 ideias que usem o tema '...', pequenas o bastante para uma equipe de dois em três dias". Peça variações até duas ou três parecerem certas.
4. **Dê nota a elas** com `/concept-card`. Agora o tema conta. Escolha uma que tire 75 ou mais, ou reduza a melhor até que tire.
5. **Faça o plano**: peça o **project-bootstrap**, responda às perguntas em poucas linhas, depois leia o `ROADMAP.md` e mantenha só o que a primeira versão jogável precisa. Coloque os extras em "fora do escopo".
6. **Construa**, rodando `/verse-check` com frequência. Gaste no máximo uma hora nos passos 3 a 5: os dias que você tem são para o jogo.

## Um caminho sugerido pela jam

1. **Antes do tema** (de agora até 11 de novembro). Instale o kit, rode `/kit-doctor`, teste em um mapa descartável para saber como os agentes e o console se comportam. Não comece o jogo.
2. **Dia do tema.** Rode `/concept-card` em duas ou três ideias, agora com o tema avaliado, e escolha uma que tire 75 ou mais.
3. **Dias de construção.** Planeje no `ROADMAP`, construa, rode `/verse-check` com frequência. Cada mudança entra no log sem trabalho extra.
4. **Antes de enviar.** Rode `/devlog`, depois `/jam-check`, e percorra você mesmo a lista que ele imprime.

## O que só você pode confirmar

O kit verifica o que consegue ver nos seus arquivos. Ele não tem como saber o código da versão privada, o vídeo, as licenças nem se a sua ideia respeita o tema, então o `/jam-check` os lista a partir das regras para você marcar. A parte "How AI was used" do dev log é o seu próprio relato do que você decidiu: o kit propõe um rascunho e você o corrige.
