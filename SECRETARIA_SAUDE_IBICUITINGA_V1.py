import sys
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from pathlib import Path
from datetime import datetime


class ScrollablePage(ttk.Frame):
    def __init__(self, parent, bg="#e5e7eb"):
        super().__init__(parent)
        self.bg = bg

        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.v_scroll = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.h_scroll = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)

        self.inner = ttk.Frame(self)
        self.inner.configure(style="Main.TFrame")

        self.inner_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")

        self.canvas.configure(
            yscrollcommand=self.v_scroll.set,
            xscrollcommand=self.h_scroll.set
        )

        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.v_scroll.grid(row=0, column=1, sticky="ns")
        self.h_scroll.grid(row=1, column=0, sticky="ew")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.inner.bind("<Configure>", self._on_inner_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_inner_configure(self, event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        largura_desejada = min(max(event.width, 1000), 1240)
        self.canvas.itemconfigure(self.inner_id, width=largura_desejada)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


class HoverCard(tk.Frame):
    def __init__(self, parent, title, value, subtitle="", width=220, height=105):
        super().__init__(
            parent,
            bg="#ffffff",
            bd=1,
            relief="solid",
            highlightthickness=1,
            highlightbackground="#dbe3ea",
            highlightcolor="#dbe3ea",
            width=width,
            height=height
        )
        self.default_bg = "#ffffff"
        self.hover_bg = "#f8fafc"
        self.default_bd = "#dbe3ea"
        self.hover_bd = "#94a3b8"

        self.pack_propagate(False)

        self.lbl_title = tk.Label(
            self,
            text=title,
            bg=self.default_bg,
            fg="#111827",
            font=("Segoe UI", 10, "bold"),
            anchor="w",
            justify="left",
            wraplength=180
        )
        self.lbl_title.pack(fill="x", padx=12, pady=(10, 2))

        self.lbl_value = tk.Label(
            self,
            text=str(value),
            bg=self.default_bg,
            fg="#0f172a",
            font=("Segoe UI", 18, "bold"),
            anchor="w",
            justify="left"
        )
        self.lbl_value.pack(fill="x", padx=12)

        self.lbl_sub = tk.Label(
            self,
            text=subtitle,
            bg=self.default_bg,
            fg="#475569",
            font=("Segoe UI", 8),
            anchor="w",
            justify="left",
            wraplength=180
        )
        self.lbl_sub.pack(fill="x", padx=12, pady=(2, 8))

        for widget in (self, self.lbl_title, self.lbl_value, self.lbl_sub):
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)

    def _on_enter(self, event=None):
        self.configure(bg=self.hover_bg, highlightbackground=self.hover_bd, highlightcolor=self.hover_bd)
        self.lbl_title.configure(bg=self.hover_bg)
        self.lbl_value.configure(bg=self.hover_bg)
        self.lbl_sub.configure(bg=self.hover_bg)

    def _on_leave(self, event=None):
        self.configure(bg=self.default_bg, highlightbackground=self.default_bd, highlightcolor=self.default_bd)
        self.lbl_title.configure(bg=self.default_bg)
        self.lbl_value.configure(bg=self.default_bg)
        self.lbl_sub.configure(bg=self.default_bg)


class SecretariaSaudeApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("SIGS-IBI - Secretaria de Saúde de Ibicuitinga")

        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        janela_w = int(screen_w * 0.88)
        janela_h = int(screen_h * 0.88)
        pos_x = (screen_w - janela_w) // 2
        pos_y = (screen_h - janela_h) // 2

        self.geometry(f"{janela_w}x{janela_h}+{pos_x}+{pos_y}")
        self.minsize(1120, 720)
        self.configure(bg="#0f172a")

        self.fullscreen = False

        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except Exception:
            pass

        self._configurar_estilos()
        self._dados_demo()
        self._layout_principal()
        self._criar_paginas()
        self.mostrar_pagina("Dashboard Central")

        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", self.sair_fullscreen)

    def _configurar_estilos(self):
        self.style.configure("Sidebar.TFrame", background="#111827")
        self.style.configure("Main.TFrame", background="#e5e7eb")
        self.style.configure("Header.TFrame", background="#1e293b")
        self.style.configure("HeaderTitle.TLabel", background="#1e293b", foreground="#ffffff", font=("Segoe UI", 18, "bold"))
        self.style.configure("HeaderSub.TLabel", background="#1e293b", foreground="#cbd5e1", font=("Segoe UI", 10))
        self.style.configure("PageTitle.TLabel", background="#e5e7eb", foreground="#0f172a", font=("Segoe UI", 18, "bold"))
        self.style.configure("Info.TLabel", background="#e5e7eb", foreground="#334155", font=("Segoe UI", 10))
        self.style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    def _dados_demo(self):
        self.indicadores = {
            "unidades": 9,
            "atendimentos_dia": 386,
            "pacientes_regulados": 42,
            "rotas_sanitarias": 11,
            "estoque_critico": 7,
            "alertas_vigilancia": 5,
            "casos_monitorados": 63,
            "vacinas_pendentes": 118
        }

        self.unidades_demo = [
            ("Secretaria Municipal da Saúde", "Gestão central", "Ativa"),
            ("Farmácia Central", "Medicamentos", "Ativa"),
            ("Unidade Mista 24h", "Urgência e observação", "Ativa"),
            ("UBS Sede I", "Atenção básica", "Ativa"),
            ("UBS Sede II", "Atenção básica", "Ativa"),
            ("UBS Canindezinho", "Atenção básica", "Ativa"),
            ("UBS Viçosa", "Atenção básica", "Atenção"),
            ("Unidade Luiz Ferreira Nobre", "Atenção básica", "Ativa"),
            ("SAMU / apoio móvel", "Urgência móvel", "Ativa"),
        ]

        self.alertas_demo = [
            "Aumento de síndromes gripais em monitoramento.",
            "2 unidades com pressão acima do padrão diário.",
            "7 itens da farmácia em nível crítico.",
            "42 pacientes aguardando regulação ou encaminhamento.",
            "118 aplicações vacinais em atraso no painel consolidado."
        ]

        self.estoque_demo = [
            ("Dipirona", "Baixo", "Farmácia Central", "Atenção"),
            ("Amoxicilina", "Regular", "Farmácia Central", "Ok"),
            ("Soro fisiológico", "Crítico", "Unidade Mista", "Prioridade"),
            ("Paracetamol", "Baixo", "UBS Sede I", "Atenção"),
            ("Luvas procedimento", "Regular", "Rede", "Ok"),
        ]

        self.transporte_demo = [
            ("Rota hospital regional", "4 pacientes", "José Carlos", "Ativa"),
            ("Rota exames especializados", "6 pacientes", "Francisco Lima", "Ativa"),
            ("Rota urgência intermunicipal", "2 pacientes", "Marcos Silva", "Alerta"),
            ("Rota hemodiálise", "5 pacientes", "Paulo Mendes", "Ativa"),
        ]

        self.regulacao_demo = [
            ("Exame cardiológico", "12", "Média"),
            ("Ultrassonografia", "9", "Média"),
            ("Consulta ortopedia", "7", "Alta"),
            ("Cirurgia eletiva", "4", "Alta"),
            ("Consulta neurologia", "10", "Moderada"),
        ]

        self.vigilancia_demo = [
            ("Síndrome gripal", "28", "Monitoramento"),
            ("Dengue suspeita", "11", "Atenção"),
            ("Diarreia aguda", "9", "Monitoramento"),
            ("Arboviroses", "6", "Observação"),
            ("Surto escolar", "2", "Análise"),
        ]

        self.documentos_demo = [
            ("Formulário de encaminhamento", "Regulação"),
            ("Ficha de atendimento", "Unidades"),
            ("Relatório de vigilância", "Vigilância"),
            ("Termo de transporte sanitário", "Transporte"),
            ("Fluxo interno de crise", "Gestão"),
        ]

        self.modulos_demo = [
            ("Cadastro do paciente", "Ativo", "v1.0", "Toda a rede"),
            ("Regulação", "Ativo", "v1.0", "Toda a rede"),
            ("Farmácia e estoque", "Ativo", "v1.0", "Rede principal"),
            ("Conselheiro epidemiológico", "Ativo", "v1.0", "Gestão central"),
            ("Alterações remotas", "Conceitual", "v0.8", "Expansão"),
        ]

    def _layout_principal(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header = ttk.Frame(self, style="Header.TFrame")
        self.header.grid(row=0, column=0, columnspan=2, sticky="nsew")
        self.header.grid_columnconfigure(1, weight=1)

        self.sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=305)
        self.sidebar.grid(row=1, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.main = ttk.Frame(self, style="Main.TFrame")
        self.main.grid(row=1, column=1, sticky="nsew")
        self.main.grid_rowconfigure(0, weight=1)
        self.main.grid_columnconfigure(0, weight=1)

        self._montar_header()
        self._montar_sidebar()

    def _montar_header(self):
        ttk.Label(
            self.header,
            text="SIGS-IBI - Painel Central da Saúde",
            style="HeaderTitle.TLabel"
        ).grid(row=0, column=0, padx=(18, 8), pady=(12, 2), sticky="w")

        ttk.Label(
            self.header,
            text="Secretaria Municipal da Saúde de Ibicuitinga - Ecossistema Integrado de Gestão em Saúde Pública",
            style="HeaderSub.TLabel"
        ).grid(row=1, column=0, padx=(18, 8), pady=(0, 12), sticky="w")

        agora = datetime.now().strftime("%d/%m/%Y  %H:%M")
        ttk.Label(
            self.header,
            text=f"Usuário: Gestão Central   |   Perfil: Secretaria de Saúde   |   {agora}",
            style="HeaderSub.TLabel"
        ).grid(row=0, column=1, rowspan=2, padx=18, sticky="e")

    def _montar_sidebar(self):
        tk.Label(
            self.sidebar,
            text="Nível Central da Saúde",
            bg="#111827",
            fg="#f8fafc",
            font=("Segoe UI", 14, "bold"),
            anchor="w"
        ).pack(fill="x", padx=16, pady=(18, 2))

        tk.Label(
            self.sidebar,
            text="Secretaria Municipal de Saúde",
            bg="#111827",
            fg="#94a3b8",
            font=("Segoe UI", 9),
            anchor="w"
        ).pack(fill="x", padx=16, pady=(0, 14))

        botoes = [
            "Dashboard Central",
            "Rede de Unidades",
            "Farmácia e Estoque",
            "Regulação e Encaminhamentos",
            "Transporte Sanitário",
            "Vigilância e Monitoramento",
            "Conselheiro Epidemiológico",
            "Documentos Padronizados",
            "Arquivo Digital da Saúde",
            "Governança de Módulos",
            "Painel de Alterações Remotas",
            "Usuários e Hierarquia",
        ]

        for nome in botoes:
            tk.Button(
                self.sidebar,
                text=nome,
                anchor="w",
                relief="flat",
                bd=0,
                font=("Segoe UI", 10, "bold"),
                fg="#e5e7eb",
                bg="#111827",
                activebackground="#1f2937",
                activeforeground="#ffffff",
                padx=14,
                pady=10,
                command=lambda n=nome: self.mostrar_pagina(n)
            ).pack(fill="x", padx=10, pady=2)

        ttk.Separator(self.sidebar).pack(fill="x", padx=14, pady=14)

        tk.Button(
            self.sidebar,
            text="Criar atalho na Área de Trabalho",
            anchor="w",
            relief="flat",
            bd=0,
            font=("Segoe UI", 10, "bold"),
            fg="#0f172a",
            bg="#fbbf24",
            activebackground="#f59e0b",
            activeforeground="#0f172a",
            padx=14,
            pady=10,
            command=self.criar_atalho_desktop
        ).pack(fill="x", padx=10, pady=4)

        tk.Button(
            self.sidebar,
            text="Alternar Fullscreen (F11)",
            anchor="w",
            relief="flat",
            bd=0,
            font=("Segoe UI", 10, "bold"),
            fg="#111827",
            bg="#cbd5e1",
            activebackground="#94a3b8",
            activeforeground="#111827",
            padx=14,
            pady=10,
            command=self.toggle_fullscreen
        ).pack(fill="x", padx=10, pady=4)

    def _criar_paginas(self):
        nomes = [
            "Dashboard Central",
            "Rede de Unidades",
            "Farmácia e Estoque",
            "Regulação e Encaminhamentos",
            "Transporte Sanitário",
            "Vigilância e Monitoramento",
            "Conselheiro Epidemiológico",
            "Documentos Padronizados",
            "Arquivo Digital da Saúde",
            "Governança de Módulos",
            "Painel de Alterações Remotas",
            "Usuários e Hierarquia",
        ]

        self.paginas = {}
        for nome in nomes:
            frame = ScrollablePage(self.main)
            frame.grid(row=0, column=0, sticky="nsew")
            self.paginas[nome] = frame

        self._pagina_dashboard()
        self._pagina_unidades()
        self._pagina_farmacia()
        self._pagina_regulacao()
        self._pagina_transporte()
        self._pagina_vigilancia()
        self._pagina_conselheiro()
        self._pagina_documentos()
        self._pagina_arquivo()
        self._pagina_governanca_modulos()
        self._pagina_alteracoes_remotas()
        self._pagina_usuarios()

    def mostrar_pagina(self, nome):
        self.paginas[nome].tkraise()

    def titulo_pagina(self, page, titulo, subtitulo=""):
        topo = ttk.Frame(page.inner, style="Main.TFrame")
        topo.pack(fill="x", padx=20, pady=(20, 10))
        ttk.Label(topo, text=titulo, style="PageTitle.TLabel").pack(anchor="w")
        if subtitulo:
            ttk.Label(topo, text=subtitulo, style="Info.TLabel").pack(anchor="w", pady=(4, 0))

    def bloco_branco(self, parent):
        return tk.Frame(
            parent,
            bg="#ffffff",
            bd=1,
            relief="solid",
            highlightthickness=1,
            highlightbackground="#dbe3ea",
            highlightcolor="#dbe3ea"
        )

    def criar_tree(self, parent, colunas, dados, altura=8):
        tree = ttk.Treeview(parent, columns=colunas, show="headings", height=altura)
        for col in colunas:
            tree.heading(col, text=col)
            tree.column(col, width=150, anchor="w")
        for item in dados:
            tree.insert("", "end", values=item)
        return tree

    def _pagina_dashboard(self):
        page = self.paginas["Dashboard Central"]
        self.titulo_pagina(page, "Dashboard Central da Saúde", "Visão consolidada da rede municipal de saúde")

        cards_frame = tk.Frame(page.inner, bg="#e5e7eb")
        cards_frame.pack(fill="x", padx=20, pady=5)

        cards = [
            ("Unidades", self.indicadores["unidades"], "Rede monitorada"),
            ("Atendimentos/Dia", self.indicadores["atendimentos_dia"], "Fluxo diário"),
            ("Pacientes Regulados", self.indicadores["pacientes_regulados"], "Regulação ativa"),
            ("Rotas Sanitárias", self.indicadores["rotas_sanitarias"], "Transporte"),
            ("Estoque Crítico", self.indicadores["estoque_critico"], "Itens em atenção"),
            ("Alertas Vigilância", self.indicadores["alertas_vigilancia"], "Ocorrências"),
            ("Casos Monitorados", self.indicadores["casos_monitorados"], "Painel epidemiológico"),
            ("Vacinas Pendentes", self.indicadores["vacinas_pendentes"], "Cobertura"),
        ]

        for i, (t, v, s) in enumerate(cards):
            row = i // 4
            col = i % 4
            card = HoverCard(cards_frame, t, v, s, width=210, height=100)
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            cards_frame.grid_columnconfigure(col, weight=1)

        meio = tk.Frame(page.inner, bg="#e5e7eb")
        meio.pack(fill="both", expand=True, padx=20, pady=10)

        q1 = self.bloco_branco(meio)
        q1.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")
        q2 = self.bloco_branco(meio)
        q2.grid(row=0, column=1, padx=8, pady=8, sticky="nsew")
        q3 = self.bloco_branco(meio)
        q3.grid(row=1, column=0, padx=8, pady=8, sticky="nsew")
        q4 = self.bloco_branco(meio)
        q4.grid(row=1, column=1, padx=8, pady=8, sticky="nsew")

        meio.grid_columnconfigure(0, weight=1)
        meio.grid_columnconfigure(1, weight=1)

        tk.Label(q1, text="Leitura Estratégica", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        tk.Label(
            q1,
            text="• Secretaria monitora toda a rede em um painel central\n• Unidades subordinadas operam localmente\n• Gestão central pode orientar crises e padronizar fluxos\n• Estrutura pensada para gargalos reais da saúde pública",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500
        ).pack(anchor="w", padx=14, pady=(0, 14))

        tk.Label(q2, text="Alertas da Rede", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        lista = tk.Listbox(q2, font=("Segoe UI", 10), height=8, bd=0, highlightthickness=0)
        lista.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        for alerta in self.alertas_demo:
            lista.insert("end", "• " + alerta)

        tk.Label(q3, text="Ecossistema de Saúde", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        tk.Label(
            q3,
            text="A plataforma integra gestão central, unidades, estoque, regulação, transporte sanitário, vigilância, arquivo digital e um conselheiro epidemiológico baseado em dados do município.",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500
        ).pack(anchor="w", padx=14, pady=(0, 14))

        tk.Label(q4, text="Governança e Expansão", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        tk.Label(
            q4,
            text="A secretaria pode padronizar módulos, documentos e fluxos da rede. Futuramente, alterações centrais poderão repercutir automaticamente nas unidades subordinadas.",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500
        ).pack(anchor="w", padx=14, pady=(0, 14))

    def _pagina_unidades(self):
        page = self.paginas["Rede de Unidades"]
        self.titulo_pagina(page, "Rede de Unidades", "Mapa administrativo das estruturas subordinadas à secretaria")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(frame, text="Unidades monitoradas", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Unidade", "Função", "Situação"), self.unidades_demo, altura=12)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_farmacia(self):
        page = self.paginas["Farmácia e Estoque"]
        self.titulo_pagina(page, "Farmácia e Estoque", "Medicamentos, insumos e pontos críticos da rede")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(frame, text="Monitoramento de estoque", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Item", "Nível", "Local", "Situação"), self.estoque_demo, altura=11)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_regulacao(self):
        page = self.paginas["Regulação e Encaminhamentos"]
        self.titulo_pagina(page, "Regulação e Encaminhamentos", "Fila, prioridades e leitura da demanda reprimida")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(frame, text="Painel de regulação", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Procedimento", "Fila", "Prioridade"), self.regulacao_demo, altura=11)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_transporte(self):
        page = self.paginas["Transporte Sanitário"]
        self.titulo_pagina(page, "Transporte Sanitário", "Viagens, motoristas e deslocamento de pacientes")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(frame, text="Operação do transporte", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Rota", "Pacientes", "Motorista", "Situação"), self.transporte_demo, altura=11)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_vigilancia(self):
        page = self.paginas["Vigilância e Monitoramento"]
        self.titulo_pagina(page, "Vigilância e Monitoramento", "Ocorrências, focos e leitura de pressão sanitária")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(frame, text="Painel da vigilância", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Evento", "Quantidade", "Situação"), self.vigilancia_demo, altura=11)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_conselheiro(self):
        page = self.paginas["Conselheiro Epidemiológico"]
        self.titulo_pagina(page, "Conselheiro Epidemiológico", "Consultoria interna baseada nos dados da rede municipal")

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        esquerda = self.bloco_branco(base)
        esquerda.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        direita = self.bloco_branco(base)
        direita.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")

        base.grid_columnconfigure(0, weight=3)
        base.grid_columnconfigure(1, weight=2)

        tk.Label(esquerda, text="Leitura Automatizada do Cenário", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))

        area = ScrolledText(esquerda, wrap="word", font=("Segoe UI", 10), height=18)
        area.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        area.insert(
            "1.0",
            "SITUAÇÃO EPIDEMIOLÓGICA - LEITURA AUTOMATIZADA\n\n"
            "Nível de atenção atual: MODERADO\n\n"
            "Sinais observados:\n"
            "• crescimento de síndromes gripais em determinadas áreas;\n"
            "• elevação do fluxo em unidades específicas;\n"
            "• pressão sobre medicamentos sintomáticos;\n"
            "• necessidade de monitoramento mais intenso nas próximas 72 horas.\n\n"
            "Recomendações ao secretário:\n"
            "1. reforçar monitoramento diário das unidades com maior demanda;\n"
            "2. revisar estoque de dipirona, paracetamol e soro;\n"
            "3. intensificar comunicação preventiva com equipes e população;\n"
            "4. manter vigilância atenta para expansão de focos;\n"
            "5. preparar relatório de resposta rápida caso os indicadores aumentem.\n\n"
            "Observação:\n"
            "Este módulo funciona como apoio técnico e consultoria interna. "
            "A decisão final permanece sob responsabilidade da gestão e das equipes competentes."
        )

        tk.Label(direita, text="Comandos de Apoio", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))

        ttk.Button(
            direita,
            text="Gerar leitura de crise",
            command=lambda: self._msg("Leitura gerada", "Leitura automatizada de crise sanitária gerada para apoio à gestão.")
        ).pack(fill="x", padx=14, pady=4)

        ttk.Button(
            direita,
            text="Emitir recomendação ao secretário",
            command=lambda: self._msg("Recomendação emitida", "Recomendação técnica interna emitida com base no cenário atual.")
        ).pack(fill="x", padx=14, pady=4)

        ttk.Button(
            direita,
            text="Simular aumento de casos",
            command=lambda: self._msg("Simulação", "Cenário simulado: aumento progressivo de casos e pressão nas unidades.")
        ).pack(fill="x", padx=14, pady=4)

        ttk.Button(
            direita,
            text="Abrir relatório epidemiológico",
            command=lambda: self._msg("Relatório", "Na fase real, este botão abrirá relatório técnico consolidado.")
        ).pack(fill="x", padx=14, pady=4)

        tk.Label(
            direita,
            text="Função do módulo:\n\nanalisar dados do município, sugerir prioridades, apoiar respostas em crises, orientar redistribuição de recursos e servir como consultoria interna da secretaria.",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=320
        ).pack(anchor="w", padx=14, pady=(12, 14))

    def _pagina_documentos(self):
        page = self.paginas["Documentos Padronizados"]
        self.titulo_pagina(page, "Documentos Padronizados", "Modelos oficiais e fluxos padronizados da rede de saúde")

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        lista = self.bloco_branco(base)
        lista.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        editor = self.bloco_branco(base)
        editor.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")

        base.grid_columnconfigure(0, weight=2)
        base.grid_columnconfigure(1, weight=3)

        tk.Label(lista, text="Documentos da rede", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(lista, ("Documento", "Setor"), self.documentos_demo, altura=11)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        tk.Label(editor, text="Pré-visualização institucional", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        area = ScrolledText(editor, wrap="word", font=("Segoe UI", 10), height=15)
        area.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        area.insert(
            "1.0",
            "FORMULÁRIO PADRÃO DE ENCAMINHAMENTO\n\n"
            "Paciente: _______________________________\n"
            "Origem: _________________________________\n"
            "Destino: ________________________________\n"
            "Prioridade: _____________________________\n"
            "Observações: ____________________________\n\n"
            "A Secretaria de Saúde pode padronizar fluxos, formulários e modelos para toda a rede."
        )

    def _pagina_arquivo(self):
        page = self.paginas["Arquivo Digital da Saúde"]
        self.titulo_pagina(page, "Arquivo Digital da Saúde", "Digitalização e preservação documental da rede de saúde")

        quadro = self.bloco_branco(page.inner)
        quadro.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(quadro, text="Diretriz do arquivo digital", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        texto = (
            "• documentos administrativos e assistenciais podem ser preservados digitalmente;\n"
            "• relatórios, fichas, formulários e históricos deixam de depender apenas do papel;\n"
            "• a secretaria pode acompanhar o avanço da digitalização por unidade;\n"
            "• o módulo se conecta ao ecossistema de governança e memória institucional da saúde."
        )
        tk.Label(
            quadro,
            text=texto,
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=920
        ).pack(anchor="w", padx=14, pady=(0, 14))

    def _pagina_governanca_modulos(self):
        page = self.paginas["Governança de Módulos"]
        self.titulo_pagina(page, "Governança de Módulos", "Controle central dos módulos distribuídos na rede de saúde")

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        esquerda = self.bloco_branco(base)
        esquerda.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        direita = self.bloco_branco(base)
        direita.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")

        base.grid_columnconfigure(0, weight=3)
        base.grid_columnconfigure(1, weight=2)

        tk.Label(esquerda, text="Módulos da rede", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(esquerda, ("Módulo", "Status", "Versão", "Abrangência"), self.modulos_demo, altura=11)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        tk.Label(direita, text="Lógica de padronização", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tk.Label(
            direita,
            text="• a secretaria define o padrão central\n• as unidades usam os módulos subordinados\n• a governança evita fragmentação da rede\n• futuras versões podem sincronizar alterações remotamente",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=320
        ).pack(anchor="w", padx=14, pady=(0, 14))

    def _pagina_alteracoes_remotas(self):
        page = self.paginas["Painel de Alterações Remotas"]
        self.titulo_pagina(page, "Painel de Alterações Remotas", "Modelo visual de futura propagação de mudanças para a rede")

        quadro = self.bloco_branco(page.inner)
        quadro.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(quadro, text="Simulação de alteração central", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))

        area = ScrolledText(quadro, wrap="word", font=("Segoe UI", 10), height=16)
        area.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        area.insert(
            "1.0",
            "Fluxo conceitual:\n\n"
            "1. Secretaria altera um módulo central (por exemplo, transporte sanitário).\n"
            "2. A nova regra é publicada na camada central do sistema.\n"
            "3. As unidades passam a obedecer o novo fluxo padronizado.\n"
            "4. A rede se mantém coerente e governada.\n\n"
            "Nesta fase, a propagação automática ainda é conceitual e demonstrativa."
        )

        ttk.Button(
            quadro,
            text="Simular publicação de módulo",
            command=lambda: self._msg("Publicação simulada", "Nova versão central publicada para a rede de saúde.")
        ).pack(anchor="w", padx=14, pady=(0, 14))

    def _pagina_usuarios(self):
        page = self.paginas["Usuários e Hierarquia"]
        self.titulo_pagina(page, "Usuários e Hierarquia", "Níveis de controle entre secretaria e unidades de saúde")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(frame, text="Perfis de hierarquia", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        dados = [
            ("Secretária de Saúde", "Controle central", "Rede completa"),
            ("Equipe técnica da secretaria", "Governança e relatórios", "Rede completa"),
            ("Coordenação de unidade", "Gestão local", "Unidade própria"),
            ("Recepção", "Cadastro e agenda", "Unidade própria"),
            ("Enfermagem", "Atendimento e triagem", "Unidade própria"),
            ("Médico", "Prontuário e evolução", "Unidade própria"),
            ("Farmácia", "Estoque e dispensação", "Setor próprio"),
            ("Transporte", "Viagens e pacientes", "Setor próprio"),
        ]
        tree = self.criar_tree(frame, ("Perfil", "Poder", "Abrangência"), dados, altura=12)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def toggle_fullscreen(self, event=None):
        self.fullscreen = not self.fullscreen
        self.attributes("-fullscreen", self.fullscreen)

    def sair_fullscreen(self, event=None):
        self.fullscreen = False
        self.attributes("-fullscreen", False)

    def _msg(self, titulo, texto):
        messagebox.showinfo(titulo, texto)

    def criar_atalho_desktop(self):
        try:
            desktop = Path.home() / "Desktop"
            script_path = Path(__file__).resolve()
            python_exe = sys.executable
            bat_path = desktop / "ABRIR_SECRETARIA_SAUDE_IBI_V1.bat"

            conteudo = f'''@echo off
title Secretaria de Saude de Ibicuitinga V1
cd /d "{script_path.parent}"
"{python_exe}" "{script_path}"
'''
            bat_path.write_text(conteudo, encoding="utf-8")
            self._msg("Atalho criado", f"Atalho criado com sucesso na Área de Trabalho:\n\n{bat_path}")
        except Exception as e:
            self._msg("Erro", f"Não foi possível criar o atalho.\n\n{e}")


if __name__ == "__main__":
    app = SecretariaSaudeApp()
    app.mainloop()