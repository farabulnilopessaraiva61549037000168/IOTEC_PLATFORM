import sys
import traceback
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText


# ============================================================
# DADOS DEMONSTRATIVOS DO ECOSSISTEMA
# ============================================================

class EcossistemaDemo:
    def __init__(self):
        self.modulos = [
            {
                "nome": "Governança Pública",
                "categoria": "Gestão Pública",
                "descricao": "Centro de comando para gabinete, controladoria, jurídico, arrecadação e eixo fiscal.",
                "especialistas": [
                    "Governança Municipal",
                    "Fiscal Municipal",
                    "Licitação Pública",
                    "Controladoria Preventiva",
                    "Risco Jurídico-Financeiro",
                    "Arrecadação e Conciliação"
                ]
            },
            {
                "nome": "Enterprise Core",
                "categoria": "Enterprise",
                "descricao": "Camada polimórfica para empresas, operações, governança corporativa e hubs de negócio.",
                "especialistas": [
                    "Arquitetura Empresarial",
                    "Planejamento Estratégico",
                    "Compliance Corporativo",
                    "Operações e Escala",
                    "Indicadores Executivos"
                ]
            },
            {
                "nome": "Engenharia e Obras",
                "categoria": "Engenharia",
                "descricao": "Módulo de projetos, obras, cronogramas, orçamento, segurança e leitura técnica.",
                "especialistas": [
                    "Planejamento de Obras",
                    "Engenharia Estrutural",
                    "Leitura Orçamentária",
                    "Fiscalização Técnica",
                    "Risco Operacional"
                ]
            },
            {
                "nome": "Arquitetura e Urbanismo",
                "categoria": "Arquitetura",
                "descricao": "Projetos arquitetônicos, urbanismo, leitura espacial, licenciamento e visão projetual.",
                "especialistas": [
                    "Arquitetura Projetual",
                    "Urbanismo Aplicado",
                    "Leitura Territorial",
                    "Licenciamento Técnico"
                ]
            },
            {
                "nome": "Agroindústria",
                "categoria": "Agro",
                "descricao": "Módulo voltado à cadeia produtiva, logística, processamento e gestão setorial.",
                "especialistas": [
                    "Produção Agroindustrial",
                    "Cadeia Produtiva",
                    "Logística de Escoamento",
                    "Risco de Produção"
                ]
            },
            {
                "nome": "Bioindústria e Laboratório",
                "categoria": "Bioindustrial",
                "descricao": "Módulo de leitura bioindustrial, processo técnico, controle e conformidade.",
                "especialistas": [
                    "Bioquímica Aplicada",
                    "Processo Laboratorial",
                    "Conformidade Técnica",
                    "Segurança de Processo"
                ]
            },
            {
                "nome": "Hub Multissetorial",
                "categoria": "Hub",
                "descricao": "Integra módulos, clientes, leads, setores e trilhas de especialização.",
                "especialistas": [
                    "Integração de Módulos",
                    "Leitura de Cliente",
                    "Orquestração Multissetorial",
                    "Expansão de Núcleo"
                ]
            }
        ]

        self.conexoes = [
            ("Governança Municipal", "Fiscal Municipal"),
            ("Governança Municipal", "Controladoria Preventiva"),
            ("Fiscal Municipal", "Arrecadação e Conciliação"),
            ("Licitação Pública", "Risco Jurídico-Financeiro"),
            ("Arquitetura Empresarial", "Planejamento Estratégico"),
            ("Planejamento de Obras", "Leitura Orçamentária"),
            ("Urbanismo Aplicado", "Leitura Territorial"),
            ("Integração de Módulos", "Orquestração Multissetorial"),
            ("Leitura de Cliente", "Arquitetura Empresarial"),
            ("Conformidade Técnica", "Compliance Corporativo")
        ]

        self.alertas = [
            ("Governança Pública", "Dependência elevada de repasses", "ALTO"),
            ("Governança Pública", "Passivo sensível requer observação", "ALTO"),
            ("Enterprise Core", "Necessidade de padronização técnica", "MÉDIO"),
            ("Engenharia e Obras", "Orçamento e cronograma exigem sincronia", "MÉDIO"),
            ("Hub Multissetorial", "Expansão de especialistas em andamento", "BAIXO"),
        ]

        self.resumo_concierge = (
            "LEITURA EXECUTIVA DO MOTOR G\n\n"
            "1. O ecossistema opera como sistema polimórfico e não como plataforma fixa.\n"
            "2. Cada módulo representa uma dependência funcional capaz de hospedar especialistas.\n"
            "3. Os especialistas não precisam nascer previamente amarrados; o sistema deve permitir especialização emergente.\n"
            "4. A comunicação entre especialistas é um eixo estrutural e não um recurso secundário.\n"
            "5. O núcleo deve coordenar, observar, registrar e permitir crescimento contínuo.\n\n"
            "RESULTADO ESPERADO\n"
            "• ecossistema expansível\n"
            "• linguagem técnica por domínio\n"
            "• leitura profissional por setor\n"
            "• centro de comando de escala internacional"
        )

    def total_modulos(self):
        return len(self.modulos)

    def total_especialistas(self):
        return sum(len(m["especialistas"]) for m in self.modulos)

    def categorias(self):
        return len({m["categoria"] for m in self.modulos})

    def total_conexoes(self):
        return len(self.conexoes)


