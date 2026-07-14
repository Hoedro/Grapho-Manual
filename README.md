# Sistema de Mapeamento de Relações Profissionais (Grapho Manual)

Aplicação modular em Python para mapear, visualizar e **consultar** a sua rede de contactos profissionais através de um grafo. Introduza pessoas, empresas, websites e software, ligue-os com relações direcionais (`CONHECE`, `TRABALHA_COM`, `DEVE_FAVORES_A`, ...) e depois faça perguntas à rede:

- **"Como chego à Universidade X?"** — mostra a cadeia de contactos mais curta até lá (ex: *Eu → CONHECE → António → TRABALHA_COM → Universidade X*).
- **"Quem sabe de redes?"** — pesquisa por nome, especialidade ou tipo de relação.
- **"Quem são os contactos-chave da minha rede?"** — relatórios com hubs, conectores, isolados e grupos separados, exportáveis para Markdown.

## ⚙️ Arquitetura

- **`main.py`** — ponto de entrada da aplicação.
- **`gestor_grafos.py`** — motor de dados sobre `NetworkX` (`MultiDiGraph`: suporta várias relações entre o mesmo par de entidades) com visualização interativa via `PyVis`.
- **`consultas.py`** — consultas à rede: caminhos entre entidades e pesquisa por competência.
- **`relatorios.py`** — relatórios: estatísticas, hubs, conectores, contactos isolados e ilhas.
- **`interface.py`** — interface gráfica em `CustomTkinter`, com abas para adicionar entidades, criar relações, consultar, gerar relatórios e visualizar.

Os dados são guardados localmente em `rede_laboral.json`.

## 🚀 Instalação e Execução

Requer Python 3.10 ou superior.

```bash
git clone https://github.com/Hoedro/Grapho-Manual.git
cd Grapho-Manual
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## 📖 Utilização

1. **Adicionar Entidade** — crie pessoas, empresas, websites ou software. Cada entidade precisa de um ID único (ex: `p_antonio`, `uni_x`).
2. **Adicionar Relação** — ligue duas entidades com uma relação direcional. O mesmo par pode ter várias relações diferentes.
3. **Consultas** — encontre o caminho entre duas entidades ou pesquise por termo (a pesquisa ignora acentos e maiúsculas e também apanha rótulos de relações, ex: "programar" encontra `SABE_PROGRAMAR_EM`).
4. **Relatórios** — mostra os hubs (quem tem mais ligações), os conectores (quem serve de ponte entre grupos), os contactos isolados e as ilhas (grupos sem ligação entre si). Pode exportar para um ficheiro Markdown.
5. **Visualização** — gera um grafo interativo em HTML e abre-o no navegador.

## 🔒 Privacidade

O ficheiro `rede_laboral.json` contém os seus contactos pessoais e está no `.gitignore` — **não é enviado para o GitHub**. Faça uma cópia de segurança dele à parte.
