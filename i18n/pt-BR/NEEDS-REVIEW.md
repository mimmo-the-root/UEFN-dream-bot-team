# pt-BR: needs review

Machine translation by the session model; back-translated to English by a different free model and compared by script (numbers, negations, warnings, length). A flag is a reason to read the file, not a proven mistake.

## Files where the back-translation differs

- `console.json`: numbers missing in back-translation: 39
- `docs/manual/daily-work.md`: warnings 19 in source, 14 back

## Files not back-translated

- none

## Sentences about keys, privacy, deleting or paying

### `console.json`

- Workers pagos podem iniciar ajudantes para terminar antes.
- Dias até apagar o que a limpeza arquivou.
- Chaves de skills que o roteador não deve usar.
- Uso semanal em que o trabalho pago é bloqueado.
- Arquivos antigos arquivados apagados: {n}

### `README.md`

- Nada é apagado pelas suas costas e nada é publicado até você mandar.
- **Um guardião de modelos grátis, ligado por padrão.** Um pequeno ajudante em segundo plano verifica somente modelos grátis (uma rodada a cada 10 minutos, no máximo 100 chamadas por dia, nunca um modelo pago, em qualquer modo do roteador).
- Para desligá-lo, use o botão Keeper na página Models do console ou crie o arquivo `Claude/KEEPER-STOP`; ele não custa nada.
- Compartilhar lições é opcional e privado por padrão.
- Dois revisores e documentos vivos custam tokens de propósito.
- Entrega | `/delivery` | `DELIVERY-GATE.md` | marcar cada item você mesmo, fazer a release privada
- Também há: **Stats** (tempo e tokens), **Score** (o jogo contra o plano, critério por critério), **News** (o que mudou no kit), **Models** (roteamento grátis e chaves) e **Fab** (o pacote do produto está pronto?).
- **v1.124.66**: as verificações de release passam no GitHub: um teste travado não derruba mais o runner, e o teste de reset-lab, exclusivo do Windows, é pulado nos outros sistemas.
- **v1.124.60**: três modos de custo (pago/misto/grátis), a sonda de progresso mantém os pacotes iniciados, guardião de modelos sem limite, hot cache por worker, guardian/watchdog consertados, uma única rota de decisão de modelo.

### `docs/manual/faq.md`

- Custa dinheiro?
- Você paga pelo próprio Claude, como pagaria normalmente.
- Preciso de Obsidian, de uma chave de API ou de uma conta no Discord?
- O segundo cérebro é opcional, o classificador do curador da comunidade precisa de uma chave de API opcional e o kit funciona sem ela, e o Discord é apenas o lugar onde as perguntas são respondidas.
- O que o kit aprende sobre gêneros é compartilhado entre os seus mapas; as notas privadas de cada mapa ficam dentro daquele mapa.

### `docs/manual/spending-fewer-tokens-with-mcp.md`

- A busca de receitas e o safe set são mantidos, não custam chamadas.

### `docs/manual/community.md`

- Nada é apagado.
- O `publish.ps1` as pega direto do perfil dele: as receitas que ele não manteve privadas se juntam às receitas oficiais, e as lições que ele não manteve privadas viram pacotes da comunidade no repositório (`genre/<skill>/community/`).
- Ambos passam por verificação de privacidade, e um arquivo com achados é pulado e relatado.

### `docs/manual/glossary.md`

- A palavra que o kit escreve no lugar de um identificador pessoal (um nome de usuário do Windows, um e-mail, um caminho da pasta pessoal) em relatórios, documentos e logs, seguindo o princípio de minimização de dados do GDPR (Regulation (EU) 2016/679).

### `docs/manual/commands.md`

- `/delivery` | Antes da entrega: a lista do que só o dono pode fazer, a release privada, a verificação de memória com as flags do dono e então o playtest | Antes da release privada.

### `docs/manual/the-second-brain.md`

- Não custa tokens de IA.
- Nenhuma IA participa, então não custam nada e não podem ser convencidos a concordar com um erro.
- `status` | Quais arquivos brutos são novos, mudaram ou foram apagados desde a última ingestão (pelo conteúdo, não pela data) e quais páginas ficaram desatualizadas.
- Exemplo: `status: 2 pending (1 new, 1 changed, 0 deleted)`
- **Ele só é tão bom quanto o que você coloca nele.** Mantenha arquivos privados, códigos de ilha e chaves fora de `raw/`.

### `docs/manual/install.md`