# ============================================================
# COMPONENTES VISUAIS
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
        largura = min(max(event.width, 1160), 1480)
        self.canvas.itemconfigure(self.inner_id, width=largura)

    def _on_mousewheel(self, event):
        try:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except Exception:
            pass


class KpiCard(tk.Frame):
    def __init__(self, parent, titulo, valor, subtitulo="", accent="#fbbf24", width=250, height=116):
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
        top.pack(fill="x", padx=12, pady=(10, 4))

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
# APLICAÇÃO
# ============================================================

class IOTECMotorGFullscreen(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("IOTEC | MOTOR G ESPECIALISTAS FULLSCREEN")
        self.configure(bg="#020617")

        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        ww = int(sw * 0.92)
        wh = int(sh * 0.92)
        px = (sw - ww) // 2
        py = (sh - wh) // 2

        self.geometry(f"{ww}x{wh}+{px}+{py}")
        self.minsize(1380, 860)
        self.fullscreen = False
        self.label_hora = None

        self.eco = EcossistemaDemo()

        self._layout_principal()
        self._criar_paginas()
        self.mostrar_pagina("WAR ROOM")
        self.atualizar_relogio()

        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", self.sair_fullscreen)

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

        self.sidebar = tk.Frame(self, bg="#0f172a", width=300)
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
            text="IOTEC | MOTOR G ESPECIALISTAS",
            bg="#020617",
            fg="#f8fafc",
            font=("Segoe UI", 16, "bold"),
            anchor="w"
        ).pack(anchor="w")

        tk.Label(
            left,
            text="Ecossistema polimórfico | especialistas emergentes | interface fullscreen premium",
            bg="#020617",
            fg="#94a3b8",
            font=("Segoe UI", 9),
            anchor="w"
        ).pack(anchor="w", pady=(2, 0))

        right = tk.Frame(self.header, bg="#020617")
        right.grid(row=0, column=1, sticky="e", padx=18, pady=10)

        tk.Label(
            right,
            text="Ambiente internacional | minimalista | profissional",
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
        self._pill(self.status, "FULLSCREEN READY", "#22c55e")
        self._pill(self.status, "MOTOR G ONLINE", "#fbbf24")
        self._pill(self.status, "ESPECIALIZAÇÃO DINÂMICA", "#38bdf8")
        self._pill(self.status, "COMUNICAÇÃO INTERESPECIALISTA", "#c4b5fd")
        self._pill(self.status, "NÚCLEO POLIMÓRFICO", "#fb7185")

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
            text="NÚCLEO DE COMANDO",
            bg="#0f172a",
            fg="#f8fafc",
            font=("Segoe UI", 13, "bold"),
            anchor="w"
        ).pack(fill="x", padx=15, pady=(18, 4))

        tk.Label(
            self.sidebar,
            text="Motor visual dos módulos e especialistas",
            bg="#0f172a",
            fg="#94a3b8",
            font=("Segoe UI", 8),
            anchor="w"
        ).pack(fill="x", padx=15, pady=(0, 14))

        for nome in [
            "WAR ROOM",
            "MÓDULOS",
            "ESPECIALISTAS",
            "CONEXÕES",
            "CONCIERGE",
            "IMPLANTAÇÃO VISUAL",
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
            "WAR ROOM",
            "MÓDULOS",
            "ESPECIALISTAS",
            "CONEXÕES",
            "CONCIERGE",
            "IMPLANTAÇÃO VISUAL",
        ]

        self.paginas = {}
        for nome in nomes:
            frame = ScrollablePage(self.main, bg="#08111f")
            frame.grid(row=0, column=0, sticky="nsew")
            self.paginas[nome] = frame

        self._pagina_war_room()
        self._pagina_modulos()
        self._pagina_especialistas()
        self._pagina_conexoes()
        self._pagina_concierge()
        self._pagina_implantacao()

    def mostrar_pagina(self, nome):
        self.paginas[nome].tkraise()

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
            tree.column(col, width=240, anchor="w")
        for item in dados:
            tree.insert("", "end", values=item)
        return tree

    # --------------------------------------------------------
    # CONTEÚDO
    # --------------------------------------------------------
    def _pagina_war_room(self):
        page = self.paginas["WAR ROOM"]
        self._titulo_pagina(
            page,
            "WAR ROOM",
            "Centro de comando do Motor G com visão ampla do ecossistema, leitura premium e arquitetura pronta para centenas de especialistas."
        )

        cards = tk.Frame(page.inner, bg="#08111f")
        cards.pack(fill="x", padx=16, pady=6)

        kpis = [
            ("MÓDULOS ATIVOS", self.eco.total_modulos(), "Dependências registradas no ecossistema", "#22c55e"),
            ("ESPECIALISTAS BASE", self.eco.total_especialistas(), "Especialistas já hospedados por módulo", "#fbbf24"),
            ("CATEGORIAS", self.eco.categorias(), "Domínios técnicos distintos", "#38bdf8"),
            ("CONEXÕES", self.eco.total_conexoes(), "Trocas entre especialistas e áreas", "#c4b5fd"),
            ("ESCALA PROJETADA", "CENTENAS", "Capacidade visual para crescimento massivo", "#fb7185"),
            ("MODO", "FULLSCREEN", "Todo o perímetro da tela em operação", "#14b8a6"),
            ("ESTILO", "INTERNACIONAL", "Minimalista, profissional e limpo", "#f59e0b"),
            ("ESTADO", "PRONTO", "Base visual preparada para expansão", "#a78bfa"),
        ]

        for i, (t, v, s, c) in enumerate(kpis):
            row = i // 4
            col = i % 4
            card = KpiCard(cards, t, v, s, c, width=250, height=116)
            card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
            cards.grid_columnconfigure(col, weight=1)

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha,
            "LEITURA DO NÚCLEO",
            "Síntese conceitual do Motor G e do comportamento esperado do ecossistema.",
            height=300
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ReadOnlyText(left.body, self.eco.resumo_concierge, height=15).pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "ALERTAS ESTRUTURAIS",
            "Ocorrências de atenção dentro do modelo demonstrativo.",
            height=300
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        tree = self._tree_dark(right.body, ("MÓDULO", "OCORRÊNCIA", "NÍVEL"), self.eco.alertas, altura=8)
        tree.pack(fill="both", expand=True)

    def _pagina_modulos(self):
        page = self.paginas["MÓDULOS"]
        self._titulo_pagina(
            page,
            "MÓDULOS",
            "Os módulos são dependências internas do ecossistema. Cada dependência pode hospedar especialistas próprios e evoluir de forma autônoma."
        )

        dados = []
        for m in self.eco.modulos:
            dados.append((m["nome"], m["categoria"], len(m["especialistas"]), m["descricao"]))

        box = PanelBox(
            page.inner,
            "ARQUITETURA DE MÓDULOS",
            "Estrutura demonstrativa das dependências que compõem o sistema polimórfico.",
            height=420
        )
        box.pack(fill="both", expand=True, padx=16, pady=6)
        tree = self._tree_dark(box.body, ("MÓDULO", "CATEGORIA", "ESPECIALISTAS", "DESCRIÇÃO"), dados, altura=11)
        tree.pack(fill="both", expand=True)

    def _pagina_especialistas(self):
        page = self.paginas["ESPECIALISTAS"]
        self._titulo_pagina(
            page,
            "ESPECIALISTAS",
            "Cada módulo hospeda seus especialistas. A estrutura não é fixa e pode crescer conforme a necessidade do sistema interno."
        )

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha,
            "MAPA DE ESPECIALISTAS",
            "Visão agregada dos especialistas que habitam cada dependência.",
            height=430
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))

        texto = []
        for m in self.eco.modulos:
            texto.append(f"{m['nome']}  |  {m['categoria']}")
            for esp in m["especialistas"]:
                texto.append(f"   • {esp}")
            texto.append("")

        ReadOnlyText(left.body, "\n".join(texto), height=22).pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "PRINCÍPIO DE ESPECIALIZAÇÃO",
            "Base conceitual para criação de especialistas emergentes.",
            height=430
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        ReadOnlyText(
            right.body,
            "O sistema não deve nascer preso a uma lista pequena de especialistas.\n\n"
            "Regra estrutural:\n"
            "• se o módulo existe, o especialista pode existir;\n"
            "• se o módulo cresce, o especialista evolui;\n"
            "• se o módulo interage, os especialistas se comunicam.\n\n"
            "Isso permite expansão real para dezenas, centenas e futuramente milhares de entidades técnicas internas.",
            height=22
        ).pack(fill="both", expand=True)

    def _pagina_conexoes(self):
        page = self.paginas["CONEXÕES"]
        self._titulo_pagina(
            page,
            "CONEXÕES",
            "Os especialistas devem poder trocar apoio técnico entre si, formando uma rede de inteligência interna."
        )

        box = PanelBox(
            page.inner,
            "REDE INTERESPECIALISTA",
            "Conexões demonstrativas entre especialistas de módulos distintos e do mesmo domínio.",
            height=430
        )
        box.pack(fill="both", expand=True, padx=16, pady=6)
        tree = self._tree_dark(box.body, ("ORIGEM", "DESTINO"), self.eco.conexoes, altura=12)
        tree.pack(fill="both", expand=True)

    def _pagina_concierge(self):
        page = self.paginas["CONCIERGE"]
        self._titulo_pagina(
            page,
            "CONCIERGE",
            "Camada de leitura automática, observação contínua e síntese profissional do ecossistema."
        )

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha,
            "MOTOR CONCIERGE",
            "Responsável por observar, sintetizar, coordenar e orientar o sistema.",
            height=320
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ReadOnlyText(
            left.body,
            "O concierge visualiza o sistema como totalidade.\n\n"
            "Ele deve:\n"
            "• acompanhar o crescimento dos módulos;\n"
            "• registrar a emergência de especialistas;\n"
            "• detectar áreas sensíveis;\n"
            "• sintetizar cenários;\n"
            "• entregar leitura profissional ao operador do sistema.",
            height=16
        ).pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "RESULTADO ESPERADO",
            "A interface precisa transmitir porte, organização e leitura de alto nível.",
            height=320
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        ReadOnlyText(
            right.body,
            "A plataforma deve parecer uma solução cara e internacional.\n\n"
            "Ela não pode parecer improvisada.\n\n"
            "Ela deve comunicar:\n"
            "• robustez;\n"
            "• escala;\n"
            "• clareza;\n"
            "• inteligência interna;\n"
            "• capacidade de expansão multissetorial.",
            height=16
        ).pack(fill="both", expand=True)

    def _pagina_implantacao(self):
        page = self.paginas["IMPLANTAÇÃO VISUAL"]
        self._titulo_pagina(
            page,
            "IMPLANTAÇÃO VISUAL",
            "Estrutura premium preparada para crescer sem entupir a leitura nem cortar textos essenciais na tela."
        )

        box = PanelBox(
            page.inner,
            "PRINCÍPIOS DE IMPLANTAÇÃO",
            "Base visual do ecossistema em tela cheia, moderna e organizada.",
            height=400
        )
        box.pack(fill="both", expand=True, padx=16, pady=6)
        ReadOnlyText(
            box.body,
            "REGRAS VISUAIS JÁ INCORPORADAS\n\n"
            "• tela fullscreen com controle por F11\n"
            "• barra de rolagem lateral\n"
            "• textos com wrap e áreas roláveis\n"
            "• atalho na área de trabalho\n"
            "• largura interna controlada\n"
            "• quadrantes organizados\n"
            "• leitura sem cortes essenciais\n"
            "• estética sóbria, premium e minimalista\n\n"
            "Esta interface foi pensada como base do centro de comando do Motor G Especialistas.",
            height=18
        ).pack(fill="both", expand=True)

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
            bat_path = desktop / "ABRIR_IOTEC_MOTOR_G_FULLSCREEN.bat"

            conteudo = (
                "@echo off\n"
                "title IOTEC MOTOR G FULLSCREEN\n"
                f'cd /d "{script_path.parent}"\n'
                f'"{python_exe}" "{script_path}"\n'
                "pause\n"
            )
            bat_path.write_text(conteudo, encoding="utf-8")
            messagebox.showinfo("Atalho criado", f"Atalho criado com sucesso na Área de Trabalho:\n\n{bat_path}")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível criar o atalho.\n\n{e}")


def main():
    app = IOTECMotorGFullscreen()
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