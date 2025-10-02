import keyboard
import threading
from functions import executar_acao_macro

macros_carregados = {}

def executar_macro_thread(acoes_para_executar, estado_execucao, btn_executar=None):
    if estado_execucao["executando"]:
        return

    estado_execucao["executando"] = True
    if btn_executar:
        btn_executar.configure(state="disabled")

    for acao_str in acoes_para_executar:
        if not estado_execucao["executando"]:
            break
        executar_acao_macro(acao_str)

    estado_execucao["executando"] = False
    if btn_executar:
        btn_executar.configure(state="normal")

def registrar_hotkey(atalho, acoes):
    try:
        estado_execucao = {"executando": False}
        acoes_para_hotkey = list(acoes)
        keyboard.add_hotkey(
            atalho,
            lambda: threading.Thread(
                target=executar_macro_thread,
                args=(acoes_para_hotkey, estado_execucao),
                daemon=True
            ).start()
        )
        return True
    except Exception as e:
        return False, str(e)

def remover_hotkey(atalho):
    try:
        keyboard.remove_hotkey(atalho)
        return True
    except KeyError:
        return False

def limpar_todos_hotkeys():
    for macro_nome, macro_data in macros_carregados.items():
        if macro_data.get("atalho"):
            try:
                keyboard.remove_hotkey(macro_data["atalho"])
            except KeyError:
                pass