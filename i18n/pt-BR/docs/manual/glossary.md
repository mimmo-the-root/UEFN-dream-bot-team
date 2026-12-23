<!-- i18n: lang=pt-BR source=docs/manual/glossary.md reviewed=no srcsha=d761d39a07a4 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/glossary.md">glossary.md</a>.</em></p>

# Glossário

Definições curtas das palavras que este manual usa.

## ***anonymized***
A palavra que o kit escreve no lugar de um identificador pessoal (um nome de usuário do Windows, um e-mail, um caminho da pasta pessoal) em relatórios, documentos e logs, seguindo o princípio de minimização de dados do GDPR (Regulation (EU) 2016/679). Em assets binários, o nome é sobrescrito com asteriscos do mesmo comprimento. Vale somente para os seus próprios arquivos, nunca para assets criados pela Epic.

## Agente
Um ajudante com um trabalho restrito e as próprias instruções, por exemplo o coder ou o agente de QA. Os agentes são arquivos em `~/.claude/agents/`. Veja [Sua equipe](ch:your-team).

## Aura
A cor de destaque do console (seis opções, escolhidas com pequenos cubos abaixo do título). As cores de status nunca fazem parte dela.

## Blueprint
O que o kit aprendeu sobre como um mapa do seu tipo é construído: layout, ciclo de jogo, devices e suas ligações, regras com números observados, ordem de construção. Guardado dentro da skill de gênero e reescrito quando o seu mapa muda.

## Console
A página web local, em `http://127.0.0.1:8765/`, que mostra os agentes trabalhando. Veja [O console](ch:the-console).

## Constituição
As regras de uma página de um jogo, escritas pelo `/game-plan` em `CONSTITUTION.md`: princípios com o seu motivo, palavras proibidas, nomes e orçamento, e o bloco de autocorreção. Um plano ou tarefa que a viole é um achado CRITICAL. Veja [Da ideia a um jogo jogável](ch:from-idea-to-game).

## Pasta Content
A pasta `Content/` de um projeto UEFN. O Claude Code é iniciado aqui, e os arquivos de projeto do kit ficam dentro dela.

## Curador
Uma etapa do pipeline da comunidade que propõe quais lições promover. O mantenedor valida cada proposta antes de uma release. Veja [Comunidade](ch:community).

## Doctor
`/kit-doctor`, um comando que verifica a saúde dos arquivos do kit de um projeto.

## Drift
O botão do console que deixa a Aura passar sozinha, aos poucos, de uma cor para a próxima.

## Cinco necessidades
O que o `/kit-doctor` verifica em um projeto: instruções, estado, verificação, escopo e passagem de bastão.

## Game spec
`GAME-SPEC.md`, escrito pelo `/spec`: a ideia, o ciclo, as histórias, os critérios de sucesso e os riscos. Diz o que o jogo é e por quê, nunca como é construído. Não é o mesmo que o `SPEC.md`, que é deduzido do código existente.

## Gênero
Um dos gêneros oficiais do Discover da Epic. O kit pede que você confirme o gênero e o tipo de mapa antes de salvar qualquer coisa.

## Hook
Um comando que o Claude Code roda sozinho quando um evento acontece, como o fim de um playtest.

## Kit
Este pacote inteiro: agentes, skills, regras, estrutura de projeto e console.

## Lição
Uma coisa curta e geral aprendida com um mapa, com um nível de confiança. Você aprova, edita ou rejeita cada uma. Veja [Skills e lições](ch:skills-and-lessons).

## Ciclo (MVP)
O jogo mínimo jogável em cinco linhas: Ação, Regra, Recompensa, Fim, Replay (por que você joga de novo). A primeira história da especificação é o próprio ciclo.

## Tipo de mapa
Um nome livre para o tipo de mapa dentro de um gênero, como pillars ou checkpoint-race.

## MCP
Model Context Protocol, o modo como o Claude fala com um editor UEFN em execução. O servidor escuta na porta 8000. Veja [O motor MCP](ch:mcp-engine).

## Demo piloto
Chicken Roundup, um exemplo completo (especificação, constituição, plano, tarefas, lista de playtest) entregue com o kit. O `/demo` (ou `/demo --auto`) o executa em um projeto de teste novo e vazio, nunca no seu mapa de verdade.

## Onda de pixels
Uma onda curta de pequenos cubos translúcidos que passa sobre um painel quando os dados dele mudam.

## Plano
`PLAN.md`, escrito pelo `/game-plan`: por história, os devices, arquivos Verse, assets, passos manuais, ordem de construção e a tarefa que reduz cada risco.

## Plano primeiro
A regra de que nenhum código é escrito antes de uma tarefa com critérios de aceitação estar aberta no `ROADMAP.md`.

## Mapa publicado
Um mapa que tem um código de ilha do lado da Epic. Somente lições de um mapa publicado podem ser compartilhadas com a comunidade.

## Prontidão
Um número honesto de 0 a 100 na página Score: somente trabalho comprovado conta.

## Receita
Como reconstruir algo (um device, uma mecânica, um modelo de mapa, um material), passo a passo, com o seu código Verse. Não é a mesma coisa que uma lição: uma lição é uma regra curta. Veja [Comunidade](ch:community).

## Ponto de restauração
Um instantâneo do seu código Verse e dos documentos, feito com `/restore-point`.

## Segundo cérebro
Uma pasta de arquivos de texto simples (um cofre do Obsidian) fora de qualquer projeto, mantida pelo `second-brain-librarian`. Guarda o que funcionou, o que não funcionou, as lições e o próprio conhecimento do kit, e todos os projetos a leem. Desligada até você informar uma pasta. Veja [O segundo cérebro](ch:the-second-brain).

## Hot cache
`wiki/hot.md` no segundo cérebro: uma dúzia de linhas sobre no que você está trabalhando, o que mudou por último e o que ainda está em aberto. É a primeira coisa lida em cada sessão.

## Autocorreção
O kit corrige sozinho bugs pequenos, somente os da lista fechada na constituição (3 tentativas por bug, 10 por sessão, com um ponto de restauração e um desfazer). Qualquer coisa maior é perguntada antes.

## Skill
Uma pasta de conhecimento que o Claude lê somente quando uma tarefa precisa. Veja [Catálogo de skills](ch:skill-catalog).

## Fontes consultadas
A seção da especificação e do plano que lista o que a etapa de estudo usou (segundo cérebro, lições de gênero, skills, receitas). "Nada encontrado" é uma resposta honesta.

## UEFN
Unreal Editor for Fortnite.

## Verse
A linguagem de programação do UEFN.
