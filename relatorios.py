# relatorios.py
"""Relatórios sobre a rede: estatísticas, hubs, conectores e contactos isolados.

Responde a perguntas como:
- "Quem são as pessoas mais bem ligadas da minha rede?" (hubs)
- "Quem me abre portas entre grupos diferentes?" (conectores/pontes)
- "Que contactos nunca liguei a nada?" (isolados)
"""
from collections import Counter
from datetime import date
import networkx as nx


def _nome(grafo, no):
    return grafo.nodes[no].get("label") or no


def gerar_relatorio(grafo, top_n=5):
    """Gera o relatório completo da rede em texto Markdown."""
    if grafo.number_of_nodes() == 0:
        return "A rede está vazia — adicione entidades primeiro."

    linhas = [f"# Relatório da Rede — {date.today().strftime('%d/%m/%Y')}", ""]

    # --- Resumo geral ---
    tipos = Counter(dados.get("tipo_entidade", "?") for _, dados in grafo.nodes(data=True))
    relacoes = Counter(dados.get("label", "?") for _, _, dados in grafo.edges(data=True))
    linhas += [
        "## Resumo",
        f"- **{grafo.number_of_nodes()}** entidades: "
        + ", ".join(f"{n} {tipo}" for tipo, n in tipos.most_common()),
        f"- **{grafo.number_of_edges()}** relações: "
        + (", ".join(f"{n}× {rel}" for rel, n in relacoes.most_common()) or "nenhuma"),
        "",
    ]

    # --- Hubs: quem tem mais ligações ---
    graus = sorted(grafo.degree, key=lambda par: par[1], reverse=True)
    com_ligacoes = [(no, grau) for no, grau in graus if grau > 0]
    linhas.append("## Hubs — entidades com mais ligações")
    if com_ligacoes:
        for no, grau in com_ligacoes[:top_n]:
            tipo = grafo.nodes[no].get("tipo_entidade", "?")
            linhas.append(f"- **{_nome(grafo, no)}** [{tipo}] — {grau} ligação(ões)")
    else:
        linhas.append("- (ainda não existem relações)")
    linhas.append("")

    # --- Conectores: quem serve de ponte entre partes diferentes da rede ---
    simples = nx.Graph(grafo.to_undirected())
    pontes = nx.betweenness_centrality(simples)
    conectores = [(no, valor) for no, valor in
                  sorted(pontes.items(), key=lambda par: par[1], reverse=True) if valor > 0]
    linhas.append("## Conectores — quem liga partes diferentes da rede")
    if conectores:
        for no, valor in conectores[:top_n]:
            linhas.append(f"- **{_nome(grafo, no)}** — muitos caminhos passam por aqui "
                          f"(centralidade {valor:.2f})")
        linhas.append("")
        linhas.append("Perder um conector divide a rede: são contactos a estimar.")
    else:
        linhas.append("- (nenhum — a rede ainda é demasiado pequena ou linear)")
    linhas.append("")

    # --- Contactos isolados ---
    isolados = [no for no, grau in grafo.degree if grau == 0]
    linhas.append("## Isolados — entidades sem qualquer ligação")
    if isolados:
        for no in isolados:
            linhas.append(f"- {_nome(grafo, no)} [{grafo.nodes[no].get('tipo_entidade', '?')}]")
        linhas.append("")
        linhas.append("Sugestão: ligue-os a alguém ou remova-os do mapa.")
    else:
        linhas.append("- (nenhum — todas as entidades estão ligadas)")
    linhas.append("")

    # --- Ilhas: grupos sem ligação entre si ---
    ilhas = [c for c in nx.weakly_connected_components(grafo) if len(c) > 1]
    linhas.append("## Ilhas — grupos separados dentro da rede")
    if len(ilhas) > 1:
        for i, ilha in enumerate(sorted(ilhas, key=len, reverse=True), 1):
            membros = ", ".join(_nome(grafo, no) for no in sorted(ilha)[:8])
            extra = f" (+{len(ilha) - 8})" if len(ilha) > 8 else ""
            linhas.append(f"- Grupo {i} ({len(ilha)} entidades): {membros}{extra}")
        linhas.append("")
        linhas.append("Grupos separados significam que não há caminho entre eles — "
                      "procure quem os possa ligar.")
    else:
        linhas.append("- (a rede forma um único grupo ligado)")

    return "\n".join(linhas)


def exportar_markdown(grafo, ficheiro=None, top_n=5):
    """Grava o relatório num ficheiro Markdown e devolve o caminho usado."""
    if ficheiro is None:
        ficheiro = f"relatorio_rede_{date.today().isoformat()}.md"
    with open(ficheiro, "w", encoding="utf-8") as f:
        f.write(gerar_relatorio(grafo, top_n=top_n) + "\n")
    return ficheiro
