# Sistema de Mapeamento de Relações Profissionais (Grafo Laboral)

Este projeto é uma aplicação modular em Python desenhada para mapear, visualizar e consultar relações profissionais e de conhecimento através de uma arquitetura de grafos. 

## 🎯 Objetivo
Permitir a introdução manual de entidades (Pessoas, Websites, Departamentos) e estabelecer relações direcionais entre elas (ex: `CONHECE`, `DEVE_FAVORES_A`, `TRABALHA_COM`). O sistema gera uma visualização interativa em HTML.

## ⚙️ Arquitetura
O sistema está dividido em três módulos centrais:
- **`main.py`**: Orquestrador central e ponto de entrada da aplicação.
- **`gestor_grafos.py`**: Motor lógico de dados construído sobre `NetworkX` e visualização interativa via `PyVis`.
- **`interface.py`**: Interface gráfica de utilizador (GUI) desenvolvida em `CustomTkinter`.

## 🚀 Instalação e Execução

1. Clone este repositório:
   ```bash
   git clone [https://github.com/SEU_UTILIZADOR/nome-do-repositorio.git](https://github.com/SEU_UTILIZADOR/nome-do-repositorio.git)