<!-- i18n: lang=pt-BR source=docs/manual/free-models.md reviewed=no srcsha=79143896eef6 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/free-models.md">free-models.md</a>.</em></p>

# Modelos grátis e 24/7

O Dream Router é um pequeno programa no seu PC que deixa o Cod trabalhar com modelos de IA grátis: o tempo todo, ou somente quando o seu plano Claude está no limite. Ele inicia e para junto com o Cod por conta própria, e um guardião o inicia de novo se ele parar.

## Os quatro modos

Escolha um na página **Models** do console. Ele vale para a próxima sessão do Cod, não importa como você o inicie.

| Modo | O que acontece | Seu plano Claude |
|---|---|---|
| **Mixed (plan then free)** (padrão) | O Cod trabalha no seu plano; no limite, troca para modelos grátis na mesma sessão. Tarefas de nível 3 esperam (estacionadas) | Usado primeiro; o roteador repassa ao Claude, sem alterações, a requisição e o login do próprio Claude Code |
| **Paid (plan)** | Somente o seu plano Claude; sem modelos grátis | Sempre usado |
| **Safe** | Trabalha em modelos grátis; só a verificação de segurança usa o seu plano, senão um veredito local | Só para a verificação de segurança |
| **Free** | Somente modelos grátis | Nunca usado |

**O modo escolhido permanece (1.124.97).** O roteador guarda o último modo bom em `last-mode.json`, ao lado do `routing.json`. Se o `routing.json` estiver ausente, vazio, escrito pela metade ou ocupado por um momento, ou o roteador reiniciar, o modo que você escolheu permanece; só uma instalação totalmente nova começa no padrão. Toda mudança de modo e todo fallback são escritos, uma linha cada, em `mode-changes.jsonl` na pasta do roteador (horário, antigo, novo, motivo, quem pediu; nunca uma chave ou um prompt).

O roteador escreve o modo escolhido no `env` das configurações do seu Claude Code (`%USERPROFILE%\.claude\settings.json`): somente os valores de que precisa, uma cópia é guardada como `settings.json.dream-router.bak`, e qualquer coisa que você mesmo definiu é deixada como está.

O Mixed (plan then free) envia o login do seu plano por um programa no seu PC. Os termos do plano Claude limitam o uso das credenciais dele fora dos aplicativos da Anthropic: a escolha é sua.

## O que você precisa

1. Contas grátis em alguns provedores. Cada um dá a você uma **chave de API**: uma senha longa que o roteador usa para chamar os modelos grátis deles. Sem assinatura, sem cartão.

| Provedor | Onde obter a chave | Notas |
|---|---|---|
| Google Gemini | https://aistudio.google.com/apikey | a chave começa com `AIza`; uma cota diária |
| Z.ai | https://z.ai/manage-apikey/apikey-list | somente os modelos GLM Flash grátis são usados |
| NVIDIA | https://build.nvidia.com/settings/api-keys | a chave começa com `nvapi-`; o uso grátis é para avaliação; lento em requisições grandes |
| OpenRouter | https://openrouter.ai/keys | modelos `:free`, 50 requisições por dia |
| Kilo Gateway | não precisa de chave | modelos grátis; os prompts podem ser registrados |
| LLM7.io | https://dash.llm7.io (token grátis, necessário desde 2026) | |
| DeepSeek (pago, barato) | https://platform.deepseek.com/api_keys | não é grátis: cerca de 0.30 USD por milhão de tokens de entrada; não está na cadeia grátis, então os modos grátis nunca o usam |
| Groq | https://console.groq.com/keys | somente requisições pequenas cabem no limite grátis |
| Ollama Cloud | https://ollama.com/settings/keys | último na ordem: o plano grátis respondeu "add credits" para todos os modelos no nosso teste |
| Cohere | https://dashboard.cohere.com/api-keys | chave de teste: cerca de 20 requisições por minuto e 1,000 por mês; somente modelos Command |
| Cloudflare Workers AI | https://dash.cloudflare.com/profile/api-tokens | o token sozinho basta (a conta é encontrada automaticamente); `ACCOUNT_ID:TOKEN` também funciona |
| api.airforce | https://api.airforce/ | somente os modelos `:free` |
| OrcaRouter | https://www.orcarouter.ai/ | somente `orcarouter/free` |
| ZenMux (pago) | https://zenmux.ai | pago por uso, por token; não está na cadeia grátis, como o DeepSeek |

