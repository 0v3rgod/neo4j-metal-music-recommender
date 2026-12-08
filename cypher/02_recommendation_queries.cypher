// =============================================================
// 02 — Queries de negócio
// Rodar depois do 01_constraints_and_import.cypher
// =============================================================

// -------------------------------------------------------------
// Q1 — Recomendação por subgênero compartilhado
// "Bandas dos estilos que eu mais ouço, que eu ainda não conheço."
//
// O score não é só "quantos gêneros em comum": ele pesa o quanto
// o usuário realmente ouve cada gênero (plays) e o quanto gostou
// (nota média). Assim um gênero que ele ama vale mais que um que
// ele ouviu de passagem.
// -------------------------------------------------------------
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
RETURN sugerido.nome          AS artista_sugerido,
       sugerido.pais          AS pais,
       sugerido.estilo_vocal  AS vocal,
       generos_em_comum,
       forca_conexao,
       round(afinidade)       AS score_afinidade
ORDER BY score_afinidade DESC, forca_conexao DESC, artista_sugerido ASC
LIMIT 15;

// -------------------------------------------------------------
// Q2 — Filtragem colaborativa
// "Quem ouve o que eu ouço também ouve..." (usuários parecidos)
//
// Primeiro mede a sobreposição de repertório entre os usuários;
// depois sugere o que o vizinho ouviu, mas o usuário ainda não.
// -------------------------------------------------------------
MATCH (u1:Usuario {id: 1})-[:OUVIU]->(comum:Musica)<-[:OUVIU]-(u2:Usuario)
WHERE u1 <> u2
WITH u1, u2, count(DISTINCT comum) AS musicas_em_comum
MATCH (u2)-[r2:OUVIU]->(m:Musica)<-[:CONTEM]-(:Album)<-[:LANCOU]-(a:Artista)
WHERE NOT EXISTS { MATCH (u1)-[:OUVIU]->(m) }
  AND r2.nota >= 4
RETURN m.titulo              AS musica_sugerida,
       a.nome                AS artista,
       collect(DISTINCT u2.nome) AS recomendado_por,
       count(DISTINCT u2)    AS usuarios_em_comum,
       sum(musicas_em_comum) AS similaridade,
       round(avg(r2.nota), 2) AS media_avaliacao,
       sum(r2.vezes_ouvido)  AS plays_no_grupo
ORDER BY usuarios_em_comum DESC, similaridade DESC, media_avaliacao DESC
LIMIT 15;

// -------------------------------------------------------------
// Q3 — "Pontes sonoras"
// Bandas híbridas que conectam dois subgêneros distintos.
// Serve para descobrir elos entre cenas (ex.: Deathcore <-> Djent).
// -------------------------------------------------------------
MATCH (a:Artista)-[:PERTENCE_A]->(g1:Genero),
      (a)-[:PERTENCE_A]->(g2:Genero)
WHERE g1.nome < g2.nome
RETURN a.nome AS banda_ponte,
       g1.nome AS genero_a,
       g2.nome AS genero_b,
       size([(a)-[:PERTENCE_A]->(g) | g]) AS total_generos
ORDER BY banda_ponte
LIMIT 25;

// -------------------------------------------------------------
// Q4 — Grafo de gêneros: quais conectam mais bandas
// -------------------------------------------------------------
MATCH (g:Genero)<-[:PERTENCE_A]-(a:Artista)
RETURN g.nome AS genero, count(a) AS artistas
ORDER BY artistas DESC;

// -------------------------------------------------------------
// Q5 — Subgrafo para print no README
// Ajuste o LIMIT para caber bonito na imagem.
// -------------------------------------------------------------
MATCH p = (u:Usuario {id: 1})-[:OUVIU]->(m:Musica)<-[:CONTEM]-(al:Album)<-[:LANCOU]-(a:Artista)
          -[:PERTENCE_A]->(g:Genero)
RETURN p
LIMIT 40;

// -------------------------------------------------------------
// Q6 — Esquema do banco (print para assets/schema.png)
// -------------------------------------------------------------
CALL db.schema.visualization();
