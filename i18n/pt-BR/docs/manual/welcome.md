<!-- i18n: lang=pt-BR source=docs/manual/welcome.md reviewed=no srcsha=ef272dc5da78 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/welcome.md">welcome.md</a>.</em></p>

# O que é este kit

Uma equipe de 35 agentes de IA para os seus mapas UEFN, um console para vê-los trabalhar e um kit que aprende com cada mapa que você constrói.

O Dream Bot Team é uma configuração para o [Claude Code](https://claude.com/claude-code) feita para o UEFN (Unreal Editor for Fortnite). Em vez de um assistente fazendo tudo, você tem especialistas com um trabalho restrito cada um: um escreve o código Verse, outros o conferem, um mantém o seu plano e os documentos honestos, um dá o sinal de vai ou não vai antes de uma release. Foi construído por um criador que cuida de cerca de 50 ilhas, para que elas não se misturem.

## O que ele faz por você

- **Escreve e corrige código Verse em um ciclo seguro.** O agente coder segue um ciclo de compilar e corrigir, e dois revisores independentes conferem cada tarefa antes de ela contar como concluída.
- **Mantém um plano.** Toda mudança começa com uma tarefa em `Claude/docs/ROADMAP.md`. O agente que escreve código nunca abre nem fecha tarefas por conta própria.
- **Encontra regressões após cada playtest,** automaticamente, e atualiza os seus documentos.
- **Aprende com os seus mapas.** Lê o seu código Verse, os seus documentos e os seus devices, e propõe lições para o seu gênero. Você as aprova. Veja [Skills e lições](ch:skills-and-lessons).
- **Mostra o que está acontecendo.** Um console local acende cada agente enquanto ele trabalha. Veja [O console](ch:the-console).
- **Ajuda o mapa a ser encontrado,** com oito skills de crescimento para títulos, miniaturas, trailers, planos de lançamento e notas de atualização.

## O que ele não faz

- Não substitui o UEFN nem o Claude Code. Ele roda dentro do Claude Code, em um terminal aberto na pasta `Content/` do seu projeto.
- Não envia nada a ninguém por conta própria. O compartilhamento de lições com a comunidade vem ligado por padrão, mas nada sai até você apertar um botão, e somente lições. Veja [Comunidade](ch:community).
- Toda mudança de verdade ainda passa por você. O console diz isso claramente: *toda mudança de verdade ainda espera por você*.

> **Nota** O kit é gratuito e de código aberto sob a Licença MIT. Não é afiliado à Epic Games.

## O que você precisa

- O UEFN instalado, com o projeto em que você quer trabalhar.
- O Claude Code, com login feito.
- Python 3, usado pelo servidor do console e pelos scripts de aprendizado. O Windows é a plataforma principal; existem versões `.sh` dos hooks para macOS e Linux.

Pronto? Vá para o [início rápido](ch:quick-start).
