<!-- i18n: lang=pt-BR source=docs/manual/skill-catalog.md reviewed=no srcsha=9ed598475138 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/skill-catalog.md">skill-catalog.md</a>.</em></p>

# Catálogo de skills

Skills são pequenas pastas de conhecimento que o Claude lê somente quando a tarefa precisa. Cada uma tem uma descrição curta (para o Claude saber quando é relevante sem carregá-la), um corpo denso e uma pasta `references/` para detalhes carregados sob demanda. Isso mantém as suas sessões baratas. Sobre as skills que aprendem com os seus próprios mapas, leia [Skills e lições](ch:skills-and-lessons).

## Construindo o mapa

| Skill | O que ela dá a você |
|---|---|
| `verse-patterns` | Idiomas reutilizáveis de Verse: máquinas de estado, autoridade multiplayer, logging e timers centrais, pools de itens, progressão de rodadas. O coder lê o arquivo correspondente antes de escrever um padrão comum do zero. |
| `uefn-device-gotchas` | Particularidades de tipos de device: tamanho e orientação do DemoDisplay, temporização do Elimination Manager e do Item Granter, posicionamento do Storm Controller e do Player Spawner. |
| `uefn-lessons` | Erros de Verse, UEFN e MCP vistos em todos os seus projetos. Leia antes de escrever ou depurar Verse; é ampliada quando algo não óbvio é encontrado. |
| `mcp-tool-contracts` | Uma única tabela de "o que quero fazer pelo servidor MCP" e "a ferramenta exata que funciona para isso". O coder, o QA e o bootstrap a usam em vez de cada um descrever a verificação com as próprias palavras. |
| `performance-uefn-checklist` | A checklist curta que o bootstrap roda na revisão estática e o QA usa quando observa a taxa de quadros. |
| `brand-collections-uefn` | Reconhece em qual coleção oficial do Fortnite (TMNT, LEGO, Fall Guys e outras) um projeto foi construído e como registrar marcadores para uma nova. |
| `game-ui-designer` | Um guia de estilo para telas no jogo, como lojas, missões ou teleportadores. Ainda é um rascunho que cresce conforme você adiciona exemplos de referência. |
| `ui-motion-decisions` | Decide se um momento de UI no jogo deve ser animado e então fixa a finalidade, a frequência, as propriedades, a curva e a duração antes de qualquer movimento ser construído. |
| `motion-review` | Revisa o movimento de UI existente e retorna achados ordenados, consertos concretos e um veredito BLOCK, APPROVE WITH CHANGES ou APPROVE. |
| `motion-performance` | Diagnostica movimento de UI travado no UEFN, nomeando a causa, o menor conserto e a medição que o comprova no hardware alvo. |
| `motion-audit-plan` | Audita o movimento de UI em um projeto UEFN e escreve planos de correção priorizados e independentes sem tocar nos arquivos-fonte. |
| `ui-stress-test` | Alimenta uma tela do UEFN com dados realistas de pior caso, expõe uma chave demo/pior só para desenvolvimento e relata o que quebra antes de consertar. |
| `motion-vocabulary` | Transforma uma descrição vaga de um efeito de movimento no termo preciso, alternativas próximas e a provável superfície de implementação no UEFN. |
| `verse-ui-kit` | Como construir e ligar telas com o Verse UI Kit gratuito da Epic: foco, gamepad, Back, eventos de clique compartilhados e o que fazer quando a Epic atualiza o guia. Ainda é um rascunho. |
| `console-ui` | Como construir ou mudar qualquer página do console a partir das cores e peças compartilhadas do kit, para que toda página tenha a mesma cara e o mesmo pulso. O `Claude/hooks/ui_lint.py` verifica isso. |
| `dream-illustration` | O estilo de desenho à mão do README, do manifesto e da filosofia, com o script que os desenha, para que figuras novas combinem com as antigas. |
| `project-scoring` | Como a página Score do console mede o projeto contra o plano: o que cada critério conta, como as tarefas se ligam aos critérios e como um critério novo é proposto e aprovado. |
| `fab-product` | Prepara um produto Fab: verifica o pacote contra as regras da Epic, cria os textos de Documentation e FabListing a partir do código e escreve um zip limpo. |
| `economy-sim` | Planeja uma economia de tycoon ou arena com números: quanto cada marco demora, qual gerador nunca vale a pena comprar. Aritmética pura, sem precisar do editor. |
| `genre` | As suas skills de gênero, preenchidas a partir dos seus mapas reais. Veja [Skills e lições](ch:skills-and-lessons). |
| `uefn-disciplines` | Um índice: você nomeia um conceito (feedback, layout, câmera, inimigos, ondas, loja, quests) ou um gênero e ele diz qual skill ou receita ler. |
| `game-feel-uefn` | Feedback em camadas com som, efeitos e texto na tela, em proporção à importância de cada evento. |
| `uefn-pcg` | Espalhar objetos, árvores e pedras em uma área com um grafo PCG criado pelo MCP: a ordem, a armadilha de posicionamento, o que perguntar ao dono. |
| `uefn-profiling` | Medir o desempenho pelo MCP: métricas e pontos críticos do Spatial Profiler, traces do Insights e snapshots de memória, e o que relatar. |
| `uefn-asset-budget` | O gate para um objeto gerado ou importado: faixa de triângulos, um material, colisão simples, tamanho de textura, escala em centímetros, um teste no editor e um registro. |
| `uefn-quests` | Quests personalizadas com a Verse Progression API que o UEFN 43.00 permite publicar: peças, fluxo, erros de compilação e correções, um exemplo mínimo. |
| `uefn-version-upgrade` | A rotina para cada release nova do UEFN (cerca de a cada 15 dias): comparar a API Verse e as ferramentas, atualizar os poucos pontos do kit que guardam fatos de versão e verificar um projeto antes de publicar. Notas por release, a 43.00 primeiro. |
| `uefn-epic-skills` | Quando ler as skills de editor da própria Epic servidas pelo MCP (PCG, Sequencer, MetaSound, iluminação, mídia gerada) e qual skill vence quando a da Epic e a do kit se aplicam. |
| `level-design-uefn` | Blockout primeiro, tamanhos medidos com o personagem real, um ritmo de tensão e descanso, portões que ensinam antes de testar, sem becos sem saída. |
| `camera-audio-uefn` | Quando mudar a câmera e como devolvê-la, e uma mixagem de áudio que continua legível. |
| `game-ai-uefn` | Papéis, quantidades e pressão para inimigos e criaturas, e como manter o mapa rápido. |

