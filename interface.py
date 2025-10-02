import customtkinter as ctk
import pyautogui
import keyboard
import threading
from tkinter import filedialog, messagebox
from functions import (executar_acao_macro, salvar_atalho_no_arquivo,
                       carregar_macro_do_arquivo, salvar_macro_em_arquivo)
from hotkeys import (executar_macro_thread, registrar_hotkey,
                     remover_hotkey, macros_carregados)

# Variáveis Globais
macro_lista = []
current_loaded_macro_data = None


def abrir_criador_macro(app):
    janela_macro = ctk.CTkToplevel(app)
    janela_macro.title("Criador de Macro")
    janela_macro.geometry("1050x700")

    main_container = ctk.CTkFrame(janela_macro)
    main_container.pack(fill="both", expand=True, padx=10, pady=10)

    frame_esquerdo = ctk.CTkScrollableFrame(main_container, width=450)
    frame_esquerdo.pack(side="left", fill="both", padx=(0, 5), pady=0)

    frame_direito = ctk.CTkFrame(main_container)
    frame_direito.pack(side="right", fill="both", expand=True, padx=(5, 0), pady=0)

    label_monitor = ctk.CTkLabel(frame_direito, text="Coordenadas do Mouse (tempo real):",
                                 font=("Segoe UI", 13, "bold"))
    label_monitor.pack(pady=(10, 3))

    label_xy_macro = ctk.CTkLabel(frame_direito, text="", font=("Consolas", 16, "bold"),
                                  text_color="white")
    label_xy_macro.pack(pady=(0, 3))

    label_instrucao_macro = ctk.CTkLabel(
        frame_direito,
        text="💡 Pressione 'P' para capturar a posição do mouse",
        font=("Segoe UI", 11),
        text_color="#aaaaaa"
    )
    label_instrucao_macro.pack(pady=(0, 10))

    ctk.CTkLabel(frame_direito, text="Macro em Construção",
                 font=("Segoe UI", 15, "bold")).pack(pady=(5, 5))
    
    macro_box = ctk.CTkTextbox(frame_direito, width=360, height=240, font=("Consolas", 10))
    macro_box.pack(pady=5, padx=15, fill="both", expand=True)

    frame_acoes_macro = ctk.CTkFrame(frame_direito, fg_color="transparent")
    frame_acoes_macro.pack(pady=10)

    ctk.CTkButton(frame_acoes_macro, text="❌ Limpar Tudo", width=170, height=32,
                  command=lambda: limpar_macro()).pack(side="left", padx=5)
    ctk.CTkButton(frame_acoes_macro, text="↩️ Desfazer Última", width=170, height=32,
                  command=lambda: desfazer_ultima()).pack(side="left", padx=5)

    ctk.CTkFrame(frame_direito, height=2, fg_color="#333333").pack(fill="x", padx=15, pady=8)

    ctk.CTkLabel(frame_direito, text="Nome do macro para salvar:",
                 font=("Segoe UI", 12)).pack(pady=(8, 5))
    entry_nome_macro = ctk.CTkEntry(frame_direito, width=300, height=32,
                                    placeholder_text="ex: clique_no_canto",
                                    font=("Segoe UI", 11))
    entry_nome_macro.pack(pady=5)

    ctk.CTkButton(frame_direito, text="💾 Salvar Macro", width=200, height=36,
                  font=("Segoe UI", 12, "bold"),
                  command=lambda: salvar_macro()).pack(pady=(8, 12))

    ctk.CTkLabel(frame_esquerdo, text="⚙️ Criar Ações", 
                 font=("Segoe UI", 20, "bold")).pack(pady=(10, 20))

    section1 = ctk.CTkFrame(frame_esquerdo, fg_color="#2b2b2b", corner_radius=10)
    section1.pack(fill="x", padx=15, pady=(0, 15))
    
    ctk.CTkLabel(section1, text="⏱️ Atraso entre ações", 
                 font=("Segoe UI", 13, "bold")).pack(pady=(15, 5))
    ctk.CTkLabel(section1, text="Define o tempo de espera após cada ação", 
                 font=("Segoe UI", 10), text_color="#888888").pack(pady=(0, 10))
    
    entry_atraso = ctk.CTkEntry(section1, width=120, height=32, 
                                placeholder_text="0.3", font=("Segoe UI", 11))
    entry_atraso.pack(pady=(0, 15))
    entry_atraso.insert(0, "0.3")

    section2 = ctk.CTkFrame(frame_esquerdo, fg_color="#2b2b2b", corner_radius=10)
    section2.pack(fill="x", padx=15, pady=(0, 15))
    
    ctk.CTkLabel(section2, text="🖱️ Posição do Mouse", 
                 font=("Segoe UI", 13, "bold")).pack(pady=(15, 5))
    ctk.CTkLabel(section2, text="Digite ou capture com 'P'", 
                 font=("Segoe UI", 10), text_color="#888888").pack(pady=(0, 10))
    
    frame_posicao = ctk.CTkFrame(section2, fg_color="transparent")
    frame_posicao.pack(pady=(0, 10))
    
    ctk.CTkLabel(frame_posicao, text="X:", font=("Segoe UI", 11)).pack(side="left", padx=(10, 5))
    entry_x = ctk.CTkEntry(frame_posicao, width=80, height=32, placeholder_text="X",
                          font=("Segoe UI", 11))
    entry_x.pack(side="left", padx=5)
    
    ctk.CTkLabel(frame_posicao, text="Y:", font=("Segoe UI", 11)).pack(side="left", padx=(15, 5))
    entry_y = ctk.CTkEntry(frame_posicao, width=80, height=32, placeholder_text="Y",
                          font=("Segoe UI", 11))
    entry_y.pack(side="left", padx=5)

    ctk.CTkButton(section2, text="➕ Adicionar Posição", width=200, height=32,
                  font=("Segoe UI", 11),
                  command=lambda: adicionar_posicao_mouse()).pack(pady=(5, 15))

    section3 = ctk.CTkFrame(frame_esquerdo, fg_color="#2b2b2b", corner_radius=10)
    section3.pack(fill="x", padx=15, pady=(0, 15))
    
    ctk.CTkLabel(section3, text="🖱️ Cliques do Mouse", 
                 font=("Segoe UI", 13, "bold")).pack(pady=(15, 10))
    
    frame_cliques = ctk.CTkFrame(section3, fg_color="transparent")
    frame_cliques.pack(pady=(0, 15))

    ctk.CTkButton(frame_cliques, text="⬅️ Esquerdo", width=120, height=32,
                  font=("Segoe UI", 10),
                  command=lambda: adicionar_clique("Clique esquerdo")).pack(side="left", padx=3)
    ctk.CTkButton(frame_cliques, text="➡️ Direito", width=120, height=32,
                  font=("Segoe UI", 10),
                  command=lambda: adicionar_clique("Clique direito")).pack(side="left", padx=3)
    ctk.CTkButton(frame_cliques, text="🖲️ Meio", width=120, height=32,
                  font=("Segoe UI", 10),
                  command=lambda: adicionar_clique("Clique meio")).pack(side="left", padx=3)

    section4 = ctk.CTkFrame(frame_esquerdo, fg_color="#2b2b2b", corner_radius=10)
    section4.pack(fill="x", padx=15, pady=(0, 15))
    
    ctk.CTkLabel(section4, text="⌨️ Pressionar Tecla", 
                 font=("Segoe UI", 13, "bold")).pack(pady=(15, 5))
    ctk.CTkLabel(section4, text="Digite a tecla ou combinação (ex: ctrl+c)", 
                 font=("Segoe UI", 10), text_color="#888888").pack(pady=(0, 10))
    
    entry_tecla = ctk.CTkEntry(section4, width=250, height=32,
                              placeholder_text="ex: enter, ctrl+c, shift+a",
                              font=("Segoe UI", 11))
    entry_tecla.pack(pady=(0, 10))

    ctk.CTkButton(section4, text="➕ Adicionar Tecla", width=200, height=32,
                  font=("Segoe UI", 11),
                  command=lambda: adicionar_tecla()).pack(pady=(0, 10))

    ctk.CTkLabel(section4, text="Teclas especiais:", 
                 font=("Segoe UI", 10), text_color="#aaaaaa").pack(pady=(10, 5))
    
    frame_teclas_linha1 = ctk.CTkFrame(section4, fg_color="transparent")
    frame_teclas_linha1.pack(pady=3)
    for tecla_especial in ["enter", "backspace", "delete", "tab"]:
        ctk.CTkButton(frame_teclas_linha1, text=tecla_especial.capitalize(), width=90, height=28,
                      font=("Segoe UI", 9),
                      command=lambda t=tecla_especial: adicionar_tecla_especial(t)).pack(side="left", padx=2)
    
    frame_teclas_linha2 = ctk.CTkFrame(section4, fg_color="transparent")
    frame_teclas_linha2.pack(pady=(3, 15))
    for tecla_especial in ["space", "esc", "alt"]:
        ctk.CTkButton(frame_teclas_linha2, text=tecla_especial.capitalize(), width=90, height=28,
                      font=("Segoe UI", 9),
                      command=lambda t=tecla_especial: adicionar_tecla_especial(t)).pack(side="left", padx=2)

    section5 = ctk.CTkFrame(frame_esquerdo, fg_color="#2b2b2b", corner_radius=10)
    section5.pack(fill="x", padx=15, pady=(0, 20))
    
    ctk.CTkLabel(section5, text="✍️ Digitar Texto Completo", 
                 font=("Segoe UI", 13, "bold")).pack(pady=(15, 5))
    ctk.CTkLabel(section5, text="O texto será digitado automaticamente", 
                 font=("Segoe UI", 10), text_color="#888888").pack(pady=(0, 10))
    
    entry_texto = ctk.CTkEntry(section5, width=300, height=32,
                              placeholder_text="ex: youtube.com",
                              font=("Segoe UI", 11))
    entry_texto.pack(pady=(0, 10))

    ctk.CTkButton(section5, text="➕ Adicionar Texto", width=200, height=32,
                  font=("Segoe UI", 11),
                  command=lambda: adicionar_texto()).pack(pady=(0, 15))

    hotkey_p_registrado = {"callback": None}
    
    def capturar_posicao_mouse():
        try:
            if not janela_macro.winfo_exists():
                return
            x, y = pyautogui.position()
            entry_x.delete(0, "end")
            entry_y.delete(0, "end")
            entry_x.insert(0, str(x))
            entry_y.insert(0, str(y))
        except (RuntimeError, KeyError):
            pass

    try:
        keyboard.remove_hotkey("p")
    except (KeyError, ValueError):
        pass
    
    try:
        keyboard.add_hotkey("p", capturar_posicao_mouse)
        hotkey_p_registrado["callback"] = True
    except (ValueError, RuntimeError):
        pass

    def desfocar_caixas(event):
        try:
            if not janela_macro.winfo_exists():
                return
            
            widget_class_name = event.widget.__class__.__name__.lower()
            if "entry" not in widget_class_name and "textbox" not in widget_class_name:
                janela_macro.focus_set()
        except (RuntimeError, AttributeError):
            pass

    janela_macro.bind_all("<Button-1>", desfocar_caixas, add="+")

    def atualizar_posicao_macro_loop():
        try:
            if janela_macro.winfo_exists():
                x, y = pyautogui.position()
                label_xy_macro.configure(text=f"{x}, {y}")
                janela_macro.after(50, atualizar_posicao_macro_loop)
        except (RuntimeError, AttributeError):
            pass

    janela_macro.after(50, atualizar_posicao_macro_loop)
    
    def adicionar_posicao_mouse():
        x = entry_x.get()
        y = entry_y.get()
        try:
            delay = float(entry_atraso.get() or 0.1)
        except ValueError:
            messagebox.showerror("Erro", "O valor de atraso deve ser um número.")
            return

        if x and y:
            acao_str = f"Mouse para ({x},{y}) [Atraso:{delay}]"
            macro_lista.append(acao_str)
            atualizar_macro()
            entry_x.delete(0, "end")
            entry_y.delete(0, "end")
        else:
            messagebox.showwarning("Aviso", "Por favor, insira as coordenadas X e Y.")

    def adicionar_clique(tipo):
        try:
            delay = float(entry_atraso.get() or 0.1)
        except ValueError:
            messagebox.showerror("Erro", "O valor de atraso deve ser um número.")
            return
        acao_str = f"{tipo} [Atraso:{delay}]"
        macro_lista.append(acao_str)
        atualizar_macro()

    def adicionar_tecla():
        tecla_input = entry_tecla.get()
        try:
            delay = float(entry_atraso.get() or 0.1)
        except ValueError:
            messagebox.showerror("Erro", "O valor de atraso deve ser um número.")
            return

        if tecla_input:
            acao_str = f"Pressionar tecla '{tecla_input}' [Atraso:{delay}]"
            macro_lista.append(acao_str)
            atualizar_macro()
            entry_tecla.delete(0, "end")
        else:
            messagebox.showwarning("Aviso", "Por favor, insira a tecla a ser pressionada.")

    def adicionar_tecla_especial(tecla_nome):
        try:
            delay = float(entry_atraso.get() or 0.1)
        except ValueError:
            messagebox.showerror("Erro", "O valor de atraso deve ser um número.")
            return
        acao_str = f"Pressionar tecla '{tecla_nome}' [Atraso:{delay}]"
        macro_lista.append(acao_str)
        atualizar_macro()

    def adicionar_texto():
        texto = entry_texto.get()
        try:
            delay = float(entry_atraso.get() or 0.1)
        except ValueError:
            messagebox.showerror("Erro", "O valor de atraso deve ser um número.")
            return

        if texto:
            macro_lista.append(f"Digitar texto \"{texto}\" [Atraso:{delay}]")
            atualizar_macro()
            entry_texto.delete(0, "end")
        else:
            messagebox.showwarning("Aviso", "Por favor, insira o texto a ser digitado.")

    def atualizar_macro():
        macro_box.delete("1.0", "end")
        for i, acao_item in enumerate(macro_lista, start=1):
            macro_box.insert("end", f"{i}. {acao_item}\n")

    def limpar_macro():
        macro_lista.clear()
        atualizar_macro()
        entry_x.delete(0, "end")
        entry_y.delete(0, "end")
        entry_tecla.delete(0, "end")
        entry_texto.delete(0, "end")
        entry_nome_macro.delete(0, "end")
        entry_atraso.delete(0, "end")
        entry_atraso.insert(0, "0.3")

    def desfazer_ultima():
        if macro_lista:
            macro_lista.pop()
            atualizar_macro()

    def salvar_macro():
        nome = entry_nome_macro.get().strip()
        if not nome:
            messagebox.showwarning("Aviso", "Por favor, insira um nome para o macro.")
            return
        if not macro_lista:
            messagebox.showwarning("Aviso", "O macro está vazio. Adicione ações antes de salvar.")
            return

        caminho_destino = filedialog.askdirectory(title="Selecionar Pasta Para Salvar Macro")
        if not caminho_destino:
            return

        caminho_completo = f"{caminho_destino}/{nome}.json"
        if salvar_macro_em_arquivo(caminho_completo, nome, list(macro_lista)):
            messagebox.showinfo("Sucesso",
                                f"Macro '{nome}' salvo com sucesso em:\n{caminho_completo}")

    def on_close_criador():
        if hotkey_p_registrado["callback"]:
            try:
                keyboard.remove_hotkey("p")
            except (KeyError, ValueError):
                pass
        janela_macro.destroy()
    
    janela_macro.protocol("WM_DELETE_WINDOW", on_close_criador)


