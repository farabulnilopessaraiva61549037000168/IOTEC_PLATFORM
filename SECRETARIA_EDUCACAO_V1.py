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
        largura_desejada = min(max(event.width, 1000), 1220)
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


class SecretariaEducacaoApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("SME - Plataforma Central da Secretaria de Educação")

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
            "escolas": 18,
            "alunos": 8420,
            "professores": 416,
            "rotas": 27,
            "inclusao": 392,
            "matriculas_pendentes": 117,
            "docs_pendentes": 286,
            "unidades_integral": 7
        }

        self.escolas_demo = [
            ("Escola Enéas Ferreira Nobre", "1284", "34", "76", "Ativa"),
            ("Escola Maria das Dores", "742", "21", "31", "Ativa"),
            ("Escola José Martins", "615", "18", "22", "Ativa"),
            ("Escola Pedro Gondim", "508", "15", "17", "Atenção"),
            ("Escola Ana Nogueira", "460", "13", "19", "Ativa"),
        ]

        self.alertas_demo = [
            "117 matrículas pendentes de conferência na rede.",
            "286 documentos aguardando digitalização nas escolas.",
            "4 escolas com demandas de infraestrutura prioritária.",
            "2 rotas do transporte escolar em revisão.",
            "31 laudos de inclusão aguardando atualização."
        ]

        self.modulos_rede_demo = [
            ("Matrícula Digital", "Ativo", "v1.2", "Toda a rede"),
            ("Arquivo Escolar Digital", "Ativo", "v1.0", "Toda a rede"),
            ("Inclusão e Acessibilidade", "Ativo", "v1.1", "Toda a rede"),
            ("Modelos Oficiais", "Ativo", "v1.0", "Toda a rede"),
            ("Transporte Escolar", "Em expansão", "v0.9", "Rede parcial"),
        ]

        self.transportes_demo = [
            ("Rota Norte", "5 escolas", "142", "Ativa"),
            ("Rota Sul", "4 escolas", "118", "Ativa"),
            ("Rota Lagoa", "3 escolas", "76", "Revisão"),
            ("Rota Centro", "6 escolas", "201", "Ativa"),
        ]

        self.inclusao_demo = [
            ("TEA", "146", "Alto volume"),
            ("Deficiência física", "54", "Monitorado"),
            ("Deficiência auditiva", "23", "Monitorado"),
            ("TDAH/TOD", "97", "Atenção"),
            ("Deficiência visual", "18", "Monitorado"),
        ]

        self.documentos_demo = [
            ("Ofício padrão SME", "Direção Central"),
            ("Declaração padrão da rede", "Secretaria Escolar"),
            ("Memorando interno", "Administrativo"),
            ("Modelo de encaminhamento inclusivo", "Coordenação"),
            ("Modelo de relatório pedagógico", "Pedagógico"),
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
            text="SME - Painel Central",
            style="HeaderTitle.TLabel"
        ).grid(row=0, column=0, padx=(18, 8), pady=(12, 2), sticky="w")

        ttk.Label(
            self.header,
            text="Secretaria Municipal de Educação - Plataforma Central de Governança da Rede",
            style="HeaderSub.TLabel"
        ).grid(row=1, column=0, padx=(18, 8), pady=(0, 12), sticky="w")

        agora = datetime.now().strftime("%d/%m/%Y  %H:%M")
        ttk.Label(
            self.header,
            text=f"Usuário: Gestão Central   |   Perfil: Secretaria de Educação   |   {agora}",
            style="HeaderSub.TLabel"
        ).grid(row=0, column=1, rowspan=2, padx=18, sticky="e")

    def _montar_sidebar(self):
        tk.Label(
            self.sidebar,
            text="Nível Central da Rede",
            bg="#111827",
            fg="#f8fafc",
            font=("Segoe UI", 14, "bold"),
            anchor="w"
        ).pack(fill="x", padx=16, pady=(18, 2))

        tk.Label(
            self.sidebar,
            text="Secretaria de Educação",
            bg="#111827",
            fg="#94a3b8",
            font=("Segoe UI", 9),
            anchor="w"
        ).pack(fill="x", padx=16, pady=(0, 14))

        botoes = [
            "Dashboard Central",
            "Rede de Escolas",
            "Governança de Módulos",
            "Inclusão na Rede",
            "Transporte Escolar da Rede",
            "Documentos Padronizados",
            "Arquivo Digital da Rede",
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
            "Rede de Escolas",
            "Governança de Módulos",
            "Inclusão na Rede",
            "Transporte Escolar da Rede",
            "Documentos Padronizados",
            "Arquivo Digital da Rede",
            "Painel de Alterações Remotas",
            "Usuários e Hierarquia",
        ]

        self.paginas = {}
        for nome in nomes:
            frame = ScrollablePage(self.main)
            frame.grid(row=0, column=0, sticky="nsew")
            self.paginas[nome] = frame

        self._pagina_dashboard()
        self._pagina_rede_escolas()
        self._pagina_governanca_modulos()
        self._pagina_inclusao_rede()
        self._pagina_transporte_rede()
        self._pagina_documentos()
        self._pagina_arquivo_rede()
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
        self.titulo_pagina(page, "Dashboard Central da Secretaria", "Visão geral da rede municipal de ensino")

        cards_frame = tk.Frame(page.inner, bg="#e5e7eb")
        cards_frame.pack(fill="x", padx=20, pady=5)

        cards = [
            ("Escolas da Rede", self.indicadores["escolas"], "Unidades monitoradas"),
            ("Alunos da Rede", self.indicadores["alunos"], "Total consolidado"),
            ("Professores", self.indicadores["professores"], "Quadro geral"),
            ("Rotas", self.indicadores["rotas"], "Transporte escolar"),
            ("Inclusão", self.indicadores["inclusao"], "Alunos acompanhados"),
            ("Matrículas Pendentes", self.indicadores["matriculas_pendentes"], "Rede municipal"),
            ("Docs Pendentes", self.indicadores["docs_pendentes"], "Digitalização"),
            ("Integral", self.indicadores["unidades_integral"], "Escolas integrais"),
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

        tk.Label(q1, text="Governança da Rede", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        tk.Label(
            q1,
            text="• A secretaria controla a padronização dos módulos\n• Alterações centrais podem refletir em toda a rede\n• Painel único para acompanhamento por escola\n• Estrutura pronta para expansão futura",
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

        tk.Label(q3, text="Escola-Modelo de Referência", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        tk.Label(
            q3,
            text="A plataforma da Escola Enéas Ferreira Nobre passa a existir como unidade subordinada à Secretaria Municipal de Educação, servindo como escola-base do ecossistema da rede.",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500
        ).pack(anchor="w", padx=14, pady=(0, 14))

        tk.Label(q4, text="Próximo Nível de Expansão", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        tk.Label(
            q4,
            text="A mesma lógica pode ser replicada depois em outras secretarias, como Saúde, com hospital e PSFs subordinados ao painel central da secretaria correspondente.",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500
        ).pack(anchor="w", padx=14, pady=(0, 14))

    def _pagina_rede_escolas(self):
        page = self.paginas["Rede de Escolas"]
        self.titulo_pagina(page, "Rede de Escolas", "Monitoramento consolidado das unidades da rede municipal")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(frame, text="Escolas monitoradas", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Escola", "Alunos", "Turmas", "Inclusão", "Situação"), self.escolas_demo, altura=12)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_governanca_modulos(self):
        page = self.paginas["Governança de Módulos"]
        self.titulo_pagina(page, "Governança de Módulos", "Controle central dos módulos distribuídos na rede")

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        esquerda = self.bloco_branco(base)
        esquerda.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        direita = self.bloco_branco(base)
        direita.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")

        base.grid_columnconfigure(0, weight=3)
        base.grid_columnconfigure(1, weight=2)

        tk.Label(esquerda, text="Módulos da Rede", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(esquerda, ("Módulo", "Status", "Versão", "Abrangência"), self.modulos_rede_demo, altura=12)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        tk.Label(direita, text="Lógica de Atualização", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        texto = (
            "• O módulo é alterado na secretaria\n"
            "• A nova versão é publicada centralmente\n"
            "• As escolas recebem a alteração de forma padronizada\n"
            "• A secretaria mantém coerência da rede\n"
            "• Futuramente: versionamento e sincronização automática"
        )
        tk.Label(
            direita,
            text=texto,
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=320
        ).pack(anchor="w", padx=14, pady=(0, 14))

    def _pagina_inclusao_rede(self):
        page = self.paginas["Inclusão na Rede"]
        self.titulo_pagina(page, "Inclusão na Rede", "Visão centralizada dos atendimentos inclusivos da rede")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(frame, text="Mapa inclusivo consolidado", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Categoria", "Quantidade", "Situação"), self.inclusao_demo, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_transporte_rede(self):
        page = self.paginas["Transporte Escolar da Rede"]
        self.titulo_pagina(page, "Transporte Escolar da Rede", "Rotas e cobertura por escola da rede municipal")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(frame, text="Operação do transporte escolar", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Rota", "Escolas", "Alunos", "Situação"), self.transportes_demo, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_documentos(self):
        page = self.paginas["Documentos Padronizados"]
        self.titulo_pagina(page, "Documentos Padronizados", "Modelos oficiais centralizados para toda a rede")

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        lista = self.bloco_branco(base)
        lista.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        editor = self.bloco_branco(base)
        editor.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")

        base.grid_columnconfigure(0, weight=2)
        base.grid_columnconfigure(1, weight=3)

        tk.Label(lista, text="Modelos centralizados", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(lista, ("Documento", "Setor"), self.documentos_demo, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        tk.Label(editor, text="Texto de padronização", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        area = ScrolledText(editor, wrap="word", font=("Segoe UI", 10), height=14)
        area.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        area.insert(
            "1.0",
            "PADRONIZAÇÃO DA REDE MUNICIPAL\n\n"
            "Todos os documentos oficiais podem ser definidos no nível central da Secretaria de Educação, "
            "de modo que as escolas passem a utilizar a mesma estrutura institucional de ofícios, declarações, "
            "encaminhamentos e relatórios."
        )

    def _pagina_arquivo_rede(self):
        page = self.paginas["Arquivo Digital da Rede"]
        self.titulo_pagina(page, "Arquivo Digital da Rede", "Preservação documental das escolas em nível central")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(frame, text="Diretriz do arquivo da rede", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        texto = (
            "• Cada escola mantém seu acervo digital local\n"
            "• A secretaria acompanha o avanço da digitalização\n"
            "• Pastas de matriculados e arquivo morto podem ser monitorados centralmente\n"
            "• Futuramente, a secretaria poderá ver percentuais de digitalização por escola"
        )
        tk.Label(
            frame,
            text=texto,
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=900
        ).pack(anchor="w", padx=14, pady=(0, 14))

    def _pagina_alteracoes_remotas(self):
        page = self.paginas["Painel de Alterações Remotas"]
        self.titulo_pagina(page, "Painel de Alterações Remotas", "Modelo visual da futura propagação de mudanças para a rede")

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        quadro = self.bloco_branco(base)
        quadro.pack(fill="both", expand=True, padx=8, pady=8)

        tk.Label(quadro, text="Simulação de alteração central", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))

        area = ScrolledText(quadro, wrap="word", font=("Segoe UI", 10), height=16)
        area.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        area.insert(
            "1.0",
            "Exemplo de fluxo:\n\n"
            "1. A Secretaria de Educação altera o módulo de matrícula.\n"
            "2. A nova regra é publicada na versão central.\n"
            "3. As escolas subordinadas passam a usar automaticamente o novo campo ou nova regra.\n"
            "4. A rede permanece padronizada e governada pelo painel central.\n\n"
            "Nesta versão, isso ainda é visual e conceitual. "
            "Na fase operacional, isso poderá evoluir para sincronização real entre secretaria e unidades."
        )

        ttk.Button(
            quadro,
            text="Simular publicação de versão",
            command=lambda: self._msg("Publicação simulada", "Versão central publicada para a rede.\n\nNa fase futura, as escolas receberão essa alteração automaticamente.")
        ).pack(anchor="w", padx=14, pady=(0, 14))

    def _pagina_usuarios(self):
        page = self.paginas["Usuários e Hierarquia"]
        self.titulo_pagina(page, "Usuários e Hierarquia", "Níveis de controle entre secretaria e escolas")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(frame, text="Perfis de hierarquia", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        dados = [
            ("Secretária de Educação", "Controle central", "Rede completa"),
            ("Equipe técnica da secretaria", "Gestão de módulos", "Rede completa"),
            ("Diretor escolar", "Gestão local", "Unidade própria"),
            ("Secretaria escolar", "Operação local", "Unidade própria"),
            ("Coordenação escolar", "Pedagógico local", "Unidade própria"),
        ]
        tree = self.criar_tree(frame, ("Perfil", "Poder", "Abrangência"), dados, altura=10)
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
            bat_path = desktop / "ABRIR_SECRETARIA_EDUCACAO_V1.bat"

            conteudo = f'''@echo off
title Secretaria de Educacao V1
cd /d "{script_path.parent}"
"{python_exe}" "{script_path}"
'''
            bat_path.write_text(conteudo, encoding="utf-8")
            self._msg("Atalho criado", f"Atalho criado com sucesso na Área de Trabalho:\n\n{bat_path}")
        except Exception as e:
            self._msg("Erro", f"Não foi possível criar o atalho.\n\n{e}")


if __name__ == "__main__":
    app = SecretariaEducacaoApp()
    app.mainloop()