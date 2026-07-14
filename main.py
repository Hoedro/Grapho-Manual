# main.py
from gestor_grafos import GestorRedeProfissional
from interface import AppInterface

def iniciar_sistema():
    # 1. Inicializa o Backend e carrega os dados locais
    motor_dados = GestorRedeProfissional()

    # 2. Inicializa a Interface Gráfica passando o motor como dependência (Dependency Injection)
    app = AppInterface(gestor=motor_dados)

    # 3. Inicia o loop da interface gráfica
    app.mainloop()

if __name__ == "__main__":
    iniciar_sistema()