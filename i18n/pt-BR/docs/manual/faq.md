<!-- i18n: lang=pt-BR source=docs/manual/faq.md reviewed=no srcsha=3b44443c072b -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/faq.md">faq.md</a>.</em></p>

# Perguntas e respostas

## O kit muda o meu mapa?

Somente quando você pede uma mudança ao coder, e somente pelas ferramentas do próprio editor. O kit também escreve os próprios arquivos: documentos em `Claude/docs/`, logs em `Claude/logs/` e os arquivos que ele gerencia em `Claude/hooks/`.

## Custa dinheiro?

O kit é gratuito (licença MIT). Você paga pelo próprio Claude, como pagaria normalmente. O kit tenta manter esse custo baixo: modelos mais baratos para verificações e ajudantes, tamanhos de tarefa e corte de histórico. O [capítulo da equipe](ch:your-team) lista em qual modelo cada agente roda.

## Preciso de Obsidian, de uma chave de API ou de uma conta no Discord?

Não para os três. O segundo cérebro é opcional, o classificador do curador da comunidade precisa de uma chave de API opcional e o kit funciona sem ela, e o Discord é apenas o lugar onde as perguntas são respondidas.

## Posso usá-lo em vários mapas?

Sim, foi para isso que ele foi construído. Faça a Fase 1 uma vez e a Fase 2 para cada projeto. O que o kit aprende sobre gêneros é compartilhado entre os seus mapas; as notas privadas de cada mapa ficam dentro daquele mapa.

## O que sai do meu computador?

Nada, a menos que você ligue o compartilhamento com a comunidade e aperte Contribute em uma lição, depois de ver o texto exato. Nomes de mapas, código, blueprints e notas nunca saem. Veja [Comunidade](ch:community).

## Funciona no macOS ou no Linux?

Os comandos neste manual são dados primeiro para Windows porque é onde o UEFN roda. Os scripts do kit são em Python e shell, e o servidor do console existe tanto em Python quanto em PowerShell.

## O Claude diz que não consegue ver o meu projeto no UEFN.

O servidor MCP atende o projeto que está aberto no UEFN. Abra o projeto certo primeiro e depois confira [O Claude perde o UEFN](ch:troubleshooting#claude-loses-uefn).

## O console está vazio.

Abra-o como `http://127.0.0.1:8765/`, não como um arquivo. Se o ponto no topo estiver vermelho, veja [O console mostra um status vermelho](ch:troubleshooting#the-console-shows-a-red-status).

## A página What's new está vazia.

Veja [A página What's new está vazia](ch:troubleshooting#the-what-s-new-page-is-empty).

## Como faço para atualizar?

Rode `/kit-update --fetch` em uma sessão e depois abra uma nova sessão. Veja [Solução de problemas](ch:troubleshooting).

## Posso mudar um agente?

Sim. Coloque um agente com o mesmo nome na pasta `.claude/agents/` do projeto. Ele substitui o do nível de usuário somente naquele projeto.

## Onde eu relato um erro ou peço uma funcionalidade?

Abra uma issue no [GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose) ou pergunte no [Discord](https://discord.gg/WXF9UgzvRX).

## Isto é oficial?

Não. O kit não é afiliado à Epic Games. Fortnite e UEFN são marcas registradas da Epic Games.
