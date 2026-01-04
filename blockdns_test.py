#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BlockDNS - Teste de Bloqueio de Domínio
Aplicação local para testar bloqueio de domínios na rede do usuário.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import subprocess
import threading
import platform
import re
import time
import webbrowser
from datetime import datetime
import math
import os

# Tentar importar PIL para suporte a imagens
try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False




class LoadingSpinner(tk.Canvas):
    """Spinner de loading animado moderno"""
    def __init__(self, parent, size=40, color="#4A90E2"):
        self.size = size
        self.color = color
        super().__init__(parent, width=size, height=size, 
                        highlightthickness=0, relief=tk.FLAT, bg=parent.cget('bg'))
        self.angle = 0
        self.animation_id = None
        self.is_running = False
    
    def start(self):
        if not self.is_running:
            self.is_running = True
            self.animate()
    
    def stop(self):
        self.is_running = False
        if self.animation_id:
            self.after_cancel(self.animation_id)
        self.delete("all")
    
    def animate(self):
        if not self.is_running:
            return
        
        self.delete("all")
        center = self.size // 2
        radius = self.size // 3
        
        # Desenhar círculo animado
        for i in range(8):
            angle = (self.angle + i * 45) * math.pi / 180
            x = center + radius * math.cos(angle)
            y = center + radius * math.sin(angle)
            
            alpha = 1.0 - (i * 0.12)
            if alpha < 0.2:
                alpha = 0.2
            
            color_intensity = int(255 * alpha)
            color = f"#{color_intensity:02x}{color_intensity:02x}{255:02x}"
            
            self.create_oval(x-3, y-3, x+3, y+3, fill=color, outline="")
        
        self.angle = (self.angle + 10) % 360
        self.animation_id = self.after(30, self.animate)