## Mantendo o uso de tokens baixo

| Skill | O que ela dá a você |
|---|---|
| `token-aware-coding` | Hábitos para qualquer agente: busca direcionada em vez de ler um arquivo inteiro, menções precisas de arquivos, não reler o que já está no contexto. |
| `docs-librarian` | Regra de uma passada para mudanças de docs: classificar o que mudou, atualizar todo arquivo afetado (console, manual, CHANGELOG, textos de release), reconstruir e conferir uma vez e relatar em cinco linhas. |
| `second-brain-query` | Regras para perguntar ao segundo cérebro de forma estreita, para a resposta ficar curta, e as verificações gratuitas dele (`status`, `done`, `quotes`, `links`, `hot`) que não custam tokens. |
| `discover-retention` | Os fatos sobre os sinais que o Discover usa (bounce rate, QPTR e outros) mais um log das ideias de retenção tentadas e o que aconteceu. |

## Fazendo o mapa crescer

Estas oito skills tratam do que acontece quando o mapa já existe: ser encontrado, clicado, jogado por mais tempo e visitado de novo. Você não precisa saber os nomes delas. Fale com o **growth-manager** em palavras simples (*me ajude a planejar o lançamento*, *por que meu CTR está baixo*, *faça uma miniatura para este mapa*) e ele escolhe uma skill ou encadeia várias em uma ordem sensata. Você também pode nomear uma skill: *use the fortnite-thumbnail-pro skill for this*.

