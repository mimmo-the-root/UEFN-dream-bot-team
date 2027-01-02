<!-- i18n: lang=pt-BR source=docs/manual/mcp-engine.md reviewed=no srcsha=59ec5c500414 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/mcp-engine.md">mcp-engine.md</a>.</em></p>

# O motor MCP

O servidor MCP do UEFN é como os agentes leem e mudam o que está dentro do UEFN: devices no level, widgets, arquivos Verse, assets, até uma sessão em execução. É o motor por baixo de quase tudo o que o kit faz, e cresce depressa.

## Por que o kit o mapeia

A Epic adiciona ferramentas ao MCP mais rápido do que as anuncia. Uma ferramenta que ninguém conhece é uma ferramenta que ninguém usa. No primeiro mapa completo, feito no UEFN 42.40, o servidor oferecia **28 toolsets e 388 ferramentas**, enquanto os contratos de ferramentas do próprio kit documentavam **6**. Isso é menos de 2%.

Então o kit faz duas coisas: tira um mapa completo do MCP e, dali em diante, diz a você o que mudou.

## O que há nele hoje

Estas famílias foram vistas no primeiro mapa. O uso somente leitura sempre está liberado; qualquer coisa que escreva, salve, compile ou inicie uma sessão pergunta a você antes.

| Família | O que consegue fazer |
|---|---|
| Devices | Ler e definir propriedades, ligações e eventos de devices; colocar devices. |
| Widgets (UMG, campos Verse, ligações de view, animações) | Ler árvores e campos de widgets, criar e editar widget blueprints. |
| Verse | Listar e escrever arquivos Verse, compilar o projeto. |
| Sessions | Iniciar uma sessão, enviar mudanças, ler logs do cliente. |
| Scene graph | Entidades e seus componentes. |
| Editor | Capturar o viewport, ler logs, rodar lotes de chamadas. |
| Assets | Materiais, Niagara, física, data e curve tables, texturas, meshes. |

A maior parte disto **ainda não é usada pelo kit**. Ler árvores de widgets funcionou no primeiro teste; a escrita está exposta, mas ainda por testar. Iniciar uma sessão, ler logs do cliente e capturar o viewport parecem o caminho para playtests e capturas de tela automáticos, mas isso é um palpite pelos nomes das ferramentas, não algo comprovado.

## O kit o mapeia sozinho

Você não faz nada. A cada início de sessão, o kit verifica, em uma fração de segundo, se o MCP do UEFN está respondendo. Se estiver, e o último mapa completo tiver mais de seis horas, ele mapeia o MCP inteiro em segundo plano e testa as ferramentas seguras. Entre mapas completos, faz uma olhada mais barata (só a lista de ferramentas, no máximo a cada dez minutos) e compara uma impressão digital do catálogo inteiro com a salva: se a Epic mudou algo sem release nem número de versão, o mapa completo roda na hora. Não custa tokens de IA e nunca atrasa a sessão. Se o UEFN estiver fechado, fica em silêncio e tenta de novo na próxima vez.

**O que a página Knowledge mostra (Editor tools).** Uma caixa Autodiscovery conta o que foi encontrado desde o primeiro mapa: recém-descobertas (7 e 30 dias), reescritas e as ferramentas novas mais recentes com o dia em que foram vistas pela primeira vez. Uma ferramenta que só mudou de nome não é nova: é associada à antiga (mesma descrição, mesmos argumentos, ou a tabela de nomes 43.00 entregue) e mantém o dia em que foi vista pela primeira vez.

**Ferramentas renomeadas continuam válidas?** Uma ferramenta renomeada com a mesma descrição e os mesmos argumentos é a mesma ferramenta: as receitas continuam válidas. Uma atualização não pede para testar tudo de novo. Só uma receita que envia um argumento que não existe mais, ou cuja ferramenta sumiu, aparece como **does not work**. As novas começam como **not tried yet** e as de escrita nunca são chamadas em massa.

O kit salva:

- o **mapa**, um catálogo legível agrupado por toolset, com um palpite de leitura ou escrita para cada ferramenta, se foi testada e uma marca nas que o kit já usa;
- as **novidades**: as ferramentas adicionadas, removidas ou mudadas desde o último mapa, com uma linha sobre o que cada ferramenta nova faz;
- o **histórico**: o mapa anterior e uma linha em um log de mudanças para cada mudança, com a data e a versão do UEFN.

