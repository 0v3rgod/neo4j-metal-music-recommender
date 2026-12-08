# assets

As figuras são **geradas a partir do banco**, não capturadas na mão.

| Arquivo | Conteúdo | Gerado por |
|---|---|---|
| `schema.svg` / `schema.png` | modelo do grafo (nós, arestas, chaves) | `scripts/export_figures.py` |
| `subgrafo_usuario1.svg` / `.png` | resultado real da Q4 para o usuário 1 | `scripts/export_figures.py` |
| `grafo_completo.svg` / `.png` | os 253 nós, em clusters por label | `scripts/export_figures.py` |

```bash
python3 scripts/export_figures.py
rsvg-convert -o assets/schema.png assets/schema.svg
rsvg-convert -o assets/subgrafo_usuario1.png assets/subgrafo_usuario1.svg
```

Se quiser o print clássico do Neo4j Browser (útil para a entrega na DIO), rode
`CALL db.schema.visualization();` em <http://localhost:7474> e use o botão de câmera.
