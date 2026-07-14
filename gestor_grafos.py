# gestor_grafos.py
import networkx as nx
from pyvis.network import Network
import json
import os
import webbrowser

class GestorRedeProfissional:
    def __init__(self, ficheiro_dados="rede_laboral.json"):
        self.ficheiro_dados = ficheiro_dados
        # MultiDiGraph permite várias relações entre o mesmo par de entidades
        # (ex: Pedro CONHECE António e Pedro TRABALHA_COM António)
        self.grafo = nx.MultiDiGraph()
        self.carregar_dados()

    def definir_estilo_no(self, tipo_entidade):
        """Atribui formas e cores consoante o tipo de entidade."""
        estilos = {
            "Pessoa": {"shape": "ellipse", "color": "#3498db"},
            "Website": {"shape": "box", "color": "#e74c3c"},
            "Empresa/Dep.": {"shape": "hexagon", "color": "#f1c40f"},
            "Software/App": {"shape": "diamond", "color": "#9b59b6"}
        }
        return estilos.get(tipo_entidade, {"shape": "dot", "color": "#95a5a6"})

    def adicionar_entidade(self, id_entidade, nome, tipo_entidade, detalhes):
        if id_entidade in self.grafo.nodes:
            return False, f"Já existe uma entidade com o ID '{id_entidade}'."
        estilo = self.definir_estilo_no(tipo_entidade)
        self.grafo.add_node(
            id_entidade,
            label=nome,
            title=f"[{tipo_entidade}] {nome}\nDetalhes: {detalhes}",
            tipo_entidade=tipo_entidade,
            detalhes=detalhes,
            shape=estilo["shape"],
            color=estilo["color"]
        )
        self.guardar_dados()
        return True, f"Entidade '{nome}' guardada com sucesso!"

    def adicionar_relacao(self, id_origem, id_destino, tipo_relacao):
        if id_origem not in self.grafo.nodes or id_destino not in self.grafo.nodes:
            return False, "Não foi possível criar a relação. Verifique se os IDs existem."
        relacoes_existentes = self.grafo.get_edge_data(id_origem, id_destino) or {}
        if any(dados.get("label") == tipo_relacao for dados in relacoes_existentes.values()):
            return False, f"A relação '{tipo_relacao}' já existe entre estas entidades."
        self.grafo.add_edge(id_origem, id_destino, label=tipo_relacao)
        self.guardar_dados()
        return True, "Relação criada no grafo."

    def guardar_dados(self):
        dados = nx.node_link_data(self.grafo, edges="edges")
        with open(self.ficheiro_dados, 'w', encoding='utf-8') as f:
            json.dump(dados, f, ensure_ascii=False, indent=4)

    def carregar_dados(self):
        if os.path.exists(self.ficheiro_dados):
            with open(self.ficheiro_dados, 'r', encoding='utf-8') as f:
                dados = json.load(f)
            # Ficheiros antigos usam a chave "links" e eram DiGraph simples
            chave_arestas = "edges" if "edges" in dados else "links"
            grafo_carregado = nx.node_link_graph(dados, edges=chave_arestas)
            self.grafo = nx.MultiDiGraph(grafo_carregado)

    def gerar_visualizacao_html(self, ficheiro_html="visualizacao_rede.html"):
        net = Network(height="800px", width="100%", bgcolor="#1a1a1a", font_color="white", directed=True)
        net.barnes_hut(gravity=-8000) # Física ajustada para afastar os nós
        net.from_nx(self.grafo)
        net.write_html(ficheiro_html)

        # Injeta o rodapé de autoria no HTML gerado
        rodape = ('<div style="position:fixed;bottom:0;left:0;width:100%;text-align:center;'
                  'color:#888;background:#1a1a1a;padding:6px 0;'
                  'font-family:sans-serif;font-size:13px;z-index:10;">'
                  'Pedro Horta Solu&ccedil;&otilde;es IA &middot; open source (Apache 2.0)</div>')
        with open(ficheiro_html, 'r', encoding='utf-8') as f:
            html = f.read()
        with open(ficheiro_html, 'w', encoding='utf-8') as f:
            f.write(html.replace("</body>", rodape + "\n</body>"))

        # Abre automaticamente no navegador padrão do sistema
        caminho_absoluto = f"file://{os.path.abspath(ficheiro_html)}"
        webbrowser.open(caminho_absoluto)

    def obter_lista_ids(self):
        return list(self.grafo.nodes)
