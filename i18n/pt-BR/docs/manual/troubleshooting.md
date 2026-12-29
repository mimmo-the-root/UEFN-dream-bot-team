<!-- i18n: lang=pt-BR source=docs/manual/troubleshooting.md reviewed=no srcsha=2885dc8f5f41 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/troubleshooting.md">troubleshooting.md</a>.</em></p>

# Solução de problemas

Atualizações, o doctor e os problemas que as pessoas mais encontram.

## Mantenha o kit atualizado

Toda vez que você inicia o `claude` em um projeto, o kit compara os arquivos daquele projeto com a cópia em `~/.claude/kit-template/` e atualiza o que está antigo ou faltando. A versão anterior de um arquivo substituído é salva em `Claude/logs/kit-backup/`. Os seus próprios dados nunca são tocados: `Claude/docs/`, `Claude/logs/` e o seu `CLAUDE.md` fora dos blocos do kit.

> **Nota** Kits anteriores à v1.108.3 não se atualizam sozinhos: rode `/kit-update --fetch` uma vez (veja [Instalação](ch:install)).

A cópia em `~/.claude/` também se atualiza: no máximo uma vez a cada 6 horas, o início da sessão consulta o GitHub em segundo plano e, se houver uma release mais nova, a baixa sem atrasar a sessão. O projeto então se atualiza no próximo início de sessão. A atualização baixa o arquivo de release `kit.zip`; o GitHub conta esses downloads, e é assim que o autor sabe aproximadamente quantas máquinas pegam cada versão (nada é enviado do seu computador). A verificação registra uma linha em `~/.claude/kit-auto-update.log`. Para desligar, crie um arquivo vazio `~/.claude/kit-auto-update.off`. Tanto o hook do projeto quanto o hook global iniciam a verificação. Na primeira vez de todas, rode `/kit-update --fetch` (ou `update-my-profile.cmd`) uma vez, para que os arquivos novos estejam no lugar.

- `/kit-update` atualiza o projeto atual agora.
- `/kit-update --fetch` primeiro baixa a release mais recente do GitHub para `~/.claude/kit-template/` e depois atualiza o projeto.
- Depois de uma atualização, **abra uma nova sessão** (regras, agentes e hooks são lidos no início) e recarregue a página do console.
- No primeiro início após uma atualização, o kit diz o que mudou, em números: por exemplo "Updated to v1.119.0. Got 8 features, 4 fixes and 1 other change", contados em todas as releases desde a que você tinha, com até três destaques. Os números vêm das notas de release (`CHANGELOG.md`); uma nota que começa com `[feature]`, `[fix]` ou `[other]` é contada como desse tipo, as outras são classificadas pela redação.

## O doctor

O `/kit-doctor` verifica a saúde do projeto: versões, hooks, backups e as **cinco necessidades** de um projeto, cada uma marcada como crítica ou recomendada, com o remédio em palavras simples: instruções (as regras do projeto estão no lugar), estado (uma lista de tarefas e uma página de status com no máximo 14 dias), verificação (uma lista de playtest ou auditoria quando algo está Done), escopo (cada tarefa diz como sabemos que funciona) e passagem de bastão (nenhum comando deixado pela metade, uma nota de passagem). Ele diz em poucas linhas o que está bem, o que está errado e o que fazer. O `/kit-doctor --fix` conserta os problemas comuns.

## Verificando o próprio kit

A verificação oficial é `python tests/run_all.py`, rodada na raiz do repositório do kit. Ela roda cada arquivo de teste no próprio processo, depois as verificações de privacidade, skills e tokens, e termina com uma linha como `247/247 steps passed`. Use esse número para dizer se uma mudança é segura. Um passo que passa não deixa arquivos temporários, e uma execução verde guarda só o resumo; depois de uma falha, o log em `_private/test-runs/` diz qual pasta temporária foi mantida.

Não use `pytest tests` puro como verificação do kit inteiro. Vários arquivos de teste antigos e independentes chamam `sys.exit()` enquanto estão sendo importados, então o pytest para durante a coleta com `INTERNALERROR`. Citar um único arquivo de teste com pytest continua bom enquanto você trabalha naquele arquivo; a verificação de release é sempre `python tests/run_all.py`.

## O console não se mexe

O Windows tem uma configuração, Efeitos de animação (Configurações, Acessibilidade, Efeitos visuais). Quando está desligada, o navegador diz à página para reduzir o movimento e o console para as coisas que se movem: a luz no topo, a elevação dos painéis, o brilho nas barras. A respiração dos painéis, os pontos pulsantes e a onda de pixels ficam. Aperte **Motion** no cabeçalho para ver tudo assim mesmo. Para desligar só a onda de cubos, rode `localStorage.setItem("kit-pixel-wave","off")` no console do navegador da página.