- Atualizando de um kit antigo: apague os agentes aposentados
- Antes de copiar uma versão nova, compare a lista de arquivos com o que há em `~/.claude/agents/` e apague tudo o que não for um dos 35 agentes listados em [Sua equipe].

### `docs/manual/epic-ai-megajam.md`

- **O UEFN MCP, mapeado, com receitas comprovadas em um UEFN anterior** (nenhuma ainda na build atual), com uma proteção contra chamadas que salvam ou apagam demais.
- Um **código de versão privada** da sua ilha, criado durante o período do concurso: a build final que você quer que seja julgada.
- Ele não tem como saber o código da versão privada, o vídeo, as licenças nem se a sua ideia respeita o tema, então o `/jam-check` os lista a partir das regras para você marcar.

### `docs/manual/your-team.md`

- Use-o no lugar de um agente de propósito geral (que roda no modelo da sessão e custa cerca de dez vezes mais pela mesma leitura).
- Ler com Haiku custa cerca de um décimo de ler com Sonnet.
- Um coordenador que inicia agentes escritores só é adotado se custar o mesmo ou menos por tarefa concluída que o escritor único, com a mesma verificação final.

### `docs/manual/skills-and-lessons.md`

- Os nomes dos seus mapas, ids de tarefas, notas e evidências ficam em uma camada privada chamada `local/` e nunca saem.
- Somente padrões generalizados podem ser compartilhados, depois de uma verificação de privacidade, e só se você escolher.
- Ninguém escolhe uma seção nem decide receita por receita: uma receita sai a menos que você a mantenha privada.

### `docs/manual/from-idea-to-game.md`

- O `/delivery` escreve o `DELIVERY-GATE.md`: o que o Claude não pode fazer (Beta Access, Python scripting, Island settings, os passos manuais), a release privada e a memória que você lê no UEFN: `Memory used: NNN MB` (o UEFN 43.00 verifica isso a cada cook, limite de 300 MB) ou a porcentagem antiga.
- Ela para antes da release privada e da publicação, que são suas.
- Ela nunca inicia o UEFN e nunca apaga nada.

### `docs/manual/fab-product-project.md`

- Na página Knowledge, cada receita aprendida tem **Share in the kit** ou **Keep private**: somente as que você compartilha são coletadas pelo `publish.ps1` (`tools/collect_recipes.py`, com verificação de privacidade) para as receitas oficiais do kit, então todo usuário as recebe na próxima atualização.
- **Regra de privacidade (GDPR).** O Regulation (EU) 2016/679 (o GDPR, em vigor na União Europeia) pede que se processem somente os dados pessoais necessários (minimização de dados, Article 5(1)(c)); um nome de usuário do Windows, um endereço de e-mail ou um caminho de pasta pessoal em um arquivo que você compartilha são dados pessoais.
- Dados anonimizados estão fora do escopo do GDPR (Recital 26).
- Ela agrupa todas as verificações em oito estações: Project, Content, Build (build de Verse, validação do UEFN e o desempenho medido com `/performance` em uma sessão de jogo), Listing, Docs (README, AUTHOR, SETTINGS, anúncio e declaração de terceiros, cada um com a contagem de TODO), Extra (cálculo de memória e uma release privada, mais uma rodada de validação), Zip e Submit.

### `docs/manual/mcp-toolsets.md`

- O mapa é privado do computador que o criou, e este capítulo é gerado a partir dele por `tools/build_toolset_manual.py`; nada aqui foi medido de novo sem o editor.
- BYOKGenericProvider.BYOKAuthoringLibrary | Criação de provedores com chave própria | 12 | 7 | 2 | 3 | 3
- EditorToolset.AssetToolset | Assets: encontrar, criar, copiar, mover, apagar, marcar com tag, salvar | 24 | 13 | 11 | 0 | 16
- EditorToolset.CurveTableToolset | Curve tables: chaves | 10 | 3 | 7 | 0 | 8
- PhysicsToolsets.PhysicsAssetToolset | Assets: encontrar, criar, copiar, mover, apagar, marcar com tag, salvar | 17 | 5 | 12 | 0 | 17

### `docs/manual/daily-work.md`

- **Um arquivo que não pode ser apagado é estacionado, não forçado:** quando um arquivo precisa sair (substituído em uma atualização, obsoleto, sobra de teste) e a equipe não tem permissão para apagá-lo, ele vai para uma pasta `_to_delete` na raiz do projeto, em uma subpasta datada, e avisa você.
- Qualquer outra chamada MCP sai na hora e não custa nada.
- Tudo o que escreve, apaga ou publica ainda pergunta a você.

