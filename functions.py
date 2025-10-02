import pyautogui
import json
import time
from tkinter import messagebox

def executar_acao_macro(acao_str):
    delay = 0.3
    if "[Atraso:" in acao_str:
        try:
            delay_part = acao_str.split("[Atraso:")[1].split("]")[0]
            delay = float(delay_part)
            acao_str = acao_str.split(" [Atraso:")[0]
        except (IndexError, ValueError):
            pass

    if acao_str.startswith("Mouse para"):
        pos = acao_str.split("(")[1].split(")", 1)[0]
        x, y = map(int, pos.split(","))
        pyautogui.moveTo(x, y)
    elif acao_str == "Clique esquerdo":
        pyautogui.click(button="left")
    elif acao_str == "Clique direito":
        pyautogui.click(button="right")
    elif acao_str == "Clique meio":
        pyautogui.click(button="middle")
    elif acao_str.startswith("Pressionar tecla"):
        tecla = acao_str.split("'")[1]
        
        teclas_especiais = ['enter', 'backspace', 'delete', 'tab', 'space', 'esc', 
                           'alt', 'ctrl', 'shift', 'up', 'down', 'left', 'right',
                           'home', 'end', 'pageup', 'pagedown', 'f1', 'f2', 'f3', 
                           'f4', 'f5', 'f6', 'f7', 'f8', 'f9', 'f10', 'f11', 'f12']
        
        if '+' in tecla or tecla.lower() in teclas_especiais:
            pyautogui.hotkey(*tecla.split('+'))
        elif len(tecla) == 1:
            pyautogui.press(tecla)
        else:
            for char in tecla:
                if char == ',':
                    pyautogui.press(',')
                else:
                    pyautogui.press(char)
                time.sleep(0.05)
    elif acao_str.startswith("Digitar texto"):
        texto = acao_str.split('"')[1]
        pyautogui.typewrite(texto, interval=0.05)

    time.sleep(delay)

def salvar_atalho_no_arquivo(caminho_arquivo, atalho_para_salvar):
    """Salva o atalho no arquivo JSON original do macro."""
    try:
        with open(caminho_arquivo, "r+", encoding="utf-8") as f:
            dados = json.load(f)
            dados["atalho"] = atalho_para_salvar
            f.seek(0)
            json.dump(dados, f, indent=2, ensure_ascii=False)
            f.truncate()
    except Exception as e:
        messagebox.showerror("Erro ao Salvar Atalho",
                           f"Não foi possível salvar o atalho no arquivo original: {e}")

def carregar_macro_do_arquivo(caminho):
    """Carrega um macro de um arquivo JSON."""
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            dados_macro = json.load(f)
            return {
                "acoes": dados_macro.get("acoes", []),
                "nome": dados_macro.get("nome", "Macro sem nome"),
                "atalho": dados_macro.get("atalho", ""),
                "caminho_arquivo": caminho
            }
    except Exception as e:
        messagebox.showerror("Erro", f"Não foi possível carregar o macro: {e}")
        return None

def salvar_macro_em_arquivo(caminho_completo, nome, macro_lista):
    """Salva um macro em um arquivo JSON."""
    try:
        dados_macro = {
            "nome": nome,
            "acoes": macro_lista,
            "atalho": ""
        }
        with open(caminho_completo, "w", encoding="utf-8") as f:
            json.dump(dados_macro, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        messagebox.showerror("Erro", f"Ocorreu um erro ao salvar o macro: {e}")
        return False