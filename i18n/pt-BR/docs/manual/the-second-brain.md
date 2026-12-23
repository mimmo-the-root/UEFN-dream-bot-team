<!-- i18n: lang=pt-BR source=docs/manual/the-second-brain.md reviewed=no srcsha=c57e00169212 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/the-second-brain.md">the-second-brain.md</a>.</em></p>

# O segundo cérebro

Uma pasta de arquivos de texto simples que todo projeto lê e que os ajudantes mantêm atualizada. A próxima sessão começa onde a última parou.

![The second brain](images/13-the-second-brain.png)

Todo chat novo começa em branco. Planos, decisões e o que funcionou na semana passada somem, a menos que morem em algum lugar que os ajudantes consigam ler. O segundo cérebro é esse lugar. Ele fica **fora de qualquer projeto**, para que o que um mapa ensina seja o ponto de partida do próximo. Fica desligado até você informar uma pasta, e o kit funciona sem ele. Com ele, cada mapa começa do que o kit já sabe.

## O que ele guarda

| Parte | O que há nela | Quem escreve |
| --- | --- | --- |
| `raw/` | Fontes: a especificação e os bugs de um projeto, um trecho de Verse, notas. Lidas, nunca editadas | Você, ou um projeto finalizado |
| `wiki/` | Páginas ligadas entre si: uma página por mecânica, device, lição ou capítulo do kit | Um ajudante, o bibliotecário (`second-brain-librarian`) |
| `wiki/hot.md` | Uma dúzia de linhas: no que você está trabalhando, o que mudou por último, o que está em aberto | O bibliotecário, depois de cada compilação |
| `wiki/kit/` | Este manual, escrito como páginas wiki, para que o kit possa responder "como o kit faz isso?" | Montado pelo kit a cada release |
| `output/` | Respostas e rascunhos que podem ser jogados fora | Qualquer ajudante |
| `CLAUDE.md` | As regras do cofre: formato de página, a regra de atualizar no lugar, os fluxos | Você, uma vez (o kit dá o modelo) |

As primeiras coisas que ele guarda são **mecânicas** que funcionaram (um item coletável, um cronômetro de rodada, um painel de pontuação em Verse), o que **não** funcionou (guardado como contraprova), as **lições** de cada mapa e o **próprio conhecimento do kit**. Uma mecânica tem uma página, não uma página por projeto: quando algo melhor é construído, a versão antiga vai para um histórico datado, e uma abordagem diferente mas válida fica como variante.

## Ligue-o

Cinco passos, uma vez. Eles também estão em [Instalação](ch:install).

1. Crie uma pasta em qualquer lugar fora dos seus projetos UEFN, por exemplo `C:\UEFN_Progetti\second-brain`, com `raw`, `wiki` e `output` dentro.
2. Copie `second-brain-template/CLAUDE.md` do kit para a raiz dessa pasta. Confira o nome real do arquivo em um terminal (`dir CLAUDE*`): ele precisa ser exatamente `CLAUDE.md`.
3. Copie `second-brain-template/wiki/kit/` para a pasta `wiki/` do cofre e crie `wiki/index.md` com uma linha para ela.
4. Rode `update-my-profile.cmd` do kit e depois coloque o caminho completo do cofre na regra 11 ("Second brain path") do `~/.claude/CLAUDE.md`. A atualização também adiciona a regra 15, a regra curta que diz a cada sessão como usá-lo.
5. Reinicie a sua sessão do Claude e rode `/kit-doctor`. Ele diz se o cofre foi encontrado e o que ainda falta (geralmente só o `wiki/hot.md`, que o bibliotecário escreve depois da primeira compilação).

> **Dica** Você pode pedir ao Cod para fazer tudo: o comando do relay "turn the second brain on" faz os cinco passos e prova cada um com saída real.

## O que acontece em uma sessão

