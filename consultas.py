# consultas.py
"""Consultas sobre a rede: caminhos entre entidades e pesquisa por competência.

Responde a perguntas como:
- "Como chego à Universidade X?"  -> encontrar_caminhos
- "Quem sabe trabalhar em redes?" -> pesquisar
"""
import unicodedata
import networkx as nx


def _normalizar(texto):
    """Remove acentos e converte para minúsculas, para pesquisa tolerante."""
    texto = unicodedata.normalize("NFD", str(texto or ""))
    return "".join(c for c in texto if unicodedata.category(c) != "Mn").lower()


def _nome(grafo, no):
    return grafo.nodes[no].get("label") or no


def _descrever_passo(grafo, a, b):
    """Descreve a ligação entre dois nós consecutivos, mostrando a direção real."""
    rotulos_ida = [d.get("label", "?") for d in (grafo.get_edge_data(a, b) or {}).values()]
    rotulos_volta = [d.get("label", "?") for d in (grafo.get_edge_data(b, a) or {}).values()]
    partes = []
    if rotulos_ida:
        partes.append(f"—[{', '.join(rotulos_ida)}]→")
    if rotulos_volta:
        partes.append(f"←[{', '.join(rotulos_volta)}]—")
    ligacao = " ".join(partes) if partes else "—[?]—"
    return f"{_nome(grafo, a)} {ligacao} {_nome(grafo, b)}"


def encontrar_caminhos(grafo, origem, destino, max_caminhos=5):
    """Encontra os caminhos mais curtos entre duas entidades.

    A direção das relações é ignorada para descobrir o caminho (se o António
    me conhece, também consigo chegar a ele), mas é mostrada no resultado.
    Devolve texto formatado, pronto a apresentar.
    """
    if origem not in grafo.nodes or destino not in grafo.nodes:
        return "Origem ou destino não existem na rede."
    if origem == destino:
        return "A origem e o destino são a mesma entidade."

    nao_dirigido = grafo.to_undirected()
    try:
        caminhos = list(nx.all_shortest_paths(nao_dirigido, origem, destino))
    except nx.NetworkXNoPath:
        return (f"Não existe qualquer ligação entre "
                f"'{_nome(grafo, origem)}' e '{_nome(grafo, destino)}'.")

    n_passos = len(caminhos[0]) - 1
    linhas = [f"Encontrado(s) {len(caminhos)} caminho(s) com {n_passos} passo(s) "
              f"de '{_nome(grafo, origem)}' até '{_nome(grafo, destino)}':", ""]
    for i, caminho in enumerate(caminhos[:max_caminhos], 1):
        linhas.append(f"Caminho {i}:")
        for n_passo, (a, b) in enumerate(zip(caminho, caminho[1:]), 1):
            linhas.append(f"   {n_passo}. {_descrever_passo(grafo, a, b)}")
        linhas.append("")
    if len(caminhos) > max_caminhos:
        linhas.append(f"(... e mais {len(caminhos) - max_caminhos} caminho(s) alternativo(s))")
    return "\n".join(linhas)


def pesquisar(grafo, termo):
    """Procura entidades cujo nome, detalhes ou tipo contenham o termo,
    e mostra as ligações diretas de cada resultado.

    Também encontra quem está ligado por uma relação cujo rótulo contém
    o termo (ex: pesquisar "programar" apanha SABE_PROGRAMAR_EM).
    """
    t = _normalizar(termo)
    if not t:
        return "Escreva um termo de pesquisa (ex: 'redes', 'António', 'universidade')."

    encontrados = []
    for no, dados in grafo.nodes(data=True):
        campos = " ".join([
            _normalizar(no),
            _normalizar(dados.get("label")),
            _normalizar(dados.get("detalhes")),
            _normalizar(dados.get("tipo_entidade")),
        ])
        if t in campos:
            encontrados.append(no)

    # Entidades ligadas por relações cujo rótulo contém o termo
    via_relacao = set()
    for a, b, dados in grafo.edges(data=True):
        if t in _normalizar(dados.get("label")):
            via_relacao.add(a)
            via_relacao.add(b)
    for no in via_relacao:
        if no not in encontrados:
            encontrados.append(no)

    if not encontrados:
        return f"Nenhuma entidade encontrada para '{termo}'."

    linhas = [f"{len(encontrados)} resultado(s) para '{termo}':", ""]
    for no in encontrados:
        dados = grafo.nodes[no]
        tipo = dados.get("tipo_entidade", "?")
        detalhes = dados.get("detalhes", "")
        linhas.append(f"● {_nome(grafo, no)}  [{tipo}]" + (f" — {detalhes}" if detalhes else ""))
        for _, destino, d in grafo.out_edges(no, data=True):
            linhas.append(f"     —[{d.get('label', '?')}]→ {_nome(grafo, destino)}")
        for origem, _, d in grafo.in_edges(no, data=True):
            linhas.append(f"     ←[{d.get('label', '?')}]— {_nome(grafo, origem)}")
        linhas.append("")
    return "\n".join(linhas)
