# assets

Prints para o README. Sugestão de capturas:

| Arquivo | O que capturar | Como gerar |
|---|---|---|
| `schema.png` | diagrama do modelo | `CALL db.schema.visualization();` no Neo4j Browser |
| `query_recomendacao.png` | grafo da recomendação | rodar a Q4 (`MATCH p = ... RETURN p LIMIT 40`) e exportar a visualização |
| `query_resultado.png` | tabela da Q1 | rodar a Q1 e capturar o painel de tabela |

No Neo4j Browser, o botão de câmera no canto da visualização exporta PNG direto.
