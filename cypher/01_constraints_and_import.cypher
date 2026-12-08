// =============================================================
// 01 — Constraints, carga e normalização
// Projeto: Recomendador musical em grafo (Metalcore / Deathcore)
// Executar inteiro no Neo4j Browser, ou via cypher-shell.
// =============================================================

// -------------------------------------------------------------
// 1. Constraints de unicidade
// -------------------------------------------------------------
// Chave simples: o nome/ID identifica sozinho a entidade.
CREATE CONSTRAINT usuario_id IF NOT EXISTS
FOR (u:Usuario) REQUIRE u.id IS UNIQUE;

CREATE CONSTRAINT artista_nome IF NOT EXISTS
FOR (a:Artista) REQUIRE a.nome IS UNIQUE;

CREATE CONSTRAINT genero_nome IF NOT EXISTS
FOR (g:Genero) REQUIRE g.nome IS UNIQUE;

// Chave composta: "Animal" da Brand of Sacrifice e "Animals" do
// Architects são músicas diferentes; álbuns homônimos também existem.
// Por isso a unicidade de Album/Musica é (titulo + artista).
CREATE CONSTRAINT album_titulo_artista IF NOT EXISTS
FOR (al:Album) REQUIRE (al.titulo, al.artista) IS UNIQUE;

CREATE CONSTRAINT musica_titulo_artista IF NOT EXISTS
FOR (m:Musica) REQUIRE (m.titulo, m.artista) IS UNIQUE;

// -------------------------------------------------------------
// 2. Artistas + gêneros
// -------------------------------------------------------------
// "generos" vem como "Deathcore;Symphonic Deathcore" no CSV.
// split + UNWIND transforma a lista em uma aresta por gênero,
// sem precisar de colunas genero_1, genero_2, genero_3...
LOAD CSV WITH HEADERS FROM 'file:///artistas.csv' AS row
WITH row WHERE row.artista IS NOT NULL
MERGE (a:Artista {nome: trim(row.artista)})
SET a.pais         = trim(row.pais),
    a.estilo_vocal = trim(row.estilo_vocal)
WITH a, split(row.generos, ';') AS lista
UNWIND lista AS gen
WITH a, trim(gen) AS nome_genero
WHERE nome_genero <> ''
MERGE (g:Genero {nome: nome_genero})
MERGE (a)-[:PERTENCE_A]->(g);

// -------------------------------------------------------------
// 3. Álbuns e músicas
// -------------------------------------------------------------
LOAD CSV WITH HEADERS FROM 'file:///musicas.csv' AS row
WITH row WHERE row.titulo IS NOT NULL
MATCH (a:Artista {nome: trim(row.artista)})
MERGE (al:Album {titulo: trim(row.album), artista: trim(row.artista)})
  ON CREATE SET al.ano = toInteger(row.ano)
MERGE (m:Musica {titulo: trim(row.titulo), artista: trim(row.artista)})
  ON CREATE SET m.duracao_seg = toInteger(row.duracao_seg),
                m.ano         = toInteger(row.ano)
MERGE (a)-[:LANCOU]->(al)
MERGE (al)-[:CONTEM]->(m);

// -------------------------------------------------------------
// 4. Usuários + interações (:OUVIU)
// -------------------------------------------------------------
LOAD CSV WITH HEADERS FROM 'file:///interacoes.csv' AS row
MERGE (u:Usuario {id: toInteger(row.usuario_id)})
SET u.nome = trim(row.usuario_nome)
WITH u, row
MATCH (m:Musica {titulo: trim(row.musica), artista: trim(row.artista)})
MERGE (u)-[r:OUVIU]->(m)
SET r.nota          = toInteger(row.nota),
    r.vezes_ouvido  = toInteger(row.vezes_ouvido);

// -------------------------------------------------------------
// 5. Relacionamento derivado (:SEGUE)
// -------------------------------------------------------------
// "Segue" não é digitado à mão: é inferido do histórico.
// Quem ouviu muito (>= 30 plays) e gostou (média >= 4) vira seguidor.
MATCH (u:Usuario)-[r:OUVIU]->(:Musica)<-[:CONTEM]-(:Album)<-[:LANCOU]-(a:Artista)
WITH u, a, sum(r.vezes_ouvido) AS plays, avg(r.nota) AS media
WHERE plays >= 30 AND media >= 4
MERGE (u)-[s:SEGUE]->(a)
SET s.plays      = plays,
    s.media_nota = round(media, 2);

// -------------------------------------------------------------
// 6. Verificação rápida da carga
// -------------------------------------------------------------
MATCH (n)
RETURN labels(n)[0] AS tipo, count(*) AS total
ORDER BY total DESC;