Isso funciona sozinho, haja ou não uma nova release do kit publicada: ele lê o seu UEFN, não o repositório do kit.

O MCP pertence ao UEFN, não a um projeto, então há **um mapa para todos os seus projetos**. Ele fica em `.claude\skills\mcp-tool-contracts\references\map\` na sua pasta de usuário. As descrições nele são textos da Epic, então essa pasta fica no seu computador e nunca é publicada nem copiada para um projeto.

## Os testes

O kit também testa o MCP, com segurança. Ele só chama ferramentas que são somente leitura (o servidor diz isso, ou o nome começa com get, list, find, describe, query, search, count, is ou has) e que não precisam de argumentos. Ferramentas de escrita nunca são chamadas. Cada resultado é registrado, e uma ferramenta que funcionou da última vez e falha agora é relatada como **parou de funcionar**: é assim que você percebe uma atualização do UEFN que quebrou algo antes que ela quebre a sua sessão.

Você pode ver os números na página **Knowledge** do console, na seção UEFN MCP: quantas ferramentas têm uma receita do total, e quantas dessas estão comprovadas (recalculado a cada mapa, então você vê crescer conforme receitas são adicionadas), o que os testes encontraram e as últimas novidades.

## Como os agentes o usam

O coder, o agente de QA e o agente de bootstrap recebem a instrução: antes de fazer algo pelo UEFN, procure no mapa (`mcp_map.py --find` seguido de algumas palavras) e prefira uma ferramenta feita para isso a um contorno. Eles nunca adivinham o nome de uma ferramenta. Quando o mapa encontra novidades no início de uma sessão, o agente diz em duas linhas o que há de novo e o que isso poderia fazer pelos seus mapas, e apenas propõe.

## Percebendo o que mudou

O mapa se atualiza sozinho, então as novidades chegam na próxima vez que você abrir uma sessão depois de o UEFN ter ficado aberto. O `/mcp-snapshot` faz o mesmo na hora, se você não quiser esperar. O `/kit-doctor` adiciona uma nota quando ainda não há mapa, ou quando o UEFN não é aberto há um mês. É uma nota, nunca um problema.

## Receitas depois de um UEFN novo

Quando o UEFN muda uma ferramenta, as receitas que a usam ficam como estão até que uma chamada real diga o contrário. `python Claude/hooks/recipes_status.py --stale` continua listando as receitas cuja ferramenta mudou ou foi removida, a partir do histórico de mapas salvo, para quem quiser repeti-las com a proteção do laboratório.

## O que acontece com as novidades

1. O agente diz o que há de novo e para que poderia ser usado. Nada muda por causa disso sem o seu sim.
2. Quando uma ferramenta se prova útil, entra nos contratos de ferramentas do kit, para que todos os agentes usem a mesma e do mesmo jeito.
3. As ferramentas de que o kit depende estão listadas em `Claude/reference/mcp-known-tools.json`; é nisso que se baseia a contagem "kit uses".

> **Aviso** Ferramentas de escrita mudam o seu projeto. Salve somente os caminhos que você mudou: uma lista vazia salva todo asset não salvo do projeto, inclusive trabalho que você não queria salvar. Os agentes são avisados disso, e vale a pena você saber também.

> **Nota** Se o UEFN está fechado ou o MCP não está acessível, o mapa não é feito e nada é adivinhado. Um mapa antigo é melhor que um inventado.

## O laboratório de exploração

Para aprender o que uma ferramenta realmente faz, o kit tem um módulo de laboratório (`Claude/hooks/mcp_lab.py`). Um agente o usa para chamar qualquer ferramenta MCP; cada chamada é escrita em `Claude/logs/explore-ledger.jsonl`, e as regras de segurança vivem no código, não em um pedido.

- **Em um projeto real** o laboratório só escreve dentro de uma pasta `KitTest`, precisa de uma chave para ferramentas de level e de sessão de jogo, e nunca apaga.
- **Em um projeto de laboratório** (um projeto limpo que você pode jogar fora) você define `LAB_AGGRESSIVE=1` e `LAB_ROOT=/<project name>` e cria o arquivo `Claude/LAB-PROJECT.txt`. O laboratório só inicia se esse arquivo existir e o level aberto estiver de fato dentro daquele projeto. Então ele pode apagar, colocar devices, rodar sessões de jogo, editar Verse e rodar Python. Ele nunca fecha nem reinicia o editor e nunca toca um caminho de disco fora do projeto.

O que uma exploração encontra é escrito uma vez, por área, no kit (`mcp-tool-contracts/references/areas/`), para que ninguém repita o trabalho. A missão a dar ao explorador está em `mcp-tool-contracts/references/exploration-mission.md`.

## Chamadas que o kit recusa

Duas leituras são sabidamente enormes: `find_assets` sem filtro (cerca de 120 MB, a conexão com o editor fecha) e `GetLogEntries` com `maxEntries` 0 e sem padrão (cerca de 2,4 MB). Um hook (`mcp_heavy_guard.py`) as recusa antes que cheguem ao editor e diz o que passar no lugar: um `folder_path` mais um `name`, um `asset_type` ou `tags`, ou um `pattern`. Não custa nada e não pode ser convencido do contrário; o dono pode desligá-lo com `UEFN_KIT_GUARD=0`.

## Baterias longas

Em um projeto de laboratório, o kit pode testar todo o conjunto de ferramentas sem ninguém escrever um teste por ferramenta. O `Claude/hooks/mcp_cover.py` lê o schema de entrada e saída de cada ferramenta, percebe quais ferramentas produzem que tipo de objeto (uma ferramenta que retorna um widget blueprint pode criar o material de teste de que outra ferramenta precisa), monta esses materiais de teste e chama cada ferramenta, em várias passadas. Ferramentas destrutivas rodam por último, e ferramentas de listagem são limitadas a uma pasta de teste para não retornarem o engine inteiro. O resultado é `Claude/docs/mcp/COVERAGE.md`: quantas ferramentas responderam, quantas estão vivas mas ainda precisam de uma receita e que tipos de objeto ainda não conseguimos criar.

Mais três suítes repetem coisas para achar o que uma única chamada esconde: `soak` repete criar, editar, compilar, salvar e apagar muitas vezes e avisa se o editor fica mais lento; `session` roda o ciclo de sessão de jogo várias vezes com tempos e sempre para a sessão; `mapcheck` confirma que o mapa salvo ainda corresponde ao servidor.

O `Claude/hooks/mcp_queue.py` as roda uma depois da outra. Inicie-o em um segundo terminal e ele espera, sem gastar tokens, até a exploração terminar, depois roda as quatro suítes e escreve o `QUEUE-REPORT.md`.

## Quão segura é uma receita?

Cada ferramenta e cada receita está em um de três estados: **works**, **does not work** ou **not tried yet**. Uma receita funciona quando aquele tipo exato de chamada (mesma ferramenta, mesmos nomes de argumentos, mesmas chaves; texto e números não contam) teve sucesso durante trabalho real. Chamadas de exploração no laboratório ou das baterias longas não contam.

**Uma prova expira?** Não. Uma ferramenta ou receita está em um de três estados: **works**, **does not work** ou **not tried yet**. Uma atualização do UEFN ou do kit não muda o estado e não pede reteste. Uma chamada real posterior que falhe a passa para *does not work*; um sucesso real posterior a traz de volta. A build do UEFN de cada chamada continua sendo escrita no log de trabalho, apenas como dado.

Você não precisa fazer nada. Cada chamada dos seus agentes ao UEFN durante o trabalho real é anotada por um pequeno hook (`Claude/hooks/mcp_work_log.py`) em `Claude/logs/explore-ledger.jsonl`, só no seu computador. A prova também fica no seu perfil (`~/.claude/mcp-evidence.json`, apenas os nomes dos campos), então apagar um projeto não a perde. `python Claude/hooks/recipes_status.py --report` mostra como você está e não grava nada. A aba Knowledge mostra o mesmo no cartão de ferramentas UEFN MCP. Uma prova feita em um projeto também vale em todos os outros projetos do mesmo computador, desde que a versão do UEFN seja a mesma.

Para compartilhar o que você comprovou, abra a aba Knowledge (Contribute to the community vem ligado por padrão) e aperte **Contribute** ao lado de *UEFN MCP evidence* em *To share*. A caixa *Receitas novas para publicar*, em *Editor tools*, lista as receitas que o seu trabalho comprovou, com o estado e os botões **Keep private** / **Promote all**. Você vê o JSON exato e depois finaliza no GitHub com a sua própria conta; nada é enviado pelo kit. (Em um terminal, `recipes_status.py --export out.json` cria o mesmo arquivo.) O arquivo guarda apenas uma contagem por receita (quantas vezes funcionou, quantas falhou, o último erro curto). Não tem argumentos, caminhos nem nomes de projetos, então não pode revelar as suas ilhas. O mantenedor junta as contagens de muitas pessoas e, com `--apply --write`, marca as receitas como comprovadas na próxima release. A próxima bateria pula receitas já comprovadas, e uma receita que ela repete com os próprios argumentos e que funciona também fica comprovada.

Você também pode pular completamente as baterias longas: se gente suficiente compartilhar o que comprovou, as receitas ficam comprovadas release após release. As baterias só tornam isso mais rápido. Em cada release, só uma rodada de validação feita pelo wrapper protegido (`mcp_lab.py`) na build do UEFN que o kit mapeia naquele momento pode tornar uma receita comprovada para todos; uma chamada feita durante trabalho comum nunca faz isso.

## Como uma chamada é feita e o que acontece quando falha

**Os argumentos vêm do servidor.** Antes de uma chamada, o kit compara os nomes dos argumentos com o esquema publicado pelo servidor. Um nome ausente ou errado é respondido no seu computador com uma linha que diz como corrigir, então nada é enviado e nenhum erro longo volta.

**Uma chamada que falhou não é repetida do mesmo jeito.** Depois de uma recusa, a mesma chamada com os mesmos argumentos fica retida por 24 horas (o freio de repetição): mude os argumentos ou corrija a causa. Compilar nunca fica retido (o resultado depende dos seus arquivos, não dos argumentos), e tentar de novo uma chamada retida não reinicia as 24 horas.

**Uma coisa se resolve sozinha.** No laboratório, se uma leitura é recusada porque antes é preciso abrir algo (uma sequência, por exemplo), o wrapper abre, repete a leitura uma vez e guarda o passo. Escritas nunca são repetidas sozinhas.

**O que fica anotado.** Uma chamada do trabalho real que chega ao editor vai para um registro local como respondida ou rejeitada. O programa de laboratório anota também as que ele recusa e as sem resposta, com o motivo. Uma chamada barrada pela proteção antes de sair não é enviada: o motivo aparece na hora. `Claude/hooks/mcp_lessons.py` lista os erros que se repetem.

**Último teste real (UEFN 6.0.0, 28 de dezembro de 2026).** Na última passada pelas ferramentas ainda não comprovadas, 41 ficaram sem uma chamada bem-sucedida. As causas: um objeto que o UEFN não permite, um objeto que o editor não enxerga quando passado pelo nome, um risco conhecido de travamento, ou um passo que uma pessoa precisa fazer no editor.

| Toolset | Ferramentas sem chamada bem-sucedida |
|---|---|
| ControlRigSequencerEditorLibrary | 10 |
| SequencerAnimToolsEditorLibrary | 6 |
| MovieSceneSectionExtensions | 4 |
| MovieSceneSequenceExtensions | 3 |
| WidgetBlueprintEditorSubsystem | 3 |
| LevelSequenceEditorSubsystem | 3 |
| SessionToolset | 2 |
| PCGToolset | 2 |
| PCGEditorSubsystem | 2 |
| MetaSoundAuthoringToolset | 1 |
| MovieScenePropertyTrackExtensions | 1 |
| VerseFieldsToolset | 1 |
| ProfilerToolset | 1 |
| CanvasToolset | 1 |
| MVVMToolset | 1 |

## Quando o UEFN fecha ou trava

O `Claude/hooks/uefn_session.py` diz o que o UEFN está fazendo e, somente depois de um travamento, pode iniciá-lo de novo. Segue a ideia de uma ponte de editor de código aberto; o crédito da licença está nos avisos de terceiros do kit.

- `python Claude/hooks/uefn_session.py status` só olha, nunca muda nada. Lê o log do editor, os programas em execução e as duas portas, e responde uma de: não está rodando, iniciando, hub (a tela inicial), abrindo, projeto aberto, fechando, outro projeto aberto, falha ao abrir, janela de travamento.
- `python Claude/hooks/uefn_session.py recover` inicia o projeto de novo. Ele se recusa a menos que tudo isto seja verdade: nenhum editor está rodando, a última execução terminou em travamento, você o ligou (`auto-recover: yes` em `Claude/LAB-PROJECT.txt`, ou `UEFN_AUTO_RECOVER=1`; vem desligado por padrão), é o mesmo projeto e ele ainda não tentou duas vezes nos últimos 30 minutos. `--wait 180` espera até o projeto estar aberto de novo (cerca de um minuto na prática).
- Um fechamento normal não é um travamento. Um editor encerrado à força é um travamento. A janela de travamento do relator da Epic ao lado de um editor saudável também não é um travamento.
- **Um editor em execução nunca é fechado nem encerrado por um agente.** Se o UEFN parar na tela inicial, o agente avisa você e você abre o projeto. Para evitar isso, configure o UEFN para abrir o último projeto ao iniciar: `python Claude/hooks/uefn_session.py set-load-on-startup LastProject` (só com o UEFN fechado; ele guarda um backup).

## UEFN 43.00: 807 ferramentas, nomeadas uma a uma

Antes de o primeiro mapa existir (uma instalação nova), o cartão Editor tools diz isso: a lista de ferramentas que vem com o kit é a linha de base 43.00, e a lista do seu próprio UEFN é lida do gateway na primeira conexão.

Hoje o servidor do UEFN 6.0.0 oferece **109 toolsets e 1676 ferramentas** (668 de leitura, 905 de escrita e 103 de execução, segundo o accessMode do próprio servidor). Esta seção é a história do 43.00.

No 43.00 o servidor oferece **807 ferramentas em 24 toolsets**. Cada ferramenta tem o próprio nome para o Claude Code (`mcp__unreal-mcp__<Toolset>_<Tool>`) em vez de um `call_tool` genérico; os scripts são assíncronos (`async def run()` com `await execute_tool(...)`); os nomes de argumentos são camelCase e o filtro de `FindAssets` é aninhado. As proteções do kit, o console e as receitas leem o formato antigo e o novo, e uma tabela entregue (`mcp-names-43.json`) une os nomes antigos das ferramentas aos novos, para que uma receita ou uma prova não se perca quando uma ferramenta é só renomeada. O UEFN também contém outras ferramentas do Unreal Editor (MetaSound, Niagara, PCG, Sequencer, MetaHuman e mais): elas aparecem como toolsets do mesmo servidor e são cobertas como o resto.

**Uma atualização silenciosa é percebida.** O servidor 43.00 não informa versão nenhuma, então o kit compara uma impressão digital do catálogo inteiro e encontra renomeações (mesma descrição, ou o mesmo nome com outra caixa ou sublinhados), ferramentas novas com a data em que foram vistas pela primeira vez, ferramentas reescritas e removidas, mesmo entre duas releases do UEFN. Uma olhada barata na lista de ferramentas roda no máximo a cada dez minutos; o mapa completo e os testes, só quando a impressão digital mudou.

**Testo tudo de novo depois de uma renomeação?** Não. Uma ferramenta apenas renomeada, com a mesma descrição e os mesmos nomes de argumentos, mantém a prova. Uma receita aparece como **does not work** só quando um argumento que ela envia, ou a ferramenta, sumiu.

**Ferramentas que param o editor.** Uma ferramenta que fechou a conexão ou travou o editor vai para uma lista de evitar (`mcp-avoid.json`, mais uma lista que o mapa aprende no seu computador). A proteção a recusa, os testes seguros a pulam, e só você pode removê-la depois de testá-la em um projeto descartável. Ferramentas que esperam você agir no viewport (como o desenho de spline do PCG) também estão na lista. O `tests/test_guard_names.py` confere, offline contra o mapa salvo, que todo nome de ferramenta na lista de evitar, nas dicas de rejeição e nas receitas ainda existe; um nome que sumiu é apagado dos arquivos de proteção, ou listado com um motivo em `guard-names-allowlist.json`. O `kit_doctor` mostra o resultado em uma linha.

**Os argumentos obrigatórios vêm do servidor (1.124.86).** Antes de uma chamada, o kit verifica os argumentos que o próprio schema de entrada do servidor marca como obrigatórios, para os nomes de ferramentas atuais (UEFN 6.0.0: 1676 ferramentas, 1427 com argumentos obrigatórios; `python tools/build_required_args.py <schemas.json>` reconstrói a tabela). Um faltando é recusado com uma linha que diz o que adicionar. Uma ferramenta cujo schema o kit não conhece é deixada passar e anotada uma vez por dia em `Claude/logs/mcp-preflight-ledger.jsonl`. A lista de evitar também tem os nomes do 6.0.0: onde a ferramenta antiga não existe mais, as ferramentas 6.0.0 mais próximas ficam bloqueadas até você testá-las em um projeto descartável.

**Um agente por área.** Dez agentes são donos cada um de uma fatia do conjunto de ferramentas (leituras do editor, level e PCG, assets, devices, entidades do Scene Graph, Verse e sessões, UI, efeitos e áudio, profiling, Sequencer), para que dois deles não escrevam no editor ao mesmo tempo. `python Claude/hooks/mcp_owner.py Toolset/Tool` diz quem é o dono de uma ferramenta; uma ferramenta que a Epic adicionar amanhã pertence à sessão principal até uma regra nomear o dono.

**As skills da própria Epic.** O servidor lista cerca de trinta skills próprias. O kit não as copia: a `uefn-epic-skills` diz quando ler uma primeiro e o que o kit acrescenta (o que decidir e comprovar).

## Armadilhas conhecidas do UEFN 43.00

- Uma level sequence criada pelo MCP não é salva sozinha; um reinício do editor a perde. Salve-a ou reconstrua-a.
- Algumas ferramentas param o editor quando chamadas com argumentos inventados, e os argumentos de exemplo de um mapa são inventados. Chame uma ferramenta com argumentos reais, de uma leitura, ou em um material de teste feito para isso.
- As posições são mostradas em LUF, mas as ferramentas recebem XYZ do engine.
- O filtro de classes do projeto recusa algumas classes (um ator de static mesh simples, por exemplo); use um ator simples com um componente.
- Um preset ou builder que lê um asset fora do projeto é recusado pela proteção do laboratório: copie o asset para o laboratório primeiro.
- Recursos experimentais (o pipeline de vida e dano, os NPCs com modelo, `timer`, `playable`, Gaussian splat) geram uma ilha que não pode ser publicada.

## Armadilhas conhecidas do UEFN 42.20

Elas também estão escritas nas skills, para que os agentes as evitem.

- **Leitores de static mesh que travam o editor:** `get_lod_count`, `get_number_verts`, `get_num_triangles`, `get_num_sections` e `agg_geom.export_text()`. Não os chame.
- **Schema de entrada dinâmico:** `GetDynamicInputSchema` travou o editor uma vez em uma entrada que não era dinâmica. Use-o somente em uma entrada dinâmica verificada.
- **Componentes de UI:** `AddUIComponent` aceita só as classes que o projeto permite; qualquer outra classe responde "is not permitted in this project".
- **"Overwrite Existing Object":** criar um asset com um nome que já existe abre uma janela que espera um clique e bloqueia o MCP. Escolha um nome novo, ou verifique antes que ele não existe.
- **Ferramentas marcadas `[experimental]`:** pergunte ao dono antes de usá-las; o mapa as mostra como "ask the owner first".
- **Editor em segundo plano:** algumas chamadas esperam até a janela do UEFN estar na frente. Se uma chamada travar, diga isso em vez de repetir em ciclo.
- **Revision Control desconectado:** `StartSession` falha com "Validation failed" e o MCP pode travar. Reconecte-o primeiro.
- **Uma chamada que muda algo e expira:** ela pode ter funcionado. O agente lê o estado do editor antes de qualquer repetição, para não criar um segundo device, entidade, arquivo ou sessão.
- **`save_assets` sem lista de assets** salvaria todo asset não salvo do projeto. A proteção do kit recusa; o agente nomeia os assets que mudou.
- **Números de mesh sem o travamento:** leia a tag `Triangles` do registro de assets, `static_materials`, a bounding box ou as configurações de Nanite em vez dos leitores que travam.
- **Mais chamadas que travam o editor:** o comando de console `EDIT COPY` sem contexto de mundo, e abrir um editor de asset a partir do Python.
- **Chamadas que precisam de um painel:** uma chamada como `SelectAssets` pode expirar quando o painel de que precisa (o Content Browser) não está aberto ou não está pronto. Outras ferramentas culpam a opção 'Use Less CPU when in Background'; no nosso teste a chamada respondeu em 1,4 s com outro app por cima, então verifique o painel primeiro.
- **Rotações:** passe um rotator por nome (roll, pitch, yaw), nunca por posição; a ordem (roll, pitch, yaw) vira um ator para o lado errado.
- **O UEFN 42.40 faz duas perguntas novas** que bloqueiam o editor até você responder: um aviso de confiança quando um projeto abre e um aviso para ativar o Python Editor Scripting.

## Descoberta e a bateria de testes (R17)

O kit não apenas mapeia as ferramentas; ele as testa. O primeiro mapa completo do servidor ao vivo tinha **807 ferramentas em 24 toolsets**, e um segundo mapa depois encontrou as mesmas 807 ferramentas, então nada precisou de conserto naquele dia.

- **Bateria somente leitura.** Todas as 358 ferramentas somente leitura foram chamadas uma vez com argumentos vazios: 69 responderam, 253 pediram argumentos, 10 falharam sem uma sequência aberta ou uma sessão, 20 foram puladas de propósito e 6 não estavam na lista ao vivo. A verificação que roda as 30 chamadas padrão do kit deu o mesmo resultado antes e depois (21 de 30 passam).
- **Scripts economizam leitura.** O mesmo trabalho feito como 5 scripts em vez de 52 chamadas diretas retornou 9.658 caracteres em vez de 185.086 (-94.8%).
- **Receitas se consertam sozinhas.** Quando uma ferramenta muda um nome de argumento, a ferramenta de reparo mapeia a receita antiga para o nome novo, enfileira uma reverificação ao vivo e marca como não funcionando uma receita que não pode ser salva, para que nunca seja enviada de novo. Em receitas reais isso ainda não rodou: não medido.
- **Ainda não testado.** As 411 ferramentas de escrita (precisam de um level de rascunho e assets de teste) e as 253 ferramentas que precisam de argumentos reais. As 38 ferramentas perigosas continuam intocadas. A lista com o motivo de cada uma está em `docs/R17-REPORT.md` e `docs/MCP-OPEN-TESTS.md`.

## A forma de gateway (MCP-1A)

Algumas builds do UEFN mostram só quatro ferramentas (`call_tool`, `describe_tools`, `describe_toolsets`, `list_toolsets`) e mantêm as ferramentas reais em toolsets: medido, 109 toolsets e 1676 ferramentas. O mapa as lê com `list_toolsets` e `describe_toolsets` (plural, uma lista de nomes, 12 por requisição) e salva cada ferramenta com o nome do toolset e o nome da ferramenta separados, porque o `call_tool` recebe `toolset_name` e `tool_name` separadamente e responde "not found" para um nome prefixado pelo toolset. Só leituras são feitas.

Leitura, escrita e execução vêm do `accessMode` do servidor; o nome da ferramenta só é usado quando o servidor não informa nenhum. Se o nome e o servidor discordam, a ferramenta conta como de escrita e o kit nunca a chama. `python Claude/hooks/mcp_map.py --contrasts` lista essas ferramentas (toolset, ferramenta, o que o nome diz, o que o servidor diz) em `Claude/logs/mcp-access-contrasts.md`. O cartão Editor tools mostra leitura, escrita e execução separadamente.

## Receitas e o gateway (MCP-1B)

`python Claude/hooks/recipes_map.py --report` confere cada receita com o mapa salvo sem executar nada: ferramenta presente, accessMode declarado, nomes de argumentos iguais. Se só o nome do toolset mudou, a receita é *renamed*; se não bate mais, é listada em `Claude/logs/recipes-to-replay.md` e aparece como **does not work**. `--apply` primeiro copia receitas e registro de chamadas comprovadas em `Claude/logs/recipes-backup-<time>/` e depois renomeia. Nunca marca uma receita como comprovada. Se um esquema não puder ser lido, nada é gravado. O kit também executa `--apply` sozinho quando a lista de ferramentas muda, na atualização em segundo plano no início de uma sessão.