## Pontos de restauração

O `/restore-point` faz um instantâneo do seu código Verse e dos documentos, mostra o que mudou desde então ou desfaz uma mudança. Rode-o sem argumentos para ver o que mudou. Uma restauração sempre mostra o que mudaria antes de fazer qualquer coisa, e nunca apaga arquivos.

## O que os agentes mudaram no editor

O `/editor-changes` lista o que os agentes escreveram no editor aberto, sessão por sessão (criado, definido, movido, apagado; chamadas de leitura ficam de fora). O `/editor-changes undo-plan` imprime os passos que desfariam a sessão mais nova. Ele nunca toca no editor: uma criação pode ser desfeita apagando o que foi criado, mas um valor alterado, uma movimentação ou uma renomeação não podem, porque o valor antigo não foi registrado. Para esses ele diz "manual": use o próprio Undo do editor, ou um ponto de restauração para o código Verse. Apagar em um projeto real sempre espera o seu sim.

Somente uma sessão por vez pode escrever no editor. Se uma segunda sessão do Claude tentar, a escrita é recusada com uma mensagem que nomeia a primeira sessão; a leitura nunca é bloqueada. A trava fica velha depois de dez minutos sem uma escrita. `python Claude/hooks/editor_lock.py status` mostra quem a detém, `release` a remove, e `UEFN_KIT_LOCK=0` a desliga para uma sessão.

## Uma leitura foi recusada

Se um agente tentar ler um documento inteiro com mais de 40 KB (um changelog longo, uma página grande do manual, um json grande), o kit recusa e responde com os títulos ou chaves e os números das linhas. O agente então lê uma parte. Isso economiza tokens e não é um erro. Para ler um arquivo inteiro de propósito, defina `UEFN_KIT_READ_KB` com um número maior, ou `UEFN_KIT_READ_GUARD=0` para desligar a proteção.

## Uma escrita foi recusada pela proteção de caminhos

O Windows não tem sandbox para o Claude Code, então um hook (`Claude/hooks/path_guard.py`) mantém os agentes dentro do kit e do projeto. Ele recusa, com saída 2 e uma mensagem que nomeia o caminho, um Write, Edit ou MultiEdit cujo alvo esteja fora das pastas permitidas: este projeto e a pasta do projeto UEFN em volta de `Content`, o repositório do kit, o cofre do segundo cérebro e os arquivos gerenciados pelo kit em `~/.claude`. Ele também recusa uma pasta nova ou uma cópia de um projeto dentro da pasta de projetos UEFN, e qualquer arquivo em Temp ou Downloads. As pastas permitidas ficam em um único arquivo, `Claude/config/path-roots.json` (tokens, sem caminhos da máquina); para permitir mais uma pasta, adicione-a a `permissions.additionalDirectories` em `.claude/settings.json`. Desligue-a para uma sessão com `UEFN_KIT_PATH_GUARD=0`.

**Isto é o melhor possível para o Bash.** Uma regra de Bash vê apenas o texto do comando. O hook verifica redirecionamentos (`>`, `>>`, `2>`), `cp`, `mv`, `copy`, `xcopy`, `robocopy`, `tee`, `touch`, `mkdir`, `sed -i`, `curl -o`, `wget -O`, `unzip -d`, `tar -C`, `git clone` e os comandos do PowerShell `Copy-Item`, `Move-Item`, `Out-File`, `Set-Content`. Ele não consegue ver um caminho montado a partir de uma variável, um arquivo escrito por um script (`python -c`, um arquivo `.py`) ou qualquer coisa que um programa decida escrever, e um alvo que ele não consegue deduzir do texto é deixado passar. É uma rede forte para erros honestos, não uma parede contra alguém determinado. Se o hook quebrar, a chamada passa (ele nunca bloqueia o trabalho por falhar). O kit doctor mostra uma linha "Path guard is on". A verificação em si leva menos de 1 ms; a maior parte dos cerca de 60 ms que uma chamada passa no hook é o Python iniciando.

## O gate diz "not assessed"

O `Claude/hooks/release_gate.py` termina com uma linha `NOT ASSESSED` e o código 2 quando não conseguiu olhar uma parte do projeto: a varredura do pacote nunca rodou, não há auditoria, ou uma linha de playtest não foi observada. Não é uma falha nem uma aprovação: rode `/audit`, preencha o `PLAYTEST.md` jogando e verifique de novo. A mesma palavra aparece na página Score para um critério que nenhuma tarefa mede, e no `/kit-doctor` para uma verificação que não pôde rodar.

## Verificando o Verse antes de um build

