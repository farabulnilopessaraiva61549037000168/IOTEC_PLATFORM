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
        largura_desejada = min(max(event.width, 1020), 1240)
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


class CIGMIbicuitingaV1(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("CIGM - Ibicuitinga | Centro Integrado de Gestão Municipal")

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
        self.mostrar_pagina("Dashboard Executivo")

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
        self.municipio = "Ibicuitinga"
        self.prefeito = "Rogerio Barreira Pinheiro"
        self.vice = "Francisco Cicero Rodrigues Nobre Lima"
        self.endereco = "Rua Edval Maia da Silva, 16 - Centro"
        self.contato = "(88) 9.9425-7091 | gabinete@ibicuitinga.ce.gov.br"
        self.horario = "Segunda a sexta - 08h às 12h e 14h às 17h"

        self.indicadores = {
            "folha_total": "R$ 3.120.433,74",
            "secretarias_monitoradas": 8,
            "atos_recentes": 12,
            "alertas": 6,
            "obras_monitoradas": 5,
            "veiculos_monitorados": 18,
            "areas_criticas": 4,
            "riscos": 3
        }

        self.secretarias = [
            ("Secretaria de Governo", "Francowillame de Sousa Aguiar", "Gabinete / Governança"),
            ("Secretaria de Infraestrutura", "Ivan Bruno Saldanha Monteiro", "Obras / Serviços"),
            ("Secretaria de Saúde", "Gestão setorial", "Saúde municipal"),
            ("Secretaria da Educação, Ciências e Tecnologia", "Gestão setorial", "Educação"),
            ("Secretaria de Planejamento e Finanças", "Gestão setorial", "Finanças / Orçamento"),
            ("Assistência Social", "Gestão setorial", "Proteção social"),
            ("Agricultura e Meio Ambiente", "Gestão setorial", "Desenvolvimento rural"),
            ("IPREV", "Genicleudo Goés Maia", "Previdência municipal"),
        ]

        self.financeiro = [
            ("Resumo da folha por cargo", "R$ 3.120.433,74", "Referência pública"),
            ("RREO 6º bimestre/2025", "Publicado", "Execução orçamentária"),
            ("RGF publicado em 29/01/2026", "Publicado", "Gestão fiscal"),
            ("Lei Municipal 873/2026", "Ativa", "Estrutura administrativa"),
        ]

        self.educacao = [
            ("Plataforma escolar integrada", "Em expansão", "Conecta secretarias e escolas"),
            ("Bolsa Universitária Municipal", "Edital 002/2026", "Política pública publicada"),
            ("Monitoramento escolar", "Ativo", "Frequência, inclusão e gestão"),
            ("Indicador de risco educacional", "Moderado", "Necessita ação preventiva"),
        ]

        self.saude = [
            ("Pressão da rede", "Moderada", "Necessita balanceamento"),
            ("Fila simulada em atenção", "2 unidades", "Prioridade média"),
            ("Indicador de insumos críticos", "1 setor", "Monitoramento preventivo"),
            ("Sugestão de gestão", "Redistribuir demanda", "Painel estratégico"),
        ]

        self.obras = [
            ("Centro urbano", "Obra de manutenção viária", "Em execução", "Acompanhamento"),
            ("Zona rural", "Recuperação de acesso", "Planejamento", "Atenção"),
            ("Equipamento público", "Adequação predial", "Em execução", "Média"),
            ("Infraestrutura hídrica", "Monitoramento", "Planejamento", "Estratégico"),
        ]

        self.alertas = [
            "Acompanhar pressão de gasto com pessoal e evolução dos relatórios fiscais.",
            "Priorizar leitura integrada entre finanças, obras e saúde para gargalos recorrentes.",
            "Usar painel de obras para prevenir atrasos e retrabalhos administrativos.",
            "Consolidar dados da educação e da saúde em uma camada executiva única.",
            "Estruturar rotina de despacho e monitoramento com base nos atos oficiais publicados.",
            "Expandir central de documentos e indicadores para consultoria interna da gestão."
        ]

        self.documentos = [
            ("Lei Municipal 873/2026", "Normativo", "02/03/2026"),
            ("Decreto 007/2026", "Normativo", "12/02/2026"),
            ("Lei Municipal 870/2026", "Normativo", "19/02/2026"),
            ("Edital 002/2026 - Bolsa Universitária", "Programa", "04/03/2026"),
        ]

        self.ia_insights = [
            "Se a pressão sobre gasto com pessoal continuar subindo, convém revisar expansão de despesas permanentes.",
            "A integração entre educação, saúde e finanças tende a reduzir decisões isoladas e melhorar priorização.",
            "A gestão ganha velocidade quando o prefeito enxerga alertas executivos em vez de relatórios dispersos.",
            "Obras, compras e atos normativos devem ser lidos como um ecossistema único de governança."
        ]

    def _layout_principal(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header = ttk.Frame(self, style="Header.TFrame")
        self.header.grid(row=0, column=0, columnspan=2, sticky="nsew")
        self.header.grid_columnconfigure(1, weight=1)

        self.sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=290)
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
            text="CIGM - IBICUITINGA",
            style="HeaderTitle.TLabel"
        ).grid(row=0, column=0, padx=(18, 8), pady=(12, 2), sticky="w")

        ttk.Label(
            self.header,
            text="Centro Integrado de Gestão Municipal | Plataforma Executiva para Prefeito, Secretarias e Monitoramento Público",
            style="HeaderSub.TLabel"
        ).grid(row=1, column=0, padx=(18, 8), pady=(0, 12), sticky="w")

        agora = datetime.now().strftime("%d/%m/%Y  %H:%M")
        ttk.Label(
            self.header,
            text=f"Município: {self.municipio}   |   Prefeito: {self.prefeito}   |   {agora}",
            style="HeaderSub.TLabel"
        ).grid(row=0, column=1, rowspan=2, padx=18, sticky="e")

    def _montar_sidebar(self):
        tk.Label(
            self.sidebar,
            text="Painel Municipal",
            bg="#0f172a",
            fg="#f8fafc",
            font=("Segoe UI", 14, "bold"),
            anchor="w"
        ).pack(fill="x", padx=16, pady=(18, 2))

        tk.Label(
            self.sidebar,
            text="Versão 1 - demonstração estratégica",
            bg="#0f172a",
            fg="#94a3b8",
            font=("Segoe UI", 9),
            anchor="w"
        ).pack(fill="x", padx=16, pady=(0, 14))

        botoes = [
            "Dashboard Executivo",
            "Governança Municipal",
            "Financeiro e Fiscal",
            "Educação",
            "Saúde",
            "Obras e Infraestrutura",
            "Transporte e Frota",
            "Documentos e Atos",
            "Consultoria Integrada",
            "Secretarias e Estrutura",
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
            "Dashboard Executivo",
            "Governança Municipal",
            "Financeiro e Fiscal",
            "Educação",
            "Saúde",
            "Obras e Infraestrutura",
            "Transporte e Frota",
            "Documentos e Atos",
            "Consultoria Integrada",
            "Secretarias e Estrutura",
        ]

        self.paginas = {}
        for nome in nomes:
            frame = ScrollablePage(self.main)
            frame.grid(row=0, column=0, sticky="nsew")
            self.paginas[nome] = frame

        self._pagina_dashboard()
        self._pagina_governanca()
        self._pagina_financeiro()
        self._pagina_educacao()
        self._pagina_saude()
        self._pagina_obras()
        self._pagina_transporte()
        self._pagina_documentos()
        self._pagina_consultoria()
        self._pagina_secretarias()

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
            tree.column(col, width=155, anchor="w")
        for item in dados:
            tree.insert("", "end", values=item)
        return tree

    def _pagina_dashboard(self):
        page = self.paginas["Dashboard Executivo"]
        self.titulo_pagina(page, "Dashboard Executivo", "Painel de comando municipal para visão integrada do prefeito")

        cards_frame = tk.Frame(page.inner, bg="#e5e7eb")
        cards_frame.pack(fill="x", padx=20, pady=5)

        cards = [
            ("Resumo da folha", self.indicadores["folha_total"], "Referência pública"),
            ("Secretarias", self.indicadores["secretarias_monitoradas"], "Monitoradas"),
            ("Atos recentes", self.indicadores["atos_recentes"], "Base demonstrativa"),
            ("Alertas", self.indicadores["alertas"], "Governança ativa"),
            ("Obras", self.indicadores["obras_monitoradas"], "Em monitoramento"),
            ("Veículos", self.indicadores["veiculos_monitorados"], "Frota estimada"),
            ("Áreas críticas", self.indicadores["areas_criticas"], "Prioridades"),
            ("Riscos executivos", self.indicadores["riscos"], "Em observação"),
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

        tk.Label(q1, text="Situação Institucional", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        tk.Label(
            q1,
            text=f"Prefeito: {self.prefeito}\nVice: {self.vice}\nEndereço: {self.endereco}\nContato: {self.contato}\nHorário: {self.horario}",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500
        ).pack(anchor="w", padx=14, pady=(0, 14))

        tk.Label(q2, text="Leitura Estratégica", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        tk.Label(
            q2,
            text="A plataforma foi desenhada para transformar transparência pública em tomada de decisão. Ela organiza finanças, secretarias, saúde, educação, documentos, atos e sinais de risco em um painel único de governança.",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500
        ).pack(anchor="w", padx=14, pady=(0, 14))

        tk.Label(q3, text="Alertas Executivos", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        lista = tk.Listbox(q3, font=("Segoe UI", 10), height=8, bd=0, highlightthickness=0)
        lista.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        for alerta in self.alertas:
            lista.insert("end", "• " + alerta)

        tk.Label(q4, text="Objetivo do CIGM", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        tk.Label(
            q4,
            text="Esta versão é um painel de impacto institucional. Ela demonstra como a prefeitura pode operar com visão integrada, consultoria interna e leitura estratégica de gargalos usando dados públicos e módulos executivos.",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500
        ).pack(anchor="w", padx=14, pady=(0, 14))

    def _pagina_governanca(self):
        page = self.paginas["Governança Municipal"]
        self.titulo_pagina(page, "Governança Municipal", "Camada executiva para gabinete, coordenação e despacho")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(frame, text="Mapa de governança", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        texto = ScrolledText(frame, wrap="word", height=16, font=("Segoe UI", 10))
        texto.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        texto.insert(
            "1.0",
            "CIGM - Centro Integrado de Gestão Municipal\n\n"
            "Eixos centrais:\n"
            "1. Gabinete do prefeito com visão consolidada.\n"
            "2. Secretarias monitoradas em ambiente único.\n"
            "3. Leituras rápidas de riscos, gargalos e prioridades.\n"
            "4. Integração entre finanças, educação, saúde, obras e documentos.\n"
            "5. Consultoria interna apoiada por indicadores públicos.\n\n"
            "Proposta institucional:\n"
            "• reduzir dispersão de informação;\n"
            "• acelerar tomada de decisão;\n"
            "• consolidar transparência em linguagem executiva;\n"
            "• apoiar planejamento, despacho e priorização."
        )

    def _pagina_financeiro(self):
        page = self.paginas["Financeiro e Fiscal"]
        self.titulo_pagina(page, "Financeiro e Fiscal", "Leitura executiva da transparência fiscal e orçamentária")

        cards_frame = tk.Frame(page.inner, bg="#e5e7eb")
        cards_frame.pack(fill="x", padx=20, pady=5)

        cards = [
            ("Folha consolidada", "R$ 3.120.433,74", "Resumo público"),
            ("RREO", "6º bimestre/2025", "Publicado"),
            ("RGF", "29/01/2026", "Publicado"),
            ("Normativos", "Ativos", "Monitoramento"),
        ]

        for i, (t, v, s) in enumerate(cards):
            card = HoverCard(cards_frame, t, v, s, width=230, height=100)
            card.grid(row=0, column=i, padx=8, pady=8, sticky="nsew")
            cards_frame.grid_columnconfigure(i, weight=1)

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        q1 = self.bloco_branco(base)
        q1.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        q2 = self.bloco_branco(base)
        q2.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")

        base.grid_columnconfigure(0, weight=1)
        base.grid_columnconfigure(1, weight=1)

        tk.Label(q1, text="Referências públicas monitoradas", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(q1, ("Indicador", "Situação", "Leitura"), self.financeiro, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        tk.Label(q2, text="Análise fiscal executiva", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        area = ScrolledText(q2, wrap="word", height=14, font=("Segoe UI", 10))
        area.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        area.insert(
            "1.0",
            "Leituras sugeridas:\n\n"
            "• acompanhar a trajetória de gasto com pessoal em paralelo aos relatórios fiscais;\n"
            "• transformar publicação de RREO/RGF em resumo executivo para gabinete;\n"
            "• relacionar finanças com obras, saúde e educação para detectar pressão orçamentária;\n"
            "• usar atos normativos e despachos como gatilho para alertas automáticos."
        )

    def _pagina_educacao(self):
        page = self.paginas["Educação"]
        self.titulo_pagina(page, "Educação", "Camada municipal para rede escolar, indicadores e políticas públicas")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Painel de educação", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Eixo", "Situação", "Observação"), self.educacao, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_saude(self):
        page = self.paginas["Saúde"]
        self.titulo_pagina(page, "Saúde", "Monitoramento estratégico de pressão assistencial, filas e insumos")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Painel de saúde", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Indicador", "Nível", "Observação"), self.saude, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_obras(self):
        page = self.paginas["Obras e Infraestrutura"]
        self.titulo_pagina(page, "Obras e Infraestrutura", "Acompanhamento executivo de obras, manutenção e prioridades")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Painel de obras", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Área", "Projeto", "Situação", "Prioridade"), self.obras, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_transporte(self):
        page = self.paginas["Transporte e Frota"]
        self.titulo_pagina(page, "Transporte e Frota", "Visão gerencial de rotas, veículos, manutenção e logística")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Transporte e mobilidade administrativa", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))

        area = ScrolledText(frame, wrap="word", height=16, font=("Segoe UI", 10))
        area.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        area.insert(
            "1.0",
            "Estrutura prevista:\n\n"
            "• cadastro da frota municipal;\n"
            "• monitoramento de manutenção;\n"
            "• leitura de consumo;\n"
            "• rotas e apoio logístico;\n"
            "• ligação com educação, saúde e infraestrutura;\n"
            "• alertas para veículos críticos e paradas preventivas.\n\n"
            "Nesta versão, o módulo é institucional e demonstrativo."
        )

    def _pagina_documentos(self):
        page = self.paginas["Documentos e Atos"]
        self.titulo_pagina(page, "Documentos e Atos", "Central executiva para leis, decretos, editais e normativos")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Documentos monitorados", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Documento", "Tipo", "Data"), self.documentos, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_consultoria(self):
        page = self.paginas["Consultoria Integrada"]
        self.titulo_pagina(page, "Consultoria Integrada", "Camada de inteligência para leitura de gargalos e apoio ao prefeito")

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        q1 = self.bloco_branco(base)
        q1.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        q2 = self.bloco_branco(base)
        q2.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")
        base.grid_columnconfigure(0, weight=1)
        base.grid_columnconfigure(1, weight=1)

        tk.Label(q1, text="Insights executivos", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        lista = tk.Listbox(q1, font=("Segoe UI", 10), height=12, bd=0, highlightthickness=0)
        lista.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        for insight in self.ia_insights:
            lista.insert("end", "• " + insight)

        tk.Label(q2, text="Módulo de consultoria", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        area = ScrolledText(q2, wrap="word", height=16, font=("Segoe UI", 10))
        area.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        area.insert(
            "1.0",
            "Função estratégica:\n\n"
            "Este módulo foi pensado como camada de assessoria interna integrada.\n"
            "Ele não substitui secretários nem relatórios oficiais; ele organiza sinais, "
            "prioriza problemas e ajuda o prefeito a decidir mais rápido.\n\n"
            "Aplicações:\n"
            "• leitura de gargalos;\n"
            "• despacho orientado por prioridades;\n"
            "• integração entre áreas;\n"
            "• apoio a reuniões e planejamento;\n"
            "• conversão de transparência pública em linguagem executiva."
        )

    def _pagina_secretarias(self):
        page = self.paginas["Secretarias e Estrutura"]
        self.titulo_pagina(page, "Secretarias e Estrutura", "Mapa administrativo do ecossistema municipal")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Estrutura setorial", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Secretaria/Órgão", "Gestor", "Escopo"), self.secretarias, altura=12)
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
            bat_path = desktop / "ABRIR_CIGM_IBICUITINGA_V1.bat"

            conteudo = f'''@echo off
title CIGM Ibicuitinga V1
cd /d "{script_path.parent}"
"{python_exe}" "{script_path}"
'''
            bat_path.write_text(conteudo, encoding="utf-8")
            self._msg("Atalho criado", f"Atalho criado com sucesso na Área de Trabalho:\n\n{bat_path}")
        except Exception as e:
            self._msg("Erro", f"Não foi possível criar o atalho.\n\n{e}")


if __name__ == "__main__":
    app = CIGMIbicuitingaV1()
    app.mainloop()