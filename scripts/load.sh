#!/usr/bin/env bash
# Carrega o dataset num Neo4j já em execução.
#   docker compose up -d      (ou o comando do README em "Troubleshooting")
#   ./scripts/load.sh [senha]
set -euo pipefail

SENHA="${1:-senha12345}"
CONT="neo4j-metal"
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"

# O Neo4j precisa atravessar data/ para ler os CSVs.
chmod 755 "$RAIZ/data"

run() {
  echo "==> $1"
  docker exec -i "$CONT" cypher-shell -u neo4j -p "$SENHA" --format plain < "$2"
}

run "1/3 Constraints + carga"        "$RAIZ/cypher/01_constraints_and_import.cypher"
run "2/3 Queries de negócio"         "$RAIZ/cypher/02_recommendation_queries.cypher"
run "3/3 Checagens de qualidade"     "$RAIZ/cypher/03_quality_checks.cypher"

# O container roda como neo4j (uid 7474) e assume a posse de ./data no boot.
# Devolvemos os arquivos para o seu usuário para não travar o git.
docker exec -u 0 "$CONT" chown -R "$(id -u):$(id -g)" /var/lib/neo4j/import >/dev/null 2>&1 || true

echo "==> ok. Browser: http://localhost:7474 (neo4j / $SENHA)"