- **No início**, um hook imprime o `wiki/hot.md`, a ordem de leitura e quantas fontes brutas esperam para ser ingeridas. Não custa tokens de IA.
- **Antes de fazer uma pergunta a você**, um ajudante procura a resposta no cofre (e nas lições de gênero). Se encontrar, ele a propõe e pede apenas um sim.
- **A ordem de leitura é sempre** `hot.md`, depois `wiki/index.md`, depois o índice do tema, depois a página. Um ajudante nunca lê o cofre para uma pergunta geral de programação, o que o mantém barato.
- **Quando um ajudante constrói algo reutilizável**, ele entrega ao bibliotecário com um resumo curto. O bibliotecário atualiza a única página daquela mecânica e reescreve o `hot.md`.
- **Depois de cada página escrita em `wiki/`**, um hook roda as verificações gratuitas abaixo. Se um link estiver quebrado ou uma citação não estiver na fonte, o problema volta na mesma resposta e a página é corrigida antes de o trabalho seguir.

## As verificações gratuitas

São scripts simples (`vault_check.py` na skill `second-brain-query`). Nenhuma IA participa, então não custam nada e não podem ser convencidos a concordar com um erro.

| Comando | O que ele diz |
| --- | --- |
| `status` | Quais arquivos brutos são novos, mudaram ou foram apagados desde a última ingestão (pelo conteúdo, não pela data) e quais páginas ficaram desatualizadas. Exemplo: `status: 2 pending (1 new, 1 changed, 0 deleted)` |
| `done raw/<file> wiki/<page>...` | Registra que uma fonte foi ingerida nessas páginas |
| `quotes` | Toda afirmação citada `> "exact text" - raw/<file>` precisa existir palavra por palavra naquele arquivo bruto. Exemplo: `quotes: 3 checked, 0 problem(s)` |
| `links` | Links quebrados entre páginas. Exemplo: `links: 22 article file(s), 0 broken link(s)` |
| `stats`, `dups`, `names` | Campos ou seções faltando, possíveis páginas duplicadas, nomes de pastas (cofres em inglês e italiano funcionam) |
| `hot` | Imprime o `wiki/hot.md` |

## Mantendo-o honesto

O ajudante que escreve uma página não pode ser o único a conferi-la: um modelo que revisa o próprio trabalho tende a concordar consigo mesmo. É por isso que as verificações são scripts. Uma afirmação forte leva uma linha de citação, e o script prova que a citação está na fonte. Uma fonte editada depois de ter sido ingerida é sinalizada, com as páginas que dependem dela.

As verificações provam que uma página copia a sua fonte, não que a fonte esteja certa. Uma fonte errada gera uma página fielmente errada. Então, quando as fontes discordam, o bibliotecário escreve as duas em *Counter-evidence* em vez de suavizar, e o comando `audit` procura contradições, páginas órfãs e desatualizadas quando você pede.

## Onde ele é fraco

- **No começo está vazio.** Com menos de umas cinquenta páginas, ele se comporta como uma boa busca. O retorno vem ao longo de muitos mapas.
- **As páginas ficam desatualizadas.** Rode a auditoria de vez em quando. Uma wiki que só cresce acaba se contradizendo.
- **Ele só é tão bom quanto o que você coloca nele.** Mantenha arquivos privados, códigos de ilha e chaves fora de `raw/`. O que os ajudantes leem é enviado ao modelo.
- **Ele é seu.** Arquivos simples: abra-os no Obsidian, edite-os, mova-os. Nada fica preso.

## Se algo não funcionar

| Você vê | O que significa |
| --- | --- |
| `/kit-doctor`: "second brain: off (placeholder)" | A regra 11 ainda tem `<SECOND_BRAIN_PATH>`. Defina o caminho (passo 4) |
| "not a valid vault" | A pasta precisa de `CLAUDE.md` e `wiki/` na raiz |
| "the kit's own knowledge is not in the vault yet" | Copie `wiki/kit/` (passo 3) |
| Nada é impresso no início de uma sessão | O projeto ainda não tem o hook `brain_brief.py`: rode `/kit-update` e reinicie a sessão |
| Uma página continua falhando em `quotes` | A citação não está no arquivo bruto palavra por palavra: copie exatamente, ou remova a linha de citação |