def carregar_macro(app):
    """Abre a janela para carregar, visualizar e atribuir atalhos a macros existentes."""
    global current_loaded_macro_data

    caminho = filedialog.askopenfilename(title="Selecionar macro",
                                         filetypes=[("Arquivos JSON", "*.json")])
    if not caminho:
        return

    dados_macro = carregar_macro_do_arquivo(caminho)
    if not dados_macro:
        return

    current_loaded_macro_data = dados_macro
    acoes = dados_macro["acoes"]
    nome_macro_carregado = dados_macro["nome"]
    atalho_salvo = dados_macro.get("atalho", "")
    atalho_parar_salvo = dados_macro.get("atalho_parar", "")
    modo_repeticao_salvo = dados_macro.get("modo_repeticao", "repeat")  # Default to repeat
    num_repeticoes_salvo = dados_macro.get("num_repeticoes", 1)

    janela_macro_carregado = ctk.CTkToplevel(app)
    janela_macro_carregado.title(f"Macro Carregado: {nome_macro_carregado}")
    janela_macro_carregado.geometry("520x780")  # Slightly reduced height

    ctk.CTkLabel(janela_macro_carregado, text=f"Ações do Macro: {nome_macro_carregado}",
                 font=("Segoe UI", 18)).pack(pady=10)
    box = ctk.CTkTextbox(janela_macro_carregado, width=450, height=200)
    box.pack(pady=5)

    for i, acao_str in enumerate(acoes, start=1):
        box.insert("end", f"{i}. {acao_str}\n")

    # === REPEAT MODE SECTION ===
    ctk.CTkLabel(janela_macro_carregado, text="Modo de Repetição:",
                 font=("Segoe UI", 15, "bold")).pack(pady=(15, 5))

    modo_repeticao = ctk.StringVar(value=modo_repeticao_salvo)

    frame_repeticao = ctk.CTkFrame(janela_macro_carregado, fg_color="#2b2b2b", corner_radius=10)
    frame_repeticao.pack(fill="x", padx=20, pady=10)

    ctk.CTkRadioButton(frame_repeticao, text="Repetir X vezes", 
                      variable=modo_repeticao, value="repeat",
                      font=("Segoe UI", 12)).pack(anchor="w", padx=20, pady=(15, 5))

    # Number of repetitions entry
    frame_num_repeticoes = ctk.CTkFrame(frame_repeticao, fg_color="transparent")
    frame_num_repeticoes.pack(anchor="w", padx=50, pady=(0, 10))
    
    ctk.CTkLabel(frame_num_repeticoes, text="Número de vezes:", 
                font=("Segoe UI", 11)).pack(side="left", padx=(0, 5))
    entry_num_repeticoes = ctk.CTkEntry(frame_num_repeticoes, width=80, height=28,
                                        font=("Segoe UI", 11))
    entry_num_repeticoes.pack(side="left")
    entry_num_repeticoes.insert(0, str(num_repeticoes_salvo))

    ctk.CTkRadioButton(frame_repeticao, text="Repetir para sempre (até parar)", 
                      variable=modo_repeticao, value="forever",
                      font=("Segoe UI", 12)).pack(anchor="w", padx=20, pady=(5, 15))

    # Start Hotkey Section
    ctk.CTkLabel(janela_macro_carregado, text="Atalho para Iniciar (ex: ctrl+alt+a):",
                 font=("Segoe UI", 14)).pack(pady=(10, 0))
    entry_atalho = ctk.CTkEntry(janela_macro_carregado, width=200,
                                placeholder_text="Digite o atalho aqui")
    entry_atalho.pack(pady=5)

    if atalho_salvo:
        entry_atalho.insert(0, atalho_salvo)

    # Stop Hotkey Section
    ctk.CTkLabel(janela_macro_carregado, text="Atalho para Parar (ex: esc):",
                 font=("Segoe UI", 14)).pack(pady=(15, 0))
    entry_atalho_parar = ctk.CTkEntry(janela_macro_carregado, width=200,
                                      placeholder_text="Digite o atalho para parar")
    entry_atalho_parar.pack(pady=5)

    if atalho_parar_salvo:
        entry_atalho_parar.insert(0, atalho_parar_salvo)
    else:
        entry_atalho_parar.insert(0, "esc")

    estado_execucao = {"executando": False}
    registered_hotkeys = {"start": None, "stop": None}

    def executar_macro_carregado_thread_wrapper(acoes_para_executar):
        """Wrapper para executar macro com controle de botão."""
        if estado_execucao["executando"]:
            return
        
        estado_execucao["executando"] = True
        btn_executar.configure(state="disabled")

        modo = modo_repeticao.get()
        
        try:
            num_repeticoes = int(entry_num_repeticoes.get() or 1)
            if num_repeticoes < 1:
                num_repeticoes = 1
        except ValueError:
            num_repeticoes = 1

        if modo == "once":
            # Execute once
            for acao_str in acoes_para_executar:
                if not estado_execucao["executando"]:
                    break
                executar_acao_macro(acao_str)
        
        elif modo == "repeat":
            # Execute X times
            for i in range(num_repeticoes):
                if not estado_execucao["executando"]:
                    break
                for acao_str in acoes_para_executar:
                    if not estado_execucao["executando"]:
                        break
                    executar_acao_macro(acao_str)
        
        elif modo == "forever":
            # Execute forever until stopped
            while estado_execucao["executando"]:
                for acao_str in acoes_para_executar:
                    if not estado_execucao["executando"]:
                        break
                    executar_acao_macro(acao_str)

        estado_execucao["executando"] = False
        btn_executar.configure(state="normal")

    def parar_macro_carregado():
        estado_execucao["executando"] = False
        btn_executar.configure(state="normal")

    frame_botoes = ctk.CTkFrame(janela_macro_carregado)
    frame_botoes.pack(pady=10)

    btn_executar = ctk.CTkButton(
        frame_botoes,
        text="▶️ Executar Macro",
        command=lambda: threading.Thread(
            target=executar_macro_carregado_thread_wrapper,
            args=(acoes,),
            daemon=True
        ).start()
    )
    btn_executar.pack(side="left", padx=5)
    ctk.CTkButton(frame_botoes, text="⏹️ Parar Execução",
                  command=parar_macro_carregado).pack(side="left", padx=5)

    def registrar_atalho_macro():
        atalho = entry_atalho.get().strip()
        atalho_parar = entry_atalho_parar.get().strip()
        
        if not atalho:
            messagebox.showwarning("Aviso", "Por favor, defina um atalho para iniciar o macro.")
            return

        if not atalho_parar:
            messagebox.showwarning("Aviso", "Por favor, defina um atalho para parar o macro.")
            return

        macro_nome = current_loaded_macro_data["nome"]

        # Remove old hotkeys if they exist
        if registered_hotkeys["start"]:
            try:
                keyboard.remove_hotkey(registered_hotkeys["start"])
            except (KeyError, ValueError):
                pass

        if registered_hotkeys["stop"]:
            try:
                keyboard.remove_hotkey(registered_hotkeys["stop"])
            except (KeyError, ValueError):
                pass

        # Also check in macros_carregados
        if macro_nome in macros_carregados:
            if macros_carregados[macro_nome].get("atalho"):
                try:
                    keyboard.remove_hotkey(macros_carregados[macro_nome]["atalho"])
                except (KeyError, ValueError):
                    pass
            if macros_carregados[macro_nome].get("atalho_parar"):
                try:
                    keyboard.remove_hotkey(macros_carregados[macro_nome]["atalho_parar"])
                except (KeyError, ValueError):
                    pass

        try:
            acoes_para_hotkey = list(current_loaded_macro_data["acoes"])
            
            # Register start hotkey
            keyboard.add_hotkey(atalho, lambda: threading.Thread(
                target=executar_macro_carregado_thread_wrapper,
                args=(acoes_para_hotkey,),
                daemon=True
            ).start())
            registered_hotkeys["start"] = atalho

            # Register stop hotkey
            keyboard.add_hotkey(atalho_parar, parar_macro_carregado)
            registered_hotkeys["stop"] = atalho_parar

            # Update current_loaded_macro_data and save to file
            current_loaded_macro_data["atalho"] = atalho
            current_loaded_macro_data["atalho_parar"] = atalho_parar
            current_loaded_macro_data["modo_repeticao"] = modo_repeticao.get()
            try:
                current_loaded_macro_data["num_repeticoes"] = int(entry_num_repeticoes.get() or 1)
            except ValueError:
                current_loaded_macro_data["num_repeticoes"] = 1
            
            macros_carregados[macro_nome] = current_loaded_macro_data
            
            # Save all settings to file
            try:
                import json
                with open(current_loaded_macro_data["caminho_arquivo"], "r+", encoding="utf-8") as f:
                    dados = json.load(f)
                    dados["atalho"] = atalho
                    dados["atalho_parar"] = atalho_parar
                    dados["modo_repeticao"] = modo_repeticao.get()
                    dados["num_repeticoes"] = current_loaded_macro_data["num_repeticoes"]
                    f.seek(0)
                    json.dump(dados, f, indent=2, ensure_ascii=False)
                    f.truncate()
            except Exception as e:
                print(f"Erro ao salvar configurações: {e}")

            modo_texto = {"repeat": f"{current_loaded_macro_data['num_repeticoes']}x", "forever": "Para sempre"}
            messagebox.showinfo("Sucesso",
                              f"✅ Atalhos registrados com sucesso!\n\n"
                              f"Iniciar: '{atalho}'\n"
                              f"Parar: '{atalho_parar}'\n"
                              f"Modo: {modo_texto.get(modo_repeticao.get(), '1x')}")

        except ValueError as ve:
            messagebox.showerror("Erro de Atalho",
                               f"Erro ao registrar atalho: {ve}\n\nVerifique a sintaxe do atalho (ex: 'ctrl+alt+s').")
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro ao registrar o atalho: {e}")

    ctk.CTkButton(janela_macro_carregado, text="✅ Registrar Atalhos",
                  command=registrar_atalho_macro, height=36,
                  font=("Segoe UI", 12, "bold")).pack(pady=15)

    # Clean up hotkeys when window closes
    def on_close():
        if registered_hotkeys["start"]:
            try:
                keyboard.remove_hotkey(registered_hotkeys["start"])
            except:
                pass
        if registered_hotkeys["stop"]:
            try:
                keyboard.remove_hotkey(registered_hotkeys["stop"])
            except:
                pass
        janela_macro_carregado.destroy()

    janela_macro_carregado.protocol("WM_DELETE_WINDOW", on_close)


def criar_janela_principal():
    """Cria e retorna a janela principal do aplicativo."""
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Hub de Macros")
    app.geometry("400x300")

    ctk.CTkLabel(app, text="Hub de Macros", font=("Segoe UI", 20)).pack(pady=20)
    ctk.CTkButton(app, text="Criar Macro",
                  command=lambda: abrir_criador_macro(app)).pack(pady=10)
    ctk.CTkButton(app, text="Carregar Macro",
                  command=lambda: carregar_macro(app)).pack(pady=10)

    return app
