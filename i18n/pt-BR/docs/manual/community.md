<!-- i18n: lang=pt-BR source=docs/manual/community.md reviewed=no srcsha=598b2c152be1 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/community.md">community.md</a>.</em></p>

# Comunidade

Compartilhe o que os seus mapas ensinaram a você e receba o que os mapas de todos ensinaram. Voluntário, ligado por padrão (nada é enviado até você apertar um botão), somente lições.

## O que é compartilhado e o que nunca é

Compartilhado, uma lição por vez e somente depois que você apertar **Contribute**: o gênero, o tipo de mapa, a seção e as três linhas da lição (afirmação, condição, ação). O seu nome no GitHub aparece no pull request.

Nunca compartilhado: nomes de mapas, código Verse, devices, blueprints, códigos de ilha, notas, evidências e ids de tarefas. Tudo isso fica no seu computador. O kit não envia nada por conta própria.

## Somente lições de um mapa publicado

Uma lição só pode ser compartilhada se foi aprendida em um mapa **publicado**. O kit verifica se o projeto tem um código de ilha e se a Epic tem dados públicos sobre ele. Uma lição de um mapa que não está publicado fica no seu computador, e o botão Contribute diz por quê. Quando o mapa for publicado, as lições passam a poder ser compartilhadas. A verificação fica em cache por um dia e roda no início de uma sessão; a página Knowledge e a página What's new mostram a resposta e o motivo.

## Como contribuir

1. Na página Knowledge, aba **Community**, confira que *Contribute to the community* está ligado e salve o seu nome no GitHub uma vez (ele entra no nome do arquivo, então você nunca renomeia nada).
2. Abra a aba **To share** e aperte **Contribute** ao lado de uma lição ou receita que esteja *Ready*. Você vê o JSON exato que sairia do seu computador, e o GitHub abre com o nome do arquivo, o título e a descrição já preenchidos: você só clica. Cada item passa pelos mesmos estados: *Collected* (aguardando, o motivo é mostrado) → *Ready* → *Shared*; **Keep private** o retira a qualquer momento antes de ser compartilhado (**Make shareable** o traz de volta).
3. Aperte **Open GitHub**. A página de novo arquivo abre com a lição preenchida. No GitHub, aperte *Propose new file*. O GitHub abre um pull request a partir da sua própria conta.

> **Nota** Ao propor o arquivo, você concorda que a lição anonimizada passe a fazer parte do kit sob a licença do repositório, e que o seu nome de usuário receba o crédito.

## O que acontece depois

Uma verificação automática lê o pull request: somente o seu arquivo de lição, um formato válido e uma triagem contra qualquer coisa que tente dar instruções a um assistente. Nada é apagado. Uma lição passa por quatro níveis: triada, hipótese, confirmada, arquivada. Uma única lição é publicada como hipótese, marcada como "a verificar". Dois criadores diferentes enviando a mesma lição, ou a decisão do mantenedor, a tornam confirmada. Um agente curador prepara uma proposta semanal, e o mantenedor a valida antes de uma release.

Você recebe lições e receitas da comunidade com as atualizações do kit. Elas esperam na aba **To approve** da sua página Knowledge, como as suas próprias: nada é usado até você aprovar, e um item aprovado sai da lista. Uma receita contém código Verse escrito por outras pessoas, então leia antes de aprovar.

## Receitas

Uma **receita** é como reconstruir algo (um device, uma mecânica, um modelo de mapa, um material), passo a passo, com o seu código Verse. O kit prepara sozinho as suas receitas a partir do código Verse dos seus mapas e produtos Fab. Uma receita entra no kit sozinha (pública, com o seu código, sob a licença do repositório) a menos que você aperte **Keep private** em **To share**. Uma receita que você compartilhou pode ser enviada à comunidade da mesma forma que uma lição, e uma que chega da comunidade passa por triagem contra links, segredos e qualquer coisa que dê instruções a um assistente.

## Para o mantenedor

O mantenedor não envia as próprias lições e receitas pelo GitHub. O `publish.ps1` as pega direto do perfil dele: as receitas que ele não manteve privadas se juntam às receitas oficiais, e as lições que ele não manteve privadas viram pacotes da comunidade no repositório (`genre/<skill>/community/`). Ambos passam por verificação de privacidade, e um arquivo com achados é pulado e relatado. Uma skill sua que ainda não está no kit entra inteira na release (a aba Knowledge a marca como *new*); uma que já está lá recebe apenas as suas lições. Depois da release, os usuários as recebem em **To approve**. Na aba Lessons, a coluna *In the kit* e o filtro *Not in the kit yet* mostram o que já saiu.

## Reputação

O seu nome de usuário aparece nas suas lições. A pontuação cresce quando as suas lições são confirmadas (3 pontos, e mais 1 para cada outro criador que enviou a mesma lição) e cai quando uma é revogada (5 pontos). Nomes novos começam em zero e recebem as verificações mais rígidas. Não há níveis nem medalhas, apenas a pontuação.

## Relatando uma lição errada

Use **Submit an issue** na página What's new, ou o formulário *Wrong community lesson* no GitHub. Uma lição que está errada ou é insegura é revogada e sai das skills de todos na próxima atualização.

## Corrigir uma tradução

Na página Skills, seção **Community**, **Corrigir um texto** propõe uma redação melhor para um rótulo da interface ou um texto do manual, em qualquer idioma do kit. Você vê exatamente o que é enviado e depois abre o GitHub com a sua conta; nada sai sozinho e o mantenedor aprova antes de publicar.