2. Rode `update-my-profile.cmd` uma vez (e depois de toda atualização do kit), para que o roteador esteja no seu perfil.

## Inicie-o

Nada a iniciar à mão: quando o Cod inicia, o kit inicia o **guardião** do roteador, que inicia o roteador, o inicia de novo se ele parar e substitui uma versão antiga depois de uma atualização. Quando você fecha a última sessão do Cod, o roteador para também. O `dream-router.cmd` (em `%USERPROFILE%\.claude\hooks`) o reinicia à mão se um dia você precisar.

Abra o console, página **Models**, cole cada chave na sua caixa e aperte **Save** (as chaves são salvas somente neste PC, em `%USERPROFILE%\.dream-router\keys.env`, mostradas com os 4 últimos caracteres). O roteador testa cada chave quando inicia, a cada 30 minutos e depois que você salva uma; **Test keys** as testa agora. Um provedor fica verde quando a chave funciona, cinza enquanto está sendo verificado, vermelho com o motivo quando não funciona.

## A página Models

- **Free models**: liga ou desliga o roteador. **How Cod works**: os quatro modos acima.
- **Providers and keys**: quais provedores estão prontos, pausados (e quando voltam) ou não funcionando, o modelo que cada um usa e as caixas de chave. **Kilo Gateway é sempre o primeiro cartão** (as contagens de modelos de cada cartão são sobre os modelos que o provedor lista agora: funcionando, não funcionando e não testados somam o número listado; um modelo que saiu da lista não é contado), com borda ciano e o rótulo "No key needed - start here": funciona sem chave e os modelos grátis são encontrados automaticamente; enquanto nenhum outro provedor tiver chave, o cartão também diz "Add a provider key to unlock more models."
- **Models used in the last 72 hours** (8 por página): cada modelo aparece conforme trabalha, com uma barra dos seus tokens, os mais usados primeiro. O seu plano aparece como `claude-plan`. Se a lista continuar vazia embora o Cod tenha rodado, o `usage-72h.json` do roteador pode estar danificado (depois de uma queda de energia): a partir da 1.124.85 o roteador o guarda de lado como `usage-72h.json.bad-<time>` e começa um novo sozinho (reinicie o roteador uma vez para carregar isso).
- **Where the tokens go**: para cada requisição do Claude Code, quanto é instrução, ferramentas e conversa, e para a última requisição quantas ferramentas UEFN foram enviadas e quais a busca de ferramentas carregou.
- **Last errors**: qual provedor e modelo falhou, a mensagem do próprio provedor e o tamanho da requisição.
- **Model health** (1.124.60): uma tabela com uma linha por modelo grátis: funcionando, falhando ou ainda não testado, por que falhou (limite atingido, não é grátis, sumiu, problema no servidor, lento demais), quando será testado de novo e com que frequência respondeu bem. **Test keys** também registra os resultados aqui. Um modelo que se revelou pago é marcado como permanente e nunca é tentado de novo.
- **The totals** (1.124.120): os chips acima da tabela somam o número de modelos oferecidos na linha do topo: funcionando + falhando + pagos + precisa de chave + não testados. Só é contado o que os provedores mostrados listam hoje (registros antigos ficam no disco); um modelo listado nunca testado conta como não testado. **Tests overdue** diz quantos esperam pelo keeper, que faz um número limitado de chamadas por dia.

Um pequeno ajudante, o **model keeper** (guardião de modelos), verifica os modelos grátis devagar em segundo plano, um por vez, com espaçamento entre provedores. Ele recusa um modelo pago ou de preço desconhecido antes de qualquer requisição ser feita, então a verificação nunca custa dinheiro. A lista de provedores grátis permitidos (endereços e preços) fica em um arquivo de catálogo. Quando a equipe envia trabalho a um modelo grátis, escolhe um que esteja saudável e distribui trabalhos paralelos por provedores diferentes para que não batam todos no mesmo limite.

### O keeper roda sozinho (1.124.77)

O botão **Keeper** no topo de *Providers and keys* liga ou desliga o model keeper. Ele vem **ligado por padrão**, em todos os modos do roteador (free, mixed e paid), e usa somente modelos grátis. Quando está ligado, um pequeno processo separado (`python tools/model_keeper.py loop --lab <Claude folder>`) verifica um modelo grátis a cada 10 minutos, sem mais nada: sem pacote, sem pipeline, sem trabalho, então continua rodando quando o pipeline está parado. A linha ao lado do botão diz se está rodando, quando rodou pela última vez, quando roda de novo e quantas chamadas fez hoje de 100.