O `python Claude/hooks/verse_static.py` lê os arquivos Verse sem o editor e relata os erros que são certos a partir do texto: colchetes desbalanceados, tabs e espaços misturados, `@editable` em um `var`, `OnBegin` sem `<override>`, a mesma classe definida em dois arquivos e imports faltando (um aviso). Um resultado limpo não significa que o código compila: só o `/verse-check` (precisa do editor aberto) diz isso.

## O console mostra um status vermelho

A página não consegue chegar ao servidor local. Na ordem:

1. Abra o console como `http://127.0.0.1:8765/`, não como um arquivo do disco.
2. Inicie o servidor à mão em um terminal aberto no projeto:

```
powershell -ExecutionPolicy Bypass -File Claude\hooks\agent-console-server.ps1
```

ou, em qualquer sistema com Python 3:

```
python3 Claude/hooks/agent-console-server.py
```

3. Recarregue a página. Se você acabou de atualizar o kit com o servidor rodando, reinicie-o: ele não percebe mudanças de arquivos sozinho. Abrir uma nova sessão faz isso por você.

## O console fica quieto enquanto os agentes trabalham

Nada aparece até um agente de fato rodar. Se os agentes rodam e a página continua vazia, verifique se o `.claude/settings.json` do projeto ainda tem os hooks do kit, o que o `/kit-doctor` faz por você. Depois de uma atualização do Claude Code que renomeie a ferramenta interna de despacho, o console fica quieto do mesmo jeito até os hooks serem atualizados por uma atualização do kit.

## A rodada começa com 0 participantes depois que mudei referências

Uma referência (de device para device, widget, asset) ou uma lista de referências foi definida pelo MCP e o gerenciador do jogo perdeu a ligação: as configurações parecem boas, mas ninguém participa. O editor não relata erro. Abra o device e olhe os campos de referência; restaure-os à mão ou a partir de um ponto de restauração (`/restore-point`). De agora em diante, os agentes leem uma referência antes e depois de mudá-la e param se ela divergir (skill `mcp-tool-contracts`). Se você não pediu a mudança, peça ao agente para listar toda referência que escreveu (`/editor-changes`).

## O Claude perde o UEFN

O servidor do UEFN escuta em `http://127.0.0.1:8000/mcp` por padrão.

**O kit o recupera sozinho (v1.124.54).** Quando uma chamada MCP falha porque o servidor sumiu, a sessão espera até 8 minutos o UEFN responder de novo e então segue; se a conexão do próprio Claude Code continuar fechada, ela chama as ferramentas por `python Claude/hooks/uefn_mcp.py call`, uma conexão nova a cada vez. Uma sessão que tente encerrar a vez esperando por você por causa do MCP é mandada de volta ao trabalho (`uefn_mcp.py wait`, depois as tarefas que não precisam do editor). O que aconteceu está em `Claude/logs/mcp-reconnect.log`. `python Claude/hooks/uefn_mcp.py status` diz na hora se o servidor responde.

Se continuar fora, siga esta ordem:

1. **Alguma coisa está escutando na porta 8000?** No PowerShell: `Get-NetTCPConnection -LocalPort 8000 -State Listen`. Nenhum resultado significa que o servidor está desligado.
2. **Leia o Output Log do editor** procurando as linhas de inicialização do servidor. Um conflito de porta aparece ali.
3. **Ele escuta, mas não responde?** Rode `npx @modelcontextprotocol/inspector` e conecte em `http://127.0.0.1:8000/mcp` com o transporte Streamable HTTP. Se as ferramentas forem listadas, o servidor está bem e o problema é do lado do Claude: reinicie a sessão.
4. **Reinicie o servidor à mão** pelo console do editor: `ModelContextProtocol.StartServer`, opcionalmente com uma porta, como `ModelContextProtocol.StartServer 8000`.

## Há dois arquivos chamados settings.json

