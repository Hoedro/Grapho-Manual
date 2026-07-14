# interface.py
import customtkinter as ctk
from tkinter import messagebox

class AppInterface(ctk.CTk):
    def __init__(self, gestor):
        super().__init__()
        self.gestor = gestor
        self.title("Sistema de Mapeamento de Relações e Conhecimento")
        self.geometry("700x500")
        
        # Tema e Cores
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Criação das Abas
        self.tabview = ctk.CTkTabview(self, width=650, height=450)
        self.tabview.pack(padx=20, pady=20)
        
        self.tab_entidades = self.tabview.add("Adicionar Entidade")
        self.tab_relacoes = self.tabview.add("Adicionar Relação")
        self.tab_visualizar = self.tabview.add("Visualização")

        self._construir_tab_entidades()
        self._construir_tab_relacoes()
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
        
        self.gestor.adicionar_entidade(
            id_val, 
            self.ent_nome.get(), 
            self.ent_tipo.get(), 
            self.ent_detalhes.get()
        )
        self.atualizar_comboboxes()
        messagebox.showinfo("Sucesso", f"Entidade '{self.ent_nome.get()}' guardada com sucesso!")
        self.ent_id.delete(0, 'end')
        self.ent_nome.delete(0, 'end')
        self.ent_detalhes.delete(0, 'end')

    def criar_relacao(self):
        origem = self.rel_origem.get()
        destino = self.rel_destino.get()
        tipo = self.rel_tipo.get()
        
        sucesso = self.gestor.adicionar_relacao(origem, destino, tipo)
        if sucesso:
            messagebox.showinfo("Sucesso", "Relação criada no grafo.")
        else:
            messagebox.showerror("Erro", "Não foi possível criar a relação. Verifique se os IDs existem.")

    def atualizar_comboboxes(self):
        ids_atualizados = self.gestor.obter_lista_ids()
        if ids_atualizados:
            self.rel_origem.configure(values=ids_atualizados)
            self.rel_destino.configure(values=ids_atualizados)