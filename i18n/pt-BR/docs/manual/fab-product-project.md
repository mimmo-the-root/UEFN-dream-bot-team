<!-- i18n: lang=pt-BR source=docs/manual/fab-product-project.md reviewed=no srcsha=8c9e81fab36f -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/fab-product-project.md">fab-product-project.md</a>.</em></p>

# Um projeto de produto Fab

Um **produto Fab** é um pequeno projeto UEFN cujos componentes o cliente adiciona ao próprio projeto. Isso muda o que o kit pode colocar nele.

## A regra: o kit não instala nada

Os arquivos do próprio kit (`Claude/`, `.claude/`, `CLAUDE.md`) nunca podem estar dentro de um produto Fab. As regras da Epic para um upload "UEFN Source" não permitem scripts Python (`.py`) no arquivo compactado, e os hooks do kit são em Python. Mesmo sem essa regra, o cliente deve receber os seus componentes, não as nossas ferramentas.

Então, em um projeto novo, responda **Fab product** quando o kit perguntar. Ele não instala nada e se lembra da sua resposta no seu computador (fora do projeto), de modo que pergunta só uma vez.

## O que continua funcionando e o que não

Funciona: os agentes, as skills e a conexão com o editor aberto, porque vivem no seu perfil de usuário, não no projeto.

Também funciona: o **aprendizado**. Uma pasta cujo nome tem FAB como palavra (por exemplo `root_FAB_rainbow`) é um produto Fab por si só, sem pergunta. Aperte *Learn from this product* na página Knowledge: o agente propõe lições (principalmente como as coisas são feitas, não só erros) e prepara as receitas dos seus devices e mecânicas, e você as aprova em *To approve*. Receitas Fab contam como confirmadas na hora, porque você as confere no editor. O kit não instala nada no projeto, então registra o seu trabalho no editor no seu perfil (`~/.claude/fab-lab/<Product>/`): toda chamada MCP, que funcionou ou falhou, como em um mapa. `fab_lab.py status <project>` mostra o que foi registrado, `fab_lab.py card <project>` escreve um rascunho de cartão de fechamento para um material ou mecânica finalizado (o que mudou, o que falhou, TODO para a receita final e assets de terceiros), e `fab_lab.py console <project> --foreground` abre o Agent Console sobre esses dados (porta 8766, para não colidir com o console de um mapa; rode na sua própria janela do PowerShell e deixe essa janela aberta, feche-a para parar o console). O console também mostra os agentes (por exemplo o `materials-expert`) trabalhando enquanto rodam. Um cartão só vira skill ou receita com o seu sim. Na página Knowledge do console Fab, a seção **FAB LAB** tem um botão "Learn from this product": ele coleta candidatos a partir das chamadas que falharam e pede lições ao agente (no final da próxima resposta); você as edita, aprova ou rejeita ali, e as aprovadas são lidas por todo produto Fab no início. Receitas salvas de um produto Fab contam como confirmadas na hora. Além de materiais, há um tipo de receita **mechanics** para devices avulsos, mecânicas de jogo e modelos de mapa inteiros: `fab_lab.py draft-recipe <project> "<name>"` cria o rascunho a partir do produto (arquivos Verse com o código, as chamadas do editor que funcionaram), o agente preenche devices, configurações, ligações, assets e como verificar, e salva com `skills_lib.py recipe-add mechanics`. Para reconstruir uma, peça-a pelo nome ou rode `skills_lib.py recipes mechanics <keyword>`. O kit prepara essas receitas sozinho a partir do código Verse (para um produto Fab, quando o console o lê; para um mapa, a cada início de sessão). Na página Knowledge, cada receita aprendida tem **Share in the kit** ou **Keep private**: somente as que você compartilha são coletadas pelo `publish.ps1` (`tools/collect_recipes.py`, com verificação de privacidade) para as receitas oficiais do kit, então todo usuário as recebe na próxima atualização. Uma receita compartilhada é pública, com o seu código Verse, sob a licença MIT do kit. As receitas também viajam pela comunidade como as lições: **Send to the community** abre uma proposta no GitHub que você mesmo finaliza; o que outros compartilharam chega com uma atualização do kit em uma caixa de entrada na página Knowledge, é verificado de novo e só é usado depois que você aprovar. Precisa da atualização do perfil (`update-my-profile.cmd`) e de uma sessão nova.

Não funciona: os comandos que vêm com a estrutura do projeto (`/verse-check`, `/handoff`, `/devlog`, `/jam-check`, `/concept-card`) e a memória em `Claude/docs/` entre sessões. Esses são de um mapa.

## Nomes dentro dos assets

