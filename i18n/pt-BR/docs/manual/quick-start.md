<!-- i18n: lang=pt-BR source=docs/manual/quick-start.md reviewed=no srcsha=42e987f83796 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/quick-start.md">quick-start.md</a>.</em></p>

# Início rápido

Do zero até a primeira sessão de trabalho. Faça a parte A uma vez por computador e a parte B uma vez por projeto.

Esta página é o caminho curto. A [Instalação completa](ch:install) tem a versão longa, com todos os passos opcionais.

## Parte A: uma vez por computador

1. **Baixe o kit** no [repositório do GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team) (botão verde Code, depois Download ZIP) e descompacte em um lugar que você vá lembrar.
2. **Deixe o UEFN falar com o Claude.** Na pasta de instalação do UEFN (no Windows, geralmente `C:\Program Files\Epic Games\Fortnite`), crie um arquivo chamado `.mcp.json` com este conteúdo e então inicie o UEFN.

```
{
  "mcpServers": {
    "unreal-mcp": { "type": "http", "url": "http://127.0.0.1:8000/mcp" }
  }
}
```

3. **Ligue o servidor** no UEFN: Edit, Editor Preferences, Model Context Protocol, e então ative *Auto Start Server*.
4. **Instale os agentes, comandos, skills e hooks.** Dê um duplo clique em `update-my-profile.cmd` na pasta do kit.
5. **Guarde uma cópia para atualizações automáticas.** Copie a pasta `project-template/` inteira para `~/.claude/kit-template/`. A partir daí, cada nova sessão atualiza os arquivos do kit do projeto em que você está.
6. **Registre o servidor do UEFN uma vez** rodando isto em um terminal:

```
claude mcp add --transport http unreal-mcp --scope user http://127.0.0.1:8000/mcp
```

> **Ponto de verificação** `claude mcp list` mostra `unreal-mcp` com escopo user.

## Parte B: uma vez por projeto

> **Atalho** Se o projeto ainda não tem o kit, abra uma sessão na pasta `Content/` dele: o kit pergunta se é um mapa ou um produto Fab e, para um mapa, se oferece para fazer os passos 2 a 4 por você (veja *Um projeto de mapa UEFN* e *Um projeto de produto Fab*). Os passos abaixo são o modo manual.

1. No UEFN, abra **Project Settings** e ative *Python Editor Scripting* e *UEFN MCP Toolsets* para este projeto.
2. Copie o **conteúdo** da pasta `project-template/` do kit para a pasta `Content/` do projeto.
3. Abra um terminal **dentro dessa pasta `Content/`** e inicie o `claude`.
4. Diga a ele: *Read Claude/SETUP-INSTRUCTIONS.md and set up this project.* Ele verifica a conexão, pergunta o que é o projeto e configura o resto.
5. Na primeira sessão, peça o **project-bootstrap**. Com código existente, ele mapeia o projeto e escreve uma primeira especificação e uma lista de bugs. Com um projeto vazio, ele faz perguntas em vez de inventar qualquer coisa.

> **Ponto de verificação** Abra `http://127.0.0.1:8765/` no navegador. O console está rodando e mostra 35 agentes, todos parados.

> **Dica** Abra o console por esse endereço web, não como um arquivo do disco, senão ele não consegue falar com o servidor local.

## Sua primeira ideia

Um jogo novo começa com uma ideia. Diga ao Claude o que você quer fazer, ou peça ideias ("me dê 5 ideias de jogo que eu consiga terminar em poucos dias"), depois dê notas a elas com `/concept-card` e peça o **project-bootstrap** para transformar a melhor em um plano. Os passos estão em [Um dia de trabalho](ch:daily-work), seção "Começando um jogo novo: a partir da ideia"; para o concurso, veja [o capítulo da jam](ch:epic-ai-megajam).

## E depois

Trabalhe como sempre. Peça uma funcionalidade ao agente coder, deixe as verificações rodarem e peça ao planner para atualizar o `STATUS.md` antes de fechar. O próximo capítulo, [Sua equipe](ch:your-team), diz quem faz o quê.