O que ele nunca fará: chamar um provedor pago ou um modelo que não seja grátis (`is_free` e a lista de provedores pagos decidem antes de qualquer requisição), fazer mais de 100 chamadas por dia (o número está no código; o comando só pode reduzi-lo), chamar o mesmo provedor duas vezes em 2 minutos, ou continuar chamando um provedor que parou de responder. Ele não espera os seus agentes ficarem ociosos. Roda em todos os modos do roteador (paid, mixed, free), porque só chama modelos grátis, e ignora o `Claude/STOP`, que pertence ao pipeline: somente `Claude/KEEPER-STOP` o para (o botão cria e remove esse arquivo). Ao iniciar, ele também limpa as entradas de `lockout.json` e `pauses.json` cujo tempo já passou. Um keeper por vez roda para um projeto (um arquivo de trava em `Claude/logs`).

**Para desligar:** aperte o botão Keeper na página Models, ou crie o arquivo `Claude/KEEPER-STOP` (ele para o ciclo em segundos; apague o arquivo e ele volta no próximo início de sessão). **Quanto custa:** nada; ele só faz sondagens grátis, uma rodada a cada 10 minutos e no máximo 100 chamadas por dia. O keeper vem **ligado por padrão** (1.124.79): um projeto sem a configuração conta como ligado, e só um `false` explícito (o botão desligado) ou `Claude/KEEPER-STOP` o para. O botão é salvo como `model_keeper.enabled` em `Claude/config/kit-settings.json`. A cada início de sessão, o `ensure-keeper.ps1` inicia o ciclo. Ele encontra o script em `~/.claude/kit-template/tools`, onde o `update-my-profile.cmd` coloca o `model_keeper.py` e os módulos de que ele precisa; `model_keeper.script` serve só para um local personalizado.

**Ele encontra modelos grátis sozinho** (1.124.81): uma vez por dia, e no início quando nada funciona, o keeper lê a lista de modelos de cada provedor utilizável (o Kilo não precisa de chave; os outros quando a chave deles está em `keys.env`, e uma chave que você adicionar é captada na próxima rodada). Ele só lê a lista, nunca chama um modelo para isso, e mantém o limite de 100 chamadas por dia. Um modelo é adicionado como "nunca testado" somente se for grátis (preço zero, um nome `:free` ou uma regra grátis no catálogo) e a lista disser que ele responde apenas em texto. Se uma lista não disser o que um modelo produz, o modelo fica de fora. Um modelo cuja lista se contradiz (preço zero mas marcado como não grátis, ou o contrário) também fica de fora, a menos que o nome termine em `:free` ou o catálogo tenha uma regra grátis para ele. A página Models mostra "Discovering free models: X of Y checked, Z working", e "Add a provider key to find more" quando você ainda não tem chave.

**Qual modelo ele tenta a seguir** (1.124.79): primeiro os nunca testados, depois os que funcionam para atualizar (os mais antigos primeiro), depois os que falharam. Um modelo encontrado pela varredura é chamado no endereço do provedor como qualquer modelo do catálogo. Um modelo que falhou espera 1 hora, dobrando a cada falha seguida, até 24 horas. Um modelo que responde "não encontrado" (404 ou 410) três vezes seguidas é posto de lado até a varredura listá-lo de novo. **Grátis ou pago** é calculado toda vez a partir do catálogo e da própria lista do provedor, nunca de uma marca salva; um modelo sem informação de preço é desconhecido e não é chamado.

**A cadeia grátis** (1.124.77): DeepSeek e ZenMux (pagos por token) não estão mais na cadeia de provedores grátis do roteador, e os modos grátis nunca os usam; continuam definidos para o modo pago. A cadeia agora são os doze provedores grátis.

## Como o roteador economiza tokens e mantém o Cod trabalhando

