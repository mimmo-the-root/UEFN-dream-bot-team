<!-- i18n: lang=pt-BR source=docs/manual/spending-fewer-tokens-with-mcp.md reviewed=no srcsha=ac6782ed83aa -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/spending-fewer-tokens-with-mcp.md">spending-fewer-tokens-with-mcp.md</a>.</em></p>

# Gastando menos tokens com MCP

As respostas do MCP do UEFN podem ser enormes. Uma única lista de tags sem filtro tem 2,87 milhões de caracteres, cerca de 718.000 tokens, em uma só resposta. Este capítulo diz como o kit mantém as respostas pequenas e quanto isso economizou quando foi medido em um editor ao vivo (release R16).

## O que o kit faz

| Mudança | O que faz por você |
|---|---|
| **Safe set** | 30 chamadas somente leitura comprovadas ao vivo no UEFN 43.00 estão congeladas em `data/mcp-golden.json`; `tools/mcp_golden.py` as repete, para que uma mudança sempre possa ser comparada com a mesma régua. |
| **Busca de receitas** | `tools/mcp_recipe.py find`, `show` e `schema` entregam primeiro os nomes (no máximo 10 linhas), para que um agente nunca carregue o arquivo de receitas inteiro. |
| **Biblioteca de scripts** | `Claude/mcp-scripts/` guarda 5 scripts (resumo de atores, lista de arquivos Verse, inventário de devices, informações de classe de widget, existência de assets). Uma chamada substitui várias e retorna JSON compacto. `tools/mcp_script.py NAME --arg ...` imprime um pronto para `execute_tool_script`. Esses arquivos estão no repositório do kit. |
| **Regra de filtro** | Os agentes nunca imprimem uma lista com mais de 20 linhas: filtram no script, ou pedem com um filtro, como uma tag pai, e retornam contagens. Três ou mais chamadas idênticas seguidas viram um script. |
| **Verificação prévia e freio de repetição** | Antes de uma chamada MCP, o hook verifica os argumentos obrigatórios e recusa localmente com uma linha curta de correção, e bloqueia a mesma chamada depois de uma rejeição. |

## O que foi medido (editor ao vivo, projeto root_example_lab, 2026-11-25 e 26)

| Medida | Antes | Depois | Mudança |
|---|---|---|---|
| Golden set, caracteres de resposta | 3,070,008 | 33,574 | -98.9% |
| Golden set, chamadas | 30 | 27 | 3 a menos |
| Cinco scripts contra as mesmas perguntas: chamadas | 52 | 5 | 47 a menos |
| Cinco scripts, caracteres (respostas mais texto de script enviado) | 185,086 | 9,658 | -94.8% |
| Resumir 15 atores (tarefa real), chamadas | 46 | 1 | 45 a menos |
| Resumir 15 atores, caracteres | 96,062 | 4,095 | -95.7% |
| Uma lista de tags, filtrada por tag pai | 2,871,529 | 8,056 | -99.7% |

Tokens são caracteres divididos por 4, uma estimativa: o console de tokens conta todas as sessões do PC, então o seu delta (934,210 na rodada de referência) é compartilhado e não é usado para o número por conjunto. O hook de verificação prévia e as regras dos agentes não foram medidos: foram incorporados depois da rodada ao vivo, então a economia deles **não foi medida**.

## Manter ou descartar

A regra era: manter uma mudança somente se os tokens caírem pelo menos 30% e toda chamada respondida continuar passando. Os scripts e a regra de filtro passam (-94.8% e -98.9%, 0 rejeitadas na comparação). A busca de receitas e o safe set são mantidos, não custam chamadas. A verificação prévia e o freio de repetição são mantidos por enquanto, o número deles **não foi medido**; as 10 chamadas do golden set que o servidor ainda rejeita precisam de assets de teste no laboratório.

O relatório completo, com cada número e sua fonte, é `docs/R16-MCP-TOKENS-REPORT.md`.
