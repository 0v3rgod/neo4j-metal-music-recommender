# 🎸 Recomendador Musical em Grafo — Metalcore & Deathcore (Neo4j)

![Neo4j](https://img.shields.io/badge/Neo4j-5.26-008CC1?logo=neo4j&logoColor=white)
![Cypher](https://img.shields.io/badge/Cypher-5.x-4A90D9)
![Docker](https://img.shields.io/badge/Docker-compose-2496ED?logo=docker&logoColor=white)
![DIO](https://img.shields.io/badge/Desafio-DIO-E94D5F)

Projeto do desafio de **Banco de Dados em Grafos** da [DIO](https://dio.me): modelar um
recorte de escuta real (Deathcore, Metalcore, Progressive/Djent, Post-Hardcore, Nu/Modern
Metal e Hardcore) em um grafo e usar travessia de caminhos para recomendar bandas.

O dataset não é fictício: são 84 bandas da minha própria lista, com subgênero, país e
estilo vocal, mais 4 perfis de ouvintes e o histórico de audição deles.

---

## 🎯 O problema: por que um grafo e não uma tabela?

A pergunta que o projeto responde é:

> *"Quais bandas pertencem aos subgêneros que eu mais ouço, ponderando o quanto eu gosto
> de cada um, e que eu ainda não conheço?"*

Num modelo relacional isso vira uma escada de `JOIN`s (`usuario → interacao → musica →
album → artista → artista_genero → genero`) com `NOT IN` e `GROUP BY` aninhado. Pior: se
uma banda pertence a 3 gêneros, aparece 3 vezes e precisa de `DISTINCT` em todo lugar.

No grafo, **gênero é um nó**, não uma coluna. Isso tem três consequências práticas:

| Problema | Relacional | Grafo |
|---|---|---|
| Banda em vários subgêneros | tabela pivô + `JOIN` triplo | aresta `:PERTENCE_A` (quantas precisar) |
| "Bandas parecidas com o que eu ouço" | `JOIN` + `NOT IN` + `GROUP BY` | travessia de 4 saltos |
| "Que gênero conecta duas cenas?" | difícil de expressar | caminho de 2 saltos |
| Novo subgênero | migração de schema | só um `MERGE` |

---

## 🧠 Modelo do grafo

```mermaid
graph LR
    U["(:Usuario)<br/>id, nome"]
    A["(:Artista)<br/>nome, pais, estilo_vocal"]
    AL["(:Album)<br/>titulo, artista, ano"]
    M["(:Musica)<br/>titulo, artista, duracao_seg"]
    G["(:Genero)<br/>nome"]

    U -->|"OUVIU<br/>nota, vezes_ouvido"| M
    U -->|"SEGUE<br/>plays, media_nota"| A
    A -->|LANCOU| AL
    AL -->|CONTEM| M
    A -->|PERTENCE_A| G
```

### Nós

| Label | Chave de unicidade | Propriedades |
|---|---|---|
| `:Usuario` | `id` | `nome` |
| `:Artista` | `nome` | `pais`, `estilo_vocal` |
| `:Album` | `(titulo, artista)` | `ano` |
| `:Musica` | `(titulo, artista)` | `duracao_seg`, `ano` |
| `:Genero` | `nome` | — |

### Arestas

| Relação | Direção | Propriedades | Origem |
|---|---|---|---|
| `:OUVIU` | Usuario → Musica | `nota` (1–5), `vezes_ouvido` | CSV `interacoes.csv` |
| `:SEGUE` | Usuario → Artista | `plays`, `media_nota` | **derivada** das interações |
| `:LANCOU` | Artista → Album | — | CSV `musicas.csv` |
| `:CONTEM` | Album → Musica | — | CSV `musicas.csv` |
| `:PERTENCE_A` | Artista → Genero | — | CSV `artistas.csv` (campo `;`) |

> **`:SEGUE` não é digitado à mão.** Ele é calculado: se um usuário tem ≥ 30 plays e média
> ≥ 4 com as músicas de uma banda, ele "segue" essa banda. Ou seja, o grafo aprende uma
> relação que ninguém cadastrou — isso é o tipo de coisa que só faz sentido num grafo.

---

## 📊 O dataset

| Nó | Total |
|---|---|
| Artistas | **84** |
| Músicas | **72** |
| Álbuns | **67** |
| Gêneros | **26** |
| Usuários | **4** |

| Relação | Total |
|---|---|
| `:PERTENCE_A` | 157 |
| `:CONTEM` | 72 |
| `:LANCOU` | 67 |
| `:OUVIU` | 38 |
| `:SEGUE` (derivada) | 12 |

Distribuição por gênero (bandas):

```
Metalcore              44      Symphonic Deathcore     6
Post-Hardcore          30      Djent                   4
Deathcore              23      Melodic Metalcore       3
Progressive Metalcore  10      Technical Deathcore     2
Alternative Metal       9      Melodic Death Metal     2
Nu-Metalcore            7      + 15 gêneros de nicho
```

---

## 📁 Estrutura do repositório

```
neo4j-metal-music-recommender/
├── README.md
├── docker-compose.yml
├── data/
│   ├── artistas.csv          # banda, país, vocal, gêneros (separados por ;)
│   ├── musicas.csv           # música, álbum, ano, duração, banda
│   └── interacoes.csv        # usuário, banda, música, nota, plays
├── cypher/
│   ├── 01_constraints_and_import.cypher
│   ├── 02_recommendation_queries.cypher
│   └── 03_quality_checks.cypher
├── scripts/
│   ├── load.sh               # roda os 3 scripts em sequência
│   └── export_figures.py     # gera as imagens a partir do banco
└── assets/
    ├── schema.png            # modelo do grafo
    ├── subgrafo_usuario1.png # resultado real da Q4
    └── grafo_completo.png    # os 253 nós em clusters
```

---

## 🚀 Como rodar

### Opção A — Docker (local)

```bash
docker compose up -d
./scripts/load.sh
```

Abra <http://localhost:7474>, conecte com `neo4j` / `senha12345` e rode:

```cypher
CALL db.schema.visualization();
```

### Opção B — Neo4j AuraDB (sem instalar nada)

1. Crie uma instância gratuita em <https://neo4j.com/cloud/aura/>.
2. No Neo4j Browser da Aura, use **`LOAD CSV` com URL**, trocando o caminho nos scripts:
   ```cypher
   LOAD CSV WITH HEADERS FROM 'https://raw.githubusercontent.com/<user>/<repo>/main/data/artistas.csv' AS row
   ```
3. Cole o conteúdo de `cypher/01_constraints_and_import.cypher` (com as URLs ajustadas).

> Os arquivos CSV são pequenos e públicos de propósito: qualquer avaliador consegue rodar
> o projeto sem baixar nada.

### Opção C — rodar só as queries

O arquivo `02_recommendation_queries.cypher` funciona em qualquer instância que já tenha o
dataset carregado. Cada query é independente e comentada.

### Regenerar as figuras

As imagens de `assets/` saem direto do banco, sem print de tela:

```bash
python3 scripts/export_figures.py                 # escreve os .svg
for f in schema subgrafo_usuario1 grafo_completo; do
  rsvg-convert -o "assets/$f.png" "assets/$f.svg"
done
```

O script só usa a biblioteca padrão do Python (`urllib`) — não precisa instalar nada.

---

## 📈 Queries de negócio

### Q1 — Recomendação por subgênero ponderado

O score não é só "quantos gêneros em comum". Ele pesa **o quanto o usuário ouve** cada
gênero (`plays`) e **o quanto gostou** (`nota média`). Um gênero que ele ama vale mais que
um que ele ouviu de passagem.

```cypher
MATCH (u:Usuario {id: 1})-[r:OUVIU]->(:Musica)<-[:CONTEM]-(:Album)<-[:LANCOU]-(ouvido:Artista)
      -[:PERTENCE_A]->(g:Genero)
WHERE r.nota >= 4
WITH g,
     count(DISTINCT ouvido) AS artistas_ouvidos,
     avg(r.nota)            AS nota_media,
     sum(r.vezes_ouvido)    AS plays
MATCH (sugerido:Artista)-[:PERTENCE_A]->(g)
WHERE NOT EXISTS {
    MATCH (u)-[:OUVIU]->(:Musica)<-[:CONTEM]-(:Album)<-[:LANCOU]-(sugerido)
  }
WITH sugerido,
     collect(DISTINCT g.nome) AS generos_em_comum,
     count(DISTINCT g)        AS forca_conexao,
     sum(plays * nota_media)  AS afinidade
RETURN sugerido.nome AS artista_sugerido,
       sugerido.pais AS pais,
       generos_em_comum,
       forca_conexao,
       round(afinidade) AS score_afinidade
ORDER BY score_afinidade DESC
LIMIT 15;
```

Resultado real para o usuário `id: 1`:

| artista_sugerido | pais | generos_em_comum | forca | score |
|---|---|---|---|---|
| Kingdom of Giants | EUA | Metalcore, Progressive Metalcore | 2 | 1656 |
| Asking Alexandria | Reino Unido | Metalcore, Post-Hardcore | 2 | 1434 |
| Aviana | Suécia | Metalcore, Post-Hardcore | 2 | 1434 |
| Beartooth | EUA | Metalcore, Post-Hardcore | 2 | 1434 |
| Landmvrks | França | Metalcore, Post-Hardcore | 2 | 1434 |
| I Prevail | EUA | Metalcore, Post-Hardcore | 2 | 1434 |

Repare que **Kingdom of Giants** sobe acima das outras: ele é Progressive Metalcore, e esse
gênero tem menos bandas no dataset — mas o usuário ouve muito dele. O peso relativo do
gênero aparece no score, não só a contagem de conexões.

### Q2 — Filtragem colaborativa ("quem ouve X também ouve Y")

```cypher
MATCH (u1:Usuario {id: 1})-[:OUVIU]->(comum:Musica)<-[:OUVIU]-(u2:Usuario)
WHERE u1 <> u2
WITH u1, u2, count(DISTINCT comum) AS musicas_em_comum
MATCH (u2)-[r2:OUVIU]->(m:Musica)<-[:CONTEM]-(:Album)<-[:LANCOU]-(a:Artista)
WHERE NOT EXISTS { MATCH (u1)-[:OUVIU]->(m) }
  AND r2.nota >= 4
RETURN m.titulo AS musica_sugerida,
       a.nome AS artista,
       collect(DISTINCT u2.nome) AS recomendado_por,
       count(DISTINCT u2) AS usuarios_em_comum,
       sum(musicas_em_comum) AS similaridade,
       round(avg(r2.nota), 2) AS media
ORDER BY usuarios_em_comum DESC, similaridade DESC
LIMIT 15;
```

| musica_sugerida | artista | recomendado_por | similaridade | media |
|---|---|---|---|---|
| Just Pretend | Bad Omens | Mariana | 3 | 5.0 |
| Reign of Darkness | Thy Art Is Murder | Lucas | 3 | 5.0 |
| Neon Grave | Dayseeker | Mariana | 3 | 5.0 |
| Suffocate | Knocked Loose | Lucas | 3 | 5.0 |
| Animal | Brand of Sacrifice | Lucas | 3 | 5.0 |

### Q3 — "Pontes sonoras": bandas que conectam duas cenas

```cypher
MATCH (a:Artista)-[:PERTENCE_A]->(g1:Genero),
      (a)-[:PERTENCE_A]->(g2:Genero)
WHERE g1.nome < g2.nome
RETURN a.nome AS banda_ponte, g1.nome AS genero_a, g2.nome AS genero_b
ORDER BY banda_ponte;
```

Exemplos que saem da consulta:

| banda_ponte | genero_a | genero_b |
|---|---|---|
| A Day to Remember | Easycore | Post-Hardcore |
| As I Lay Dying | Melodic Death Metal | Metalcore |
| Darko US | Deathcore | Nu-Metalcore |
| Make Them Suffer | Deathcore | Metalcore |
| Northlane | Industrial Metal | Progressive Metalcore |
| Tesseract | Djent | Progressive Metal |

É a consulta que responde *"qual banda é a porta de entrada entre dois mundos?"* — e é
impossível de escrever com a mesma clareza num schema relacional normalizado.

### Q4 — Subgrafo para visualização

```cypher
MATCH p = (u:Usuario {id: 1})-[:OUVIU]->(m:Musica)<-[:CONTEM]-(al:Album)
          <-[:LANCOU]-(a:Artista)-[:PERTENCE_A]->(g:Genero)
RETURN p LIMIT 40;
```

![Subgrafo do usuário 1 — 14 músicas, 14 álbuns, 13 artistas e 10 gêneros](assets/subgrafo_usuario1.png)

A imagem acima **não é mockup**: é o resultado real dessa consulta, extraído do banco e
renderizado por `scripts/export_figures.py`. Cada coluna é um salto da travessia, e as
linhas mostram por quais caminhos o grafo chegou em cada gênero.

---

## 🔭 Como ver o grafo inteiro

No Neo4j Browser (<http://localhost:7474>):

```cypher
// 1. o esquema: só o modelo, sem dados
CALL db.schema.visualization();

// 2. tudo de uma vez — 253 nós
MATCH (n) RETURN n;

// 3. com as relações (é o que desenha as linhas)
MATCH p = ()-->() RETURN p LIMIT 300;

// 4. um pedaço por vez, que é o que rende imagem legível
MATCH p = (:Artista)-[:PERTENCE_A]->(:Genero) RETURN p;
```

Com 253 nós e 346 arestas, o `MATCH (n) RETURN n` vira um novelo: o Browser não faz
layout por cluster, então tudo se empilha no centro. Para ler de verdade, filtre por
label ou use o **Neo4j Bloom** / **Neo4j Explore** (na Aura), que agrupam por categoria.

A figura abaixo é o grafo inteiro com layout em clusters por label — cada nó tem o
tamanho proporcional ao seu grau:

![Grafo completo: 253 nós e 346 arestas, agrupados por label](assets/grafo_completo.png)

Dá para ler a estrutura do dataset só de olhar: **Metalcore** e **Post-Hardcore** são os
gêneros com mais bandas (nós maiores), e o cluster de Artista é o mais denso porque cada
banda se liga a álbuns e a gêneros ao mesmo tempo.

---

## 🔍 Checagens de qualidade (`03_quality_checks.cypher`)

O repositório audita o próprio dataset. Hoje ele acusa:

| Checagem | Resultado |
|---|---|
| Artistas com metadados `n/d` | 3 (`President`, `Sace6`, `Rev3rent`) |
| Músicas órfãs (sem álbum/artista) | 0 ✅ |
| Artistas sem música no catálogo | 25 |
| Gêneros com 1 banda só | 15 |
| Possíveis nomes duplicados | 0 ✅ |

**Por que 25 artistas sem música não é bug:** a recomendação (Q1) acontece no nível de
*Artista*, não de música. O catálogo de faixas é uma amostra; os artistas restantes já
existem como nós para que a recomendação por gênero funcione antes de o catálogo estar
completo. É uma decisão de modelagem, não uma lacuna de carga.

---

## 🩹 Cicatrizes de projeto (o que quebrou de verdade)

Esta é a parte que nenhum tutorial conta. Tudo abaixo aconteceu durante a construção.

### 1. `CREATE CONSTRAINT` não aceita dois nós com o mesmo título

A primeira versão usava `REQUIRE m.titulo IS UNIQUE` para `:Musica`. Errado: "Animal"
(Brand of Sacrifice) e "Animals" (Architects) já são títulos distintos, mas **duas bandas
podem ter música com o mesmo nome**. A correção foi chave composta:

```cypher
CREATE CONSTRAINT musica_titulo_artista IF NOT EXISTS
FOR (m:Musica) REQUIRE (m.titulo, m.artista) IS UNIQUE;
```

O `MERGE` também passou a usar as duas propriedades — se não, a segunda banda sobrescreveria
a música da primeira.

### 2. `SET` seguido de `MATCH` sem `WITH` quebra a query inteira

O Cypher exige `WITH` entre uma cláusula de escrita (`SET`, `MERGE`, `CREATE`) e um novo
`MATCH`. O erro foi `WITH is required between SET and MATCH`. Bastou um `;` no fim da seção
para separar as duas queries — mas o erro apontava a linha errada, o que custou tempo.

### 3. A lista original tinha nomes duplicados e corrompidos

Antes da carga havia:

- `Sleep / While She Sleeps` — duas bandas coladas num campo só (virou `While She Sleeps`);
- `Humanity's Lsat Breath` — typo (virou `Humanity's Last Breath`);
- `The Devil Wear Prada` — faltava o "s" (virou `The Devil Wears Prada`);
- `BMTH`, `ADTR`, `MIW` — siglas misturadas com nomes completos.

Sem normalizar antes, o `MERGE` cria **nós duplicados** e as recomendações se fragmentam
entre eles. A regra adotada: **nome completo oficial, sempre**, e sigla nunca entra no CSV.

### 4. Gêneros eram strings repetidas, não entidades

O campo `generos` guarda `"Deathcore;Symphonic Deathcore"`. Se eu usasse `genero_1`,
`genero_2`, `genero_3`, uma banda com 4 estilos quebraria o CSV. A solução:

```cypher
WITH a, split(row.generos, ';') AS lista
UNWIND lista AS gen
MERGE (g:Genero {nome: trim(gen)})
MERGE (a)-[:PERTENCE_A]->(g);
```

`UNWIND` transforma a lista em uma aresta por gênero, e o `MERGE` no `:Genero` garante que
bandas da mesma cena apontem para o **mesmo nó** — é isso que faz a ponte entre cenas
funcionar na Q3.

### 5. O container tomou posse dos meus CSVs

O entrypoint da imagem oficial roda como `neo4j` (uid 7474) e faz `chown` no diretório de
import. Resultado: os CSVs no host ficaram com dono `7474` e o `git` passou a reclamar.
O `scripts/load.sh` devolve a posse no final:

```bash
docker exec -u 0 neo4j-metal chown -R "$(id -u):$(id -g)" /var/lib/neo4j/import
```

Junto com isso, o diretório `data/` precisa ser **755**. Se ficar `700`, o Neo4j não
consegue atravessar e o `LOAD CSV` falha com `Couldn't load the external resource`.

### 6. `docker compose` e o erro `veth ... operation not supported`

Neste kernel o Docker não consegue criar o par `veth` da rede bridge. O contorno é rodar
sem rede isolada:

```bash
docker run -d --name neo4j-metal --network host \
  -e NEO4J_AUTH=neo4j/senha12345 \
  -v "$PWD/data":/var/lib/neo4j/import \
  -v neo4j_metal_data:/data neo4j:5.26-community
```

Se o `docker compose up -d` funcionar na sua máquina, ignore este item.

### 7. `cypher-shell -f -` não existe

Tentar ler o script da entrada padrão com `-f -` devolve `(No such file or directory)`.
O correto é redirecionar a entrada:

```bash
docker exec -i neo4j-metal cypher-shell -u neo4j -p senha12345 < cypher/01_constraints_and_import.cypher
```

### 8. `:SEGUE` derivado duplica se você usar `CREATE`

A primeira versão do passo 5 usava `CREATE (u)-[:SEGUE]->(a)`. Rodar o script duas vezes
duplicava as relações. Com `MERGE` + `SET`, reexecutar é seguro — e o script inteiro é
idempotente. **Regra do projeto: nenhum `CREATE` na carga, só `MERGE`.**

---

## 🧭 Próximos passos

- [ ] Ampliar o catálogo de faixas para os 25 artistas hoje "sem música"
- [ ] Modelar participações especiais (`:PARTICIPA_EM`) — ex.: Poppy em *Suffocate*
- [ ] Adicionar `:OUVIU` com timestamp para recomendação sensível ao tempo
- [ ] Exportar o grafo com `apoc.export.graphml` e visualizar no Gephi
- [ ] Trocar a senha padrão antes de expor a instância

---

## 👤 Autor

**Taylor Soares** — [@0v3rgod](https://github.com/0v3rgod)

Projeto desenvolvido para o desafio de Banco de Dados em Grafos da
[Digital Innovation One](https://dio.me).

## 📄 Licença

MIT — use, fork, quebre e conserte.