Eles são diferentes e nunca devem ser mesclados à mão. O `~/.claude/settings.json` é seu: as preferências do próprio Claude Code. O `<project>/.claude/settings.json` pertence àquele projeto: os hooks e permissões do kit. O Claude Code lê os dois e os combina. A tabela completa está em [Instalação completa](ch:install#two-files-called-settings-json).

## O modo auto continua bloqueando os scripts do próprio kit
Há um bloco opcional para o modo auto. Nada o adiciona sozinho: rode `python tools\auto_mode_block.py apply` se quiser. Ele diz à verificação de segurança do Claude Code qual pasta e quais scripts são seus, e que push e publicação continuam bloqueados ali. Mostra a diferença primeiro e só escreve se você digitar GO; as suas próprias entradas não são alteradas. Para confiar também em um projeto de teste, defina `DREAM_KIT_LAB` com a pasta `Content` dele antes de rodá-lo. Veja a diferença a qualquer momento com `python tools\auto_mode_block.py show` e retire o bloco com `python tools\auto_mode_block.py remove`. O bloco confia em scripts que os ajudantes podem editar, então leia-o antes de digitar GO. O `/kit-doctor` também aponta regras de permissão amplas demais, velhas ou que deixam um push passar.

## A página Knowledge de um produto Fab parece antiga, ou não tem a aba Checklist
O console que você está vendo foi iniciado antes da última atualização. Rode `update-my-profile.cmd` e depois inicie o console de novo com `fab_lab.py console <project> --foreground`: agora ele substitui sozinho um console antigo do mesmo produto. Aperte Ctrl+F5 no navegador.

## O console para sozinho
O hook SessionEnd (`Claude/hooks/agent-console-shutdown.ps1`) para o servidor do console e o guardião do pipeline somente quando a sessão que termina é a última interativa. Um worker headless (`claude -p`, ou uma sessão iniciada por um pacote) não para nada, e uma sessão interativa também não enquanto outra ainda está aberta. Para ver o que ele decidiu, crie um arquivo vazio `Claude/logs/shutdown-debug.on`, feche uma sessão e leia `Claude/logs/shutdown.log`: as linhas dizem `worker session: nothing stopped`, `left running: N other sessions` ou qual processo foi parado. Se o pipeline está desligado depois de um reinício, o `Claude/plan/NIGHT-LOG-<date>.md` tem uma linha dizendo que nenhum guardião estava vivo e que o `Claude/STOP` foi escrito: ligue o botão do pipeline na página Roadmap.

## Uma página do console não carrega, ou termina em uma página de erro
Desde a v1.124.122 o console envia cada página em pequenos pedaços, porque em alguns PCs Windows um único pedaço grande enviado para `127.0.0.1` chegava cortado e o navegador desistia depois de cerca de 20 segundos. Ele também se recusa a iniciar um segundo servidor em uma porta que já tem um, e as páginas sempre mostram a versão em `Claude/KIT-VERSION`. Um servidor iniciado antes da atualização ainda roda o código antigo: reinicie-o com `python Claude/hooks/console_restart.py` e aperte Ctrl+F5.

## A página What's new está vazia

Ela mostra o resumo da última release, enviado com o kit. Depois de uma release, rode `/kit-update --fetch` e abra uma nova sessão. As seções sobre colaboradores só se enchem quando chegam lições de outros criadores.

## Meu mapa aparece como "not published"

A página diz por quê. Os motivos usuais: o projeto não tem um código de ilha salvo, a Epic ainda não tem dados públicos sobre ele, ou não foi possível chegar à Epic. Veja [Comunidade](ch:community).

## Há algo errado com uma lição da comunidade

Use **Submit an issue** na página What's new. Veja [Comunidade](ch:community).

## O pipeline automático para nas ferramentas do editor

Uma sessão que ninguém acompanha (o pipeline inicia `claude -p`) para na primeira chamada ao editor que precisa da sua permissão, porque ninguém pode responder. Nas versões em que o editor oferece uma única ferramenta de acesso, toda chamada, inclusive leituras, passa por `mcp__unreal-mcp__call_tool`.

Para liberar, adicione isto em `permissions` de um arquivo de configurações (acrescente a linha à lista que você já tem, não substitua o arquivo):

```json
{ "permissions": { "allow": ["mcp__unreal-mcp__call_tool"] } }
```

- Apenas um projeto: `<project>/Content/.claude/settings.local.json`
- Todos os seus projetos: `~/.claude/settings.json`

Se a sua UEFN dá um nome a cada ferramenta (43.00), a regra para o servidor inteiro é `mcp__unreal-mcp`.

Em vez de editar o arquivo, você pode digitar `/permissions` no Claude Code, escolher Allow, adicionar a mesma regra e selecionar o projeto ou as configurações do usuário.

**Risco:** com essa regra, chamadas que alteram ou apagam coisas no nível rodam sem perguntar. As proteções do kit que recusam uma chamada continuam valendo nos projetos com o kit. Trabalhe em um mapa que você possa restaurar.

**Para desfazer:** apague a linha (ou remova a regra em `/permissions`) e inicie uma nova sessão.

> **Note** No Claude Code interativo não existe esse bloqueio: você está ali e responde ao pedido. Se não quiser adicionar a linha, faça de forma interativa o trabalho que usa o editor.

## Ainda travado?

Abra uma issue no [repositório do GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose) ou pergunte no [Discord](https://discord.gg/WXF9UgzvRX) do criador. Informe a versão do seu kit (mostrada no topo de cada página do console) e o que o `/kit-doctor` disse.
