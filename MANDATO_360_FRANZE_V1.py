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
        largura_desejada = min(max(event.width, 1020), 1260)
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
            highlightthickness=0
        )
        self.default_bg = "#ffffff"
        self.hover_bg = "#f8fafc"
        self.default_bd = "#dbe3ea"
        self.hover_bd = "#94a3b8"

        self.configure(
            bg=self.default_bg,
            highlightbackground=self.default_bd,
            highlightcolor=self.default_bd,
            highlightthickness=1,
            width=width,
            height=height
        )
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

        self._bind_hover(self)
        self._bind_hover(self.lbl_title)
        self._bind_hover(self.lbl_value)
        self._bind_hover(self.lbl_sub)

    def _bind_hover(self, widget):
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


class Mandato360FranzeV1(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("MANDATO 360 - Franzé Carneiro")

        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        janela_w = int(screen_w * 0.90)
        janela_h = int(screen_h * 0.90)
        pos_x = (screen_w - janela_w) // 2
        pos_y = (screen_h - janela_h) // 2

        self.geometry(f"{janela_w}x{janela_h}+{pos_x}+{pos_y}")
        self.minsize(1180, 760)
        self.configure(bg="#0b1220")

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
        self.mostrar_pagina("Dashboard Principal")

        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", self.sair_fullscreen)

    def _configurar_estilos(self):
        self.style.configure("Sidebar.TFrame", background="#0f172a")
        self.style.configure("Main.TFrame", background="#e5e7eb")
        self.style.configure("Header.TFrame", background="#111827")
        self.style.configure("HeaderTitle.TLabel", background="#111827", foreground="#ffffff", font=("Segoe UI", 18, "bold"))
        self.style.configure("HeaderSub.TLabel", background="#111827", foreground="#cbd5e1", font=("Segoe UI", 10))
        self.style.configure("PageTitle.TLabel", background="#e5e7eb", foreground="#0f172a", font=("Segoe UI", 18, "bold"))
        self.style.configure("Info.TLabel", background="#e5e7eb", foreground="#334155", font=("Segoe UI", 10))
        self.style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    def _dados_demo(self):
        self.candidato = "FRANZÉ CARNEIRO"
        self.plataforma = "MANDATO 360"
        self.subtitulo = "Plataforma de Articulação, Inteligência Territorial e Termômetro Técnico"

        self.indicadores = {
            "territorios": 28,
            "liderancas": 146,
            "demandas": 312,
            "agenda_mes": 24,
            "frentes": 9,
            "documentos": 57,
            "risco": 4,
            "oportunidades": 11
        }

        self.regioes = [
            ("Sertão Central", "Alta presença", "Base estratégica"),
            ("Vale do Jaguaribe", "Expansão", "Prioridade"),
            ("Litoral Leste", "Média presença", "Construção"),
            ("Região Metropolitana", "Baixa presença", "Mapeamento"),
            ("Centro-Sul", "Apoio em formação", "Atenção"),
            ("Inhamuns", "Contato inicial", "Prospectar"),
        ]

        self.demandas = [
            ("Saúde", "Fortaleza interiorizada de atendimento", "Alta", "Em leitura"),
            ("Educação", "Transporte e estrutura escolar", "Alta", "Mapeada"),
            ("Infraestrutura", "Acessos, estradas e pavimentação", "Alta", "Acompanhar"),
            ("Agricultura", "Água, apoio e produção", "Média", "Expandir"),
            ("Assistência Social", "Proteção e inclusão", "Média", "Atenção"),
            ("Juventude", "Qualificação e oportunidade", "Média", "Construção"),
        ]

        self.agenda = [
            ("Reunião regional", "Sertão Central", "Articulação política", "Confirmado"),
            ("Visita institucional", "Vale do Jaguaribe", "Escuta territorial", "Planejado"),
            ("Encontro de lideranças", "Fortaleza", "Alinhamento", "Confirmado"),
            ("Evento setorial", "Litoral Leste", "Juventude e emprego", "Em definição"),
        ]

        self.liderancas = [
            ("Ibicuitinga", "Coordenação local", "Alta conexão", "Ativa"),
            ("Morada Nova", "Articulação regional", "Expansão", "Ativa"),
            ("Quixadá", "Liderança setorial", "Construção", "Acompanhar"),
            ("Limoeiro do Norte", "Base temática", "Média", "Acompanhar"),
            ("Fortaleza", "Rede estratégica", "Inicial", "Prospectar"),
        ]

        self.documentos = [
            ("Ofício institucional", "Modelo", "Pronto"),
            ("Proposta regional de infraestrutura", "Documento-base", "Rascunho"),
            ("Relatório de demandas", "Interno", "Atualizado"),
            ("Agenda de visitas", "Interno", "Atualizado"),
            ("Mapa de prioridades", "Executivo", "Em construção"),
        ]

        self.insights = [
            "O termômetro técnico mostra maior tração em regiões com escuta territorial contínua.",
            "Demandas de saúde, infraestrutura e educação tendem a puxar a percepção política.",
            "Áreas com presença moderada podem crescer com agenda mais frequente e coordenação local.",
            "A campanha ganha força quando proposta, demanda e articulação caminham juntas.",
            "Regiões com liderança ativa respondem melhor a acompanhamento sistemático.",
            "A leitura estadual precisa combinar densidade política com capilaridade territorial."
        ]

        self.frentes = [
            ("Saúde", "Alta ressonância", "Mobiliza base ampla"),
            ("Educação", "Alta ressonância", "Conecta interior e juventude"),
            ("Infraestrutura", "Alta ressonância", "Leitura objetiva"),
            ("Desenvolvimento regional", "Média-alta", "Expande discurso"),
            ("Assistência social", "Média", "Fortalece presença"),
            ("Juventude e emprego", "Média", "Abre novos públicos"),
        ]

        self.roteiro = [
            ("Etapa 1", "Mapear regiões-chave", "Prioridade máxima"),
            ("Etapa 2", "Consolidar lideranças", "Alta"),
            ("Etapa 3", "Refinar propostas por eixo", "Alta"),
            ("Etapa 4", "Sincronizar agenda e presença", "Alta"),
            ("Etapa 5", "Expandir termômetro estadual", "Média"),
        ]

    def _layout_principal(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header = ttk.Frame(self, style="Header.TFrame")
        self.header.grid(row=0, column=0, columnspan=2, sticky="nsew")
        self.header.grid_columnconfigure(1, weight=1)

        self.sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=300)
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
            text=f"{self.plataforma} - {self.candidato}",
            style="HeaderTitle.TLabel"
        ).grid(row=0, column=0, padx=(18, 8), pady=(12, 2), sticky="w")

        ttk.Label(
            self.header,
            text=self.subtitulo,
            style="HeaderSub.TLabel"
        ).grid(row=1, column=0, padx=(18, 8), pady=(0, 12), sticky="w")

        agora = datetime.now().strftime("%d/%m/%Y  %H:%M")
        ttk.Label(
            self.header,
            text=f"Modo híbrido: mandato + articulação + termômetro técnico   |   {agora}",
            style="HeaderSub.TLabel"
        ).grid(row=0, column=1, rowspan=2, padx=18, sticky="e")

    def _montar_sidebar(self):
        tk.Label(
            self.sidebar,
            text="Núcleo Estratégico",
            bg="#0f172a",
            fg="#f8fafc",
            font=("Segoe UI", 14, "bold"),
            anchor="w"
        ).pack(fill="x", padx=16, pady=(18, 2))

        tk.Label(
            self.sidebar,
            text="Versão 1 - híbrida e territorial",
            bg="#0f172a",
            fg="#94a3b8",
            font=("Segoe UI", 9),
            anchor="w"
        ).pack(fill="x", padx=16, pady=(0, 14))

        botoes = [
            "Dashboard Principal",
            "Mapa Territorial",
            "Demandas da População",
            "Agenda e Articulação",
            "Equipe e Lideranças",
            "Frentes Prioritárias",
            "Documentos e Comunicação",
            "Termômetro Técnico",
            "Projetos e Visão de Futuro",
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
                bg="#0f172a",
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

        tk.Label(
            self.sidebar,
            text="Esc: sair da tela cheia\nF11: alternar tela cheia",
            justify="left",
            fg="#94a3b8",
            bg="#0f172a",
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=16, pady=(12, 0))

    def _criar_paginas(self):
        nomes = [
            "Dashboard Principal",
            "Mapa Territorial",
            "Demandas da População",
            "Agenda e Articulação",
            "Equipe e Lideranças",
            "Frentes Prioritárias",
            "Documentos e Comunicação",
            "Termômetro Técnico",
            "Projetos e Visão de Futuro",
        ]

        self.paginas = {}
        for nome in nomes:
            frame = ScrollablePage(self.main)
            frame.grid(row=0, column=0, sticky="nsew")
            self.paginas[nome] = frame

        self._pagina_dashboard()
        self._pagina_territorio()
        self._pagina_demandas()
        self._pagina_agenda()
        self._pagina_liderancas()
        self._pagina_frentes()
        self._pagina_documentos()
        self._pagina_termometro()
        self._pagina_projetos()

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
            tree.column(col, width=160, anchor="w")
        for item in dados:
            tree.insert("", "end", values=item)
        return tree

    def _pagina_dashboard(self):
        page = self.paginas["Dashboard Principal"]
        self.titulo_pagina(page, "Dashboard Principal", "Visão consolidada da articulação estadual e do termômetro técnico")

        cards_frame = tk.Frame(page.inner, bg="#e5e7eb")
        cards_frame.pack(fill="x", padx=20, pady=5)

        cards = [
            ("Territórios", self.indicadores["territorios"], "Mapeados"),
            ("Lideranças", self.indicadores["liderancas"], "Registradas"),
            ("Demandas", self.indicadores["demandas"], "Em monitoramento"),
            ("Agenda", self.indicadores["agenda_mes"], "Compromissos do mês"),
            ("Frentes", self.indicadores["frentes"], "Temáticas"),
            ("Documentos", self.indicadores["documentos"], "Base ativa"),
            ("Riscos", self.indicadores["risco"], "Áreas sensíveis"),
            ("Oportunidades", self.indicadores["oportunidades"], "Expansão"),
        ]

        for i, (t, v, s) in enumerate(cards):
            row = i // 4
            col = i % 4
            card = HoverCard(cards_frame, t, v, s, width=220, height=100)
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

        tk.Label(q1, text="Leitura Geral", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        tk.Label(
            q1,
            text="A plataforma foi desenhada para organizar presença territorial, captar demandas, acompanhar articulação e transformar isso em leitura estratégica para escala estadual.",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500
        ).pack(anchor="w", padx=14, pady=(0, 14))

        tk.Label(q2, text="Objetivo do Modo Híbrido", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        tk.Label(
            q2,
            text="Mandato, articulação e campanha compartilham a mesma inteligência territorial. A lógica aqui é não operar no escuro: cada região, frente e demanda deixa um sinal técnico.",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500
        ).pack(anchor="w", padx=14, pady=(0, 14))

        tk.Label(q3, text="Alertas Estratégicos", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        lista = tk.Listbox(q3, font=("Segoe UI", 10), height=8, bd=0, highlightthickness=0)
        lista.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        for insight in self.insights[:4]:
            lista.insert("end", "• " + insight)

        tk.Label(q4, text="Posicionamento da Plataforma", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        tk.Label(
            q4,
            text="Esta V1 é uma base institucional e organizacional. Ela serve para apresentar visão, método e capacidade de leitura territorial com aparência de gabinete de alto nível.",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500
        ).pack(anchor="w", padx=14, pady=(0, 14))

    def _pagina_territorio(self):
        page = self.paginas["Mapa Territorial"]
        self.titulo_pagina(page, "Mapa Territorial", "Capilaridade, regiões-chave e expansão de ressonância estadual")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Territórios monitorados", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Região", "Presença", "Leitura"), self.regioes, altura=12)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_demandas(self):
        page = self.paginas["Demandas da População"]
        self.titulo_pagina(page, "Demandas da População", "Registro e leitura das pressões sociais por eixo")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Demandas agrupadas", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Área", "Descrição", "Prioridade", "Status"), self.demandas, altura=12)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_agenda(self):
        page = self.paginas["Agenda e Articulação"]
        self.titulo_pagina(page, "Agenda e Articulação", "Compromissos, visitas, encontros e sincronização territorial")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Agenda estratégica", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Tipo", "Região", "Objetivo", "Situação"), self.agenda, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_liderancas(self):
        page = self.paginas["Equipe e Lideranças"]
        self.titulo_pagina(page, "Equipe e Lideranças", "Base organizacional, coordenações e vínculos territoriais")

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        q1 = self.bloco_branco(base)
        q1.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        q2 = self.bloco_branco(base)
        q2.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")

        base.grid_columnconfigure(0, weight=1)
        base.grid_columnconfigure(1, weight=1)

        tk.Label(q1, text="Lideranças mapeadas", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(q1, ("Município", "Tipo", "Nível", "Situação"), self.liderancas, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        tk.Label(q2, text="Função da equipe", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        area = ScrolledText(q2, wrap="word", height=15, font=("Segoe UI", 10))
        area.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        area.insert(
            "1.0",
            "Estrutura pensada:\n\n"
            "• coordenação geral;\n"
            "• coordenação territorial;\n"
            "• apoio documental;\n"
            "• agenda e articulação;\n"
            "• leitura técnica de demandas;\n"
            "• expansão estadual por eixos.\n\n"
            "A equipe deve transformar presença em método."
        )

    def _pagina_frentes(self):
        page = self.paginas["Frentes Prioritárias"]
        self.titulo_pagina(page, "Frentes Prioritárias", "Eixos com maior ressonância política e técnica")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Frentes e potencial de ressonância", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Frente", "Força", "Leitura"), self.frentes, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_documentos(self):
        page = self.paginas["Documentos e Comunicação"]
        self.titulo_pagina(page, "Documentos e Comunicação", "Base organizacional de textos, relatórios e modelos")

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        q1 = self.bloco_branco(base)
        q1.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        q2 = self.bloco_branco(base)
        q2.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")

        base.grid_columnconfigure(0, weight=1)
        base.grid_columnconfigure(1, weight=1)

        tk.Label(q1, text="Biblioteca de documentos", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(q1, ("Documento", "Tipo", "Situação"), self.documentos, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        tk.Label(q2, text="Rascunho institucional", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        area = ScrolledText(q2, wrap="word", height=15, font=("Segoe UI", 10))
        area.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        area.insert(
            "1.0",
            "MODELO DE RELATÓRIO TERRITORIAL\n\n"
            "Região:\n"
            "Lideranças-chave:\n"
            "Demandas centrais:\n"
            "Frentes com maior ressonância:\n"
            "Ações prioritárias:\n"
            "Leitura estratégica:\n"
        )

    def _pagina_termometro(self):
        page = self.paginas["Termômetro Técnico"]
        self.titulo_pagina(page, "Termômetro Técnico", "Camada de leitura estratégica da campanha e do território")

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        q1 = self.bloco_branco(base)
        q1.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        q2 = self.bloco_branco(base)
        q2.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")

        base.grid_columnconfigure(0, weight=1)
        base.grid_columnconfigure(1, weight=1)

        tk.Label(q1, text="Leituras automáticas", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        lista = tk.Listbox(q1, font=("Segoe UI", 10), height=12, bd=0, highlightthickness=0)
        lista.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        for insight in self.insights:
            lista.insert("end", "• " + insight)

        tk.Label(q2, text="Roteiro técnico", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(q2, ("Fase", "Objetivo", "Prioridade"), self.roteiro, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_projetos(self):
        page = self.paginas["Projetos e Visão de Futuro"]
        self.titulo_pagina(page, "Projetos e Visão de Futuro", "Camada programática para escala estadual")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Visão de futuro", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))

        area = ScrolledText(frame, wrap="word", height=18, font=("Segoe UI", 10))
        area.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        area.insert(
            "1.0",
            "Linhas para evolução:\n\n"
            "• consolidar visão estadual por eixos;\n"
            "• ampliar leitura territorial por microrregião;\n"
            "• estruturar propostas com base em demandas recorrentes;\n"
            "• ligar agenda, documentos e inteligência num único núcleo;\n"
            "• criar camada de gabinete digital para uso pós-eleição.\n\n"
            "A plataforma foi pensada para crescer sem perder o centro: território, método e leitura técnica."
        )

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
            bat_path = desktop / "ABRIR_MANDATO_360_FRANZE_V1.bat"

            conteudo = f'''@echo off
title Mandato 360 Franzé V1
cd /d "{script_path.parent}"
"{python_exe}" "{script_path}"
'''
            bat_path.write_text(conteudo, encoding="utf-8")
            self._msg("Atalho criado", f"Atalho criado com sucesso na Área de Trabalho:\n\n{bat_path}")
        except Exception as e:
            self._msg("Erro", f"Não foi possível criar o atalho.\n\n{e}")


if __name__ == "__main__":
    app = Mandato360FranzeV1()
    app.mainloop()