O editor lembra de onde um arquivo foi importado, então uma textura pode carregar um nome de usuário do Windows ou o nome de outro dos seus projetos. Antes de todo `check` e `zip`, o kit substitui esses nomes por asteriscos do mesmo comprimento (o tamanho do arquivo não muda), guarda o original no seu perfil, fora do projeto, e diz o que limpou; nos próprios relatórios o nome é escrito `***anonymized***`. Nada mais em um asset é tocado.

**Regra de privacidade (GDPR).** O Regulation (EU) 2016/679 (o GDPR, em vigor na União Europeia) pede que se processem somente os dados pessoais necessários (minimização de dados, Article 5(1)(c)); um nome de usuário do Windows, um endereço de e-mail ou um caminho de pasta pessoal em um arquivo que você compartilha são dados pessoais. Em todo texto que o kit escreve (relatórios, anúncios, documentos, logs, mensagens de commit), um identificador pessoal é escrito `***anonymized***`. Nos seus próprios assets binários, onde o comprimento do texto não pode mudar, o nome é sobrescrito com asteriscos do mesmo comprimento (o arquivo mantém o tamanho). A regra vale SOMENTE para os seus próprios arquivos: assets criados pela Epic (bibliotecas, modelos, conteúdo do Fortnite e do Engine) nunca são tocados, para evitar problemas com o editor e com a validação da Epic. Dados anonimizados estão fora do escopo do GDPR (Recital 26). Isto não é aconselhamento jurídico.

## O que a Epic pede de um upload no Fab

Da documentação Fab da Epic: nenhum script Python no arquivo compactado; nomes de assets e pastas somente com letras, dígitos e sublinhado; caminhos de no máximo 140 caracteres, contando a pasta de nível superior do projeto; nenhuma pasta `Saved` ou `Intermediate`; teste o pacote em um projeto limpo; software e assets de terceiros declarados no anúncio; um título de cerca de 30 caracteres ou menos. A Epic não informa tamanhos de imagem para o anúncio, então confira as páginas atuais do Fab antes de fazer as imagens.

## Estrutura de pastas que o agente deve seguir

Dentro de `Content/<Product>/`, cada tipo de asset tem a própria pasta, e o kit verifica isso sozinho (estação 1, sem marcação manual). Exemplo de um produto finalizado:

```
CurrencySystem/
  Documentation/  FabListing/
  Material/  (CustomizableMaterial, Glint, MaterialInstance, UI_C, ui_Font)
  Texture/  Widget_ui/  Player_ui/  Verse_device/  custom_popups/  Custom_mat/
```

- **Nenhum asset fica solto** na pasta do produto, e **nenhuma pasta mistura tipos** (um widget entre materiais). O tipo é lido pelo prefixo da Epic: `M_`, `MI_`, `MF_` materiais, `WBP_` widgets, `T_` texturas, `SM_` meshes, `BP_` blueprints. Nomes sem prefixo conhecido não são julgados.
- **Toda mudança de lugar ou de nome deixa um redirector.** O agente roda *Fix Up Redirectors* na pasta do produto logo depois. O kit encontra as sobras nos arquivos e reprova "No redirectors left in the folders", citando cada uma.
- As duas regras também estão no texto de início de sessão do agente e na skill `fab-product` (regras 12 e 13).

## Documentos: mapa e Fab lado a lado

| | Projeto de mapa | Produto Fab |
|---|---|---|
| Kit instalado no projeto | Sim | **Não, nunca** |
| Documentos do projeto | `Claude/docs/` (especificação, status, roadmap, bugs, mapa, handoff, dev log) | `Documentation/` e `FabListing/` (criados por `fab_pack.py docs`) |
| Para quem são os documentos | Você e os agentes | O cliente e o anúncio no Fab |
| Cabeçalhos Verse | Resumo, data, versão; mudanças no log | Mesma regra para o código que você escreve |
| Python e arquivos do kit no pacote | Inofensivos | **Proibidos** |

## A página Status de um produto Fab (1.123)

Em um produto Fab, a página Docs não mostra a jornada de um mapa. Suas setas são as oito estações da checklist abaixo, cada uma com quantas verificações estão verdes; a barra abaixo delas é o veredito (porcentagem, aprovadas, reprovadas, a fazer, as suas verificações); um clique em uma estação lista as verificações dela com o estado, quem faz, a evidência e o que fazer. Uma verificação reprovada deixa a estação vermelha. Para marcar uma verificação sua ou colar a validação do UEFN, use a página Checklist.

## A página Checklist

No console de um produto Fab aparece uma aba **Checklist** (outros projetos não a têm). Ela agrupa todas as verificações em oito estações: Project, Content, Build (build de Verse, validação do UEFN e o desempenho medido com `/performance` em uma sessão de jogo), Listing, Docs (README, AUTHOR, SETTINGS, anúncio e declaração de terceiros, cada um com a contagem de TODO), Extra (cálculo de memória e uma release privada, mais uma rodada de validação), Zip e Submit. As texturas são lidas do editor aberto pelo kit; verificações que não se aplicam (áudio sem som, devices e ciclo de jogo sem código Verse) se pulam sozinhas. Cada linha diz o que o kit olhou e o que fazer; o rótulo diz quem verifica: o kit, o editor (um registro do UEFN), você, ou "extra" (uma verificação adicionada depois de uma rejeição). O veredito mostra NOT READY enquanto algo bloqueia o upload, com uma barra e a porcentagem de verificações aprovadas.

