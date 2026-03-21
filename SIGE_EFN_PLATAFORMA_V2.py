import sys
import textwrap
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
        largura_desejada = min(max(event.width, 980), 1180)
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


class SIGEEFNV3(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("SIGE-EFN - Plataforma Escolar V3")

        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        janela_w = int(screen_w * 0.88)
        janela_h = int(screen_h * 0.88)
        pos_x = (screen_w - janela_w) // 2
        pos_y = (screen_h - janela_h) // 2

        self.geometry(f"{janela_w}x{janela_h}+{pos_x}+{pos_y}")
        self.minsize(1100, 700)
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
        self.mostrar_pagina("Dashboard")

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
            "alunos": 1284,
            "turmas": 34,
            "professores": 52,
            "matriculas_pendentes": 19,
            "inclusao": 76,
            "documentos_pendentes": 31,
            "veiculos": 8,
            "rotas": 11
        }

        self.alunos_demo = [
            ("2026-001", "Maria Eduarda Lima", "7º Ano A", "Manhã", "Ativa"),
            ("2026-002", "João Pedro Nobre", "8º Ano B", "Integral", "Ativa"),
            ("2026-003", "Ana Vitória Sousa", "6º Ano C", "Tarde", "Pendente"),
            ("2026-004", "Lucas Ferreira", "9º Ano A", "Manhã", "Ativa"),
            ("2026-005", "Emanuely Rocha", "5º Ano B", "Tarde", "Ativa"),
        ]

        self.inclusao_demo = [
            ("Maria Eduarda Lima", "TEA", "Acompanhamento pedagógico", "Coordenação"),
            ("João Pedro Nobre", "Cadeirante", "Acessibilidade física", "Direção"),
            ("Ana Vitória Sousa", "TDAH/TOD", "Observação de rotina", "Coordenação"),
            ("Lucas Ferreira", "Deficiência auditiva", "Suporte comunicacional", "Secretaria"),
        ]

        self.transporte_demo = [
            ("Rota Norte 01", "Carlos Mendes", "Ônibus 01", "38 alunos", "Ativa"),
            ("Rota Sul 02", "Francisco Lima", "Micro-ônibus 02", "24 alunos", "Ativa"),
            ("Rota Lagoa 03", "Marcos Silva", "Van 01", "15 alunos", "Revisão"),
        ]

        self.modelos_demo = [
            ("Ofício padrão", "Direção"),
            ("Declaração de matrícula", "Secretaria"),
            ("Declaração de frequência", "Secretaria"),
            ("Memorando interno", "Administrativo"),
            ("Ata de reunião", "Coordenação"),
            ("Encaminhamento pedagógico", "Pedagógico"),
            ("Solicitação de material", "Administrativo"),
            ("Termo de recebimento", "Administrativo"),
        ]

        self.acervo_ativo_demo = [
            ("AT-001", "Maria Eduarda Lima", "Ficha + documentos", "PDF", "Digitalizado"),
            ("AT-002", "João Pedro Nobre", "Matrícula atual", "PDF", "Digitalizado"),
            ("AT-003", "Ana Vitória Sousa", "Pendência documental", "PDF", "Revisão"),
            ("AT-004", "Lucas Ferreira", "Histórico + ficha", "PDF", "Digitalizado"),
        ]

        self.arquivo_morto_demo = [
            ("AM-2018-014", "Aluno transferido", "2018", "PDF", "Digitalizado"),
            ("AM-2019-022", "Ex-aluno concluinte", "2019", "PDF", "Digitalizado"),
            ("AM-2020-031", "Pasta histórica", "2020", "PDF", "Revisão"),
            ("AM-2016-007", "Ficha individual antiga", "2016", "PDF", "Digitalizado"),
        ]

        self.alertas_demo = [
            "19 matrículas aguardando conferência documental.",
            "3 alunos da inclusão com acompanhamento pendente de atualização.",
            "2 veículos do transporte escolar com manutenção próxima.",
            "31 documentos da secretaria aguardando digitalização.",
            "Estoque de arroz e gás em nível de atenção.",
        ]

    def _layout_principal(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header = ttk.Frame(self, style="Header.TFrame")
        self.header.grid(row=0, column=0, columnspan=2, sticky="nsew")
        self.header.grid_columnconfigure(1, weight=1)

        self.sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=285)
        self.sidebar.grid(row=1, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.main = ttk.Frame(self, style="Main.TFrame")
        self.main.grid(row=1, column=1, sticky="nsew")
        self.main.grid_rowconfigure(0, weight=1)
        self.main.grid_columnconfigure(0, weight=1)

        self._montar_header()
        self._montar_sidebar()

    def _montar_header(self):
        ttk.Label(self.header, text="SIGE-EFN", style="HeaderTitle.TLabel").grid(row=0, column=0, padx=(18, 8), pady=(12, 2), sticky="w")

        ttk.Label(
            self.header,
            text="Sistema Integrado de Gestão Escolar - Escola de Ensino Fundamental I e Integral Fundamental II Enéas Ferreira Nobre",
            style="HeaderSub.TLabel"
        ).grid(row=1, column=0, padx=(18, 8), pady=(0, 12), sticky="w")

        agora = datetime.now().strftime("%d/%m/%Y  %H:%M")
        ttk.Label(
            self.header,
            text=f"Usuário: Diretora Geral   |   Perfil: Administração Superior   |   {agora}",
            style="HeaderSub.TLabel"
        ).grid(row=0, column=1, rowspan=2, padx=18, sticky="e")

    def _montar_sidebar(self):
        tk.Label(self.sidebar, text="Painel Institucional", bg="#111827", fg="#f8fafc", font=("Segoe UI", 14, "bold"), anchor="w").pack(fill="x", padx=16, pady=(18, 2))
        tk.Label(self.sidebar, text="Versão 3 ajustada", bg="#111827", fg="#94a3b8", font=("Segoe UI", 9), anchor="w").pack(fill="x", padx=16, pady=(0, 14))

        botoes = [
            "Dashboard",
            "Matrícula Digital",
            "Prontuário do Aluno",
            "Secretaria Escolar",
            "Inclusão e Acessibilidade",
            "Coordenação Pedagógica",
            "Transporte Escolar",
            "Financeiro",
            "Merenda e Estoque",
            "Infraestrutura e Manutenção",
            "Modelos Oficiais",
            "Arquivo Escolar Digital",
            "Usuários e Permissões",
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

        tk.Label(
            self.sidebar,
            text="Esc: sair da tela cheia\nF11: alternar tela cheia",
            justify="left",
            fg="#94a3b8",
            bg="#111827",
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=16, pady=(12, 0))

    def _criar_paginas(self):
        nomes = [
            "Dashboard",
            "Matrícula Digital",
            "Prontuário do Aluno",
            "Secretaria Escolar",
            "Inclusão e Acessibilidade",
            "Coordenação Pedagógica",
            "Transporte Escolar",
            "Financeiro",
            "Merenda e Estoque",
            "Infraestrutura e Manutenção",
            "Modelos Oficiais",
            "Arquivo Escolar Digital",
            "Usuários e Permissões",
        ]

        self.paginas = {}
        for nome in nomes:
            frame = ScrollablePage(self.main)
            frame.grid(row=0, column=0, sticky="nsew")
            self.paginas[nome] = frame

        self._pagina_dashboard()
        self._pagina_matricula()
        self._pagina_prontuario()
        self._pagina_secretaria()
        self._pagina_inclusao()
        self._pagina_coordenacao()
        self._pagina_transporte()
        self._pagina_financeiro()
        self._pagina_merenda()
        self._pagina_infraestrutura()
        self._pagina_modelos()
        self._pagina_arquivo()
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
            tree.column(col, width=135, anchor="w")
        for item in dados:
            tree.insert("", "end", values=item)
        return tree

    def _pagina_dashboard(self):
        page = self.paginas["Dashboard"]
        self.titulo_pagina(page, "Dashboard Executivo", "Painel institucional da Escola Enéas Ferreira Nobre")

        cards_frame = tk.Frame(page.inner, bg="#e5e7eb")
        cards_frame.pack(fill="x", padx=20, pady=5)

        cards = [
            ("Alunos Matriculados", self.indicadores["alunos"], "Total da escola"),
            ("Turmas Ativas", self.indicadores["turmas"], "Fundamental I e II"),
            ("Professores", self.indicadores["professores"], "Quadro atual"),
            ("Matrículas Pendentes", self.indicadores["matriculas_pendentes"], "Aguardando conferência"),
            ("Inclusão", self.indicadores["inclusao"], "Acompanhamento"),
            ("Docs Pendentes", self.indicadores["documentos_pendentes"], "Secretaria e arquivo"),
            ("Veículos", self.indicadores["veiculos"], "Transporte escolar"),
            ("Rotas", self.indicadores["rotas"], "Rotas cadastradas"),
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

        tk.Label(q1, text="Painel Pedagógico", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        tk.Label(
            q1,
            text="• Frequência média geral: 92,4%\n• 4 turmas em atenção por rendimento\n• 3 acompanhamentos pedagógicos urgentes\n• 76 alunos vinculados ao eixo de inclusão\n• 12 registros pedagógicos nesta semana",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500
        ).pack(anchor="w", padx=14, pady=(0, 14))

        tk.Label(q2, text="Painel Administrativo", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        tk.Label(
            q2,
            text="• 31 documentos aguardando digitalização\n• 5 ofícios em preparação\n• 2 solicitações de manutenção prioritária\n• 8 modelos oficiais em biblioteca\n• Transporte escolar operando em 11 rotas",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500
        ).pack(anchor="w", padx=14, pady=(0, 14))

        tk.Label(q3, text="Alertas da Semana", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        lista = tk.Listbox(q3, font=("Segoe UI", 10), height=8, bd=0, highlightthickness=0)
        lista.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        for alerta in self.alertas_demo:
            lista.insert("end", "• " + alerta)

        tk.Label(q4, text="Visão Estratégica", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        texto = (
            "A plataforma integra matrícula digital, prontuário do aluno, secretaria escolar, inclusão, transporte, "
            "financeiro, merenda, manutenção, modelos oficiais e arquivo escolar digital. Nesta fase ela é demonstrativa, "
            "sem banco real e sem integração física com scanner."
        )
        tk.Label(
            q4,
            text=texto,
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500
        ).pack(anchor="w", padx=14, pady=(0, 14))

    def _pagina_matricula(self):
        page = self.paginas["Matrícula Digital"]
        self.titulo_pagina(page, "Matrícula Digital", "Cadastro, foto, documentação e protocolo")

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        esquerda = self.bloco_branco(base)
        esquerda.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        direita = self.bloco_branco(base)
        direita.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")

        base.grid_columnconfigure(0, weight=3)
        base.grid_columnconfigure(1, weight=2)

        tk.Label(esquerda, text="Ficha de Matrícula", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, columnspan=4, padx=14, pady=(12, 10), sticky="w")

        campos = [
            "Nome completo", "Data de nascimento", "Filiação",
            "Endereço", "Telefone", "Responsável legal",
            "CPF do responsável", "Turma", "Turno", "Ano letivo"
        ]
        self.entries_matricula = {}

        for i, campo in enumerate(campos):
            r = 1 + i // 2
            c = (i % 2) * 2
            tk.Label(esquerda, text=campo, bg="#ffffff", fg="#334155", font=("Segoe UI", 10, "bold")).grid(row=r, column=c, sticky="w", padx=14, pady=6)
            ent = ttk.Entry(esquerda, width=28)
            ent.grid(row=r, column=c + 1, sticky="ew", padx=(0, 14), pady=6)
            self.entries_matricula[campo] = ent

        tk.Label(esquerda, text="Observações", bg="#ffffff", fg="#334155", font=("Segoe UI", 10, "bold")).grid(row=7, column=0, sticky="nw", padx=14, pady=6)
        self.obs_matricula = ScrolledText(esquerda, height=6, width=58, font=("Segoe UI", 10))
        self.obs_matricula.grid(row=7, column=1, columnspan=3, padx=(0, 14), pady=6, sticky="nsew")

        barra = tk.Frame(esquerda, bg="#ffffff")
        barra.grid(row=8, column=0, columnspan=4, sticky="ew", padx=14, pady=(8, 14))

        ttk.Button(barra, text="Nova matrícula", command=self._limpar_matricula).pack(side="left", padx=4)
        ttk.Button(barra, text="Salvar demonstração", command=self._salvar_demo_matricula).pack(side="left", padx=4)
        ttk.Button(barra, text="Capturar foto", command=lambda: self._msg("Foto", "Na versão real, este botão abrirá câmera ou upload.")).pack(side="left", padx=4)
        ttk.Button(barra, text="Anexar documentos", command=lambda: self._msg("Documentos", "Na versão real, este botão anexará PDFs e imagens.")).pack(side="left", padx=4)

        tk.Label(direita, text="Painel de Protocolo", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tk.Label(
            direita,
            text="• Status da matrícula: Em preparação\n• Foto do aluno: pendente\n• Documentos anexados: 0\n• Protocolo previsto: SIGE-EFN/2026/0001\n• Conferência documental: aguardando",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=320
        ).pack(anchor="w", padx=14, pady=(0, 16))

        foto = tk.Canvas(direita, width=210, height=240, bg="#e2e8f0", highlightthickness=1, highlightbackground="#cbd5e1")
        foto.pack(padx=14, pady=(0, 16))
        foto.create_text(105, 120, text="ÁREA DA FOTO\nDO ALUNO", font=("Segoe UI", 15, "bold"), fill="#475569", justify="center")

        docs = ttk.LabelFrame(direita, text="Documentos esperados")
        docs.pack(fill="x", padx=14, pady=(0, 14))
        for item in [
            "Certidão de nascimento",
            "RG/CPF",
            "Comprovante de residência",
            "Cartão do SUS",
            "Histórico escolar",
            "Laudos, quando houver",
        ]:
            ttk.Checkbutton(docs, text=item).pack(anchor="w", padx=10, pady=2)

    def _pagina_prontuario(self):
        page = self.paginas["Prontuário do Aluno"]
        self.titulo_pagina(page, "Prontuário do Aluno", "Dados individuais, situação, documentos e histórico")

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        perfil = self.bloco_branco(base)
        perfil.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        dados = self.bloco_branco(base)
        dados.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")

        base.grid_columnconfigure(0, weight=2)
        base.grid_columnconfigure(1, weight=3)

        tk.Label(perfil, text="Perfil do Estudante", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        canvas = tk.Canvas(perfil, width=170, height=210, bg="#e2e8f0", highlightthickness=1, highlightbackground="#cbd5e1")
        canvas.pack(padx=14, pady=8)
        canvas.create_text(85, 105, text="FOTO", font=("Segoe UI", 18, "bold"), fill="#475569")

        detalhes = (
            "Nome: Maria Eduarda Lima\n"
            "Matrícula: 2026-001\n"
            "Turma: 7º Ano A\n"
            "Turno: Manhã\n"
            "Situação: Ativa\n"
            "Responsável: Carla Lima\n"
            "Contato: (88) 99999-0000"
        )
        tk.Label(perfil, text=detalhes, bg="#ffffff", fg="#334155", font=("Segoe UI", 10), justify="left", wraplength=260).pack(anchor="w", padx=14, pady=(8, 14))

        notebook = ttk.Notebook(dados)
        notebook.pack(fill="both", expand=True, padx=12, pady=12)

        abas = {
            "Dados gerais": "Nascimento: 10/02/2013\nEndereço: Rua Exemplo, 120\nFiliação: Carla Lima e José Lima\nNecessidades específicas: TEA\nObservações cadastrais: acompanhamento pedagógico.",
            "Documentos": "• Certidão anexada\n• RG anexado\n• Comprovante de residência anexado\n• Histórico escolar anexado\n• Laudo em atualização",
            "Histórico": "• Matrícula efetuada em 2024\n• Atualização cadastral em 2025\n• Participação em projeto de leitura\n• Encaminhamento pedagógico em 2026",
            "Inclusão": "• Tipo: TEA\n• Nível de apoio: moderado\n• Estratégias: rotina visual, mediação pedagógica, orientação à equipe\n• Última revisão: fevereiro/2026",
        }

        for nome, texto in abas.items():
            aba = ttk.Frame(notebook)
            notebook.add(aba, text=nome)
            txt = ScrolledText(aba, wrap="word", font=("Segoe UI", 10))
            txt.pack(fill="both", expand=True, padx=8, pady=8)
            txt.insert("1.0", texto)

    def _pagina_secretaria(self):
        page = self.paginas["Secretaria Escolar"]
        self.titulo_pagina(page, "Secretaria Escolar", "Consulta rápida, emissão e gestão documental")

        top = tk.Frame(page.inner, bg="#e5e7eb")
        top.pack(fill="x", padx=20, pady=10)

        tk.Label(top, text="Busca global:", bg="#e5e7eb", fg="#0f172a", font=("Segoe UI", 10, "bold")).pack(side="left")
        self.busca_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.busca_var, width=38).pack(side="left", padx=8)
        ttk.Button(top, text="Buscar", command=self._buscar_demo).pack(side="left", padx=4)
        ttk.Button(top, text="Emitir declaração", command=lambda: self._msg("Declaração", "Na versão real, esta ação gerará o documento oficial.")).pack(side="left", padx=4)
        ttk.Button(top, text="Transferência", command=lambda: self._msg("Transferência", "Na versão real, esta ação abrirá o fluxo de transferência.")).pack(side="left", padx=4)

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Registros recentes", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Matrícula", "Nome", "Turma", "Turno", "Situação"), self.alunos_demo, altura=12)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_inclusao(self):
        page = self.paginas["Inclusão e Acessibilidade"]
        self.titulo_pagina(page, "Inclusão e Acessibilidade", "Acompanhamento, laudos, estratégias pedagógicas e acessibilidade física")

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        esq = self.bloco_branco(base)
        esq.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        dir_ = self.bloco_branco(base)
        dir_.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")

        base.grid_columnconfigure(0, weight=3)
        base.grid_columnconfigure(1, weight=2)

        tk.Label(esq, text="Registros de Inclusão", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(esq, ("Aluno", "Condição", "Acompanhamento", "Setor"), self.inclusao_demo, altura=12)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        tk.Label(dir_, text="Painel Inclusivo", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tk.Label(
            dir_,
            text="• 76 alunos com acompanhamento inclusivo\n• 11 alunos com necessidade de acessibilidade física\n• 8 alunos com mediação mais intensiva\n• 4 laudos aguardando atualização\n• 3 encaminhamentos prioritários nesta semana",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=320
        ).pack(anchor="w", padx=14, pady=(0, 14))

        txt = ScrolledText(dir_, wrap="word", height=10, font=("Segoe UI", 10))
        txt.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        txt.insert("1.0", "Exemplo de registro:\n\n• Rotina visual estruturada\n• Adaptação de linguagem nas atividades\n• Apoio em transições de ambiente\n• Registro de gatilhos e observações relevantes\n• Coordenação acompanhando evolução mensal")

    def _pagina_coordenacao(self):
        page = self.paginas["Coordenação Pedagógica"]
        self.titulo_pagina(page, "Coordenação Pedagógica", "Acompanhamento de turmas, frequência, rendimento e observações")

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        q1 = self.bloco_branco(base)
        q1.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        q2 = self.bloco_branco(base)
        q2.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")

        base.grid_columnconfigure(0, weight=1)
        base.grid_columnconfigure(1, weight=1)

        tk.Label(q1, text="Indicadores Pedagógicos", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tk.Label(
            q1,
            text="• Frequência geral por turma\n• Rendimento em atenção\n• Estudantes com baixa participação\n• Encaminhamentos pedagógicos\n• Reuniões com responsáveis",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=450
        ).pack(anchor="w", padx=14, pady=(0, 14))

        txt = ScrolledText(q1, wrap="word", height=10, font=("Segoe UI", 10))
        txt.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        txt.insert("1.0", "Exemplo:\n\nTurma 7º Ano A apresentou queda em leitura interpretativa.\nEncaminhada revisão de estratégias e reforço de acompanhamento.")

        tk.Label(q2, text="Turmas monitoradas", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        dados = [
            ("7º Ano A", "92%", "Atenção leve", "Coordenação"),
            ("8º Ano B", "89%", "Atenção moderada", "Coordenação"),
            ("6º Ano C", "95%", "Regular", "Coordenação"),
            ("9º Ano A", "90%", "Atenção leve", "Coordenação"),
        ]
        tree = self.criar_tree(q2, ("Turma", "Frequência", "Situação", "Setor"), dados, altura=9)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_transporte(self):
        page = self.paginas["Transporte Escolar"]
        self.titulo_pagina(page, "Transporte Escolar", "Veículos, motoristas, rotas e alunos vinculados")

        top = tk.Frame(page.inner, bg="#e5e7eb")
        top.pack(fill="x", padx=20, pady=5)

        dados_cards = [
            ("Veículos Ativos", 8, "Frota em operação"),
            ("Motoristas", 8, "Condutores vinculados"),
            ("Rotas", 11, "Cobertura atual"),
            ("Alunos transportados", 263, "Estimativa diária"),
        ]

        for i, (t, v, s) in enumerate(dados_cards):
            card = HoverCard(top, t, v, s, width=220, height=100)
            card.grid(row=0, column=i, padx=8, pady=8, sticky="nsew")
            top.grid_columnconfigure(i, weight=1)

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Rotas e operação", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Rota", "Motorista", "Veículo", "Capacidade/uso", "Situação"), self.transporte_demo, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_financeiro(self):
        page = self.paginas["Financeiro"]
        self.titulo_pagina(page, "Financeiro", "Despesas, planejamento, empenhos e estrutura para licitações")

        cards_frame = tk.Frame(page.inner, bg="#e5e7eb")
        cards_frame.pack(fill="x", padx=20, pady=5)

        cards = [
            ("Orçamento previsto", "R$ 480.000", "Ano letivo"),
            ("Executado", "R$ 312.500", "Até o momento"),
            ("Saldo estimado", "R$ 167.500", "Projeção atual"),
        ]

        for i, (t, v, s) in enumerate(cards):
            card = HoverCard(cards_frame, t, v, s, width=245, height=100)
            card.grid(row=0, column=i, padx=8, pady=8, sticky="nsew")
            cards_frame.grid_columnconfigure(i, weight=1)

        baixo = tk.Frame(page.inner, bg="#e5e7eb")
        baixo.pack(fill="both", expand=True, padx=20, pady=10)

        q1 = self.bloco_branco(baixo)
        q1.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        q2 = self.bloco_branco(baixo)
        q2.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")

        baixo.grid_columnconfigure(0, weight=1)
        baixo.grid_columnconfigure(1, weight=1)

        tk.Label(q1, text="Resumo Administrativo", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tk.Label(
            q1,
            text="• Controle de despesas por categoria\n• Área para notas de empenho\n• Cadastro de fornecedores\n• Estrutura aberta para licitações e contratos\n• Planejamento mensal e anual",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=450
        ).pack(anchor="w", padx=14, pady=(0, 14))

        txt = ScrolledText(q2, wrap="word", height=11, font=("Segoe UI", 10))
        txt.pack(fill="both", expand=True, padx=14, pady=(12, 14))
        txt.insert("1.0", "Exemplo de planejamento:\n\nRevisar gastos com merenda, manutenção predial, material pedagógico e transporte. Preparar evolução futura para empenhos, processos administrativos e fornecedores.")

    def _pagina_merenda(self):
        page = self.paginas["Merenda e Estoque"]
        self.titulo_pagina(page, "Merenda e Estoque", "Controle de entrada, saída, validade e consumo")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Estoque prioritário", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))

        dados = [
            ("Arroz", "124 kg", "Mínimo", "Atenção"),
            ("Feijão", "98 kg", "Regular", "Ok"),
            ("Macarrão", "70 kg", "Regular", "Ok"),
            ("Leite", "35 caixas", "Baixo", "Atenção"),
            ("Gás", "2 unidades", "Crítico", "Prioridade"),
        ]
        tree = self.criar_tree(frame, ("Item", "Quantidade", "Nível", "Situação"), dados, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_infraestrutura(self):
        page = self.paginas["Infraestrutura e Manutenção"]
        self.titulo_pagina(page, "Infraestrutura e Manutenção", "Salas, equipamentos, chamados e prioridades")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Demandas de manutenção", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))

        dados = [
            ("Sala 03", "Ventilador", "Troca", "Média"),
            ("Biblioteca", "Iluminação", "Revisão elétrica", "Alta"),
            ("Banheiro B", "Torneira", "Conserto", "Baixa"),
            ("Pátio", "Piso", "Avaliação", "Média"),
            ("Acesso principal", "Rampa", "Adequação", "Alta"),
        ]
        tree = self.criar_tree(frame, ("Setor", "Item", "Serviço", "Prioridade"), dados, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _pagina_modelos(self):
        page = self.paginas["Modelos Oficiais"]
        self.titulo_pagina(page, "Modelos Oficiais", "Biblioteca institucional de ofícios, declarações, memorandos e formulários")

        base = tk.Frame(page.inner, bg="#e5e7eb")
        base.pack(fill="both", expand=True, padx=20, pady=10)

        lista = self.bloco_branco(base)
        lista.grid(row=0, column=0, padx=(0, 8), pady=8, sticky="nsew")
        editor = self.bloco_branco(base)
        editor.grid(row=0, column=1, padx=(8, 0), pady=8, sticky="nsew")

        base.grid_columnconfigure(0, weight=2)
        base.grid_columnconfigure(1, weight=3)

        tk.Label(lista, text="Biblioteca de modelos", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(lista, ("Modelo", "Setor"), self.modelos_demo, altura=12)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        tk.Label(editor, text="Pré-visualização do modelo", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        area = ScrolledText(editor, wrap="word", font=("Segoe UI", 10), height=15)
        area.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        area.insert("1.0", "MODELO DE OFÍCIO\n\nÀ ______________________________________\n\nAssunto: _______________________________________________\n\nVenho por meio deste...\n\nAtenciosamente,\n\n______________________________________\nEscola Enéas Ferreira Nobre")

    def _pagina_arquivo(self):
        page = self.paginas["Arquivo Escolar Digital"]
        self.titulo_pagina(page, "Arquivo Escolar Digital", "Digitalização das pastas de matriculados e do arquivo morto da secretaria")

        topo = tk.Frame(page.inner, bg="#e5e7eb")
        topo.pack(fill="x", padx=20, pady=10)

        ttk.Button(topo, text="Escanear pasta de matriculado", command=lambda: self._msg("Escanear", "Na versão real, este botão iniciará o fluxo de digitalização do acervo ativo.")).pack(side="left", padx=4)
        ttk.Button(topo, text="Escanear arquivo morto", command=lambda: self._msg("Escanear", "Na versão real, este botão iniciará o fluxo de digitalização do arquivo morto da secretaria.")).pack(side="left", padx=4)
        ttk.Button(topo, text="Importar PDF já escaneado", command=lambda: self._msg("Importação", "Na versão real, este botão anexará PDFs ao arquivo escolar digital.")).pack(side="left", padx=4)

        painel_info = self.bloco_branco(page.inner)
        painel_info.pack(fill="x", padx=20, pady=(0, 10))
        tk.Label(painel_info, text="Núcleo de Preservação Documental", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 8))
        tk.Label(
            painel_info,
            text="Este módulo foi pensado para proteger o acervo físico da secretaria escolar. Ele separa o arquivo em duas frentes: acervo ativo de alunos matriculados e arquivo morto de alunos antigos, transferidos, concluintes e pastas históricas.",
            bg="#ffffff",
            fg="#334155",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=980
        ).pack(anchor="w", padx=14, pady=(0, 14))

        notebook = ttk.Notebook(page.inner)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)

        aba_ativo = ttk.Frame(notebook)
        aba_morto = ttk.Frame(notebook)
        aba_regras = ttk.Frame(notebook)

        notebook.add(aba_ativo, text="Acervo Ativo - Matriculados")
        notebook.add(aba_morto, text="Arquivo Morto")
        notebook.add(aba_regras, text="Fluxo de Digitalização")

        frame_ativo = self.bloco_branco(aba_ativo)
        frame_ativo.pack(fill="both", expand=True, padx=10, pady=10)
        tk.Label(frame_ativo, text="Pastas de alunos matriculados", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree1 = self.criar_tree(frame_ativo, ("Código", "Aluno", "Conteúdo", "Formato", "Situação"), self.acervo_ativo_demo, altura=12)
        tree1.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        frame_morto = self.bloco_branco(aba_morto)
        frame_morto.pack(fill="both", expand=True, padx=10, pady=10)
        tk.Label(frame_morto, text="Arquivo morto da secretaria", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))
        tree2 = self.criar_tree(frame_morto, ("Código", "Descrição", "Ano", "Formato", "Situação"), self.arquivo_morto_demo, altura=12)
        tree2.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        frame_regras = self.bloco_branco(aba_regras)
        frame_regras.pack(fill="both", expand=True, padx=10, pady=10)
        tk.Label(frame_regras, text="Etapas do processo de digitalização", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))

        txt = ScrolledText(frame_regras, wrap="word", font=("Segoe UI", 10), height=18)
        txt.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        txt.insert(
            "1.0",
            "1. Separar a pasta física.\n"
            "2. Conferir nome do aluno, ano e tipo documental.\n"
            "3. Retirar grampos e organizar a ordem das folhas.\n"
            "4. Escanear em lote no scanner da secretaria.\n"
            "5. Conferir a legibilidade do PDF.\n"
            "6. Classificar como ACERVO ATIVO ou ARQUIVO MORTO.\n"
            "7. Registrar operador, data e situação.\n"
            "8. Salvar no sistema com busca por nome, ano, turma e categoria.\n\n"
            "Observação:\n"
            "Nesta versão demonstrativa, os botões de escaneamento ainda não estão ligados a scanner real. "
            "Eles representam o ponto futuro de integração com o equipamento físico."
        )

    def _pagina_usuarios(self):
        page = self.paginas["Usuários e Permissões"]
        self.titulo_pagina(page, "Usuários e Permissões", "Hierarquia administrativa por perfil de acesso")

        frame = self.bloco_branco(page.inner)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(frame, text="Perfis institucionais", bg="#ffffff", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 10))

        dados = [
            ("Diretora", "Acesso total", "Gestão completa"),
            ("Vice-direção", "Acesso amplo", "Gestão e apoio executivo"),
            ("Coordenação", "Pedagógico e inclusão", "Acompanhamento escolar"),
            ("Secretaria", "Cadastros e documentos", "Matrícula e arquivo"),
            ("Professor", "Turmas e registros", "Uso restrito"),
            ("Apoio administrativo", "Setores específicos", "Uso controlado"),
        ]
        tree = self.criar_tree(frame, ("Perfil", "Permissão", "Escopo"), dados, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _limpar_matricula(self):
        for ent in self.entries_matricula.values():
            ent.delete(0, "end")
        self.obs_matricula.delete("1.0", "end")

    def _salvar_demo_matricula(self):
        nome = self.entries_matricula["Nome completo"].get().strip()
        turma = self.entries_matricula["Turma"].get().strip()
        turno = self.entries_matricula["Turno"].get().strip()
        if not nome:
            self._msg("Atenção", "Preencha ao menos o nome completo para salvar a demonstração.")
            return
        self._msg("Demonstração salva", f"Matrícula registrada na demonstração:\n\nAluno: {nome}\nTurma: {turma}\nTurno: {turno}")

    def _buscar_demo(self):
        termo = self.busca_var.get().strip()
        if not termo:
            self._msg("Busca", "Digite um nome, turma, matrícula ou responsável.")
            return
        self._msg("Busca", f"Consulta de demonstração realizada para:\n\n{termo}")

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
            bat_path = desktop / "ABRIR_SIGE_EFN_V3.bat"

            conteudo = f'''@echo off
title SIGE-EFN V3
cd /d "{script_path.parent}"
"{python_exe}" "{script_path}"
'''
            bat_path.write_text(conteudo, encoding="utf-8")
            self._msg("Atalho criado", f"Atalho criado com sucesso na Área de Trabalho:\n\n{bat_path}")
        except Exception as e:
            self._msg("Erro", f"Não foi possível criar o atalho.\n\n{e}")


if __name__ == "__main__":
    app = SIGEEFNV3()
    app.mainloop()