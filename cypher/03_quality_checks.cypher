// =============================================================
// 03 — Checagens de qualidade dos dados
// Rode antes de publicar o repositório: são essas consultas que
// revelam os problemas que viram a seção "cicatrizes" do README.
// =============================================================

// 1. Artistas com metadados faltando (pais/estilo_vocal = "n/d")
MATCH (a:Artista)
WHERE a.pais = 'n/d' OR a.estilo_vocal = 'n/d'
RETURN a.nome AS artista_sem_metadados
ORDER BY artista_sem_metadados;

// 2. Músicas órfãs: sem álbum ou sem artista
MATCH (m:Musica)
WHERE NOT (:Album)-[:CONTEM]->(m)
   OR NOT (:Artista)-[:LANCOU]->(:Album)-[:CONTEM]->(m)
RETURN m.titulo AS musica_orfa, m.artista AS artista;

// 3. Artistas sem nenhuma música no dataset
MATCH (a:Artista)
WHERE NOT (a)-[:LANCOU]->(:Album)
RETURN a.nome AS artista_sem_musica
ORDER BY artista_sem_musica;

// 4. Possíveis duplicatas de nome (mesma banda escrita de dois jeitos)
MATCH (a:Artista)
WITH toLower(replace(a.nome, ' ', '')) AS chave, collect(a.nome) AS nomes
WHERE size(nomes) > 1
RETURN chave, nomes;

// 5. Gêneros que só aparecem uma vez (candidatos a unificar)
MATCH (g:Genero)<-[:PERTENCE_A]-(a:Artista)
WITH g, count(a) AS artistas
WHERE artistas = 1
RETURN g.nome AS genero_orfao, artistas;