| Skill | Quando é usada |
|---|---|
| `fortnite-analytics-coach` | Você cola números do Creator Portal (CTR, tempo de jogo, retenção do dia 1 e do dia 7, CCU) ou pede uma leitura de desempenho. Ela retorna um plano priorizado. |
| `fortnite-competitor-analyzer` | Você pergunta o que funciona no seu gênero. Ela estuda os principais mapas em rastreadores públicos e encontra onde você pode se destacar. |
| `fortnite-marketing-launch` | Você está prestes a lançar, ou quer impulsionar um mapa no ar. Um plano de pré-lançamento, lançamento e pós-lançamento com um calendário de conteúdo. |
| `fortnite-retention-gamedesign` | Os jogadores saem cedo demais. Consertos de design para onboarding, ciclo principal, progressão e ritmo. |
| `fortnite-social-trailer` | Roteiros de trailer, ganchos para vídeos curtos e legendas construídos em torno de um primeiro segundo forte. |
| `fortnite-thumbnail-pro` | Conceitos de miniatura e prompts de geração que respeitam as regras da Epic (1920x1080, sem clickbait). |
| `fortnite-title-description` | O pacote de publicação inteiro: título, descrição, gênero, quatro tags e três linhas de como jogar, com contagem de caracteres verificada, mais um texto para o blog da comunidade. |
| `fortnite-update-writer` | Notas de atualização, versões curtas para Discord e anúncios que fazem os jogadores quererem voltar. |
| `fortnite-growth-lessons` | O registro compartilhado do que realmente funcionou ou fracassou no trabalho de crescimento. Lido antes das oito acima e ampliado quando um resultado real é conhecido. |

> **Nota** O `growth-manager` não toca em Verse nem em devices e nunca escreve em `STATUS.md`, `ROADMAP.md` ou `BUGS.md`.

## Skills do UEFN MCP

Quatorze skills criadas a partir das 388 ferramentas do MCP da Epic, testadas em um projeto de laboratório. Os detalhes por área, as receitas (cada uma com um status `verified` ou `unverified`) e o relatório de cobertura vivem nas referências de `mcp-tool-contracts`.

