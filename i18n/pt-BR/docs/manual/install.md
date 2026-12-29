<!-- i18n: lang=pt-BR source=docs/manual/install.md reviewed=no srcsha=cf5932ad5bb4 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/install.md">install.md</a>.</em></p>

# Instalação completa

O [início rápido](ch:quick-start) é o caminho curto. Este capítulo acrescenta tudo o que ele deixa de fora: o plugin de skills do Unreal Engine, como atualizar uma instalação antiga, os extras opcionais, o que a primeira sessão faz e como atualizar um projeto sem perder nada.

## Duas fases, duas pastas

Misturar as fases é a fonte de confusão mais comum, então tenha esta tabela em mente.

| | Fase 1: ambiente | Fase 2: projeto |
|---|---|---|
| Com que frequência | Uma vez por computador | Uma vez por projeto UEFN |
| Você inicia o `claude` a partir de | A pasta de **instalação** do UEFN (no Windows, geralmente `C:\Program Files\Epic Games\Fortnite`) | A própria pasta `Content/` do projeto |
| O que faz | Coloca o servidor MCP para rodar e o registra no Claude | Instala a estrutura do projeto e a conecta àquele projeto |

## Fase 1 em detalhes

Os passos do [início rápido](ch:quick-start) (o arquivo `.mcp.json`, *Auto Start Server*, copiar agentes e skills, registrar o servidor) são a Fase 1. Estas são as partes que ele não repete.

### Confira se o servidor está escutando

A porta padrão é 8000. No Windows rode `netstat -ano | findstr :8000`; no macOS ou Linux rode `lsof -i :8000`. Uma linha que mostra a porta como escutando significa que deu certo. Nenhuma saída significa que não deu: confira se o `.mcp.json` está na pasta certa, se o UEFN foi reiniciado **depois** de o arquivo ser criado e se *Auto Start Server* está mesmo ligado.

### Atualizando de um kit antigo: apague os agentes aposentados

Copiar `user-level-agents/` para `~/.claude/agents/` só adiciona ou substitui arquivos. Deixe de fora `mcp-build.md`, `mcp-level.md` e `mcp-material-vfx.md`: eles são só para o laboratório de exploração. Um agente que o kit renomeou ou aposentou continua no disco e ainda pode ser chamado por hábito. No console ele aparece como um agente que não está na lista. Antes de copiar uma versão nova, compare a lista de arquivos com o que há em `~/.claude/agents/` e apague tudo o que não for um dos 35 agentes listados em [Sua equipe](ch:your-team).

### Instale o plugin de skills do Unreal Engine da Anthropic

