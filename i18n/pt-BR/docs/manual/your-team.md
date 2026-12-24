<!-- i18n: lang=pt-BR source=docs/manual/your-team.md reviewed=no srcsha=68ea7e0f12a8 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/your-team.md">your-team.md</a>.</em></p>

# Sua equipe

Trinta e cinco agentes, cada um com um trabalho restrito, para que quem escreve nunca seja quem aprova.

Você não precisa se lembrar de todos. No trabalho do dia a dia você fala com o Claude, e ele chama o agente certo. Você também pode pedir um pelo nome.

## Como chamar um agente

- Em palavras simples: *use the coder agent to add the respawn checkpoint*.
- Pelo nome, o que garante a passagem: `@"coder (agent)" add the respawn checkpoint`.
- Ou apenas descreva a tarefa. O Claude pode escolher o agente pela descrição de cada um.

## O caminho de uma tarefa

Toda mudança segue os mesmos cinco estágios, mostrados ao vivo no console:

1. O **planner-docs** abre uma tarefa no roadmap com os critérios de aceitação.
2. O **intent-gate** verifica se a tarefa é concreta o bastante para ser construída sem adivinhar.
3. O **coder** escreve o código e o compila.
4. O **intent-reviewer** verifica, linha por linha, se o resultado corresponde aos critérios de aceitação.
5. O **compliance-reviewer** verifica as regras mecânicas do kit: logging, nomes, autoridade multiplayer e assim por diante. Só então o **planner-docs** marca a tarefa como Done.

> **Nota** O coder nunca fecha a própria tarefa. Dois revisores independentes precisam aprová-la primeiro.

## Os agentes e seus modelos

Custo importa. O kit coloca o modelo mais barato no trabalho que é principalmente verificação ou contabilidade, e o mais forte onde são necessários julgamento e código.

| Agente | Modelo | O que faz |
|---|---|---|
| project-bootstrap | Sonnet | Use uma vez, no início de um projeto: mapeia o código existente ou faz as perguntas para um novo. |
| planner-docs | Haiku | Dono do roadmap e do status. Abre e fecha tarefas. |
| intent-gate | Haiku | Verifica se a tarefa está clara antes de qualquer código ser escrito. |
| coder | Sonnet | Escreve e corrige código, em um ciclo de compilar e corrigir. |
| coder-prep | Sonnet | Ajudante interno: escreve uma área independente de código em paralelo. |
| intent-reviewer | Sonnet | Primeiro portão de revisão: faz o que a tarefa pediu? |
| compliance-reviewer | Haiku | Segundo portão de revisão: segue as regras do kit? |
| qa-regression | Sonnet | Encontra regressões e bugs não vistos depois de mudanças e playtests. |
| release-gate | Sonnet | Vai ou não vai antes de uma release, a partir dos documentos do próprio projeto. |
| codebase-auditor | Sonnet | Auditoria independente de todo o código, sob demanda. |
| skill-reflector | Haiku | Propõe lições para o seu gênero depois de um playtest real. |
| piece-orchestrator | Sonnet | Divide uma tarefa grande em pedaços pequenos e roda cada um em uma sessão nova e curta (`/pieces`); um pedaço que falha é dividido de novo (até 3 níveis), depois tentado em pelo menos outros 10 modelos grátis e então pulado: a execução nunca para por causa de uma falha. |
| learn-slicer | Sonnet | Interno: roda UMA fatia do aprendizado do mapa (um lote de código, um lote de documentos, os devices, o blueprint) com contexto novo; iniciado somente pelo `/learn-map`. |
| growth-manager | Sonnet | Tudo sobre fazer o mapa ser encontrado e jogado: títulos, miniaturas, trailers, planos de lançamento. |
| materials-expert | Sonnet | Audita e reutiliza materiais no projeto. |
| template-reader | Sonnet | Lê um template da Epic, somente leitura. |
| second-brain-librarian | Sonnet | Opcional: mantém um cofre compartilhado do Obsidian com mecânicas reutilizáveis. |
| second-brain-trainer | Sonnet | Opcional: uma varredura deliberada do projeto para encher esse cofre. |
| Explore | Haiku | Busca e leitura somente leitura: encontra arquivos, lê logs, lista o que há em uma pasta, resume documentos longos. Use-o no lugar de um agente de propósito geral (que roda no modelo da sessão e custa cerca de dez vezes mais pela mesma leitura). Ele nunca edita nem decide. |
| second-brain-scout | Haiku | Ajudante interno do trainer: analisa uma área, somente leitura. |

Haiku é o modelo mais leve e barato; Sonnet é o mais forte. Nenhum agente usa Opus.

> **Dica** Agentes que só verificam mantêm os relatórios curtos de propósito: o relatório cai na sua sessão principal, o lugar mais caro para gastar palavras.

## Os cinco subagentes MCP

Cinco dos trinta e cinco são subagentes (os três marcados como "Laboratório de exploração" não são instalados no seu perfil) que fazem o trabalho prático pelo MCP do UEFN. Você não os chama: o `coder` os chama, uma tarefa restrita cada (cerca de 15 chamadas MCP, uma resposta de no máximo 10 linhas), e monta o resultado. Só um deles escreve por vez, porque o editor é uma única instância compartilhada.