### `docs/manual/troubleshooting.md`

- Ela roda cada arquivo de teste no próprio processo, depois as verificações de privacidade, skills e tokens, e termina com uma linha como `247/247 steps passed`.
- Uma restauração sempre mostra o que mudaria antes de fazer qualquer coisa, e nunca apaga arquivos.
- O `/editor-changes` lista o que os agentes escreveram no editor aberto, sessão por sessão (criado, definido, movido, apagado; chamadas de leitura ficam de fora).
- Ele nunca toca no editor: uma criação pode ser desfeita apagando o que foi criado, mas um valor alterado, uma movimentação ou uma renomeação não podem, porque o valor antigo não foi registrado.
- Apagar em um projeto real sempre espera o seu sim.
- Se um agente tentar ler um documento inteiro com mais de 40 KB (um changelog longo, uma página grande do manual, um json grande), o kit recusa e responde com os títulos ou chaves e os números das linhas.

### `docs/manual/how-the-kit-thinks.md`

- Cada ferramenta do editor está mapeada; o plano, as notas e as decisões são arquivos; nada é apagado nunca; uma caixa de correio separa o planejador do worker; o caminho da ideia à entrega já é um grafo com um portão humano.
- Apagar nunca acontece: as coisas são estacionadas em uma pasta segura e você decide.
- Sem desfazer (publicar, apagar, enviar, dinheiro) | somente decisão do dono | um sim explícito registrado em DECISIONS.md ou na outbox do relay
- Ela fica privada por padrão.
- Um hook coloca o cache curto `wiki/hot.md` na frente dos ajudantes no início de uma sessão, eles leem em uma ordem fixa (hot, índice, tema, página) e nunca para uma pergunta simples de programação, e scripts simples que não custam tokens conferem cada página: links quebrados, fontes editadas depois de ingeridas, e toda afirmação citada precisa existir palavra por palavra na fonte.

### `docs/manual/free-models.md`

- Toda mudança de modo e todo fallback são escritos, uma linha cada, em `mode-changes.jsonl` na pasta do roteador (horário, antigo, novo, motivo, quem pediu; nunca uma chave ou um prompt).
- Cada um dá a você uma **chave de API**: uma senha longa que o roteador usa para chamar os modelos grátis deles.
- Provedor | Onde obter a chave | Notas
- Google Gemini | https://aistudio.google.com/apikey | a chave começa com `AIza`; uma cota diária
- NVIDIA | https://build.nvidia.com/settings/api-keys | a chave começa com `nvapi-`; o uso grátis é para avaliação; lento em requisições grandes
- Kilo Gateway | não precisa de chave | modelos grátis; os prompts podem ser registrados
- DeepSeek (pago, barato) | https://platform.deepseek.com/api_keys | não é grátis: cerca de 0.30 USD por milhão de tokens de entrada; não está na cadeia grátis, então os modos grátis nunca o usam
- Cohere | https://dashboard.cohere.com/api-keys | chave de teste: cerca de 20 requisições por minuto e 1,000 por mês; somente modelos Command
- ZenMux (pago) | https://zenmux.ai | pago por uso, por token; não está na cadeia grátis, como o DeepSeek
- Abra o console, página **Models**, cole cada chave na sua caixa e aperte **Save** (as chaves são salvas somente neste PC, em `%USERPROFILE%\.dream-router\keys.env`, mostradas com os 4 últimos caracteres).
- O roteador testa cada chave quando inicia, a cada 30 minutos e depois que você salva uma; **Test keys** as testa agora.
- Um provedor fica verde quando a chave funciona, cinza enquanto está sendo verificado, vermelho com o motivo quando não funciona.
- **Providers and keys**: quais provedores estão prontos, pausados (e quando voltam) ou não funcionando, o modelo que cada um usa e as caixas de chave.
- **Kilo Gateway é sempre o primeiro cartão** (as contagens de modelos de cada cartão são sobre os modelos que o provedor lista agora: funcionando, não funcionando e não testados somam o número listado; um modelo que saiu da lista não é contado), com borda ciano e o rótulo "No key needed - start here": funciona sem chave e os modelos grátis são encontrados automaticamente; enquanto nenhum outro provedor tiver chave, o cartão também diz "Add a provider key to unlock more models."
- Um modelo que se revelou pago é marcado como permanente e nunca é tentado de novo.
- **The totals** (1.124.120): os chips acima da tabela somam o número de modelos oferecidos na linha do topo: funcionando + falhando + pagos + precisa de chave + não testados.
- Ele recusa um modelo pago ou de preço desconhecido antes de qualquer requisição ser feita, então a verificação nunca custa dinheiro.
- O que ele nunca fará: chamar um provedor pago ou um modelo que não seja grátis (`is_free` e a lista de provedores pagos decidem antes de qualquer requisição), fazer mais de 100 chamadas por dia (o número está no código; o comando só pode reduzi-lo), chamar o mesmo provedor duas vezes em 2 minutos, ou continuar chamando um provedor que parou de responder.
- **Para desligar:** aperte o botão Keeper na página Models, ou crie o arquivo `Claude/KEEPER-STOP` (ele para o ciclo em segundos; apague o arquivo e ele volta no próximo início de sessão).
- **Quanto custa:** nada; ele só faz sondagens grátis, uma rodada a cada 10 minutos e no máximo 100 chamadas por dia.
- **Ele encontra modelos grátis sozinho** (1.124.81): uma vez por dia, e no início quando nada funciona, o keeper lê a lista de modelos de cada provedor utilizável (o Kilo não precisa de chave; os outros quando a chave deles está em `keys.env`, e uma chave que você adicionar é captada na próxima rodada).
- A página Models mostra "Discovering free models: X of Y checked, Z working", e "Add a provider key to find more" quando você ainda não tem chave.
- **Grátis ou pago** é calculado toda vez a partir do catálogo e da própria lista do provedor, nunca de uma marca salva; um modelo sem informação de preço é desconhecido e não é chamado.
- **A cadeia grátis** (1.124.77): DeepSeek e ZenMux (pagos por token) não estão mais na cadeia de provedores grátis do roteador, e os modos grátis nunca os usam; continuam definidos para o modo pago.
- **Um modelo fixado é apenas a primeira escolha.** Um trabalho fixado em um modelo (`--model dream:provider/model`) passa para o próximo modelo grátis quando aquele está pausado ou falhando, e nunca para um pago.
- As cotas grátis acabam durante o dia: com poucas chaves, o Cod pode encontrar todos os provedores pausados por um tempo.
- Arquivos com mais de 12 meses são deixados como estão (sem exclusão automática).
- Um provedor está vermelho | Leia o motivo ao lado: chave errada, firewall, modelo que não é grátis.
- Cole uma chave nova ou deixe assim