| Skill | O que ela dá a você |
|---|---|
| `uefn-mcp-lab-guard` | Como um agente experimenta ferramentas MCP com segurança no projeto de laboratório: a forma de caminho GUID, o que a proteção recusa e por quê, nunca contornar uma recusa. |
| `uefn-validation-failure-diagnosis` | O que fazer quando `StartSession` falha com `Validation failed` (por exemplo, um ator TargetPoint perdido) e como ler o log de validação. |
| `uefn-create-use-remove-one-script` | Criar, usar e remover um objeto de teste em UMA chamada de script, para que uma falha nunca deixe sujeira no level. |
| `uefn-mcp-heavy-calls` | Limites de custo para leituras e escritas pesadas no MCP: quais chamadas são lentas ou grandes e como agrupá-las ou filtrá-las. As duas piores também são recusadas por um hook. |
| `uefn-ui-widgets` | Widget Blueprints pelo MCP: árvore de widgets, texto, campos Verse, ligações MVVM, animações. |
| `uefn-assets-data` | Criar, encontrar, copiar, mover e apagar assets e data tables pelo MCP. |
| `uefn-editor-logs` | Ler somente as linhas NOVAS do log do editor depois de uma ação; filtros de log e limites do log do cliente. |
| `uefn-level-devices` | Colocar e editar atores e devices, tags, pastas, ligações de eventos, entidades e propriedades de devices. |
| `uefn-editor-dispatch` | Uma única porta verificada para escritas no editor: conferir a ilha, nomear o recurso tocado, serializar conflitos, reler. |
| `uefn-plan-verify` | Pequenas folhas de tarefa com uma verificação Done.when escrita, depois Diagnose, Fix, Verify com evidência independente. |
| `uefn-private-publish` | Enviar uma build privada da ilha, guardar o código de acesso e verificá-la em um cliente antes de chamá-la de publicável. |
| `uefn-safe-verification` | Verificar um build ou script em um estado descartável; reler o resultado e não deixar rastro no projeto do dono. |
| `uefn-agent-discipline` | Regras de eficiência e evidência: leituras em lote, buscar uma vez, ficar na sua faixa, usar primeiro as ferramentas mapeadas, comprovar o resultado. |
| `uefn-verse-build` | Ler, escrever, compilar e consertar Verse pelo MCP: o ciclo escrever, BuildAll, ler erros, corrigir. |
| `uefn-session-regression` | Teste rápido de play-in-editor: StartSession, prontidão do StartGame, veredito dos logs, StopGame, StopSession. |
| `uefn-scripting-batch` | Rodar cinco ou mais chamadas MCP em um script no servidor, e as armadilhas (sem rollback, proteção cega dentro de scripts). |
| `uefn-materials` | Materiais e instâncias de material: criar, parâmetros, pai, flags de uso. |
| `uefn-vfx-niagara` | Sistemas e emissores Niagara: criar, adicionar e definir módulos, ler e restaurar. |
| `uefn-physics-mesh` | Static e skeletal meshes, physics assets e texturas pelo MCP, com as ferramentas sabidamente recusadas ou propensas a travar. |
| `scenegraph` | Entidades, componentes e Entity Prefabs do Scene Graph a partir de Verse: spawn, consulta, concessões de inventário, câmeras e releitura sob autoridade do servidor. |
| `virtualpointer` | Entrada de ponteiro multiplataforma: TouchMapping, PointerSelect/PointerZoom, gestos de toque e deslize, desprojeção de tela e world traces. |
| `localization` | Localização de projeto, exportação PO, tradução automática e manual revisada, assets L10N e textos localizáveis de Verse ou UMG. |
| `animation` | Importar, fazer retarget, bake e tocar animação esquelética: Mixamo/FBX, IK Rig, AnimSequence, device Animated Mesh e controlador de animação do jogador. |
| `playtester` | Playtests curtos observados com roteiros de passos, evidência por passo e testadores simultâneos para julgar o que os jogadores de fato veem e fazem. |
| `asset-authoring` | Rota integrada de criação 3D: modelar, esculpir, UV, PBR, rig e QA de um asset, depois conferi-lo contra o orçamento do UEFN e exportar. |
| `blender` | Blender via MCP: inspecionar a cena, rodar edições bpy, limpar UVs, materiais e colisão, exportar com eixos e escala explícitos para o UEFN. |
| `asset-optimization` | Gate de orçamento antes da importação: triângulos, um material, colisão simples, tamanho de textura, escala em centímetros, LODs e um veredito no editor. |
| `unreal-export` | Exportação do Blender para o UEFN: nomes de colisão UCX, transformações aplicadas, sockets e ossos estáveis, LODs, slots de material e verificações pós-importação. |
| `islandsettings` | Configuração do núcleo da sessão: MaxPlayers, classe inicial, times e regras de spawn, com um Player Spawn Pad por vaga e uma verificação de lobby cheio. |
| `metahuman` | Pipeline de MetaHuman para o UEFN: Creator, Mesh to MetaHuman, UEFN Export, ligação do NPC Spawner, animação de rosto/corpo e orçamento de groom. |
| `tester` | Testes repetíveis de UEFN: simulação do grafo de devices, asserts de harness em Verse e sondas de sessão com limpeza e vereditos registrados. |
| `game-design-review` | Triagem de design entre disciplinas: transforma um retorno sem graça, lento ou injusto em três consertos priorizados com skills donas e evidência. |
| `balance-check` | Encontra opções fortes demais, progressões quebradas e estratégias dominantes e retorna consertos de um só ajuste com verificações repetíveis. |
| `art-bible` | Contrato visual de uma página para uma ilha: leitura do jogo, linguagem de formas, paleta, superfícies, tom de UI e critérios de aceitação. |
| `asset-audit` | Inventário de assets do projeto inteiro: desvios de nomes, duplicatas, órfãos, referências faltando e um plano de limpeza ordenado e revisável. |
| `content-audit` | Tabela de lacunas entre design e ilha: recursos prometidos contra entregues, parciais, placeholders ou não documentados, ordenados por impacto no jogador. |
| `playtest-report` | Evidência estruturada de playtest: resultado por passo, severidade, sistema, um conserto e um passo de prova para a próxima rodada. |
| `soak-test` | Protocolo de sessão longa no UEFN para vazamentos, queda de FPS, bugs de spawn repetido, quem entra atrasado e cansaço do ciclo. |
| `security-audit` | Revisão de caminhos de abuso para recompensas, inventários e estado oculto: confiança no cliente, disparos repetidos, autoridade e consertos de validação. |
| `vertical-slice` | A menor ilha completa e jogável: um ciclo, uma área, um encontro, uma recompensa e um veredito claro de seguir/consertar/parar. |
| `review-all-gdds` | Matriz de conflitos entre documentos: regras opostas, estratégias dominantes, lacunas de dependência e desvio dos pilares com decisões do dono. |
| `prototype` | O teste descartável mais barato de uma hipótese de design, com um sinal escrito antes e um veredito PROCEED / PIVOT / KILL. |
| `uefn-editor-automation` | Mapa seguro da automação de editor em Python instalada: edições em massa, saúde do level, arenas, ponte Verse e particularidades, com o MCP oficial primeiro. |

