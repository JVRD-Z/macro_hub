from tkinter import messagebox
from interface import criar_janela_principal
from hotkeys import limpar_todos_hotkeys

def main():
    app = criar_janela_principal()

    def on_closing():
        if messagebox.askokcancel("Sair",
                                  "Deseja realmente sair do aplicativo? Os atalhos de macro serão desativados."):
            limpar_todos_hotkeys()
            app.destroy()

    app.protocol("WM_DELETE_WINDOW", on_closing)
    app.mainloop()

if __name__ == "__main__":
    main()