class BlockDNSTester:
    def __init__(self, root):
        self.root = root
        self.root.title("BlockDNS - Teste de Bloqueio de Domínio")
        
        # Configurar para alta qualidade (Full HD ou maior)
        # Obter resolução da tela
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        
        # Usar pelo menos 1920x1080 ou 80% da tela, o que for menor
        window_width = min(1920, int(screen_width * 0.85))
        window_height = min(1080, int(screen_height * 0.85))
        
        self.root.geometry(f"{window_width}x{window_height}")
        self.root.resizable(True, True)
        self.root.minsize(1200, 700)
        
        # Configurar DPI awareness para melhor qualidade
        try:
            # Windows DPI awareness
            if platform.system() == 'Windows':
                try:
                    from ctypes import windll
                    windll.shcore.SetProcessDpiAwareness(1)
                except:
                    pass
        except:
            pass
        
        # Cores modernas e neutras
        self.bg_color = "#F8F9FA"
        self.card_color = "#FFFFFF"
        self.border_color = "#E1E4E8"
        self.primary_color = "#2C3E50"
        self.primary_hover = "#34495E"
        self.text_color = "#2C3E50"
        self.text_light = "#6C757D"
        self.hover_bg = "#F1F3F5"
        
        # Configurar cor de fundo
        self.root.configure(bg=self.bg_color)
        
        # Configurar ícone da janela (barra de tarefas e canto superior esquerdo)
        self.set_window_icon()
        
        # Variáveis
        self.testing = False
        self.results = {}
        self.all_results = []  # Lista de todos os resultados para ordenação
        self.sort_ascending = True  # Controla direção da ordenação (A-Z / Z-A)
        
        # Detectar sistema operacional
        self.os_type = platform.system().lower()
        
        # Configurar estilos modernos
        self.setup_styles()
        
        # Criar widgets da interface
        self.create_widgets()
    
    def set_window_icon(self):
        """Configura o ícone da janela usando a logo"""
        try:
            if HAS_PIL:
                logo_path = os.path.join(os.path.dirname(__file__), "ORIGEM_icone_semfundo_1.png")
                if os.path.exists(logo_path):
                    # Carregar e redimensionar para tamanhos de ícone padrão
                    logo_img = Image.open(logo_path)
                    
                    # Criar múltiplos tamanhos para melhor qualidade em diferentes contextos
                    # Tamanho padrão para ícone de janela (32x32 é comum)
                    icon_sizes = [(32, 32), (16, 16), (48, 48), (64, 64)]
                    self.icon_images = []  # Manter referência para evitar garbage collection
                    
                    for size in icon_sizes:
                        resized = logo_img.resize(size, Image.Resampling.LANCZOS)
                        photo = ImageTk.PhotoImage(resized)
                        self.icon_images.append(photo)  # Guardar referência
                    
                    # Usar o método iconphoto que aceita múltiplos tamanhos
                    # O primeiro será usado como padrão
                    if self.icon_images:
                        self.root.iconphoto(True, *self.icon_images)
                    
                    # Para Windows, também tentar criar arquivo .ico temporário se necessário
                    # Mas iconphoto geralmente funciona bem
                    
        except Exception as e:
            # Se não conseguir carregar o ícone, continuar sem ele
            self.icon_images = []
            pass
    
    def setup_styles(self):
        """Configura estilos modernos para ttk widgets"""
        style = ttk.Style()
        
        # Tentar usar tema moderno
        try:
            style.theme_use('clam')
        except:
            pass
        
        # Configurar fonte arredondada (tentar várias opções)
        font_family = "Segoe UI"
        try:
            # Testar se a fonte existe
            test_font = tk.Font(family=font_family, size=10)
            if test_font.actual()['family'] != font_family:
                font_family = "Arial"
        except:
            font_family = "Arial"
        
        self.font_normal = (font_family, 10)
        self.font_bold = (font_family, 12, "bold")
        self.font_title = (font_family, 18, "bold")
        self.font_small = (font_family, 9)
        
        # Estilo para Treeview
        style.configure("Treeview", 
                       background=self.card_color,
                       foreground=self.text_color,
                       fieldbackground=self.card_color,
                       font=self.font_normal,
                       rowheight=25)
        
        style.configure("Treeview.Heading",
                      background=self.bg_color,
                      foreground=self.text_color,
                      font=(font_family, 10, "bold"),
                      relief=tk.FLAT)
        
        style.map("Treeview.Heading",
                 background=[("active", self.primary_color)],
                 foreground=[("active", "white")])
        
        # Estilo para botões ttk modernos com bordas
        style.configure("TButton",
                       font=self.font_normal,
                       padding=(15, 10),
                       relief=tk.FLAT,
                       borderwidth=1,
                       focuscolor='none')
        
        style.map("TButton",
                 background=[("active", self.hover_bg),
                            ("!disabled", self.card_color)],
                 foreground=[("!disabled", self.text_color)],
                 bordercolor=[("!disabled", self.border_color),
                             ("active", self.primary_color)],
                 lightcolor=[("!disabled", self.border_color)],
                 darkcolor=[("!disabled", self.border_color)])
        
        # Estilo para botão primário
        style.configure("Primary.TButton",
                       font=self.font_bold,
                       padding=(20, 12),
                       relief=tk.FLAT,
                       borderwidth=1)
        
        style.map("Primary.TButton",
                 background=[("active", self.primary_hover),
                            ("!disabled", self.primary_color)],
                 foreground=[("!disabled", "white")],
                 bordercolor=[("!disabled", self.primary_color),
                             ("active", self.primary_hover)])
        
        # Estilo para botões de ação com destaque
        style.configure("Action.TButton",
                       font=self.font_normal,
                       padding=(15, 10),
                       relief=tk.RAISED,
                       borderwidth=1)
        
        style.map("Action.TButton",
                 background=[("active", "#E9ECEF"),
                            ("!disabled", "#F8F9FA")],
                 foreground=[("!disabled", self.text_color)],
                 bordercolor=[("!disabled", "#CED4DA"),
                             ("active", "#ADB5BD")],
                 lightcolor=[("!disabled", "#DEE2E6")],
                 darkcolor=[("!disabled", "#CED4DA")],
                 relief=[("pressed", tk.SUNKEN),
                        ("!pressed", tk.RAISED)])
        
        # Estilo para ScrolledText
        style.configure("TFrame", background=self.bg_color)
        
    def create_widgets(self):
        """Cria os widgets da interface"""
        # Frame principal com padding
        main_frame = tk.Frame(self.root, bg=self.bg_color, padx=20, pady=20)
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)  # Área de domínios
        main_frame.rowconfigure(6, weight=1)  # Área de resultados
        
        # Título moderno com logo
        title_frame = tk.Frame(main_frame, bg=self.bg_color)
        title_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 20))
        
        # Carregar e exibir logo
        try:
            if HAS_PIL:
                logo_path = os.path.join(os.path.dirname(__file__), "ORIGEM_icone_semfundo_1.png")
                if os.path.exists(logo_path):
                    logo_img = Image.open(logo_path)
                    # Redimensionar logo para tamanho adequado (altura ~50px)
                    logo_img = logo_img.resize((50, 50), Image.Resampling.LANCZOS)
                    self.logo_photo = ImageTk.PhotoImage(logo_img)
                    
                    logo_label = tk.Label(
                        title_frame,
                        image=self.logo_photo,
                        bg=self.bg_color
                    )
                    logo_label.pack(side=tk.LEFT, padx=(0, 15))
        except Exception as e:
            # Se não conseguir carregar a logo, continuar sem ela
            pass
        
        title_label = tk.Label(
            title_frame, 
            text="🌐 BlockDNS",
            font=self.font_title,
            bg=self.bg_color,
            fg=self.text_color
        )
        title_label.pack(side=tk.LEFT)
        
        subtitle_label = tk.Label(
            title_frame,
            text="Teste de Bloqueio de Domínio",
            font=self.font_small,
            bg=self.bg_color,
            fg=self.text_light
        )
        subtitle_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # Card para área de entrada com borda
        input_card = tk.Frame(main_frame, bg=self.card_color, relief=tk.FLAT, bd=1, 
                             highlightbackground=self.border_color, highlightthickness=1)
        input_card.grid(row=1, column=0, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 15))
        input_card.columnconfigure(0, weight=1)
        input_card.rowconfigure(1, weight=1)
        
        # Label e campo de entrada de domínios
        domains_label = tk.Label(
            input_card, 
            text="Domínios (um por linha):",
            font=self.font_normal,
            bg=self.card_color,
            fg=self.text_color,
            anchor=tk.W
        )
        domains_label.grid(row=0, column=0, sticky=tk.W, padx=15, pady=(15, 8))
        
        # Frame para o texto com borda simples
        text_frame = tk.Frame(input_card, bg=self.card_color, relief=tk.FLAT, bd=1, highlightbackground=self.border_color, highlightthickness=1)
        text_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=15, pady=(0, 15))
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)
        
        self.domains_text = scrolledtext.ScrolledText(
            text_frame, 
            height=8, 
            wrap=tk.WORD,
            font=self.font_normal,
            bg=self.card_color,
            fg=self.text_color,
            relief=tk.FLAT,
            bd=0,
            padx=15,
            pady=15,
            insertbackground=self.primary_color
        )
        self.domains_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Frame para botão e loading (fixo, sempre visível)
        control_frame = tk.Frame(main_frame, bg=self.bg_color)
        control_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        control_frame.columnconfigure(1, weight=1)
        
        # Botão de teste moderno com borda
        self.test_button = ttk.Button(
            control_frame,
            text="▶ Iniciar Teste",
            command=self.start_test,
            style="Primary.TButton"
        )
        self.test_button.grid(row=0, column=0, padx=(0, 15))
        
        # Frame para loading moderno
        loading_frame = tk.Frame(control_frame, bg=self.bg_color)
        loading_frame.grid(row=0, column=1, sticky=(tk.W, tk.E))
        loading_frame.columnconfigure(0, weight=1)
        
        # Spinner de loading
        spinner_frame = tk.Frame(loading_frame, bg=self.bg_color)
        spinner_frame.grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        
        self.loading_spinner = LoadingSpinner(spinner_frame, size=30, color=self.primary_color)
        self.loading_spinner.pack(side=tk.LEFT, padx=(0, 10))
        
        # Label de status do loading
        self.loading_label = tk.Label(
            loading_frame, 
            text="",
            font=self.font_small,
            bg=self.bg_color,
            fg=self.text_light
        )
        self.loading_label.grid(row=0, column=1, sticky=tk.W)
        
        # Área de resultados
        results_header_frame = tk.Frame(main_frame, bg=self.bg_color)
        results_header_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        results_header_frame.columnconfigure(0, weight=1)
        
        results_label = tk.Label(
            results_header_frame, 
            text="📊 Resultados", 
            font=self.font_bold,
            bg=self.bg_color,
            fg=self.text_color
        )
        results_label.grid(row=0, column=0, sticky=tk.W)
        
        # Botões de ação para resultados (em frame separado)
        actions_frame = tk.Frame(results_header_frame, bg=self.bg_color)
        actions_frame.grid(row=0, column=1, sticky=tk.E)
        
        # Botões modernos com bordas destacadas e sombreamento
        self.sort_button = ttk.Button(
            actions_frame,
            text="🔀 Ordenar",
            command=self.sort_results,
            style="Action.TButton"
        )
        self.sort_button.grid(row=0, column=0, padx=3)
        
        copy_acc_btn = ttk.Button(
            actions_frame,
            text="✓ Copiar Acessíveis",
            command=self.copy_accessible,
            style="Action.TButton"
        )
        copy_acc_btn.grid(row=0, column=1, padx=3)
        
        copy_blk_btn = ttk.Button(
            actions_frame,
            text="✗ Copiar Bloqueados",
            command=self.copy_blocked,
            style="Action.TButton"
        )
        copy_blk_btn.grid(row=0, column=2, padx=3)
        
        export_btn = ttk.Button(
            actions_frame,
            text="💾 Exportar",
            command=self.export_results,
            style="Action.TButton"
        )
        export_btn.grid(row=0, column=3, padx=3)
        
        # Frame para resultados com scrollbar (card com borda)
        results_card = tk.Frame(main_frame, bg=self.card_color, relief=tk.FLAT, bd=1, 
                               highlightbackground=self.border_color, highlightthickness=1)
        results_card.grid(row=6, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        results_card.columnconfigure(0, weight=1)
        results_card.rowconfigure(0, weight=1)
        
        results_frame = tk.Frame(results_card, bg=self.card_color)
        results_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=2, pady=2)
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        # Treeview para resultados
        columns = ('status', 'domain', 'time', 'response')
        self.results_tree = ttk.Treeview(
            results_frame, 
            columns=columns, 
            show='headings',
            height=12
        )
        
        self.results_tree.heading('status', text='Status', command=lambda: self.sort_by_column('status'))
        self.results_tree.heading('domain', text='Domínio', command=lambda: self.sort_by_column('domain'))
        self.results_tree.heading('time', text='Tempo (ms)', command=lambda: self.sort_by_column('time'))
        self.results_tree.heading('response', text='Resposta', command=lambda: self.sort_by_column('response'))
        
        self.results_tree.column('status', width=140, anchor=tk.CENTER)
        self.results_tree.column('domain', width=280, anchor=tk.W)
        self.results_tree.column('time', width=100, anchor=tk.CENTER)
        self.results_tree.column('response', width=280, anchor=tk.W)
        
        # Configurar tags para colorir o texto da coluna status (cores mais suaves)
        self.results_tree.tag_configure('accessible', foreground='#28A745', font=self.font_normal)
        self.results_tree.tag_configure('blocked', foreground='#DC3545', font=self.font_normal)
        
        # Bind duplo clique para abrir domínio no navegador
        self.results_tree.bind('<Double-1>', self.on_double_click)
        
        # Scrollbar para treeview
        scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=scrollbar.set)
        
        self.results_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Estatísticas modernas
        stats_frame = tk.Frame(main_frame, bg=self.bg_color)
        stats_frame.grid(row=7, column=0, pady=(5, 0))
        
        self.stats_label = tk.Label(
            stats_frame, 
            text="", 
            font=self.font_normal,
            bg=self.bg_color,
            fg=self.text_light
        )
        self.stats_label.pack()
        
        # Footer com marca ORIGEM DIGITAL 2026
        footer_frame = tk.Frame(main_frame, bg=self.bg_color)
        footer_frame.grid(row=8, column=0, pady=(15, 5), sticky=(tk.W, tk.E))
        footer_frame.columnconfigure(0, weight=1)
        
        # Obter font_family do setup_styles
        font_family = self.font_normal[0]
        
        footer_label = tk.Label(
            footer_frame,
            text="ORIGEM DIGITAL 2026",
            font=(font_family, 8),
            bg=self.bg_color,
            fg="#B0B0B0"  # Cor muito sutil e clara
        )
        footer_label.pack()
        
    def validate_domain(self, domain):
        """Valida se o domínio tem formato válido"""
        domain = domain.strip()
        if not domain:
            return False
        
        # Regex simples para validar domínio
        pattern = r'^([a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$'
        return bool(re.match(pattern, domain))
    
    def ping_domain(self, domain):
        """Executa ping no domínio e retorna o resultado com tempo de resposta"""
        domain = domain.strip()
        if not domain:
            return None, "Domínio vazio", None
        
        try:
            # Configurar comando ping baseado no OS (timeout de 5 segundos)
            if self.os_type == 'windows':
                cmd = ['ping', '-n', '2', '-w', '5000', domain]
            else:
                cmd = ['ping', '-c', '2', '-W', '5', domain]
            
            # Configurar flags para ocultar janela do CMD no Windows
            creation_flags = 0
            if self.os_type == 'windows':
                creation_flags = subprocess.CREATE_NO_WINDOW
            
            # Medir tempo de resposta
            start_time = time.time()
            
            # Executar ping com timeout (ocultando janela do CMD)
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=5,
                creationflags=creation_flags
            )
            
            elapsed_time = time.time() - start_time
            elapsed_ms = int(elapsed_time * 1000)
            
            # Verificar resultado
            if result.returncode == 0:
                # Tentar extrair tempo médio do ping (se disponível)
                ping_time = self.extract_ping_time(result.stdout, elapsed_ms)
                return True, "Acessível", ping_time
            else:
                return False, "Bloqueado ou inacessível", None
                
        except subprocess.TimeoutExpired:
            return False, "Timeout - Domínio não respondeu", None
        except Exception as e:
            return False, f"Erro: {str(e)}", None
    
    def extract_ping_time(self, output, fallback_time):
        """Extrai o tempo médio do ping da saída do comando"""
        try:
            if self.os_type == 'windows':
                # Windows: "Média = XXXms"
                match = re.search(r'Média\s*=\s*(\d+)ms', output, re.IGNORECASE)
                if match:
                    return int(match.group(1))
            else:
                # Linux/macOS: "min/avg/max/mdev = X.XXX/X.XXX/X.XXX/X.XXX ms"
                match = re.search(r'min/avg/max/[^=]*=\s*[\d.]+/([\d.]+)/[\d.]+', output)
                if match:
                    return int(float(match.group(1)) * 1000)
        except:
            pass
        
        # Retornar tempo medido como fallback
        return fallback_time
    
    def start_test(self):
        """Inicia o teste de domínios em thread separada"""
        if self.testing:
            return
        
        # Limpar resultados anteriores
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        self.all_results = []
        
        # Obter domínios do campo de texto
        domains_text = self.domains_text.get("1.0", tk.END)
        domains = [d.strip() for d in domains_text.split('\n') if d.strip()]
        
        if not domains:
            messagebox.showwarning("Aviso", "Por favor, insira pelo menos um domínio para testar.")
            return
        
        # Filtrar domínios válidos
        valid_domains = []
        invalid_domains = []
        
        for domain in domains:
            if self.validate_domain(domain):
                valid_domains.append(domain)
            else:
                invalid_domains.append(domain)
        
        if not valid_domains:
            messagebox.showerror("Erro", "Nenhum domínio válido encontrado. Verifique o formato dos domínios.")
            return
        
        if invalid_domains:
            invalid_list = '\n'.join(invalid_domains[:5])
            if len(invalid_domains) > 5:
                invalid_list += f"\n... e mais {len(invalid_domains) - 5} domínio(s)"
            messagebox.showwarning(
                "Aviso", 
                f"Os seguintes domínios foram ignorados (formato inválido):\n\n{invalid_list}"
            )
        
        # Iniciar teste em thread separada
        self.testing = True
        self.test_button.config(state=tk.DISABLED, text="⏸ Testando...")
        self.loading_spinner.start()
        self.loading_label.config(text="Preparando teste...", fg=self.primary_color)
        
        thread = threading.Thread(target=self.run_tests, args=(valid_domains,))
        thread.daemon = True
        thread.start()
    
    def run_tests(self, domains):
        """Executa os testes de ping para cada domínio"""
        self.results = {}
        total = len(domains)
        accessible = 0
        blocked = 0
        
        for i, domain in enumerate(domains):
            if not self.testing:  # Verificar se foi cancelado
                break
            
            # Atualizar status do loading
            progress_text = f"Testando {i+1}/{total}: {domain}"
            self.root.after(0, self.update_loading_status, progress_text)
            
            # Executar ping
            is_accessible, response, ping_time = self.ping_domain(domain)
            
            # Atualizar contadores
            if is_accessible:
                accessible += 1
                status = "✓ Acessível"
                status_color = "green"
            else:
                blocked += 1
                status = "✗ Bloqueado"
                status_color = "red"
            
            self.results[domain] = {
                'status': status,
                'accessible': is_accessible,
                'response': response,
                'time': ping_time
            }
            
            # Atualizar interface na thread principal
            self.root.after(0, self.update_result, domain, status, response, status_color, ping_time)
        
        # Finalizar
        self.root.after(0, self.finish_test, total, accessible, blocked)
    
    def update_loading_status(self, text):
        """Atualiza o texto de status do loading"""
        self.loading_label.config(text=text)
    
    def update_result(self, domain, status, response, status_color, ping_time):
        """Atualiza a interface com resultado de um domínio"""
        # Formatar tempo (apenas número, sem "ms" pois já está no cabeçalho)
        time_str = str(ping_time) if ping_time is not None else "-"
        
        # Determinar tag baseada no status
        tag = 'accessible' if status_color == "green" else 'blocked'
        
        # Inserir item com o status na coluna e tag para colorir
        item = self.results_tree.insert('', tk.END, values=(status, domain, time_str, response), tags=(tag,))
        
        # Armazenar resultado para ordenação e exportação
        self.all_results.append({
            'item': item,
            'status': status,
            'domain': domain,
            'response': response,
            'time': ping_time,
            'accessible': status_color == "green",
            'status_color': '#2d7a2d' if status_color == "green" else '#cc0000'
        })
    
    
    def on_double_click(self, event):
        """Abre o domínio no navegador ao dar duplo clique"""
        # Obter item selecionado
        item = self.results_tree.selection()[0] if self.results_tree.selection() else None
        if not item:
            return
        
        # Obter valores do item
        values = self.results_tree.item(item, 'values')
        if not values or len(values) < 2:
            return
        
        domain = values[1]  # Coluna 'domain'
        
        # Confirmar se deseja abrir
        if messagebox.askyesno("Abrir Domínio", f"Deseja abrir '{domain}' no navegador?"):
            # Adicionar protocolo se não tiver
            url = domain if domain.startswith(('http://', 'https://')) else f"https://{domain}"
            try:
                webbrowser.open(url)
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao abrir o domínio:\n{str(e)}")
    
    def finish_test(self, total, accessible, blocked):
        """Finaliza o teste e atualiza estatísticas"""
        self.testing = False
        self.loading_spinner.stop()
        self.loading_label.config(text="✓ Teste concluído!", fg="#28A745")
        
        # Restaurar botão
        self.test_button.config(state=tk.NORMAL, text="▶ Iniciar Teste")
        
        # Atualizar estatísticas com estilo moderno
        stats_text = f"📈 Total: {total}  |  ✅ Acessíveis: {accessible}  |  ❌ Bloqueados: {blocked}"
        self.stats_label.config(text=stats_text, fg=self.text_color)
        
        # Animação suave de fade-in para estatísticas
        self.animate_stats_fade()
        
        messagebox.showinfo(
            "Teste Concluído",
            f"Teste finalizado!\n\nTotal: {total}\nAcessíveis: {accessible}\nBloqueados: {blocked}"
        )
    
    def animate_stats_fade(self):
        """Anima fade-in das estatísticas"""
        def fade_step(step=0):
            if step <= 20:
                alpha = step / 20.0
                r = int(44 + (111 - 44) * alpha)
                g = int(62 + (117 - 62) * alpha)
                b = int(80 + (125 - 80) * alpha)
                color = f"#{r:02x}{g:02x}{b:02x}"
                try:
                    self.stats_label.config(fg=color)
                    self.root.after(20, lambda: fade_step(step + 1))
                except:
                    pass
        
        fade_step()
    
    def get_accessible_domains(self):
        """Retorna lista de domínios acessíveis"""
        return [r['domain'] for r in self.all_results if r['accessible']]
    
    def get_blocked_domains(self):
        """Retorna lista de domínios bloqueados"""
        return [r['domain'] for r in self.all_results if not r['accessible']]
    
    def copy_accessible(self):
        """Copia domínios acessíveis para a área de transferência"""
        accessible = self.get_accessible_domains()
        if not accessible:
            messagebox.showinfo("Info", "Nenhum domínio acessível encontrado.")
            return
        
        text = '\n'.join(accessible)
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        messagebox.showinfo("Copiado", f"{len(accessible)} domínio(s) acessível(is) copiado(s) para a área de transferência.")
    
    def copy_blocked(self):
        """Copia domínios bloqueados para a área de transferência"""
        blocked = self.get_blocked_domains()
        if not blocked:
            messagebox.showinfo("Info", "Nenhum domínio bloqueado encontrado.")
            return
        
        text = '\n'.join(blocked)
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        messagebox.showinfo("Copiado", f"{len(blocked)} domínio(s) bloqueado(s) copiado(s) para a área de transferência.")
    
    def export_results(self):
        """Exporta resultados para arquivo de texto"""
        if not self.all_results:
            messagebox.showwarning("Aviso", "Nenhum resultado para exportar.")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Arquivo de texto", "*.txt"), ("Todos os arquivos", "*.*")],
            title="Salvar resultados"
        )
        
        if not filename:
            return
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("=" * 60 + "\n")
                f.write("BlockDNS - Resultados do Teste\n")
                f.write("=" * 60 + "\n")
                f.write(f"Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
                f.write("=" * 60 + "\n\n")
                
                # Estatísticas
                accessible = len(self.get_accessible_domains())
                blocked = len(self.get_blocked_domains())
                total = len(self.all_results)
                f.write(f"Total: {total} | Acessíveis: {accessible} | Bloqueados: {blocked}\n\n")
                
                # Domínios acessíveis
                f.write("=" * 60 + "\n")
                f.write("DOMÍNIOS ACESSÍVEIS\n")
                f.write("=" * 60 + "\n")
                accessible_results = [r for r in self.all_results if r['accessible']]
                for result in accessible_results:
                    time_str = f" ({result['time']} ms)" if result['time'] is not None else ""
                    f.write(f"{result['domain']}{time_str}\n")
                
                f.write("\n")
                
                # Domínios bloqueados
                f.write("=" * 60 + "\n")
                f.write("DOMÍNIOS BLOQUEADOS\n")
                f.write("=" * 60 + "\n")
                for domain in self.get_blocked_domains():
                    f.write(f"{domain}\n")
                
                f.write("\n")
                
                # Detalhes completos
                f.write("=" * 60 + "\n")
                f.write("DETALHES COMPLETOS\n")
                f.write("=" * 60 + "\n")
                for result in self.all_results:
                    time_str = f"{result['time']} ms" if result['time'] is not None else "-"
                    f.write(f"{result['status']} | {result['domain']} | {time_str} | {result['response']}\n")
            
            messagebox.showinfo("Sucesso", f"Resultados exportados para:\n{filename}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao exportar resultados:\n{str(e)}")
    
    def sort_results(self):
        """Ordena resultados por resposta (A-Z ou Z-A alternadamente)"""
        if not self.all_results:
            messagebox.showinfo("Info", "Nenhum resultado para ordenar.")
            return
        
        # Limpar treeview
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # Ordenar por resposta (A-Z ou Z-A)
        # Tratar casos onde response pode ser None ou vazio
        def get_response_key(x):
            response = x.get('response', '')
            if response is None:
                return ''
            return str(response).lower()
        
        # Ordenar na direção atual (antes de alternar)
        if self.sort_ascending:
            sorted_results = sorted(self.all_results, key=get_response_key)
        else:
            sorted_results = sorted(self.all_results, key=get_response_key, reverse=True)
        
        # Reinserir ordenados com tags coloridas na coluna status
        for result in sorted_results:
            time_str = str(result['time']) if result['time'] is not None else "-"
            response_str = result.get('response', '') or ''
            
            # Determinar tag baseada no status
            tag = 'accessible' if result.get('accessible', False) else 'blocked'
            
            # Inserir item com status e tag para colorir
            item = self.results_tree.insert('', tk.END, values=(result['status'], result['domain'], time_str, response_str), tags=(tag,))
            
            # Atualizar referência do item no resultado
            result['item'] = item
        
        # Alternar direção da ordenação para próxima vez
        self.sort_ascending = not self.sort_ascending
        
        # Atualizar texto do botão
        if self.sort_ascending:
            self.sort_button.config(text="🔀 Ordenar (A-Z)")
        else:
            self.sort_button.config(text="🔀 Ordenar (Z-A)")
    
    def sort_by_column(self, column):
        """Ordena resultados por coluna clicada"""
        if not self.all_results:
            return
        
        # Limpar treeview
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # Determinar chave de ordenação
        if column == 'status':
            key_func = lambda x: (not x['accessible'], x['domain'].lower())
        elif column == 'domain':
            key_func = lambda x: x['domain'].lower()
        elif column == 'time':
            key_func = lambda x: (x['time'] is None, x['time'] if x['time'] is not None else float('inf'))
        else:  # response
            key_func = lambda x: x['response'].lower()
        
        # Ordenar
        sorted_results = sorted(self.all_results, key=key_func)
        
        # Reinserir ordenados com tags coloridas na coluna status
        for result in sorted_results:
            time_str = str(result['time']) if result['time'] is not None else "-"
            
            # Determinar tag baseada no status
            tag = 'accessible' if result['accessible'] else 'blocked'
            
            # Inserir item com status e tag para colorir
            item = self.results_tree.insert('', tk.END, values=(result['status'], result['domain'], time_str, result['response']), tags=(tag,))
            
            # Atualizar referência do item no resultado
            result['item'] = item


def main():
    """Função principal"""
    root = tk.Tk()
    app = BlockDNSTester(root)
    root.mainloop()


if __name__ == "__main__":
    main()

