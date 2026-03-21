import sys
import traceback
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText


# ============================================================
# COMPONENTES BASE
# ============================================================

class ScrollablePage(ttk.Frame):
    def __init__(self, parent, bg="#08111f"):
        super().__init__(parent)

        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.v_scroll = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)

        self.inner = tk.Frame(self.canvas, bg=bg)
        self.inner_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")

        self.canvas.configure(yscrollcommand=self.v_scroll.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.v_scroll.pack(side="right", fill="y")

        self.inner.bind("<Configure>", self._on_inner_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_inner_configure(self, event=None):
        bbox = self.canvas.bbox("all")
        if bbox:
            self.canvas.configure(scrollregion=bbox)

    def _on_canvas_configure(self, event):
        largura = min(max(event.width, 1120), 1460)
        self.canvas.itemconfigure(self.inner_id, width=largura)

    def _on_mousewheel(self, event):
        try:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except Exception:
            pass


class PremiumCard(tk.Frame):
    def __init__(self, parent, titulo, valor, subtitulo="", accent="#fbbf24", width=245, height=116):
        super().__init__(
            parent,
            bg="#0f172a",
            highlightthickness=1,
            highlightbackground="#1f2937",
            highlightcolor="#1f2937",
            width=width,
            height=height
        )
        self.pack_propagate(False)

        top = tk.Frame(self, bg="#0f172a")
        top.pack(fill="x", padx=12, pady=(10, 5))

        tk.Frame(top, bg=accent, width=8, height=8).pack(side="left", padx=(0, 7))
        tk.Label(
            top,
            text=titulo,
            bg="#0f172a",
            fg="#94a3b8",
            font=("Segoe UI", 8, "bold"),
            anchor="w",
            justify="left",
            wraplength=width - 40
        ).pack(side="left", fill="x", expand=True)

        tk.Label(
            self,
            text=str(valor),
            bg="#0f172a",
            fg="#f8fafc",
            font=("Segoe UI", 18, "bold"),
            anchor="w",
            justify="left",
            wraplength=width - 24
        ).pack(fill="x", padx=12)

        tk.Label(
            self,
            text=subtitulo,
            bg="#0f172a",
            fg="#64748b",
            font=("Segoe UI", 8),
            anchor="w",
            justify="left",
            wraplength=width - 24
        ).pack(fill="x", padx=12, pady=(4, 10))


class PanelBox(tk.Frame):
    def __init__(self, parent, titulo, subtitulo="", height=260):
        super().__init__(
            parent,
            bg="#0f172a",
            highlightthickness=1,
            highlightbackground="#1f2937",
            highlightcolor="#1f2937"
        )

        head = tk.Frame(self, bg="#0f172a")
        head.pack(fill="x", padx=14, pady=(12, 8))

        tk.Label(
            head,
            text=titulo,
            bg="#0f172a",
            fg="#f8fafc",
            font=("Segoe UI", 11, "bold"),
            anchor="w"
        ).pack(anchor="w")

        if subtitulo:
            tk.Label(
                head,
                text=subtitulo,
                bg="#0f172a",
                fg="#94a3b8",
                font=("Segoe UI", 8),
                anchor="w",
                justify="left",
                wraplength=900
            ).pack(anchor="w", pady=(3, 0))

        self.body = tk.Frame(self, bg="#0f172a", height=height)
        self.body.pack(fill="both", expand=True, padx=12, pady=(0, 12))


class ReadOnlyText(tk.Frame):
    def __init__(self, parent, texto, height=12):
        super().__init__(parent, bg="#0f172a")

        area = ScrolledText(
            self,
            wrap="word",
            font=("Segoe UI", 9),
            height=height,
            bg="#0b1220",
            fg="#e5e7eb",
            insertbackground="#e5e7eb",
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground="#1f2937",
            highlightcolor="#1f2937"
        )
        area.pack(fill="both", expand=True)
        area.insert("1.0", texto)
        area.configure(state="disabled")


class ActionButton(tk.Button):
    def __init__(self, parent, text, command=None, primary=False):
        bg = "#fbbf24" if primary else "#1e293b"
        fg = "#111827" if primary else "#f8fafc"
        activebg = "#f59e0b" if primary else "#334155"
        super().__init__(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=activebg,
            activeforeground=fg,
            relief="flat",
            bd=0,
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=9,
            cursor="hand2"
        )


# ============================================================
# APP PRINCIPAL
# ============================================================

class IOTECShowroomComercial(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("IOTEC | SHOWROOM COMERCIAL AUTOMÁTICO")
        self.configure(bg="#020617")

        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        ww = int(sw * 0.90)
        wh = int(sh * 0.90)
        px = (sw - ww) // 2
        py = (sh - wh) // 2

        self.geometry(f"{ww}x{wh}+{px}+{py}")
        self.minsize(1380, 860)

        self.fullscreen = False
        self.label_hora = None

        self._dados()
        self._layout_principal()
        self._criar_paginas()
        self.mostrar_pagina("SHOWROOM")
        self.atualizar_relogio()

        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", self.sair_fullscreen)

    # --------------------------------------------------------
    # DADOS
    # --------------------------------------------------------
    def _dados(self):
        self.empresa = "IOTEC"
        self.ambiente = "SHOWROOM COMERCIAL AUTOMÁTICO"

        self.kpis = [
            ("PRODUTOS EM VITRINE", "8", "Módulos e ecossistemas demonstrativos", "#22c55e"),
            ("PERFIS DE CLIENTE", "6", "Prefeito, empresa, hub, saúde, engenharia e multissetorial", "#38bdf8"),
            ("MODO DE OPERAÇÃO", "AUTOMÁTICO", "Apresenta, conduz e organiza a venda", "#fbbf24"),
            ("ESTADO COMERCIAL", "ATIVO", "Showroom pronto para exibição institucional", "#a78bfa"),
            ("QUALIFICAÇÃO", "GUIADA", "A vitrine adapta a leitura ao tipo de cliente", "#fb7185"),
            ("APARÊNCIA", "PREMIUM", "Padrão internacional, sóbrio e profissional", "#14b8a6"),
            ("MÓDULOS FLEXÍVEIS", "SIM", "Cada solução pode crescer por camadas", "#f59e0b"),
            ("NÚCLEO VENDEDOR", "PRONTO", "Base comercial pronta para envio ao núcleo", "#ef4444"),
        ]

        self.perfis_cliente = [
            ("Prefeito / Gestão Pública", "Governança, saúde, fiscal, crise, secretaria e comando executivo"),
            ("Secretaria de Saúde", "Saúde integral, laboratório, regulação, vigilância, frota e equipe"),
            ("Empresa / Enterprise", "Gestão corporativa, compliance, operação, indicadores e expansão"),
            ("Hub Multissetorial", "Integração de módulos, clientes, leads e estruturas conectadas"),
            ("Engenharia / Arquitetura", "Projetos, obras, cronograma, urbanismo e leitura técnica"),
            ("Agro / Bioindustrial", "Produção, cadeia, laboratório, risco e operação setorial"),
        ]

        self.solucoes = [
            ("WAR ROOM CONCIERGE GOV", "Centro de comando municipal premium", "Alta gestão / prefeitura"),
            ("SUS COREM SAÚDE INTEGRAL", "Ecossistema completo de saúde municipal", "Secretaria de saúde"),
            ("MÓDULO LABORATÓRIO", "Tempo assistencial, fila, coleta, laudo e retorno", "Laboratório municipal"),
            ("MOTOR G ESPECIALISTAS", "Especialização dinâmica por módulo e domínio", "Núcleo polimórfico"),
            ("ENTERPRISE CORE", "Estrutura corporativa adaptável para empresas", "Mercado privado"),
            ("HUB MULTISSETORIAL", "Integração de áreas, clientes, leads e operação", "Ecossistema expandido"),
            ("ENGENHARIA & OBRAS", "Gestão técnica, cronograma, orçamento e risco", "Infraestrutura"),
            ("ARQUITETURA & URBANISMO", "Leitura projetual e organização territorial", "Projetos e planejamento"),
        ]

        self.planos = [
            ("PLANO DEMONSTRATIVO", "Acesso à vitrine institucional, apresentação e prova de conceito", "R$ 15.000 a R$ 35.000"),
            ("PLANO EXECUTIVO", "Entrega premium com painéis, módulos-base e showroom guiado", "R$ 40.000 a R$ 95.000"),
            ("PLANO CONCIERGE INTELIGENTE", "Núcleo com IA interna, observação e consultoria", "R$ 120.000 a R$ 300.000"),
            ("IMPLANTAÇÃO PREMIUM", "Parametrização, identidade, estrutura por cliente e ativação", "Sob escopo"),
            ("SUSTENTAÇÃO MENSAL", "Manutenção, evolução e suporte comercial/técnico", "R$ 3.000 a R$ 20.000/mês"),
        ]

        self.etapas_venda = [
            ("1. Identificar o cliente", "Quem é, qual setor e qual dor principal"),
            ("2. Abrir a vitrine correta", "Showroom adaptado ao perfil do interessado"),
            ("3. Demonstrar a solução", "Exibir telas, valor, impacto e diferenciais"),
            ("4. Guiar a leitura", "Traduzir o problema do cliente em solução institucional"),
            ("5. Organizar a proposta", "Plano, implantação, módulos e sustentação"),
            ("6. Encaminhar fechamento", "Cliente segue para reunião, validação ou licenciamento"),
        ]

        self.diferenciais = [
            ("Visual premium", "Sistema com aparência robusta e institucional"),
            ("Linguagem adaptativa", "Apresentação moldada ao tipo de cliente"),
            ("Biblioteca de soluções", "Múltiplas vitrines dentro do mesmo núcleo"),
            ("Venda guiada", "O sistema conduz a conversa comercial"),
            ("Escalabilidade", "Cada produto pode crescer por módulos"),
            ("Posicionamento forte", "Não vende só software; vende inteligência operacional"),
        ]

        self.texto_showroom = (
            "CONCEITO DO SHOWROOM COMERCIAL AUTOMÁTICO\n\n"
            "O núcleo não deve apenas guardar os sistemas.\n"
            "Ele também precisa apresentar, demonstrar e vender os sistemas.\n\n"
            "Este módulo foi pensado como uma vitrine comercial premium, capaz de:\n"
            "• identificar o perfil do cliente;\n"
            "• abrir a solução mais adequada;\n"
            "• mostrar telas de amostra;\n"
            "• destacar problema, impacto e valor;\n"
            "• organizar proposta e plano;\n"
            "• funcionar como vendedor automático do ecossistema.\n\n"
            "A lógica é simples:\n"
            "o sistema apresenta por você,\n"
            "qualifica por você,\n"
            "e prepara o terreno para o fechamento."
        )

        self.texto_condução = (
            "CONDUÇÃO COMERCIAL AUTOMÁTICA\n\n"
            "O showroom deve agir como um consultor comercial digital.\n\n"
            "Ele precisa:\n"
            "• entender quem está na frente;\n"
            "• saber qual solução abrir;\n"
            "• usar linguagem adequada ao perfil;\n"
            "• não parecer improvisado;\n"
            "• traduzir complexidade em valor;\n"
            "• mostrar que o sistema é grande, organizado e tecnicamente forte.\n\n"
            "Ele não substitui o fechamento humano.\n"
            "Ele prepara o cliente com força, clareza e impacto."
        )

        self.texto_valor = (
            "POSICIONAMENTO DE VALOR\n\n"
            "Este showroom não vende telas vazias.\n\n"
            "Ele vende:\n"
            "• inteligência operacional;\n"
            "• governança;\n"
            "• automação de leitura;\n"
            "• observação contínua;\n"
            "• centro de comando;\n"
            "• estrutura profissional;\n"
            "• expansão modular.\n\n"
            "Em vez de apresentar um software simples,\n"
            "ele apresenta um ecossistema pronto para ser compreendido e desejado."
        )

        self.texto_memoria = (
            "MEMÓRIA COMERCIAL E ORGANIZAÇÃO DO CLIENTE\n\n"
            "A lógica futura do showroom pode registrar:\n"
            "• qual cliente acessou;\n"
            "• qual perfil foi identificado;\n"
            "• quais soluções chamaram atenção;\n"
            "• qual plano interessou;\n"
            "• em que fase da conversa o lead está.\n\n"
            "Assim o núcleo pode funcionar como biblioteca de produtos e também como máquina de acompanhamento comercial."
        )

    # --------------------------------------------------------
    # LAYOUT
    # --------------------------------------------------------
    def _layout_principal(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.header = tk.Frame(self, bg="#020617", height=74)
        self.header.grid(row=0, column=0, columnspan=2, sticky="nsew")
        self.header.grid_columnconfigure(1, weight=1)

        self.status = tk.Frame(self, bg="#0b1220", height=40)
        self.status.grid(row=1, column=0, columnspan=2, sticky="nsew")

        self.sidebar = tk.Frame(self, bg="#0f172a", width=310)
        self.sidebar.grid(row=2, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.main = tk.Frame(self, bg="#08111f")
        self.main.grid(row=2, column=1, sticky="nsew")
        self.main.grid_rowconfigure(0, weight=1)
        self.main.grid_columnconfigure(0, weight=1)

        self._montar_header()
        self._montar_status()
        self._montar_sidebar()

    def _montar_header(self):
        left = tk.Frame(self.header, bg="#020617")
        left.grid(row=0, column=0, sticky="w", padx=18, pady=10)

        tk.Label(
            left,
            text="IOTEC | SHOWROOM COMERCIAL AUTOMÁTICO",
            bg="#020617",
            fg="#f8fafc",
            font=("Segoe UI", 16, "bold"),
            anchor="w"
        ).pack(anchor="w")

        tk.Label(
            left,
            text="Vitrine premium de produtos, qualificação comercial e apresentação guiada do ecossistema",
            bg="#020617",
            fg="#94a3b8",
            font=("Segoe UI", 9),
            anchor="w"
        ).pack(anchor="w", pady=(2, 0))

        right = tk.Frame(self.header, bg="#020617")
        right.grid(row=0, column=1, sticky="e", padx=18, pady=10)

        tk.Label(
            right,
            text="Ambiente comercial premium | pronto para o núcleo",
            bg="#020617",
            fg="#cbd5e1",
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="e")

        self.label_hora = tk.Label(
            right,
            text="",
            bg="#020617",
            fg="#64748b",
            font=("Segoe UI", 8)
        )
        self.label_hora.pack(anchor="e", pady=(3, 0))

    def _pill(self, parent, texto, fg="#e5e7eb"):
        tk.Label(
            parent,
            text=texto,
            bg="#0f172a",
            fg=fg,
            font=("Segoe UI", 8, "bold"),
            padx=8,
            pady=5
        ).pack(side="left", padx=5, pady=5)

    def _montar_status(self):
        self._pill(self.status, "SHOWROOM ONLINE", "#22c55e")
        self._pill(self.status, "VENDA GUIADA", "#fbbf24")
        self._pill(self.status, "QUALIFICAÇÃO DE CLIENTE", "#38bdf8")
        self._pill(self.status, "VITRINE PREMIUM", "#c4b5fd")
        self._pill(self.status, "PRONTO PARA O NÚCLEO", "#fb7185")

    def _sidebar_button(self, nome):
        tk.Button(
            self.sidebar,
            text=nome,
            anchor="w",
            relief="flat",
            bd=0,
            bg="#0f172a",
            fg="#e5e7eb",
            activebackground="#1e293b",
            activeforeground="#ffffff",
            font=("Segoe UI", 9, "bold"),
            padx=15,
            pady=10,
            command=lambda n=nome: self.mostrar_pagina(n),
            cursor="hand2"
        ).pack(fill="x", padx=10, pady=2)

    def _montar_sidebar(self):
        tk.Label(
            self.sidebar,
            text="NÚCLEO COMERCIAL",
            bg="#0f172a",
            fg="#f8fafc",
            font=("Segoe UI", 13, "bold"),
            anchor="w"
        ).pack(fill="x", padx=15, pady=(18, 4))

        tk.Label(
            self.sidebar,
            text="Vendedor automático do ecossistema",
            bg="#0f172a",
            fg="#94a3b8",
            font=("Segoe UI", 8),
            anchor="w"
        ).pack(fill="x", padx=15, pady=(0, 14))

        for nome in [
            "SHOWROOM",
            "PERFIS DE CLIENTE",
            "VITRINE DE SOLUÇÕES",
            "CONDUÇÃO DE VENDA",
            "PLANOS E PROPOSTA",
            "MEMÓRIA COMERCIAL",
        ]:
            self._sidebar_button(nome)

        ttk.Separator(self.sidebar).pack(fill="x", padx=14, pady=14)

        ActionButton(
            self.sidebar,
            "Criar atalho na Área de Trabalho",
            command=self.criar_atalho_desktop,
            primary=True
        ).pack(fill="x", padx=10, pady=4)

        ActionButton(
            self.sidebar,
            "Alternar Fullscreen (F11)",
            command=self.toggle_fullscreen
        ).pack(fill="x", padx=10, pady=4)

    # --------------------------------------------------------
    # PÁGINAS
    # --------------------------------------------------------
    def _criar_paginas(self):
        nomes = [
            "SHOWROOM",
            "PERFIS DE CLIENTE",
            "VITRINE DE SOLUÇÕES",
            "CONDUÇÃO DE VENDA",
            "PLANOS E PROPOSTA",
            "MEMÓRIA COMERCIAL",
        ]

        self.paginas = {}
        for nome in nomes:
            frame = ScrollablePage(self.main, bg="#08111f")
            frame.grid(row=0, column=0, sticky="nsew")
            self.paginas[nome] = frame

        self._pagina_showroom()
        self._pagina_perfis()
        self._pagina_vitrine()
        self._pagina_conducao()
        self._pagina_planos()
        self._pagina_memoria()

    def mostrar_pagina(self, nome):
        self.paginas[nome].tkraise()

    # --------------------------------------------------------
    # HELPERS
    # --------------------------------------------------------
    def _titulo_pagina(self, page, titulo, subtitulo):
        top = tk.Frame(page.inner, bg="#08111f")
        top.pack(fill="x", padx=20, pady=(20, 10))

        tk.Label(
            top,
            text=titulo,
            bg="#08111f",
            fg="#f8fafc",
            font=("Segoe UI", 20, "bold"),
            anchor="w"
        ).pack(anchor="w")

        tk.Label(
            top,
            text=subtitulo,
            bg="#08111f",
            fg="#94a3b8",
            font=("Segoe UI", 9),
            anchor="w",
            justify="left",
            wraplength=1180
        ).pack(anchor="w", pady=(4, 0))

    def _tree_dark(self, parent, colunas, dados, altura=10):
        style = ttk.Style()
        style.configure(
            "Dark.Treeview",
            background="#0b1220",
            fieldbackground="#0b1220",
            foreground="#e5e7eb",
            rowheight=28,
            font=("Segoe UI", 9)
        )
        style.configure(
            "Dark.Treeview.Heading",
            background="#111827",
            foreground="#f8fafc",
            font=("Segoe UI", 9, "bold")
        )

        tree = ttk.Treeview(parent, columns=colunas, show="headings", height=altura, style="Dark.Treeview")
        for col in colunas:
            tree.heading(col, text=col)
            tree.column(col, width=235, anchor="w")
        for item in dados:
            tree.insert("", "end", values=item)
        return tree

    # --------------------------------------------------------
    # CONTEÚDO
    # --------------------------------------------------------
    def _pagina_showroom(self):
        page = self.paginas["SHOWROOM"]
        self._titulo_pagina(
            page,
            "SHOWROOM",
            "Centro de apresentação institucional, comercial e estratégica das soluções do núcleo."
        )

        cards = tk.Frame(page.inner, bg="#08111f")
        cards.pack(fill="x", padx=16, pady=6)

        for i, (t, v, s, c) in enumerate(self.kpis):
            row = i // 4
            col = i % 4
            card = PremiumCard(cards, t, v, s, c, width=240, height=118)
            card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
            cards.grid_columnconfigure(col, weight=1)

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha,
            "CONCEITO DO SHOWROOM",
            "O núcleo apresenta e vende os produtos sem depender de uma explicação improvisada.",
            height=320
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ReadOnlyText(left.body, self.texto_showroom, height=16).pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "DIFERENCIAIS COMERCIAIS",
            "Pontos que fortalecem a percepção de valor do ecossistema.",
            height=320
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        tree = self._tree_dark(right.body, ("DIFERENCIAL", "LEITURA"), self.diferenciais, altura=9)
        tree.pack(fill="both", expand=True)

        linha2 = tk.Frame(page.inner, bg="#08111f")
        linha2.pack(fill="x", padx=16, pady=(6, 18))

        box = PanelBox(
            linha2,
            "COMANDOS RÁPIDOS",
            "Abertura rápida das áreas de demonstração comercial.",
            height=100
        )
        box.pack(fill="x", expand=True)

        barra = tk.Frame(box.body, bg="#0f172a")
        barra.pack(fill="x", pady=4)

        ActionButton(barra, "Abrir Perfis de Cliente", command=lambda: self.mostrar_pagina("PERFIS DE CLIENTE"), primary=True).pack(side="left", padx=6)
        ActionButton(barra, "Abrir Vitrine de Soluções", command=lambda: self.mostrar_pagina("VITRINE DE SOLUÇÕES")).pack(side="left", padx=6)
        ActionButton(barra, "Abrir Planos e Proposta", command=lambda: self.mostrar_pagina("PLANOS E PROPOSTA")).pack(side="left", padx=6)

    def _pagina_perfis(self):
        page = self.paginas["PERFIS DE CLIENTE"]
        self._titulo_pagina(
            page,
            "PERFIS DE CLIENTE",
            "O vendedor automático precisa saber para quem está falando antes de abrir a vitrine correta."
        )

        box = PanelBox(
            page.inner,
            "LEITURA DE PERFIL",
            "Cada público exige linguagem, problema e proposta de valor adequados.",
            height=420
        )
        box.pack(fill="both", expand=True, padx=16, pady=6)
        tree = self._tree_dark(box.body, ("PERFIL", "FOCO COMERCIAL"), self.perfis_cliente, altura=10)
        tree.pack(fill="both", expand=True)

    def _pagina_vitrine(self):
        page = self.paginas["VITRINE DE SOLUÇÕES"]
        self._titulo_pagina(
            page,
            "VITRINE DE SOLUÇÕES",
            "Biblioteca institucional de módulos e sistemas prontos para demonstração ao cliente."
        )

        box = PanelBox(
            page.inner,
            "PORTFÓLIO DE PRODUTOS",
            "As soluções ficam salvas no núcleo e o showroom abre a vitrine adequada conforme o contexto.",
            height=430
        )
        box.pack(fill="both", expand=True, padx=16, pady=6)
        tree = self._tree_dark(box.body, ("SOLUÇÃO", "ENTREGA", "PÚBLICO"), self.solucoes, altura=11)
        tree.pack(fill="both", expand=True)

    def _pagina_conducao(self):
        page = self.paginas["CONDUÇÃO DE VENDA"]
        self._titulo_pagina(
            page,
            "CONDUÇÃO DE VENDA",
            "A apresentação não pode ser fraca nem improvisada; ela deve conduzir o cliente por etapas claras."
        )

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha,
            "ETAPAS DE CONDUÇÃO",
            "Fluxo ideal para apresentar, qualificar e avançar a conversa comercial.",
            height=360
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        tree = self._tree_dark(left.body, ("ETAPA", "FUNÇÃO"), self.etapas_venda, altura=10)
        tree.pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "LÓGICA DO VENDEDOR AUTOMÁTICO",
            "O showroom atua como consultor comercial digital, não como tela vazia.",
            height=360
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        ReadOnlyText(right.body, self.texto_condução, height=18).pack(fill="both", expand=True)

    def _pagina_planos(self):
        page = self.paginas["PLANOS E PROPOSTA"]
        self._titulo_pagina(
            page,
            "PLANOS E PROPOSTA",
            "Depois da demonstração, o cliente precisa enxergar com clareza o formato comercial da solução."
        )

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha,
            "COMANDA COMERCIAL",
            "Planos referenciais para estruturação da proposta.",
            height=360
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        tree = self._tree_dark(left.body, ("PLANO", "ENTREGA", "FAIXA"), self.planos, altura=10)
        tree.pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "POSICIONAMENTO DE VALOR",
            "A proposta precisa mostrar que o cliente não está comprando uma ferramenta rasa.",
            height=360
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        ReadOnlyText(right.body, self.texto_valor, height=18).pack(fill="both", expand=True)

    def _pagina_memoria(self):
        page = self.paginas["MEMÓRIA COMERCIAL"]
        self._titulo_pagina(
            page,
            "MEMÓRIA COMERCIAL",
            "O showroom também pode funcionar como organizador de leads, interesses e etapas da conversa."
        )

        box = PanelBox(
            page.inner,
            "LÓGICA DE ACOMPANHAMENTO",
            "Base conceitual para o núcleo lembrar o que foi mostrado e como o cliente reagiu.",
            height=400
        )
        box.pack(fill="both", expand=True, padx=16, pady=6)
        ReadOnlyText(box.body, self.texto_memoria, height=18).pack(fill="both", expand=True)

    # --------------------------------------------------------
    # AÇÕES
    # --------------------------------------------------------
    def atualizar_relogio(self):
        agora = datetime.now().strftime("%d/%m/%Y  %H:%M:%S")
        if self.label_hora:
            self.label_hora.config(text=f"Ambiente premium | {agora}")
        self.after(1000, self.atualizar_relogio)

    def toggle_fullscreen(self, event=None):
        self.fullscreen = not self.fullscreen
        self.attributes("-fullscreen", self.fullscreen)

    def sair_fullscreen(self, event=None):
        self.fullscreen = False
        self.attributes("-fullscreen", False)

    def criar_atalho_desktop(self):
        try:
            desktop = Path.home() / "Desktop"
            script_path = Path(__file__).resolve()
            python_exe = sys.executable
            bat_path = desktop / "ABRIR_IOTEC_SHOWROOM_COMERCIAL.bat"

            conteudo = (
                "@echo off\n"
                "title IOTEC SHOWROOM COMERCIAL AUTOMATICO\n"
                f'cd /d "{script_path.parent}"\n'
                f'"{python_exe}" "{script_path}"\n'
                "pause\n"
            )
            bat_path.write_text(conteudo, encoding="utf-8")
            messagebox.showinfo("Atalho criado", f"Atalho criado com sucesso na Área de Trabalho:\n\n{bat_path}")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível criar o atalho.\n\n{e}")

def main():
    app = IOTECShowroomComercial()
    app.mainloop()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        erro = traceback.format_exc()
        print(erro)
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Erro na execução", erro)
            root.destroy()
        except Exception:
            pass
        input("Pressione ENTER para fechar...")