- **Quando todos os modelos grátis estão ocupados ao mesmo tempo** (todas as cotas usadas por um tempo), o roteador não desiste: guarda a requisição e tenta todos os provedores de novo a cada 3 minutos (antes, quando a pausa de um termina). Se o Claude Code desistir mesmo assim depois das próprias tentativas, um hook digita um "continue" curto na sessão a cada 3 minutos até um modelo responder: o Cod nunca para para esperar você.
- **Um modelo fixado é apenas a primeira escolha.** Um trabalho fixado em um modelo (`--model dream:provider/model`) passa para o próximo modelo grátis quando aquele está pausado ou falhando, e nunca para um pago. Para usar o modelo fixado e nada mais, defina `"pin_strict": true` em `routing.json`.
- **Um trabalho parado por modelos ocupados é repetido.** O pipeline espera 2, 4, 8 ... até 30 minutos e inicia o mesmo trabalho de novo; essas tentativas não contam contra ele.
- Quando um provedor está no limite, lento ou recusa uma requisição, o roteador passa ao próximo sozinho. Um modelo que não é grátis para a sua conta é posto de lado por 6 horas, mesmo entre reinícios.
- **Mixed (plan then free)** envia o login do seu plano por um programa no seu PC. Os termos do plano Claude limitam o uso das credenciais dele fora dos aplicativos da Anthropic: a escolha é sua.
- As saídas de ferramentas que vão para um modelo grátis são encolhidas sempre do mesmo jeito: cores e linhas repetidas saem, saídas muito longas são mantidas como começo e fim com uma nota. Requisições no seu plano passam intocadas, então o cache de prompt do Claude continua funcionando.
- **Clear old tool results** (ligado por padrão): em uma conversa longa, o roteador substitui resultados de ferramentas mais antigos que os últimos 5 por uma nota de uma linha (o nome da ferramenta e quanto foi cortado) e guarda só a última cópia de um texto longo que aparece duas vezes. O que você escreveu nunca é tocado, e o trabalho recente permanece inteiro. A página Models mostra quanto foi economizado.
- As ferramentas UEFN chegam aos modelos grátis: o roteador as carrega do jeito que o Claude faz, só quando a busca de ferramentas pede, e encurta nomes de ferramentas maiores do que os provedores grátis aceitam (64 caracteres), depois devolve o nome real.
- **Spread the load** (ligado por padrão): os provedores que responderam nos últimos 30 minutos se revezam, para que nenhuma cota grátis se esgote antes. Desligado, o provedor que respondeu por último é tentado primeiro. Um provedor que trava ou já usou a cota diária é deixado de lado por 10 minutos (lembrado entre reinícios); um modelo que trava duas vezes seguidas é posto de lado por 30 minutos.
- O modo de permissão auto funciona em modelos grátis: a verificação de segurança dele é enviada como uma requisição comum pelo roteador. Essa verificação reenvia a sessão inteira a cada ação (cerca de 45k tokens): com **Safety check on free models: Short** (o padrão), o roteador envia só as suas mensagens e a parte recente da sessão, uma fração dos tokens. Full envia tudo, como o Claude faria.
- **Accept edits on free models** (desligado por padrão): no modo Free, o Cod inicia no modo de permissão accept-edits, então essa verificação de segurança nunca roda, mas o Cod pergunta antes de todo comando que ainda não é permitido. Desligado, o Cod fica em modo auto e a verificação de segurança é enviada curta. O seu próprio modo de permissão volta quando você sai do modo Free.

## Quando o seu plano Claude é usado

Você nunca digita quanto do plano já usou. O roteador registra o que as respostas do próprio plano dizem (`plan-state.json` na pasta do roteador): quando o limite é atingido, ele guarda o horário exato de reinício e, depois desse horário, a próxima requisição real tenta o plano de novo. Nenhuma chamada de sondagem é feita. Uma porcentagem de uso só é mostrada quando as respostas do plano trazem uma, e é esquecida no reinício da janela ou depois de um dia. Quando nada se sabe, o modo decide.

| Modo | Quando o plano é usado |
|---|---|
| Free | Nunca |
| Safe | Só para a verificação de segurança |
| Mixed (plan then free) | Enquanto o plano não estiver parado e o uso informado estiver abaixo da porcentagem de bloqueio nas configurações (95% a menos que mudada) |
| Paid (plan) | Sempre; a recusa do próprio plano é a parada |

A página Models mostra o modo, o estado e o uso do plano, de onde vêm, há quanto tempo e quem atendeu a última requisição. Uma configuração antiga `weekly_used_pct` ou um `budget.json` escrito à mão são ignorados.

## Tarefas grandes: pedaços pequenos