| Subagente | Modelo | Trabalho |
|---|---|---|
| mcp-build | Haiku | Laboratório de exploração: escritas de Verse, `BuildAll`, lotes de scripting, em um projeto de laboratório descartável. Não é usado para construir o seu jogo. |
| mcp-session | Sonnet | Teste rápido de play-in-editor e o veredito dos logs. |
| mcp-level | Sonnet | Laboratório de exploração: atores, devices, ligações de eventos, entidades, meshes, physics assets, em um projeto de laboratório descartável. Não é usado para construir o seu jogo. |
| mcp-ui-assets | Haiku | Widget Blueprints, assets e data tables. |
| mcp-material-vfx | Haiku | Laboratório de exploração: materiais, instâncias de material e Niagara, em um projeto de laboratório descartável. Não é usado para construir o seu jogo. |

## Os dez agentes de área

Para o seu próprio jogo, mais dez agentes são donos cada um de uma área das ferramentas do UEFN. A sessão principal (ou o Cod como coordenador) entrega um passo ao agente certo; cada um relê o que mudou e responde em dez linhas. O guard do kit recusa uma ferramenta que pertence a outro agente e diz quem é o dono, então dois agentes nunca brigam pelo editor. As leituras do núcleo do editor são abertas a todos.

| Agente | Modelo | É dono de |
|---|---|---|
| scene-scout | Haiku | Leituras da cena e dos assets; captura da cena. Nunca muda nada. |
| env-builder | Sonnet | Atores, componentes, pastas, data layers, câmera, PCG, geometria, physics assets. |
| asset-builder | Sonnet | Materiais, texturas, data tables, coleções, meshes, importações. |
| device-builder | Sonnet | Colocar devices, propriedades, ligações de eventos, gameplay tags. |
| entity-builder | Sonnet | Entidades, componentes e prefabs do Scene Graph. |
| verse-dev | Sonnet | Build de Verse, push, sessões, logs. |
| ui-builder | Sonnet | Widgets, view models, animações de widget. |
| fx-audio | Sonnet | Niagara e MetaSound. |
| perf-profiler | Sonnet | Medições com o Spatial Profiler e o Insights. |
| cinematics | Sonnet | Sequências, tracks e keys do Sequencer. |

## O que os relatórios dizem

Os agentes de auditoria (`qa-regression`, `release-gate`, `codebase-auditor`) terminam todo relatório com duas linhas: o que **verificaram** e o que **não** verificaram. Uma aprovação nunca se cala sobre o que não verificou.

## Substituindo um agente em um projeto

Crie um agente com o mesmo nome na pasta `.claude/agents/` daquele projeto. Ele vence ali e só ali.

## Gastando menos tokens

A sessão que escreve fica em um único modelo (Sonnet 5.5 com esforço médio basta para programação de escopo bem definido) e continua sendo a única que escreve no editor. A economia vem de quem faz a leitura, não de um modelo maior.

- **A leitura vai para o `Explore` (Haiku).** Achar arquivos, ler logs, listar uma pasta ou o level, resumir documentos longos: peça o `Explore`, não um agente de propósito geral. Ler com Haiku custa cerca de um décimo de ler com Sonnet. O `coder`, os revisores e o auditor mantêm os próprios modelos.
- **Não defina `CLAUDE_CODE_SUBAGENT_MODEL`.** Dependendo da versão do Claude Code, isso pode forçar todos os agentes, inclusive o coder, para o modelo pequeno sem aviso.
- **O aprendizado roda em fatias** (`/learn-map`): um `learn-slicer` novo por fatia. O antigo agente único, retomado várias vezes, relia de 136k a 425k tokens a cada retomada e era o maior custo individual no projeto medido.
- **Mantenha a primeira mensagem de uma tarefa curta e exata**, com nomes de arquivos, para que nenhum agente precise varrer o projeto.

### Medindo durante um trabalho real

Antes de mudar qualquer outra coisa, tire medidas em trabalho real (uma game jam é uma boa). Para cada tarefa concluída, adicione uma linha em `Claude/logs/token-notes.md`: data, ID da tarefa, modelo e esforço da sessão, quais subagentes rodaram (tipo e modelo) e os números do `/usage` (e do `/context` no início da sessão). Compare somente tarefas do mesmo tamanho.

O que testar depois, uma mudança por vez, contra essas linhas:
1. Tarefas com verificação automática (`/verse-check`, os testes, a checklist Fab): rode com esforço baixo e repita com esforço alto somente se a verificação falhar.
2. `learn-slicer` no Haiku em vez do Sonnet: mantenha somente se as propostas que ele enfileira continuarem tão boas.
3. `CLAUDE_CODE_SUBAGENT_EFFORT` (Claude Code 2.1.316 ou posterior) para subagentes, primeiro em um projeto de laboratório.
4. Mover as partes situacionais dos dois arquivos `CLAUDE.md` para referências lidas sob demanda, depois que o `/context` mostrar o tamanho real da parte fixa.
Um coordenador que inicia agentes escritores só é adotado se custar o mesmo ou menos por tarefa concluída que o escritor único, com a mesma verificação final.
