import requests
import time
import threading
import tkinter as tk
from colorama import Fore, Style
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from collections import deque


# ======= Função para obter cotação =======
def obter_cotacao():
    url = "https://economia.awesomeapi.com.br/json/last/USD-BRL"
    try:
        r = requests.get(url, timeout=5)
        data = r.json()
        return float(data["USDBRL"]["bid"])
    except Exception:
        return None


# ======= Monitor no CMD =======
def monitor_terminal(callback):
    print("Monitor de cotação do Dólar (USD/BRL) em tempo real\n")
    anterior = None
    while True:
        atual = obter_cotacao()
        if atual is None:
            time.sleep(5)
            continue

        if anterior is not None:
            if atual < anterior:
                cor = Fore.GREEN
                status = "↓ Dólar em baixa"
            elif atual > anterior:
                cor = Fore.RED
                status = "↑ Dólar em alta"
            else:
                cor = Fore.WHITE
                status = "→ Dólar estável"
            print(f"{cor}{status}: R$ {atual:.4f} (antes: R$ {anterior:.4f}){Style.RESET_ALL}")
        else:
            print(f"Dólar atual: R$ {atual:.4f}")

        callback(atual, anterior)
        anterior = atual
        time.sleep(5)


# ======= Criação do popup =======
def criar_popup():
    root = tk.Tk()
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.config(bg="black")
    root.attributes("-transparentcolor", "black")

    largura, altura = 220, 100
    root.geometry(f"{largura}x{altura}+40+40")

    lbl_titulo = tk.Label(root, text="$ → R$", font=("Arial", 9, "bold"), bg="black", fg="white")
    lbl_titulo.pack(pady=(5, 0))

    lbl_valor = tk.Label(root, text="Carregando...", font=("Arial", 16, "bold"), bg="black", fg="white")
    lbl_valor.pack(pady=(0, 2))

    # ---- Mini gráfico super compacto ----
    fig, ax = plt.subplots(figsize=(1.8, 0.25))  # gráfico bem pequeno
    fig.patch.set_alpha(0)
    ax.set_facecolor("black")

    # reduz margens ao mínimo
    plt.subplots_adjust(left=0.02, right=0.98, top=0.95, bottom=0.1)

    linha, = ax.plot([], [], color="white", linewidth=0.9)
    ax.tick_params(left=False, bottom=False, labelleft=False, labelbottom=False)
    for spine in ax.spines.values():
        spine.set_visible(False)

    canvas = FigureCanvasTkAgg(fig, master=root)
    canvas.get_tk_widget().pack(fill="x", expand=False, pady=(0, 3))

    historico = deque(maxlen=25)

    def atualizar(atual, anterior):
        if anterior is None or atual is None:
            return
        cor = "white"
        if atual < anterior:
            cor = "lime"
        elif atual > anterior:
            cor = "red"
        lbl_valor.config(text=f"R$ {atual:.4f}", fg=cor)
        historico.append(atual)
        linha.set_data(range(len(historico)), list(historico))
        ax.relim()
        ax.autoscale_view()
        linha.set_color(cor)
        canvas.draw_idle()

    def fechar(event=None):
        root.destroy()
        exit(0)
    root.bind("<Button-3>", fechar)

    return root, atualizar


# ======= Controle de posição =======
def controle_posicao(popup):
    largura, altura = 220, 100
    while True:
        print("\nEscolha a posição do popup:")
        print("1 → Superior esquerdo")
        print("2 → Superior centro")
        print("3 → Superior direito")
        print("4 → Meio esquerdo")
        print("5 → Meio centro")
        print("6 → Meio direito")
        print("7 → Inferior esquerdo")
        print("8 → Inferior centro")
        print("9 → Inferior direito")
        print("(Ou ENTER para manter no lugar atual)")
        escolha = input(">>> ").strip()

        sw, sh = popup.winfo_screenwidth(), popup.winfo_screenheight()

        if escolha == "1": x, y = 40, 40
        elif escolha == "2": x, y = (sw - largura) // 2, 40
        elif escolha == "3": x, y = sw - largura - 40, 40
        elif escolha == "4": x, y = 40, (sh - altura) // 2
        elif escolha == "5": x, y = (sw - largura) // 2, (sh - altura) // 2
        elif escolha == "6": x, y = sw - largura - 40, (sh - altura) // 2
        elif escolha == "7": x, y = 40, sh - altura - 60
        elif escolha == "8": x, y = (sw - largura) // 2, sh - altura - 60
        elif escolha == "9": x, y = sw - largura - 40, sh - altura - 60
        else:
            continue

        popup.geometry(f"{largura}x{altura}+{x}+{y}")
        print(Fore.CYAN + f"Popup movido para a posição {escolha}!" + Style.RESET_ALL)


# ======= Execução principal =======
if __name__ == "__main__":
    popup, atualizar_popup = criar_popup()

    t1 = threading.Thread(target=monitor_terminal, args=(atualizar_popup,), daemon=True)
    t1.start()

    t2 = threading.Thread(target=controle_posicao, args=(popup,), daemon=True)
    t2.start()

    popup.mainloop()