Uma sessão longa relê a conversa inteira a cada requisição, e isso é a maior parte dos tokens (e dos minutos em modelos grátis). Para uma tarefa grande, use `/pieces <task>` (agente `piece-orchestrator`): a tarefa é cortada em 2-6 pedaços pequenos, cada um rodado em uma sessão nova e curta que recebe só o seu resumo e as notas dos pedaços anteriores. Quando um pedaço falha, era grande demais: é cortado de novo em pedaços menores (até 3 níveis). Um pedaço que continue falhando é tentado em pelo menos outros 10 modelos grátis, um após o outro, e só então pulado; os próximos pedaços são avisados e contornam. A execução nunca para por uma falha e completa o máximo de pedaços que puder (`python Claude/hooks/pieces.py status <task>` mostra a árvore). Ferramentas UEFN que só leem o level rodam sem pedir permissão, para que uma sessão sem supervisão não pare ali; ferramentas que mudam o mapa ainda perguntam.

## O que esperar

Modelos grátis são mais fracos que o Claude em Verse e nas ferramentas do editor: espere mais rodadas de correção. Os revisores do kit e a regra "a mesma falha duas vezes: pare e pergunte" continuam ligados. Provedores grátis podem usar o que você envia para treinar os modelos deles. As cotas grátis acabam durante o dia: com poucas chaves, o Cod pode encontrar todos os provedores pausados por um tempo.

## Histórico de modelos

O roteador mantém um histórico diário de cada modelo grátis que usa, e uma página de resumo semanal no segundo cérebro.

### Arquivos JSONL diários

- **Local**: `%USERPROFILE%\.dream-router\history\YYYY-MM.jsonl` (um arquivo por mês)
- **Escrito**: na primeira requisição depois da meia-noite e no encerramento do roteador (`/router/quit`)
- **Uma linha por modelo por dia** — nunca duplicatas. Cada linha tem:
  - `date` (YYYY-MM-DD)
  - `provider` (gemini, openrouter, nvidia, etc.)
  - `model` (p. ex. `gemini-flash-latest`, `qwen/qwen3-coder:free`)
  - `requests` (total de requisições naquele dia)
  - `failures` (requisições que falharam naquele dia)
  - `tokens_in`, `tokens_out` (totais daquele dia)
  - `median_ms` (tempo mediano de resposta, de `perf.json`)
- Arquivos com mais de 12 meses são deixados como estão (sem exclusão automática).

### Página de resumo semanal no segundo cérebro

- **Quando**: segunda-feira, no primeiro início do roteador na semana.
- **Onde**: `<vault>/wiki/kit/modelli-gratuiti.md` (caminho do cofre pela regra 11 do `~/.claude/CLAUDE.md`; pulado quando é o placeholder `C:\SecondBrainOssidian`).
- **O que contém**: Markdown com o frontmatter do cofre, informando que é escrito pelo roteador (não pelo second-brain-librarian). Substitui a si mesma toda semana.
- **Índice**: adiciona uma linha em `wiki/indice.md` se faltar.
- **Log**: uma linha em `wiki/log.md`.

### Resumo pela linha de comando

```bash
python %USERPROFILE%\.claude\hooks\model_history.py summary [--weeks 4]
```
Imprime Markdown com:
- Melhores modelos (respondidas / falhas / tempo médio)
- Provedores que funcionaram
- Modelos que pararam de funcionar (tiveram requisições, mas 0 na última semana)

### Link do histórico na página Models

Um pequeno link **"history"** ao lado do chip **learned** na página Models abre `GET /router/history` (o mesmo resumo como texto seguro para HTML).

## Quando algo dá errado

| O que você vê | O que fazer |
|---|---|
| `cod.cmd --plan` ainda usa modelos grátis | Corrigido na 1.124.21: atualize o seu perfil (`update-my-profile.cmd`) |
| Cod: "Connection refused" | O roteador não está rodando: rode `dream-router.cmd`; o guardião o mantém rodando a partir daí. Veja `%USERPROFILE%\.dream-router\guardian.log` e `router.log` |
| Um provedor está vermelho | Leia o motivo ao lado: chave errada, firewall, modelo que não é grátis. Cole uma chave nova ou deixe assim |
| LLM7 mostra "no key" | O LLM7 agora precisa de um token grátis de dash.llm7.io: cole-o, ou deixe o LLM7 de fora |
| Todos os provedores pausados | As cotas grátis acabaram; elas voltam sozinhas (a página diz quando) |
| No Mixed (plan then free), uma linha vermelha diz que o login do seu plano não chega ao roteador | O seu plano não consegue passar pelo roteador neste PC: escolha Paid (plan) ou Free |
