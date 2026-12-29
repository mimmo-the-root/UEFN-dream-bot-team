<!-- i18n: lang=es-419 source=docs/manual/spending-fewer-tokens-with-mcp.md version=1.124.130 reviewed=no srcsha=ac6782ed83aa -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traducción automática: correcciones bienvenidas. Texto de referencia en inglés: <a href="../../../../docs/manual/spending-fewer-tokens-with-mcp.md">docs/manual/spending-fewer-tokens-with-mcp.md</a>.</em></p>

# Gastar menos tokens con MCP

Las respuestas de MCP de UEFN pueden ser enormes. Una lista de tags sin filtrar son 2.87 millones de caracteres, unos 718,000 tokens, en una sola respuesta. Este capítulo explica cómo el kit mantiene pequeñas las respuestas y cuánto se ahorró al medirlo en un editor en vivo (release R16).

## Lo que hace el kit

| Cambio | Qué hace por ti |
|---|---|
| **Conjunto seguro** | 30 llamadas de solo lectura probadas en vivo en UEFN 43.00 están congeladas en `data/mcp-golden.json`; `tools/mcp_golden.py` las repite, así que un cambio siempre se puede comparar con la misma vara de medir. |
| **Búsqueda de recetas** | `tools/mcp_recipe.py find`, `show` y `schema` dan primero los nombres (10 líneas como máximo), así que un agente nunca carga el archivo de recetas completo. |
| **Biblioteca de scripts** | `Claude/mcp-scripts/` contiene 5 scripts (resumen de actores, lista de archivos Verse, inventario de dispositivos, información de clases de widgets, existencia de assets). Una llamada sustituye a muchas y devuelve JSON compacto. `tools/mcp_script.py NAME --arg ...` imprime uno listo para `execute_tool_script`. Estos archivos están en el repositorio del kit. |
| **Regla de filtro** | Los agentes nunca imprimen una lista de más de 20 filas: filtran en el script, o preguntan con un filtro como una etiqueta padre, y devuelven recuentos. Tres o más llamadas idénticas seguidas se convierten en un script. |
| **Comprobación previa y freno de reintentos** | Antes de una llamada MCP, el hook comprueba los argumentos obligatorios y la rechaza en local con una línea corta de corrección, y bloquea la misma llamada tras un rechazo. |

## Qué se midió (editor en vivo, proyecto root_example_lab, 2026-11-25 y 26)

| Medida | Antes | Después | Cambio |
|---|---|---|---|
| Conjunto golden, caracteres de respuesta | 3,070,008 | 33,574 | -98.9% |
| Conjunto golden, llamadas | 30 | 27 | 3 menos |
| Cinco scripts frente a las mismas preguntas: llamadas | 52 | 5 | 47 menos |
| Cinco scripts, caracteres (respuestas más texto de script enviado) | 185,086 | 9,658 | -94.8% |
| Resumir 15 actores (tarea real), llamadas | 46 | 1 | 45 menos |
| Resumir 15 actores, caracteres | 96,062 | 4,095 | -95.7% |
| Una lista de tags, filtrada por etiqueta padre | 2,871,529 | 8,056 | -99.7% |

Los tokens son caracteres divididos entre 4, una estimación: la consola de tokens cuenta cada sesión del PC, así que su diferencia (934,210 para la ejecución de referencia) es compartida y no se usa para la cifra por conjunto. El hook de comprobación previa y las reglas de los agentes no se midieron: se integraron después de la ejecución en vivo, así que su propio ahorro **no está medido**.

## Mantener o descartar

La regla fue: mantener un cambio solo si los tokens bajan al menos un 30% y cada llamada respondida sigue pasando. Los scripts y la regla de filtro pasan (-94.8% y -98.9%, 0 rechazadas en la comparación). La búsqueda de recetas y el conjunto seguro se mantienen, no cuestan llamadas. La comprobación previa y el freno de reintentos se mantienen por ahora; su cifra **no está medida**; las 10 llamadas del conjunto golden que el servidor sigue rechazando necesitan assets de prueba en el Lab.

El informe completo con cada cifra y su fuente está en `docs/R16-MCP-TOKENS-REPORT.md`.
