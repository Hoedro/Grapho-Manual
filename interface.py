# interface.py
import os
import sys
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
from datetime import date
import consultas
import relatorios


def _caminho_recurso(relativo):
    """Resolve caminhos de recursos, quer em execução normal quer dentro do .exe (PyInstaller)."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relativo)

class AppInterface(ctk.CTk):
    def __init__(self, gestor):
        super().__init__()
        self.gestor = gestor
        self.title("Sistema de Mapeamento de Relações e Conhecimento")
        self.geometry("780x640")

        # Tema e Cores
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Ícone da janela
        try:
            self._icone = tk.PhotoImage(file=_caminho_recurso(os.path.join("assets", "icone.png")))
            self.iconphoto(True, self._icone)
        except Exception:
            pass  # sem ícone, a aplicação continua a funcionar

        # Rodapé (empacotado primeiro para reservar o espaço inferior)
        rodape = ctk.CTkLabel(
            self,
            text="Pedro Horta Soluções IA  ·  open source (Apache 2.0)",
            font=("Arial", 12), text_color="gray"
        )
        rodape.pack(side="bottom", pady=(0, 8))

        # Criação das Abas
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(padx=20, pady=(20, 10), fill="both", expand=True)

        self.tab_entidades = self.tabview.add("Adicionar Entidade")
        self.tab_relacoes = self.tabview.add("Adicionar Relação")
        self.tab_consultas = self.tabview.add("Consultas")
        self.tab_relatorios = self.tabview.add("Relatórios")
        self.tab_visualizar = self.tabview.add("Visualização")

        self._construir_tab_entidades()
        self._construir_tab_relacoes()
        self._construir_tab_consultas()
        self._construir_tab_relatorios()
        self._construir_tab_visualizar()

    def _construir_tab_entidades(self):
        # Campos de Input
        self.ent_id = ctk.CTkEntry(self.tab_entidades, placeholder_text="ID Único (ex: p_joao, site_google)")
        self.ent_id.pack(pady=10, padx=20, fill="x")

        self.ent_nome = ctk.CTkEntry(self.tab_entidades, placeholder_text="Nome da Entidade / Título")
        self.ent_nome.pack(pady=10, padx=20, fill="x")

        self.ent_tipo = ctk.CTkComboBox(self.tab_entidades, values=["Pessoa", "Website", "Empresa/Dep.", "Software/App"])
        self.ent_tipo.pack(pady=10, padx=20, fill="x")

        self.ent_detalhes = ctk.CTkEntry(self.tab_entidades, placeholder_text="Especialidade, Título, ou URL")
        self.ent_detalhes.pack(pady=10, padx=20, fill="x")

        btn_guardar = ctk.CTkButton(self.tab_entidades, text="Guardar Entidade", command=self.guardar_entidade)
        btn_guardar.pack(pady=20)

    def _construir_tab_relacoes(self):
        # Os valores da Combobox devem ser atualizados dinamicamente
        self.rel_origem = ctk.CTkComboBox(self.tab_relacoes, values=self.gestor.obter_lista_ids() or ["Sem dados"])
        self.rel_origem.pack(pady=10, padx=20, fill="x")

        self.rel_tipo = ctk.CTkComboBox(self.tab_relacoes, values=[
            "CONHECE", "DEVE_FAVORES_A", "TRABALHA_COM",
            "SABE_PROGRAMAR_EM", "ESTA_ALOJADO_EM", "PESQUISA_EM"
        ])
        self.rel_tipo.pack(pady=10, padx=20, fill="x")

        self.rel_destino = ctk.CTkComboBox(self.tab_relacoes, values=self.gestor.obter_lista_ids() or ["Sem dados"])
        self.rel_destino.pack(pady=10, padx=20, fill="x")

        btn_relacao = ctk.CTkButton(self.tab_relacoes, text="Criar Relação", command=self.criar_relacao)
        btn_relacao.pack(pady=20)

        btn_atualizar_listas = ctk.CTkButton(self.tab_relacoes, text="Atualizar Listas de IDs", fg_color="gray", command=self.atualizar_comboboxes)
        btn_atualizar_listas.pack(pady=5)

    def _construir_tab_consultas(self):
        ids = self.gestor.obter_lista_ids() or ["Sem dados"]

        # --- Secção 1: Caminho entre duas entidades ---
        frame_caminho = ctk.CTkFrame(self.tab_consultas)
        frame_caminho.pack(pady=(10, 5), padx=20, fill="x")

        lbl_caminho = ctk.CTkLabel(frame_caminho, text="Como chego a...?  (caminho entre duas entidades)")
        lbl_caminho.grid(row=0, column=0, columnspan=3, pady=(10, 5), padx=10, sticky="w")

        self.con_origem = ctk.CTkComboBox(frame_caminho, values=ids)
        self.con_origem.grid(row=1, column=0, pady=5, padx=10, sticky="ew")

        self.con_destino = ctk.CTkComboBox(frame_caminho, values=ids)
        self.con_destino.grid(row=1, column=1, pady=5, padx=10, sticky="ew")

        btn_caminho = ctk.CTkButton(frame_caminho, text="Encontrar Caminho", command=self.encontrar_caminho)
        btn_caminho.grid(row=1, column=2, pady=5, padx=10)

        frame_caminho.grid_columnconfigure((0, 1), weight=1)

        # --- Secção 2: Pesquisa por nome/competência ---
        frame_pesquisa = ctk.CTkFrame(self.tab_consultas)
        frame_pesquisa.pack(pady=5, padx=20, fill="x")

        lbl_pesquisa = ctk.CTkLabel(frame_pesquisa, text="Quem sabe de...?  (pesquisa por nome, especialidade ou relação)")
        lbl_pesquisa.grid(row=0, column=0, columnspan=2, pady=(10, 5), padx=10, sticky="w")

        self.con_termo = ctk.CTkEntry(frame_pesquisa, placeholder_text="ex: redes, António, universidade")
        self.con_termo.grid(row=1, column=0, pady=5, padx=10, sticky="ew")
        self.con_termo.bind("<Return>", lambda e: self.pesquisar_rede())

        btn_pesquisa = ctk.CTkButton(frame_pesquisa, text="Pesquisar", command=self.pesquisar_rede)
        btn_pesquisa.grid(row=1, column=1, pady=5, padx=10)

        frame_pesquisa.grid_columnconfigure(0, weight=1)

        # --- Resultados ---
        self.con_resultado = ctk.CTkTextbox(self.tab_consultas, font=("Courier", 13))
        self.con_resultado.pack(pady=10, padx=20, fill="both", expand=True)
        self.con_resultado.insert("1.0", "Os resultados das consultas aparecem aqui.")
        self.con_resultado.configure(state="disabled")

    def _construir_tab_relatorios(self):
        frame_botoes = ctk.CTkFrame(self.tab_relatorios, fg_color="transparent")
        frame_botoes.pack(pady=(10, 5), padx=20, fill="x")

        btn_gerar = ctk.CTkButton(frame_botoes, text="Gerar Relatório", command=self.gerar_relatorio)
        btn_gerar.pack(side="left", padx=(0, 10))

        btn_exportar = ctk.CTkButton(frame_botoes, text="Exportar (Markdown)", fg_color="gray", command=self.exportar_relatorio)
        btn_exportar.pack(side="left")

        self.rep_resultado = ctk.CTkTextbox(self.tab_relatorios, font=("Courier", 13))
        self.rep_resultado.pack(pady=10, padx=20, fill="both", expand=True)
        self.rep_resultado.insert("1.0", "Clique em 'Gerar Relatório' para ver hubs, conectores, contactos isolados e grupos separados da sua rede.")
        self.rep_resultado.configure(state="disabled")

    def _construir_tab_visualizar(self):
        lbl_info = ctk.CTkLabel(self.tab_visualizar, text="Gera um ficheiro HTML interativo e abre no navegador padrão.", wraplength=400)
        lbl_info.pack(pady=30)

        btn_visualizar = ctk.CTkButton(self.tab_visualizar, text="Gerar Grafo e Visualizar", font=("Arial", 16, "bold"), height=50, command=self.gestor.gerar_visualizacao_html)
        btn_visualizar.pack(pady=20)

    def guardar_entidade(self):
        id_val = self.ent_id.get()
        if not id_val:
            messagebox.showwarning("Erro", "O ID é obrigatório.")
            return

        sucesso, mensagem = self.gestor.adicionar_entidade(
            id_val,
            self.ent_nome.get(),
            self.ent_tipo.get(),
            self.ent_detalhes.get()
        )
        if not sucesso:
            messagebox.showwarning("Erro", mensagem)
            return
        self.atualizar_comboboxes()
        messagebox.showinfo("Sucesso", mensagem)
        self.ent_id.delete(0, 'end')
        self.ent_nome.delete(0, 'end')
        self.ent_detalhes.delete(0, 'end')

    def criar_relacao(self):
        origem = self.rel_origem.get()
        destino = self.rel_destino.get()
        tipo = self.rel_tipo.get()

        sucesso, mensagem = self.gestor.adicionar_relacao(origem, destino, tipo)
        if sucesso:
            messagebox.showinfo("Sucesso", mensagem)
        else:
            messagebox.showerror("Erro", mensagem)

    def encontrar_caminho(self):
        resultado = consultas.encontrar_caminhos(
            self.gestor.grafo, self.con_origem.get(), self.con_destino.get()
        )
        self._mostrar_resultado(resultado)

    def pesquisar_rede(self):
        resultado = consultas.pesquisar(self.gestor.grafo, self.con_termo.get())
        self._mostrar_resultado(resultado)

    def gerar_relatorio(self):
        texto = relatorios.gerar_relatorio(self.gestor.grafo)
        self.rep_resultado.configure(state="normal")
        self.rep_resultado.delete("1.0", "end")
        self.rep_resultado.insert("1.0", texto)
        self.rep_resultado.configure(state="disabled")

    def exportar_relatorio(self):
        ficheiro = filedialog.asksaveasfilename(
            title="Guardar relatório",
            initialfile=f"relatorio_rede_{date.today().isoformat()}.md",
            defaultextension=".md",
            filetypes=[("Markdown", "*.md"), ("Texto", "*.txt")]
        )
        if not ficheiro:
            return
        caminho = relatorios.exportar_markdown(self.gestor.grafo, ficheiro)
        messagebox.showinfo("Sucesso", f"Relatório guardado em:\n{caminho}")

    def _mostrar_resultado(self, texto):
        self.con_resultado.configure(state="normal")
        self.con_resultado.delete("1.0", "end")
        self.con_resultado.insert("1.0", texto)
        self.con_resultado.configure(state="disabled")

    def atualizar_comboboxes(self):
        ids_atualizados = self.gestor.obter_lista_ids()
        if ids_atualizados:
            self.rel_origem.configure(values=ids_atualizados)
            self.rel_destino.configure(values=ids_atualizados)
            self.con_origem.configure(values=ids_atualizados)
            self.con_destino.configure(values=ids_atualizados)
