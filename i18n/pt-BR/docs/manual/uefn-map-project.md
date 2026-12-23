<!-- i18n: lang=pt-BR source=docs/manual/uefn-map-project.md reviewed=no srcsha=ea79b8d67359 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Tradução automática: correções são bem-vindas. Texto de referência em inglês: <a href="../../../../docs/manual/uefn-map-project.md">uefn-map-project.md</a>.</em></p>

# Um projeto de mapa UEFN

O que o kit coloca em um projeto que é um **mapa** (uma ilha que você vai jogar e publicar) e quais documentos ele produz.

## Configurando

Abra uma sessão a partir da pasta `Content` do projeto. Se o projeto ainda não tem o kit, o kit pergunta se é um mapa ou um produto Fab. Responda **map** e ele mostra quantos arquivos copiaria, pede o seu sim, copia o conteúdo de `project-template/` para `Content/` (nunca sobrescrevendo um arquivo que já existe) e executa os passos de configuração. Os hooks começam a funcionar a partir da próxima sessão. O modo manual está no *Início rápido*.

## Aprendendo com o mapa

O kit lê o código Verse, os documentos e os devices a cada início de sessão. Para fazer isso agora mesmo, aperte **Learn from this map** na página Knowledge: o kit prepara sozinho as receitas dos seus devices e mecânicas, e o agente termina o aprendizado no final da próxima resposta (blueprint e lições de como fazer). Você aprova o resultado na aba *To approve*.

## O que há no projeto

| Onde | O quê |
|---|---|
| `CLAUDE.md` | A identidade do projeto e as regras que os agentes seguem. |
| `.claude/` | Comandos (`/verse-check`, `/handoff`, `/devlog`, `/jam-check`, `/concept-card` e outros) e os comandos seguros pré-aprovados. |
| `Claude/hooks/` | Os scripts e as páginas do console. Atualizados pelo próprio kit. |
| `Claude/docs/` | Os documentos do próprio projeto, listados abaixo. São SEUS dados: o kit nunca os sobrescreve. |
| `Claude/logs/` | Logs: mudanças de Verse, erros de build, eventos do console. |

## Os documentos que o kit produz

- **`SPEC.md`**: o que o mapa é e como funciona.
- **`ROADMAP.md`** e **`STATUS.md`**: o plano e onde você está nele.
- **`BUGS.md`**: problemas conhecidos, com os resolvidos condensados.
- **`RETENTION-NOTES.md`**, **`RELEASE-READINESS.md`**, **`TEST-PLAN.md`**, **`DESIGN-SYSTEM.md`**, **`DEPENDENCY-MAP.md`**: preenchidos conforme o trabalho precisa deles.
- **`map/`**: um mapa do seu código Verse e dos devices que os agentes leem em vez do projeto inteiro.
- **`HANDOFF.md`**: escrito pelo `/handoff` para a próxima sessão.
- **`concept-card.md`** e **`devlog.md`**: escritos por `/concept-card` e `/devlog`, úteis principalmente para uma jam.
- **`archive/`**: entradas antigas de status e histórico antigo de cabeçalhos movidos para fora dos arquivos que os agentes leem.

## Os arquivos Verse

Todo arquivo Verse começa com o seu nome, um resumo em inglês sempre atualizado e a data e versão reais. Nenhum histórico de mudanças fica no arquivo: cada mudança é uma linha em `Claude/logs/verse-changes.jsonl`.

## Por que o kit mora dentro do projeto

`Content` é a pasta que o UEFN sincroniza, então documentos e logs viajam com o projeto quando você troca de computador. Um mapa é seu para publicar, então ter os arquivos do kit nele é inofensivo. É exatamente o que NÃO vale para um produto Fab: veja o próximo capítulo.
