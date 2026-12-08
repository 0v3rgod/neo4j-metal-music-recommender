#!/usr/bin/env python3
"""
Gera as figuras do README a partir do grafo carregado no Neo4j.

Não depende de nenhuma biblioteca externa: fala com a API HTTP do Neo4j
e escreve SVG na mão. Depois o scripts/load.sh (ou o README) converte
para PNG com rsvg-convert.

Uso:
    python3 scripts/export_figures.py
    rsvg-convert -o assets/schema.png assets/schema.svg
"""

import base64
import json
import os
import urllib.request
from html import escape

NEO4J_URL = os.environ.get("NEO4J_URL", "http://localhost:7474")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASS = os.environ.get("NEO4J_PASS", "senha12345")
SAIDA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

FONTE = "DejaVu Sans, Helvetica, Arial, sans-serif"
TEXTO = "#1F2933"
SUAVE = "#6B7280"

PALETA = {
    "Usuario": ("#2E6FD9", "#E8F0FD"),
    "Musica": ("#0F9DB5", "#E4F7FA"),
    "Album": ("#9B59B6", "#F4EAF9"),
    "Artista": ("#E67E22", "#FDF0E3"),
    "Genero": ("#27AE60", "#E7F7EE"),
}


# ------------------------------------------------------------------
# Neo4j via HTTP
# ------------------------------------------------------------------
def cypher(consulta):
    token = base64.b64encode(f"{NEO4J_USER}:{NEO4J_PASS}".encode()).decode()
    corpo = json.dumps({"statements": [{"statement": consulta}]}).encode()
    req = urllib.request.Request(
        f"{NEO4J_URL}/db/neo4j/tx/commit",
        data=corpo,
        headers={"Content-Type": "application/json", "Authorization": f"Basic {token}"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        dados = json.load(resp)
    if dados.get("errors"):
        raise SystemExit(f"Erro no Cypher: {dados['errors']}")
    res = dados["results"][0]
    return [dict(zip(res["columns"], linha["row"])) for linha in res["data"]]


# ------------------------------------------------------------------
# Helpers de SVG
# ------------------------------------------------------------------
def svg_inicio(largura, altura, titulo):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}"
     viewBox="0 0 {largura} {altura}" font-family="{FONTE}">
  <defs>
    <marker id="seta" viewBox="0 0 10 10" refX="9" refY="5"
            markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="{SUAVE}"/>
    </marker>
  </defs>
  <rect width="{largura}" height="{altura}" fill="#FFFFFF"/>
  <text x="{largura / 2}" y="42" text-anchor="middle" font-size="21"
        font-weight="600" fill="{TEXTO}">{escape(titulo)}</text>
"""


def caixa(x, y, w, h, rotulo, detalhe, tipo, raio=12):
    borda, fundo = PALETA[tipo]
    partes = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{raio}" '
              f'fill="{fundo}" stroke="{borda}" stroke-width="2"/>']
    if detalhe:
        partes.append(f'<text x="{x + w / 2}" y="{y + h / 2 - 5}" text-anchor="middle" '
                      f'font-size="14" font-weight="600" fill="{TEXTO}">{escape(rotulo)}</text>')
        partes.append(f'<text x="{x + w / 2}" y="{y + h / 2 + 14}" text-anchor="middle" '
                      f'font-size="11" fill="{SUAVE}">{escape(detalhe)}</text>')
    else:
        partes.append(f'<text x="{x + w / 2}" y="{y + h / 2 + 5}" text-anchor="middle" '
                      f'font-size="14" font-weight="600" fill="{TEXTO}">{escape(rotulo)}</text>')
    return "\n  ".join(partes)


def seta(x1, y1, x2, y2, rotulo, curva=None, tracejada=False):
    if curva:
        cx1, cy1, cx2, cy2 = curva
        d = f"M {x1} {y1} C {cx1} {cy1}, {cx2} {cy2}, {x2} {y2}"
        mx, my = (x1 + 3 * cx1 + 3 * cx2 + x2) / 8, (y1 + 3 * cy1 + 3 * cy2 + y2) / 8
    else:
        d = f"M {x1} {y1} L {x2} {y2}"
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dash = ' stroke-dasharray="7 5"' if tracejada else ""
    partes = [f'<path d="{d}" fill="none" stroke="{SUAVE}" stroke-width="1.8"'
              f'{dash} marker-end="url(#seta)"/>']
    if rotulo:
        largura = len(rotulo) * 6.4 + 16
        partes.append(f'<rect x="{mx - largura / 2}" y="{my - 12}" width="{largura}" '
                      f'height="24" rx="12" fill="#FFFFFF" stroke="#E5E7EB"/>')
        partes.append(f'<text x="{mx}" y="{my + 4}" text-anchor="middle" font-size="11.5" '
                      f'fill="{SUAVE}">{escape(rotulo)}</text>')
    return "\n  ".join(partes)


# ------------------------------------------------------------------
# Figura 1 — esquema do modelo
# ------------------------------------------------------------------
def figura_schema():
    W, H = 1700, 620
    partes = [svg_inicio(W, H, "Modelo do grafo — Recomendador musical")]

    partes.append(caixa(260, 400, 280, 110, "Usuario", "id · nome", "Usuario"))
    partes.append(caixa(720, 400, 300, 110, "Musica", "titulo · artista · duracao_seg", "Musica"))
    partes.append(caixa(720, 230, 300, 110, "Album", "titulo · artista · ano", "Album"))
    partes.append(caixa(720, 60, 300, 110, "Artista", "nome · pais · estilo_vocal", "Artista"))
    partes.append(caixa(1360, 60, 300, 110, "Genero", "nome", "Genero"))

    partes.append(seta(870, 170, 870, 228, "LANCOU"))
    partes.append(seta(870, 340, 870, 398, "CONTEM"))
    partes.append(seta(542, 455, 718, 455, "OUVIU  {nota, vezes_ouvido}"))
    partes.append(seta(1022, 115, 1358, 115, "PERTENCE_A"))
    partes.append(seta(400, 398, 718, 118, "SEGUE  (derivada)",
                       curva=(400, 250, 520, 118), tracejada=True))

    partes.append(f'<text x="850" y="580" text-anchor="middle" font-size="12" fill="{SUAVE}">'
                  f'Chave composta em Album e Musica: (titulo, artista) — duas bandas podem ter '
                  f'faixa com o mesmo nome.</text>')
    partes.append("</svg>")
    return "\n".join(partes)


# ------------------------------------------------------------------
# Figura 2 — subgrafo real do usuário (Q4)
# ------------------------------------------------------------------
def figura_subgrafo(usuario_id=1):
    uid = int(usuario_id)
    linhas = cypher(
        f"""
        MATCH (u:Usuario {{id: {uid}}})-[:OUVIU]->(m:Musica)
              <-[:CONTEM]-(al:Album)<-[:LANCOU]-(a:Artista)-[:PERTENCE_A]->(g:Genero)
        RETURN u.nome AS usuario, m.titulo AS musica, al.titulo AS album,
               a.nome AS artista, collect(DISTINCT g.nome) AS generos
        ORDER BY m.titulo
        """
    )
    if not linhas:
        raise SystemExit("Sem dados: rode o cypher/01 antes.")

    usuario = linhas[0]["usuario"]

    # ordem das músicas define a linha base
    musicas, albuns, artistas = [], [], []
    generos, liga = [], {}
    for l in linhas:
        for lista, valor in ((musicas, l["musica"]), (albuns, l["album"]), (artistas, l["artista"])):
            if valor not in lista:
                lista.append(valor)
        for g in l["generos"]:
            if g not in generos:
                generos.append(g)
        liga.setdefault(("musica", l["musica"]), set()).add(l["album"])
        liga.setdefault(("album", l["album"]), set()).add(l["artista"])
        liga.setdefault(("artista", l["artista"]), set()).update(l["generos"])

    TOPO, ESPACO = 170, 62
    altura = max(len(musicas) * ESPACO + TOPO + 90, 620)
    largura = 1760
    colunas = [
        ("Usuario", [usuario]),
        ("Musica", musicas),
        ("Album", albuns),
        ("Artista", artistas),
        ("Genero", generos),
    ]
    centros_x = [130, 470, 830, 1190, 1550]
    LARG = 250

    # posiciona: coluna 0 e 1 na ordem natural; as seguintes pelo baricentro
    pos = {}
    for i, (tipo, itens) in enumerate(colunas):
        if tipo in ("Usuario", "Musica"):
            desejado = {item: n for n, item in enumerate(itens)}
        else:
            anterior = colunas[i - 1][0]
            desejado = {}
            for item in itens:
                vizinhos = liga.get((tipo.lower(), item), set())
                ys = [pos[(anterior, v)] for v in vizinhos if (anterior, v) in pos]
                desejado[item] = sum(ys) / len(ys) if ys else 0

        ordenado = sorted(itens, key=lambda x: desejado[x])
        total = len(ordenado)
        if tipo == "Usuario":
            ys = [altura / 2]
        else:
            passo = min(ESPACO, (altura - TOPO - 60) / max(total, 1))
            inicio = TOPO + ((altura - TOPO - 60) - passo * (total - 1)) / 2
            ys = [inicio + n * passo for n in range(total)]
        for item, y in zip(ordenado, ys):
            pos[(tipo, item)] = y

    partes = [svg_inicio(
        largura, altura,
        f"Q4 — subgrafo do usuário {usuario}: {len(musicas)} músicas · "
        f"{len(albuns)} álbuns · {len(artistas)} artistas · {len(generos)} gêneros"
    )]

    # cabeçalhos
    for (tipo, _), x in zip(colunas, centros_x):
        cor = PALETA[tipo][0]
        partes.append(f'<text x="{x}" y="100" text-anchor="middle" font-size="13" '
                      f'font-weight="700" fill="{cor}" letter-spacing="1.2">{tipo.upper()}</text>')

    # arestas (antes das caixas, para ficarem atrás)
    for i in range(len(colunas) - 1):
        tipo_a, itens_a = colunas[i]
        tipo_b, itens_b = colunas[i + 1]
        for a in itens_a:
            for b in liga.get((tipo_a.lower(), a), set()):
                if (tipo_b, b) not in pos:
                    continue
                y1, y2 = pos[(tipo_a, a)], pos[(tipo_b, b)]
                x1, x2 = centros_x[i] + LARG / 2, centros_x[i + 1] - LARG / 2
                cx = (x1 + x2) / 2
                partes.append(
                    f'<path d="M {x1:.0f} {y1:.0f} C {cx:.0f} {y1:.0f}, {cx:.0f} {y2:.0f}, '
                    f'{x2:.0f} {y2:.0f}" fill="none" stroke="{PALETA[tipo_b][0]}" '
                    f'stroke-width="1.3" opacity="0.35"/>'
                )

    # nós
    for i, (tipo, itens) in enumerate(colunas):
        for item in itens:
            y = pos[(tipo, item)]
            rotulo = item if len(item) <= 30 else item[:29] + "…"
            partes.append(caixa(centros_x[i] - LARG / 2, y - 20, LARG, 40,
                                rotulo, "", tipo, raio=9))

    partes.append(f'<text x="{largura / 2}" y="{altura - 26}" text-anchor="middle" font-size="11.5" '
                  f'fill="{SUAVE}">Dados reais extraídos do banco — '
                  f'cypher/02_recommendation_queries.cypher, consulta Q4.</text>')
    partes.append("</svg>")
    return "\n".join(partes)


def figura_grafo_completo():
    """Grafo inteiro em clusters por label, com nós dimensionados pelo grau."""
    import math

    nos = cypher("""
        MATCH (n)
        RETURN id(n) AS id, labels(n)[0] AS tipo,
               coalesce(n.nome, n.titulo, 'usuario ' + toString(n.id)) AS rotulo
    """)
    arestas = cypher("MATCH (a)-[r]->(b) RETURN id(a) AS a, id(b) AS b")

    grau = {}
    for e in arestas:
        grau[e["a"]] = grau.get(e["a"], 0) + 1
        grau[e["b"]] = grau.get(e["b"], 0) + 1

    ORDEM = ["Usuario", "Musica", "Album", "Artista", "Genero"]
    por_tipo = {t: [n for n in nos if n["tipo"] == t] for t in ORDEM}

    LARG, ALT = 2900, 2080
    cx, cy = LARG / 2, 1040
    raio_anel = 690
    ancoras = {}
    for i, t in enumerate(ORDEM):
        ang = math.radians(90 - i * 72)
        ancoras[t] = (cx + raio_anel * math.cos(ang), cy - raio_anel * math.sin(ang))

    pos = {}
    for t in ORDEM:
        itens = sorted(por_tipo[t], key=lambda n: -grau.get(n["id"], 0))
        ax, ay = ancoras[t]

        if t == "Genero":
            colunas, linhas = 2, math.ceil(len(itens) / 2)
            for i, no in enumerate(itens):
                col, lin = divmod(i, linhas)
                pos[no["id"]] = (ax - 130 + col * 330, ay - (linhas - 1) * 20 + lin * 40)
        elif t == "Usuario":
            for i, no in enumerate(itens):
                pos[no["id"]] = (ax, ay - (len(itens) - 1) * 26 + i * 52)
        else:
            raio_max = 330
            passo = raio_max / math.sqrt(max(len(itens), 1))
            for i, no in enumerate(itens):
                r = passo * math.sqrt(i)
                a = i * math.radians(137.5)
                pos[no["id"]] = (ax + r * math.cos(a), ay + r * math.sin(a))

    partes = [svg_inicio(
        LARG, ALT,
        f"Grafo completo — {len(nos)} nós, {len(arestas)} arestas, 5 labels"
    )]

    for e in arestas:
        x1, y1 = pos[e["a"]]
        x2, y2 = pos[e["b"]]
        partes.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" '
                      f'stroke="#9CA3AF" stroke-width="1.4" opacity="0.15"/>')

    # cabeçalhos dos clusters
    desloc = {"Usuario": 175, "Genero": 300, "Musica": 370, "Album": 370, "Artista": 370}
    for t in ORDEM:
        x, y = ancoras[t]
        cor = PALETA[t][0]
        partes.append(f'<text x="{x:.0f}" y="{y - desloc[t]:.0f}" text-anchor="middle" '
                      f'font-size="26" font-weight="700" fill="{cor}" letter-spacing="2">'
                      f'{t.upper()}</text>')
        partes.append(f'<text x="{x:.0f}" y="{y - desloc[t] + 28:.0f}" text-anchor="middle" '
                      f'font-size="17" fill="{SUAVE}">{len(por_tipo[t])} nós</text>')

    for no in nos:
        x, y = pos[no["id"]]
        tipo = no["tipo"]
        borda, fundo = PALETA[tipo]
        g = grau.get(no["id"], 0)
        r = 6 + min(g, 14) * 1.1
        partes.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{fundo}" '
                      f'stroke="{borda}" stroke-width="2.4"/>')

        if tipo in ("Usuario", "Genero"):
            rotulo = no["rotulo"]
            if len(rotulo) > 24:
                rotulo = rotulo[:23] + "…"
            partes.append(f'<text x="{x + r + 9:.0f}" y="{y + 5:.0f}" font-size="15" '
                          f'fill="{TEXTO}">{escape(rotulo)}</text>')

    lx = 240
    for t in ORDEM:
        borda, fundo = PALETA[t]
        partes.append(f'<circle cx="{lx}" cy="{ALT - 46}" r="10" fill="{fundo}" '
                      f'stroke="{borda}" stroke-width="2.4"/>')
        partes.append(f'<text x="{lx + 18}" y="{ALT - 41}" font-size="17" fill="{SUAVE}">'
                      f'{t} ({len(por_tipo[t])})</text>')
        lx += 290

    partes.append(f'<text x="{LARG / 2}" y="{ALT - 96}" text-anchor="middle" font-size="15" '
                  f'fill="{SUAVE}">Tamanho do nó = grau (número de conexões). '
                  f'As bordas são as 346 relações do grafo.</text>')
    partes.append("</svg>")
    return "\n".join(partes)


if __name__ == "__main__":
    os.makedirs(SAIDA, exist_ok=True)
    for nome, conteudo in (
        ("schema.svg", figura_schema()),
        ("subgrafo_usuario1.svg", figura_subgrafo(1)),
        ("grafo_completo.svg", figura_grafo_completo()),
    ):
        caminho = os.path.join(SAIDA, nome)
        with open(caminho, "w", encoding="utf-8") as fh:
            fh.write(conteudo)
        print(f"ok  {caminho}")