### `docs/manual/skill-catalog.md`

- `ui-stress-test` | Alimenta uma tela do UEFN com dados realistas de pior caso, expõe uma chave demo/pior só para desenvolvimento e relata o que quebra antes de consertar.
- `second-brain-query` | Regras para perguntar ao segundo cérebro de forma estreita, para a resposta ficar curta, e as verificações gratuitas dele (`status`, `done`, `quotes`, `links`, `hot`) que não custam tokens.
- `uefn-assets-data` | Criar, encontrar, copiar, mover e apagar assets e data tables pelo MCP.
- `uefn-private-publish` | Enviar uma build privada da ilha, guardar o código de acesso e verificá-la em um cliente antes de chamá-la de publicável.
- O kit não apaga skills que você mesmo adicionou.

### `docs/manual/mcp-engine.md`

- Não custa tokens de IA e nunca atrasa a sessão.
- **Em um projeto real** o laboratório só escreve dentro de uma pasta `KitTest`, precisa de uma chave para ferramentas de level e de sessão de jogo, e nunca apaga.
- Então ele pode apagar, colocar devices, rodar sessões de jogo, editar Verse e rodar Python.
- Não custa nada e não pode ser convencido do contrário; o dono pode desligá-lo com `UEFN_KIT_GUARD=0`.
- Mais três suítes repetem coisas para achar o que uma única chamada esconde: `soak` repete criar, editar, compilar, salvar e apagar muitas vezes e avisa se o editor fica mais lento; `session` roda o ciclo de sessão de jogo várias vezes com tempos e sempre para a sessão; `mapcheck` confirma que o mapa salvo ainda corresponde ao servidor.
- **Proven** significa que exatamente esse tipo de chamada (mesma ferramenta, mesmos nomes de argumentos, mesmas chaves liga/desliga; o texto e os números não importam) funcionou enquanto alguém trabalhava de verdade.
- A prova também é guardada no seu perfil (`~/.claude/mcp-evidence.json`, somente os nomes dos campos de argumentos), então apagar um projeto do disco não a perde.
- O `tests/test_guard_names.py` confere, offline contra o mapa salvo, que todo nome de ferramenta na lista de evitar, nas dicas de rejeição e nas receitas ainda existe; um nome que sumiu é apagado dos arquivos de proteção, ou listado com um motivo em `guard-names-allowlist.json`.