## Revisão de design, testes, arte e movimento

| Skill | O que ela dá a você |
|---|---|
| `art-bible` | Define as regras visuais de uma ilha UEFN ou Fortnite antes da produção de assets: silhueta, paleta, linguagem de formas, tratamento de superfícies, tom de UI e critérios de aceitação. |
| `asset-audit` | Audita o inventário de assets de um projeto UEFN em busca de desvios de nomes, conteúdo duplicado ou órfão, referências faltando, pastas erradas e dependências quebradas. |
| `asset-authoring` | Cria e entrega assets 3D com um motor de criação integrado baseado em Blender: hard-surface, escultura, retopologia, UV, PBR, rig, animação, QA e exportação para UEFN, UE, Unity, Godot, Roblox ou impressão. |
| `asset-optimization` | Confere um objeto ou material contra o orçamento do UEFN antes da importação: faixa de triângulos, um material, colisão simples, tamanho de textura, escala em centímetros, LOD e um teste no editor. |
| `balance-check` | Encontra falhas de equilíbrio em um jogo UEFN ou Fortnite — opções fortes demais ou inúteis, progressões quebradas, estratégias dominantes e recompensas injustas — e retorna uma lista curta e ordenada de consertos com uma verificação repetível. |
| `blender` | Comanda o Blender pelo MCP para trabalho com assets do UEFN: inspecionar a cena, rodar operações bpy, importar e exportar FBX ou glTF, definir materiais, UVs e colisão, e encaminhar as muitas sub-skills artísticas que dependem de uma cena limpa no Blender. |
| `content-audit` | Compara o que um documento de design de jogo promete com o que um projeto UEFN de fato contém, encontrando modos, levels, personagens, itens ou mecânicas anunciados que faltam ou estão só parcialmente construídos. |
| `game-design-review` | Faz uma revisão entre disciplinas de uma ideia de jogo, protótipo ou documento de design de UEFN ou Fortnite e transforma um retorno vago como sem graça, lento ou injusto em uma lista curta e priorizada de consertos. |
| `islandsettings` | Define o núcleo da sessão da ilha UEFN: MaxPlayers, classe inicial, times e regras de spawn, com o par obrigatório de um Player Spawn Pad por vaga de jogador. |
| `localization` | Localiza ilhas UEFN: configurações de projeto, arquivos PO do Export Localization, tradução automática e manual, pastas de assets L10N e texto Verse ou UMG que pode de fato ser traduzido. |
| `metahuman` | Cria e monta personagens MetaHuman para o UEFN: MetaHuman Creator, Mesh to MetaHuman, UEFN Export, ligação do NPC Spawner, animação de rosto e corpo e desempenho de groom. |
| `motion-audit-plan` | Audita todo o movimento de UI em um projeto UEFN e escreve planos de correção priorizados e independentes sem mudar os arquivos-fonte. |
| `motion-performance` | Diagnostica movimento de UI travado ou que derruba quadros no UEFN e retorna a causa nomeada, um conserto limitado e a medição que o comprova. |
| `motion-review` | Revisa o movimento de UI existente em projetos UEFN e retorna achados ordenados, consertos concretos e um veredito claro. |
| `motion-vocabulary` | Transforma uma descrição vaga de um efeito de movimento no termo preciso e em alternativas próximas e o mapeia para uma superfície de implementação no UEFN. |
| `playtest-report` | Transforma notas, gravações ou observações brutas de playtest em um relatório estruturado de UEFN com evidência por passo, severidade, princípio afetado, conserto concreto e um passo de prova para a próxima rodada. |
| `playtester` | Faz playtests reais e observáveis com um ou mais testadores: um roteiro curto de passos, cerca de uma ação por segundo e reações registradas em builds de Fortnite, UEFN, UE ou Godot. |
| `prototype` | Testa uma ideia de jogo com a build descartável mais barata que responda a uma pergunta de design e retorna um veredito explícito PROCEED, PIVOT ou KILL. |
| `review-all-gdds` | Cruza vários documentos de design de UEFN em busca de contradições, regras conflitantes, estratégias dominantes, lacunas de dependência e desvio dos pilares centrais da ilha. |
| `scenegraph` | Cria e liga entidades, componentes e Entity Prefabs do Scene Graph do UEFN a partir de Verse, com releitura e verificações de autoridade. |
| `security-audit` | Revisa uma ilha UEFN em busca de trapaças, confiança no lado do cliente, caminhos de exploit, manipulação de saves ou pontuação e vazamentos de informação entre jogadores, com consertos de autoridade no servidor. |
| `soak-test` | Roda uma sessão mais longa de UEFN para achar falhas que um teste rápido não vê: crescimento de memória, queda de FPS, bugs de spawn repetido, cansaço no ciclo e casos-limite de fim de sessão. |
| `tester` | Roda a suíte de testes de UEFN: simulação do grafo de devices, asserts de harness em Verse e sondas de sessão que verificam devices e lógica sem um playtest manual. |
| `uefn-editor-automation` | Mapeia um pacote de automação Python instalado para UEFN para tarefas seguras de criação de jogos — saúde do level, arenas procedurais, organização de assets, uma ponte Verse e particularidades documentadas do editor — mantendo o MCP oficial da Epic em primeiro lugar. |
| `ui-motion-decisions` | Decide se um momento de UI no jogo deve ser animado e então fixa a finalidade, frequência, propriedades, curva e duração para telas do UEFN. |
| `ui-stress-test` | Faz teste de estresse em telas de interface do UEFN com dados realistas de pior caso e relata cada quebra antes de consertar qualquer coisa. |
| `unreal-export` | Exporta assets do Blender para Unreal e UEFN com os detalhes de compatibilidade que importam: nomes de colisão UCX, LODs, sockets, skeletal meshes, slots de material e uma verificação pós-importação. |
| `vertical-slice` | Constrói a menor fatia completa e jogável de uma ilha UEFN — ciclo principal, uma área, um encontro, UI mínima e uma recompensa — para a equipe julgar o jogo de verdade antes de expandir o conteúdo. |
| `virtualpointer` | Adiciona entrada de ponteiro multiplataforma ao UEFN com o Verse Enhanced Input: TouchMapping, PointerSelect, PointerZoom, gestos de deslize e toque, desprojeção de tela e world traces. |

## Onde elas ficam

As skills de nível de usuário são instaladas em `~/.claude/skills/<name>/`. O kit não apaga skills que você mesmo adicionou. Um projeto pode substituir qualquer agente colocando um agente com o mesmo nome na própria pasta `.claude/agents/`; a versão do projeto vence, somente ali.