É um plugin separado, mantido pela Anthropic, e complementa este kit. Precisa do Git no computador ([Git for Windows](https://gitforwindows.org/) no Windows).

> **Aviso** Se o Claude Code já estava rodando no PowerShell quando você instalou o Git, essa janela não enxerga o novo comando `git`. Feche a janela e abra uma nova antes de continuar, ou a instalação do plugin falha com "Git is missing".

Depois rode isto dentro do Claude Code:

```
/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official
```

### Opcional: um segundo cérebro no Obsidian

Uma wiki separada, fora de qualquer projeto, mantida pelo agente `second-brain-librarian`. Mecânicas reutilizáveis, lições e o próprio conhecimento do kit são escritos ali uma vez e encontrados de novo em todo projeto. Fica desligada até você informar uma pasta: pule este passo e o kit funciona, mas cada mapa começa do zero. [Como o kit pensa](ch:how-the-kit-thinks) explica o que ela guarda e como os ajudantes a usam.

1. Crie um cofre em qualquer lugar do computador (não dentro de um projeto UEFN) com as pastas `raw/`, `wiki/` e `output/`, e copie `second-brain-template/CLAUDE.md` para a raiz do cofre.
2. Confira o nome do arquivo em um terminal (`dir CLAUDE*` no Windows, `ls CLAUDE*` nos outros). Ele precisa ser exatamente `CLAUDE.md`.
3. Copie `second-brain-template/wiki/kit/` para a pasta `wiki/` do cofre e adicione uma linha para ela no `wiki/index.md`. Ela contém o manual do kit como páginas wiki, para que os ajudantes possam responder "como o kit faz isso?" a partir do segundo cérebro.
4. Abra o `~/.claude/CLAUDE.md` e defina o caminho completo do cofre como "Second brain path" na regra 11. A partir da próxima sessão, um hook imprime o `wiki/hot.md` e o número de fontes brutas ainda por ingerir, e outro roda as verificações gratuitas (links quebrados, citações não encontradas em `raw/`) depois de cada página que o bibliotecário escreve.

> **Aviso** O Explorador de Arquivos esconde extensões conhecidas, então um arquivo pode ser salvo como `CLAUDE.MD.md` e parecer idêntico ao nome certo. Só o terminal diz a verdade.

### Opcional: respostas mais curtas

O plugin de terceiros `caveman` deixa as respostas do Claude muito mais curtas e economiza tokens de saída. Não faz parte do kit e não é obrigatório. As próprias regras de custo do kit (modelos baratos, dimensionamento de tarefas pequeno/médio/grande, corte de histórico) já fazem a maior parte da economia.

## Fase 2 em detalhes

Antes da primeira sessão, no UEFN, abra **Project Settings** deste projeto e ative *Python Editor Scripting* e *UEFN MCP Toolsets*. Isso é por projeto e não pode ser pulado.

Copie o **conteúdo** de `project-template/` para a pasta `Content/` do projeto, abra um terminal ali, inicie o `claude` e diga: *Read Claude/SETUP-INSTRUCTIONS.md and set up this project.* O agente então:

1. lê o nome real do projeto na pasta acima de `Content/` e o grava em `CLAUDE.md`;
2. confere se a conexão MCP realmente responde a partir desta pasta;
3. pergunta o que é o projeto, o seu tipo e eventuais convenções;
4. lista as ferramentas MCP disponíveis e configura o hook pós-playtest;
5. confere se o projeto aberto no UEFN é o certo;
6. só então roda o `project-bootstrap` para a primeira análise.

Depois você pode deixar o `SETUP-INSTRUCTIONS.md` no lugar; não faz mal nenhum.

> **Nota** O servidor MCP sempre atende o projeto que está **aberto no UEFN**, não a pasta onde você iniciou o Claude. Abra o projeto no UEFN primeiro e só depois inicie a sessão. Todo agente que usa o servidor confere isso antes de tocar em qualquer coisa.

## Atualizando um projeto

> **Nota** Se você instalou o kit **antes da v1.108.3**, atualize-o manualmente uma vez: rode `/kit-update --fetch` em uma sessão (ou `update-my-profile.cmd` na pasta do repositório) e abra uma nova sessão. Kits mais antigos nunca olham o GitHub, então não conseguem achar a versão nova sozinhos. A partir da v1.108.3, uma verificação em segundo plano no início da sessão (no máximo a cada 6 horas) baixa releases novas sozinha, e cada projeto acompanha na sessão seguinte. Para desligá-la, crie um arquivo vazio `~/.claude/kit-auto-update.off`.

O jeito fácil está descrito em [Solução de problemas](ch:troubleshooting): com o `~/.claude/kit-template/` no lugar, cada sessão atualiza os arquivos do kit do projeto que você abrir. Se preferir fazer à mão, esta é a regra.

**Seguro sobrescrever a qualquer momento:** `Claude/hooks/` (o console, o servidor dele e todos os hooks), `Claude/reference/`, `Claude/community/`, `Claude/SETUP-INSTRUCTIONS.md` e `.claude/settings.json` (compare antes se você editou um matcher de hook).

**Nunca copie por cima:** `Claude/docs/` (SPEC, STATUS, ROADMAP, BUGS: a história inteira do projeto), o seu `CLAUDE.md` e `Claude/logs/`. São dados do próprio projeto. A memória dos agentes por projeto fica totalmente fora da pasta e não é tocada em nenhum dos casos.

Depois de uma atualização, faça um recarregamento forçado da aba do console. A página antiga pode ainda estar no navegador.

### A atualização adiciona regras de proteção

Desde a v1.124.157, a atualização do kit também adiciona regras de proteção ao `.claude/settings.json` do projeto, em `permissions.deny`. Uma regra deny é algo que o Claude não tem permissão de fazer. A lista fica no arquivo do kit `Claude/config/protection-rules.json` do template, e hoje contém uma regra: `Edit(tests/acceptance/**)`, para que o Claude não possa editar os arquivos em `tests/acceptance/` (as verificações que dizem se o trabalho está concluído). Uma instalação nova recebe a mesma regra.

- Só regras deny são adicionadas. A atualização nunca adiciona uma regra allow ou ask e nunca remove nem reordena as suas.
- Antes, o arquivo anterior é salvo em `Claude/logs/kit-backup/`.
- A mensagem de início de sessão nomeia cada regra que foi adicionada.
- Se você remover uma regra, ela não é adicionada de novo. O projeto lembra disso em `Claude/config/kit-protection-state.json`; mantenha esse arquivo.

## Um projeto em um segundo computador

O registro do servidor MCP é guardado por computador, então um projeto configurado no computador A não mostra ferramentas MCP na primeira vez que você o abre no computador B. Isso não significa que ele precise de uma nova configuração. Faça a Fase 1 no computador B uma vez; os agentes registram o servidor sozinhos quando percebem que ele está faltando.

## Dois arquivos chamados settings.json

O seu computador tem duas pastas chamadas `.claude`, cada uma com o próprio `settings.json`, e eles nunca são mesclados à mão.

| | `~/.claude/settings.json` | `<project>/.claude/settings.json` |
|---|---|---|
| Onde | Na sua pasta de usuário, um por computador | Em cada projeto, um por projeto |
| Criado por | O próprio Claude Code | O kit, copiado de `project-template/` |
| Contém | As suas preferências pessoais (tema, canal de atualização) | O hook pós-playtest e as permissões daquele projeto |
| O que fazer | Não mexa nele | Copie-o junto com o resto do `project-template/` |

O Claude Code lê os dois e aplica o do projeto por cima do seu.