As linhas que só você pode julgar têm uma caixa: marque quando tiver feito a verificação. Para a validação do UEFN, rode-a no UEFN com **Skip Fix-up**, copie a saída e cole na caixa da estação 3; o kit conta erros e avisos e guarda o registro. Inicie a página com `fab_lab.py console <project>`, como para as lições. Nada é escrito no projeto.

![Checklist](images/shot-fab.png)

## O ajudante Fab (versão 1.109)

Peça no chat a skill **fab-product**, ou rode o ajudante você mesmo. Ele vive no seu perfil (`~/.claude/hooks/fab_pack.py`), nunca no projeto, e não precisa do kit no projeto.

| Comando | O que faz |
|---|---|
| `python fab_pack.py check "<project>"` | Verifica o pacote contra as regras da Epic e lista o que bloqueia o upload, avisos e notas. Os caminhos são contados como `<ProjectName>/Content/<path>`. |
| `python fab_pack.py docs "<project>"` | Mostra quais documentos ele criaria. Adicione `--apply` para escrevê-los. |
| `python fab_pack.py grid "<images folder>" [out.png]` | Coloca as imagens de uma pasta (as capturas para o anúncio) em uma grade panorâmica sobre um fundo liso. Opções `--cols`, `--size`, `--bg`. Precisa do Pillow. |
| `python fab_pack.py zip "<project>"` | Escreve `<ProjectName>.zip` ao lado do projeto, com uma pasta no topo, sem `.py`, `Saved`, `Intermediate` ou arquivos do kit. Ele se recusa enquanto nomes ou caminhos estiverem errados. |

### Estilo dos arquivos Verse

Em um produto Fab, todo arquivo Verse começa com um cabeçalho manual (o que faz, por que é útil, configuração rápida, bom saber, versão e data) e termina o cabeçalho com o seu bloco de assinatura: autor, arte ASCII e links. Salve o bloco uma vez a partir de um arquivo pronto com `python fab_pack.py signature save <file>` (ele fica no seu perfil, nunca em um projeto); `python fab_pack.py header <Name>` imprime um cabeçalho novo com ele, e o `check` avisa quando falta uma parte ou a assinatura em um cabeçalho. Isso vale somente para produtos Fab, não para mapas.

### Para onde vão os arquivos

O Fab quer o **projeto inteiro compactado**, então todo arquivo gerado vive dentro de `Content`, na pasta que guarda os assets do produto (`Content/<Product>/`). O ajudante escolhe a pasta de Content com mais arquivos (nunca `Collections`, `Developers` ou uma biblioteca de terceiros como `VerseUIKit`); use `--product NAME` para escolher outra. Se uma versão antiga deixou `Documentation/` ou `FabListing/` ao lado de `Content`, `docs --apply` os move para dentro (nada é sobrescrito) e renomeia `third-party.md` para `third_party.md`, porque nomes dentro do arquivo compactado não podem conter hífen.

### As duas pastas

- **`Documentation/`** (dentro de `Content/<Product>/`, viaja com o produto): `README.md` (configuração e uso, com campos TODO para você), `SETTINGS.md` (gerado a partir das configurações `@editable`, seus padrões e a nota `#` acima de cada uma, mais o Summary de cada arquivo Verse; regenerado somente enquanto ainda tiver a marca de gerado, então as suas edições manuais são preservadas).
- **`FabListing/`** (também dentro de `Content/<Product>/`: o Fab leva o projeto inteiro, então os textos do anúncio viajam no arquivo compactado; copie-os para o portal): `listing.md` (título, descrição, tags, detalhes técnicos), `third_party.md` (assets e bibliotecas a declarar, por exemplo o Verse UI Kit da Epic). As imagens do anúncio são feitas à mão.

Documentos existentes nunca são sobrescritos. Nada é escrito sem `--apply`.

### Imagens para o anúncio

Faça as capturas no editor (a skill usa as receitas (comprovadas em um UEFN anterior) e a proteção do laboratório), guarde-as como PNG em `FabListing/images/` e rode `grid` para fazer a imagem panorâmica. A Epic não informa tamanhos de imagem: confira as páginas atuais do Fab antes de escolher `--size`.

### Não faz parte do kit

Encurtar caminhos longos demais e conferir licenças de terceiros são feitos à mão: o `check` lista os caminhos acima do limite e o conteúdo de terceiros, e você decide o que renomear ou declarar.