### `docs/manual/the-console.md`

- Conta tokens, não dinheiro, porque os preços mudam, e deixa de fora a sua sessão principal, que a caixa acima já mostra.
- **Arquivos estacionados para limpeza** (páginas What's new e Models): o kit nunca apaga os seus arquivos; os substituídos ou antigos esperam na pasta `_to_delete` do projeto.
- **Open the folder to inspect** a mostra no gerenciador de arquivos; **Delete everything** ou **Delete this one** (uma pasta estacionada por vez, com um segundo clique para confirmar) a limpa quando você decidir.
- Roteamento grátis ligado ou desligado, como o Cod trabalha (Free, Paid (plan), Mixed (plan then free), Safe), as suas chaves de provedores com **Test keys**, o Keeper, os modelos usados nas últimas 72 horas e os últimos erros.
- **Por que existe.** Para você escolher quanto uma sessão custa e ver quais modelos grátis realmente respondem.
- O kit entrega uma faixa, `Nocturnal Focus.mp3`, uma única vez: apague-a ou adicione a sua; uma atualização do kit nunca mais toca nessa pasta.
- **O movimento mostra vida e quase não custa nada**: um anel em volta do que está rodando, uma respiração lenta no que espera, uma luz passando pelo passo em andamento.
- Nada seu é apagado.
- Os arquivos movidos ficam em `Claude/relay/archive/self-clean/` por 30 dias (configuração `pipeline.archive_retention_days`, 0 os guarda para sempre), e depois somente os arquivos que a limpeza colocou ali são apagados.
- Arquivos com mais de 7 dias são apagados (configuração `logs.keep_days`).
- A página Settings também tem o botão "Sub-agents" (ligado por padrão) e o número "Max sub-agents" (1 a 5): workers pagos podem iniciar ajudantes em um pacote; modelos grátis nunca fazem isso.

## Update redone on 2026-12-24 (pkg-928, not a human review, no new back-translation)

Compared: for each of these five files, the diff between the English text the Portuguese file was stamped from and the current English text, then only those changed lines were applied. The rest of each file was not re-read sentence by sentence. The lists above are from the earlier back-translation and do not cover the new lines.

- `docs/manual/fab-product-project.md`: only the picture line changed in English and it was already here; only the source version in the header was updated.
- `docs/manual/install.md`: the sentence leaving out the three exploration lab agent files.
- `docs/manual/the-console.md`: the `start-pipeline.cmd` paragraph added; the Settings picture was already here.
- `docs/manual/the-second-brain.md`: the rule 15 sentence now says rule 11.
- `docs/manual/your-team.md`: the note on the three "Exploration lab" sub-agents.

## Read after the check (2026-12-23, by the translator, not a human review)

- `console.json`: the number 39 is the apostrophe code `&#39;` of the English text, not a fact.
- `docs/manual/daily-work.md`: the source warnings were compared with the Portuguese lines; the gap is wording in the back-translation.

## What was really compared (pkg-982, 2026-12-24)

A second model (Claude Sonnet, read only) compared with the English, by sample: README.md and the manual pages quick-start, faq, community, free-models, install; all of console.review.json and part of console.json (more than 60 strings; messages.json not read).

Every other page was NOT read. It was only checked by script: i18n_check (placeholders, code blocks, links, headings, keys), i18n_fresh and a search for code spans and numbers lost against the English.

Not checked: the console layout at three widths (postponed by the owner), the fonts on screen, a native speaker. Known open: in README.md some relative links (LICENSE, docs/...) do not resolve from this folder.

## Update to the current English (2026-12-29, by the translator, not a human review)

- Changed: `messages.json` (155 strings that were still in English), README.md (badge label, three tool states, recipes row, v1.128.17 line, v1.124.162), epic-ai-megajam, fab-product-project, how-the-kit-thinks (wording on proven recipes), install.md (new section on protection rules), mcp-engine (two small omissions). The other stale files already matched the changed English lines and were only restamped.
- Checked: the newly written passages compared back into English (facts, numbers, negations, warnings); two mcp-engine gaps fixed ("no long error comes back", "the wrapper"). i18n_check and i18n_fresh report nothing for pt-BR.
- Not checked: unchanged text, the parts that only needed restamping beyond the diffed lines, a native speaker.
