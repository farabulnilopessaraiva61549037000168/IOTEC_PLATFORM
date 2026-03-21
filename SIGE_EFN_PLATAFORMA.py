import os
import sys
import textwrap
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from pathlib import Path
from datetime import datetime


# ============================================================
# SIGE-EFN
# Sistema Integrado de Gestão Escolar - Enéas Ferreira Nobre
# Versão única de demonstração - arquivo único
# ============================================================


class SIGEEFNDemo(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("SIGE-EFN - Sistema Integrado de Gestão Escolar")
        self.geometry("1600x900")
        self.minsize(1200, 700)
        self.configure(bg="#0f172a")

        self.fullscreen = True
        self.attributes("-fullscreen", True)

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

    # --------------------------------------------------------
    # ESTILOS
    # --------------------------------------------------------
    def _configurar_estilos(self):
        self.style.configure("Card.TFrame", background="#ffffff")
        self.style.configure("Sidebar.TFrame", background="#111827")
        self.style.configure("Main.TFrame", background="#e5e7eb")
        self.style.configure("Header.TFrame", background="#1e293b")
        self.style.configure("HeaderTitle.TLabel", background="#1e293b", foreground="#ffffff", font=("Segoe UI", 18, "bold"))
        self.style.configure("HeaderSub.TLabel", background="#1e293b", foreground="#cbd5e1", font=("Segoe UI", 10))
        self.style.configure("SidebarTitle.TLabel", background="#111827", foreground="#f8fafc", font=("Segoe UI", 14, "bold"))
        self.style.configure("SidebarSub.TLabel", background="#111827", foreground="#94a3b8", font=("Segoe UI", 9))
        self.style.configure("PageTitle.TLabel", background="#e5e7eb", foreground="#0f172a", font=("Segoe UI", 18, "bold"))
        self.style.configure("Section.TLabel", background="#e5e7eb", foreground="#0f172a", font=("Segoe UI", 12, "bold"))
        self.style.configure("CardTitle.TLabel", background="#ffffff", foreground="#111827", font=("Segoe UI", 12, "bold"))
        self.style.configure("CardValue.TLabel", background="#ffffff", foreground="#0f172a", font=("Segoe UI", 20, "bold"))
        self.style.configure("CardSub.TLabel", background="#ffffff", foreground="#475569", font=("Segoe UI", 9))
        self.style.configure("Info.TLabel", background="#e5e7eb", foreground="#334155", font=("Segoe UI", 10))
        self.style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        self.style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"))
        self.style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))

    # --------------------------------------------------------
    # DADOS DEMO
    # --------------------------------------------------------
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

        self.arquivo_demo = [
            ("Pasta 001", "Aluno transferido - 2018", "PDF", "Digitalizado"),
            ("Pasta 002", "Matrícula histórica - 2016", "PDF", "Digitalizado"),
            ("Pasta 003", "Documentos diversos - 2020", "PDF", "Pendente revisão"),
            ("Pasta 004", "Ficha individual - 2019", "PDF", "Digitalizado"),
        ]

        self.alertas_demo = [
            "19 matrículas aguardando conferência documental.",
            "3 alunos da inclusão com acompanhamento pendente de atualização.",
            "2 veículos do transporte escolar com manutenção próxima.",
            "31 documentos da secretaria aguardando digitalização.",
            "Estoque de arroz e gás em nível de atenção.",
        ]

    # --------------------------------------------------------
    # LAYOUT PRINCIPAL
    # --------------------------------------------------------
    def _layout_principal(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header = ttk.Frame(self, style="Header.TFrame")
        self.header.grid(row=0, column=0, columnspan=2, sticky="nsew")
        self.header.grid_columnconfigure(1, weight=1)

        self.sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=270)
        self.sidebar.grid(row=1, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.main = ttk.Frame(self, style="Main.TFrame")
        self.main.grid(row=1, column=1, sticky="nsew")
        self.main.grid_rowconfigure(0, weight=1)
        self.main.grid_columnconfigure(0, weight=1)

        self._montar_header()
        self._montar_sidebar()

    def _montar_header(self):
        titulo = ttk.Label(
            self.header,
            text="SIGE-EFN",
            style="HeaderTitle.TLabel"
        )
        titulo.grid(row=0, column=0, padx=(18, 8), pady=(12, 2), sticky="w")

        subtitulo = ttk.Label(
            self.header,
            text="Sistema Integrado de Gestão Escolar - Escola de Ensino Fundamental I e Integral Fundamental II Enéas Ferreira Nobre",
            style="HeaderSub.TLabel"
        )
        subtitulo.grid(row=1, column=0, padx=(18, 8), pady=(0, 12), sticky="w")

        data_str = datetime.now().strftime("%d/%m/%Y  %H:%M")
        self.lbl_usuario = ttk.Label(
            self.header,
            text=f"Usuário: Diretora Geral   |   Perfil: Administração Superior   |   {data_str}",
            style="HeaderSub.TLabel"
        )
        self.lbl_usuario.grid(row=0, column=1, rowspan=2, padx=18, sticky="e")

    def _montar_sidebar(self):
        ttk.Label(self.sidebar, text="Painel Institucional", style="SidebarTitle.TLabel").pack(anchor="w", padx=16, pady=(18, 2))
        ttk.Label(self.sidebar, text="Versão única de demonstração", style="SidebarSub.TLabel").pack(anchor="w", padx=16, pady=(0, 14))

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
            btn = tk.Button(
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
            )
            btn.pack(fill="x", padx=10, pady=2)

        ttk.Separator(self.sidebar).pack(fill="x", padx=14, pady=14)

        btn_atalho = tk.Button(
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
        )
        btn_atalho.pack(fill="x", padx=10, pady=4)

        btn_tela = tk.Button(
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
        )
        btn_tela.pack(fill="x", padx=10, pady=4)

        info = tk.Label(
            self.sidebar,
            text="Esc: sair da tela cheia\nF11: alternar tela cheia",
            justify="left",
            fg="#94a3b8",
            bg="#111827",
            font=("Segoe UI", 9)
        )
        info.pack(anchor="w", padx=16, pady=(12, 0))

    # --------------------------------------------------------
    # PÁGINAS
    # --------------------------------------------------------
    def _criar_paginas(self):
        self.paginas = {}

        for nome in [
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
        ]:
            frame = ttk.Frame(self.main, style="Main.TFrame")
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

    # --------------------------------------------------------
    # HELPERS VISUAIS
    # --------------------------------------------------------
    def titulo_pagina(self, parent, titulo, subtitulo=""):
        topo = ttk.Frame(parent, style="Main.TFrame")
        topo.pack(fill="x", padx=18, pady=(18, 8))
        ttk.Label(topo, text=titulo, style="PageTitle.TLabel").pack(anchor="w")
        if subtitulo:
            ttk.Label(topo, text=subtitulo, style="Info.TLabel").pack(anchor="w", pady=(4, 0))

    def card(self, parent, titulo, valor, subtitulo="", row=0, col=0):
        box = ttk.Frame(parent, style="Card.TFrame")
        box.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
        ttk.Label(box, text=titulo, style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 2))
        ttk.Label(box, text=str(valor), style="CardValue.TLabel").pack(anchor="w", padx=14, pady=(0, 2))
        ttk.Label(box, text=subtitulo, style="CardSub.TLabel").pack(anchor="w", padx=14, pady=(0, 12))
        return box

    def criar_tree(self, parent, colunas, dados, altura=8):
        tree = ttk.Treeview(parent, columns=colunas, show="headings", height=altura)
        for col in colunas:
            tree.heading(col, text=col)
            tree.column(col, width=130, anchor="w")
        for item in dados:
            tree.insert("", "end", values=item)
        return tree

    def caixa_texto(self, parent, titulo, texto, largura=70, altura=8):
        frame = ttk.Frame(parent, style="Card.TFrame")
        ttk.Label(frame, text=titulo, style="CardTitle.TLabel").pack(anchor="w", padx=12, pady=(10, 4))
        area = ScrolledText(frame, wrap="word", height=altura, width=largura, font=("Segoe UI", 10))
        area.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        area.insert("1.0", texto)
        return frame, area

    # --------------------------------------------------------
    # DASHBOARD
    # --------------------------------------------------------
    def _pagina_dashboard(self):
        page = self.paginas["Dashboard"]
        self.titulo_pagina(
            page,
            "Dashboard Executivo",
            "Painel institucional da Escola Enéas Ferreira Nobre"
        )

        cards = ttk.Frame(page, style="Main.TFrame")
        cards.pack(fill="x", padx=18)
        for i in range(4):
            cards.grid_columnconfigure(i, weight=1)
        for i in range(2):
            cards.grid_rowconfigure(i, weight=1)

        self.card(cards, "Alunos Matriculados", self.indicadores["alunos"], "Total da escola", 0, 0)
        self.card(cards, "Turmas Ativas", self.indicadores["turmas"], "Fundamental I e II", 0, 1)
        self.card(cards, "Professores", self.indicadores["professores"], "Quadro atual", 0, 2)
        self.card(cards, "Matrículas Pendentes", self.indicadores["matriculas_pendentes"], "Aguardando conferência", 0, 3)
        self.card(cards, "Inclusão", self.indicadores["inclusao"], "Alunos com acompanhamento", 1, 0)
        self.card(cards, "Docs Pendentes", self.indicadores["documentos_pendentes"], "Secretaria e arquivo", 1, 1)
        self.card(cards, "Veículos", self.indicadores["veiculos"], "Transporte escolar", 1, 2)
        self.card(cards, "Rotas", self.indicadores["rotas"], "Rotas cadastradas", 1, 3)

        meio = ttk.Frame(page, style="Main.TFrame")
        meio.pack(fill="both", expand=True, padx=18, pady=8)
        meio.grid_columnconfigure(0, weight=1)
        meio.grid_columnconfigure(1, weight=1)
        meio.grid_rowconfigure(0, weight=1)
        meio.grid_rowconfigure(1, weight=1)

        quadro1 = ttk.Frame(meio, style="Card.TFrame")
        quadro1.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        ttk.Label(quadro1, text="Painel Pedagógico", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=12)

        texto_ped = (
            "• Frequência média geral: 92,4%\n"
            "• 4 turmas em atenção por rendimento\n"
            "• 3 acompanhamentos pedagógicos urgentes\n"
            "• 76 alunos vinculados ao eixo de inclusão\n"
            "• 12 registros de observação pedagógica nesta semana"
        )
        ttk.Label(quadro1, text=texto_ped, background="#ffffff", foreground="#334155", font=("Segoe UI", 10), justify="left").pack(anchor="w", padx=14, pady=(0, 12))

        quadro2 = ttk.Frame(meio, style="Card.TFrame")
        quadro2.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)
        ttk.Label(quadro2, text="Painel Administrativo", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=12)
        texto_adm = (
            "• 31 documentos aguardando digitalização\n"
            "• 5 ofícios em preparação\n"
            "• 2 solicitações de manutenção prioritária\n"
            "• 8 modelos oficiais em biblioteca\n"
            "• Transporte escolar operando em 11 rotas"
        )
        ttk.Label(quadro2, text=texto_adm, background="#ffffff", foreground="#334155", font=("Segoe UI", 10), justify="left").pack(anchor="w", padx=14, pady=(0, 12))

        quadro3 = ttk.Frame(meio, style="Card.TFrame")
        quadro3.grid(row=1, column=0, sticky="nsew", padx=8, pady=8)
        ttk.Label(quadro3, text="Agenda e Alertas", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=12)
        lista = tk.Listbox(quadro3, font=("Segoe UI", 10), height=8, bd=0, highlightthickness=0)
        lista.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        for alerta in self.alertas_demo:
            lista.insert("end", "• " + alerta)

        quadro4 = ttk.Frame(meio, style="Card.TFrame")
        quadro4.grid(row=1, column=1, sticky="nsew", padx=8, pady=8)
        ttk.Label(quadro4, text="Visão Estratégica da Plataforma", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=12)
        texto = (
            "Esta demonstração integra matrícula digital, prontuário do aluno, secretaria escolar, "
            "inclusão e acessibilidade, transporte, financeiro, merenda, manutenção, modelos oficiais "
            "e arquivo escolar digital. A proposta central é proteger a memória documental da escola, "
            "modernizar a gestão e reduzir a dependência exclusiva de arquivos físicos."
        )
        ttk.Label(quadro4, text=textwrap.fill(texto, 80), background="#ffffff", foreground="#334155", font=("Segoe UI", 10), justify="left").pack(anchor="w", padx=14, pady=(0, 14))

    # --------------------------------------------------------
    # MATRÍCULA
    # --------------------------------------------------------
    def _pagina_matricula(self):
        page = self.paginas["Matrícula Digital"]
        self.titulo_pagina(page, "Matrícula Digital", "Cadastro, foto, documentação e protocolo")

        base = ttk.Frame(page, style="Main.TFrame")
        base.pack(fill="both", expand=True, padx=18, pady=8)
        base.grid_columnconfigure(0, weight=3)
        base.grid_columnconfigure(1, weight=2)
        base.grid_rowconfigure(0, weight=1)

        esquerda = ttk.Frame(base, style="Card.TFrame")
        esquerda.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=8)
        direita = ttk.Frame(base, style="Card.TFrame")
        direita.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=8)

        ttk.Label(esquerda, text="Ficha de Matrícula", style="CardTitle.TLabel").grid(row=0, column=0, columnspan=4, padx=14, pady=(12, 10), sticky="w")

        campos = [
            "Nome completo", "Data de nascimento", "Filiação",
            "Endereço", "Telefone", "Responsável legal",
            "CPF do responsável", "Turma", "Turno", "Ano letivo"
        ]

        self.entries_matricula = {}
        for i, campo in enumerate(campos):
            r = 1 + i // 2
            c = (i % 2) * 2
            ttk.Label(esquerda, text=campo, background="#ffffff", foreground="#334155", font=("Segoe UI", 10, "bold")).grid(row=r, column=c, sticky="w", padx=14, pady=6)
            ent = ttk.Entry(esquerda, width=35)
            ent.grid(row=r, column=c + 1, sticky="ew", padx=(0, 14), pady=6)
            self.entries_matricula[campo] = ent

        ttk.Label(esquerda, text="Observações", background="#ffffff", foreground="#334155", font=("Segoe UI", 10, "bold")).grid(row=7, column=0, sticky="nw", padx=14, pady=6)
        self.obs_matricula = ScrolledText(esquerda, height=6, width=60, font=("Segoe UI", 10))
        self.obs_matricula.grid(row=7, column=1, columnspan=3, padx=(0, 14), pady=6, sticky="nsew")

        barra = ttk.Frame(esquerda, style="Card.TFrame")
        barra.grid(row=8, column=0, columnspan=4, sticky="ew", padx=14, pady=(8, 14))

        ttk.Button(barra, text="Nova matrícula", command=self._limpar_matricula).pack(side="left", padx=4)
        ttk.Button(barra, text="Salvar demonstração", command=self._salvar_demo_matricula).pack(side="left", padx=4)
        ttk.Button(barra, text="Capturar foto", command=lambda: self._msg("Foto", "Na versão real, este botão abrirá a câmera ou upload de imagem.")).pack(side="left", padx=4)
        ttk.Button(barra, text="Anexar documentos", command=lambda: self._msg("Documentos", "Na versão real, este botão anexará PDFs e imagens dos documentos.")).pack(side="left", padx=4)

        ttk.Label(direita, text="Painel de Protocolo", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))

        texto = (
            "• Status da matrícula: Em preparação\n"
            "• Foto do aluno: pendente\n"
            "• Documentos anexados: 0\n"
            "• Protocolo previsto: SIGE-EFN/2026/0001\n"
            "• Conferência documental: aguardando"
        )
        ttk.Label(direita, text=texto, background="#ffffff", foreground="#334155", font=("Segoe UI", 10), justify="left").pack(anchor="w", padx=14, pady=(0, 16))

        foto = tk.Canvas(direita, width=220, height=250, bg="#e2e8f0", highlightthickness=1, highlightbackground="#cbd5e1")
        foto.pack(padx=14, pady=(0, 16))
        foto.create_text(110, 125, text="ÁREA DA FOTO\nDO ALUNO", font=("Segoe UI", 16, "bold"), fill="#475569", justify="center")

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

    # --------------------------------------------------------
    # PRONTUÁRIO
    # --------------------------------------------------------
    def _pagina_prontuario(self):
        page = self.paginas["Prontuário do Aluno"]
        self.titulo_pagina(page, "Prontuário do Aluno", "Dados individuais, situação, documentos e histórico")

        base = ttk.Frame(page, style="Main.TFrame")
        base.pack(fill="both", expand=True, padx=18, pady=8)
        base.grid_columnconfigure(0, weight=2)
        base.grid_columnconfigure(1, weight=3)
        base.grid_rowconfigure(0, weight=1)

        perfil = ttk.Frame(base, style="Card.TFrame")
        perfil.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=8)
        dados = ttk.Frame(base, style="Card.TFrame")
        dados.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=8)

        ttk.Label(perfil, text="Perfil do Estudante", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))
        canvas = tk.Canvas(perfil, width=180, height=220, bg="#e2e8f0", highlightthickness=1, highlightbackground="#cbd5e1")
        canvas.pack(padx=14, pady=8)
        canvas.create_text(90, 110, text="FOTO", font=("Segoe UI", 18, "bold"), fill="#475569")

        detalhes = (
            "Nome: Maria Eduarda Lima\n"
            "Matrícula: 2026-001\n"
            "Turma: 7º Ano A\n"
            "Turno: Manhã\n"
            "Situação: Ativa\n"
            "Responsável: Carla Lima\n"
            "Contato: (88) 99999-0000"
        )
        ttk.Label(perfil, text=detalhes, background="#ffffff", foreground="#334155", font=("Segoe UI", 10), justify="left").pack(anchor="w", padx=14, pady=(8, 14))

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

    # --------------------------------------------------------
    # SECRETARIA
    # --------------------------------------------------------
    def _pagina_secretaria(self):
        page = self.paginas["Secretaria Escolar"]
        self.titulo_pagina(page, "Secretaria Escolar", "Consulta rápida, emissão e gestão documental")

        top = ttk.Frame(page, style="Main.TFrame")
        top.pack(fill="x", padx=18, pady=8)

        ttk.Label(top, text="Busca global:", background="#e5e7eb", foreground="#0f172a", font=("Segoe UI", 10, "bold")).pack(side="left")
        self.busca_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.busca_var, width=45).pack(side="left", padx=8)
        ttk.Button(top, text="Buscar", command=self._buscar_demo).pack(side="left", padx=4)
        ttk.Button(top, text="Emitir declaração", command=lambda: self._msg("Declaração", "Na versão real, esta ação gerará o documento oficial.")).pack(side="left", padx=4)
        ttk.Button(top, text="Transferência", command=lambda: self._msg("Transferência", "Na versão real, esta ação abrirá o fluxo de transferência.")).pack(side="left", padx=4)

        frame = ttk.Frame(page, style="Card.TFrame")
        frame.pack(fill="both", expand=True, padx=18, pady=8)
        ttk.Label(frame, text="Registros recentes", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Matrícula", "Nome", "Turma", "Turno", "Situação"), self.alunos_demo, altura=14)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _buscar_demo(self):
        termo = self.busca_var.get().strip()
        if not termo:
            self._msg("Busca", "Digite um nome, turma, matrícula ou responsável.")
            return
        self._msg("Busca", f"Consulta de demonstração realizada para:\n\n{termo}")

    # --------------------------------------------------------
    # INCLUSÃO
    # --------------------------------------------------------
    def _pagina_inclusao(self):
        page = self.paginas["Inclusão e Acessibilidade"]
        self.titulo_pagina(page, "Inclusão e Acessibilidade", "Acompanhamento, laudos, estratégias pedagógicas e acessibilidade física")

        base = ttk.Frame(page, style="Main.TFrame")
        base.pack(fill="both", expand=True, padx=18, pady=8)
        base.grid_columnconfigure(0, weight=3)
        base.grid_columnconfigure(1, weight=2)
        base.grid_rowconfigure(0, weight=1)

        esq = ttk.Frame(base, style="Card.TFrame")
        esq.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=8)
        dir_ = ttk.Frame(base, style="Card.TFrame")
        dir_.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=8)

        ttk.Label(esq, text="Registros de Inclusão", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(esq, ("Aluno", "Condição", "Acompanhamento", "Setor"), self.inclusao_demo, altura=14)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        ttk.Label(dir_, text="Painel Inclusivo", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))
        texto = (
            "• 76 alunos com acompanhamento inclusivo\n"
            "• 11 alunos com necessidade de acessibilidade física\n"
            "• 8 alunos com mediação mais intensiva\n"
            "• 4 laudos aguardando atualização\n"
            "• 3 encaminhamentos prioritários nesta semana"
        )
        ttk.Label(dir_, text=texto, background="#ffffff", foreground="#334155", font=("Segoe UI", 10), justify="left").pack(anchor="w", padx=14, pady=(0, 14))

        area, txt = self.caixa_texto(
            dir_,
            "Diretrizes pedagógicas registradas",
            "Exemplo de registro:\n\n"
            "• Rotina visual estruturada\n"
            "• Adaptação de linguagem nas atividades\n"
            "• Apoio em transições de ambiente\n"
            "• Registro de gatilhos e observações relevantes\n"
            "• Coordenação acompanhando evolução mensal",
            largura=45,
            altura=10
        )
        area.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    # --------------------------------------------------------
    # COORDENAÇÃO
    # --------------------------------------------------------
    def _pagina_coordenacao(self):
        page = self.paginas["Coordenação Pedagógica"]
        self.titulo_pagina(page, "Coordenação Pedagógica", "Acompanhamento de turmas, frequência, rendimento e observações")

        base = ttk.Frame(page, style="Main.TFrame")
        base.pack(fill="both", expand=True, padx=18, pady=8)
        base.grid_columnconfigure(0, weight=1)
        base.grid_columnconfigure(1, weight=1)
        base.grid_rowconfigure(0, weight=1)

        q1 = ttk.Frame(base, style="Card.TFrame")
        q1.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=8)
        q2 = ttk.Frame(base, style="Card.TFrame")
        q2.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=8)

        ttk.Label(q1, text="Indicadores Pedagógicos", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))
        texto = (
            "• Frequência geral por turma\n"
            "• Rendimento em atenção\n"
            "• Estudantes com baixa participação\n"
            "• Encaminhamentos pedagógicos\n"
            "• Reuniões com responsáveis"
        )
        ttk.Label(q1, text=texto, background="#ffffff", foreground="#334155", font=("Segoe UI", 10), justify="left").pack(anchor="w", padx=14, pady=(0, 14))

        area1, _ = self.caixa_texto(
            q1,
            "Registro de acompanhamento",
            "Exemplo:\n\nTurma 7º Ano A apresentou queda em leitura interpretativa.\n"
            "Encaminhada revisão de estratégias e reforço de acompanhamento.",
            largura=45,
            altura=12
        )
        area1.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        ttk.Label(q2, text="Turmas monitoradas", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))
        dados = [
            ("7º Ano A", "92%", "Atenção leve", "Coordenação"),
            ("8º Ano B", "89%", "Atenção moderada", "Coordenação"),
            ("6º Ano C", "95%", "Regular", "Coordenação"),
            ("9º Ano A", "90%", "Atenção leve", "Coordenação"),
        ]
        tree = self.criar_tree(q2, ("Turma", "Frequência", "Situação", "Setor"), dados, altura=10)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    # --------------------------------------------------------
    # TRANSPORTE
    # --------------------------------------------------------
    def _pagina_transporte(self):
        page = self.paginas["Transporte Escolar"]
        self.titulo_pagina(page, "Transporte Escolar", "Veículos, motoristas, rotas e alunos vinculados")

        top = ttk.Frame(page, style="Main.TFrame")
        top.pack(fill="x", padx=18, pady=8)
        for i in range(4):
            top.grid_columnconfigure(i, weight=1)

        self.card(top, "Veículos Ativos", 8, "Frota em operação", 0, 0)
        self.card(top, "Motoristas", 8, "Condutores vinculados", 0, 1)
        self.card(top, "Rotas", 11, "Cobertura atual", 0, 2)
        self.card(top, "Alunos transportados", 263, "Estimativa diária", 0, 3)

        frame = ttk.Frame(page, style="Card.TFrame")
        frame.pack(fill="both", expand=True, padx=18, pady=8)
        ttk.Label(frame, text="Rotas e operação", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(frame, ("Rota", "Motorista", "Veículo", "Capacidade/uso", "Situação"), self.transporte_demo, altura=12)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    # --------------------------------------------------------
    # FINANCEIRO
    # --------------------------------------------------------
    def _pagina_financeiro(self):
        page = self.paginas["Financeiro"]
        self.titulo_pagina(page, "Financeiro", "Despesas, planejamento, empenhos e estrutura para licitações")

        base = ttk.Frame(page, style="Main.TFrame")
        base.pack(fill="both", expand=True, padx=18, pady=8)
        for i in range(3):
            base.grid_columnconfigure(i, weight=1)

        self.card(base, "Orçamento previsto", "R$ 480.000", "Ano letivo", 0, 0)
        self.card(base, "Executado", "R$ 312.500", "Até o momento", 0, 1)
        self.card(base, "Saldo estimado", "R$ 167.500", "Projeção atual", 0, 2)

        baixo = ttk.Frame(page, style="Main.TFrame")
        baixo.pack(fill="both", expand=True, padx=18, pady=8)
        baixo.grid_columnconfigure(0, weight=1)
        baixo.grid_columnconfigure(1, weight=1)
        baixo.grid_rowconfigure(0, weight=1)

        q1 = ttk.Frame(baixo, style="Card.TFrame")
        q1.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=8)
        q2 = ttk.Frame(baixo, style="Card.TFrame")
        q2.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=8)

        ttk.Label(q1, text="Resumo Administrativo", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))
        ttk.Label(
            q1,
            text=(
                "• Controle de despesas por categoria\n"
                "• Área para notas de empenho\n"
                "• Cadastro de fornecedores\n"
                "• Estrutura aberta para licitações e contratos\n"
                "• Planejamento mensal e anual"
            ),
            background="#ffffff",
            foreground="#334155",
            font=("Segoe UI", 10),
            justify="left"
        ).pack(anchor="w", padx=14, pady=(0, 14))

        area2, _ = self.caixa_texto(
            q2,
            "Planejamento financeiro",
            "Exemplo de observação:\n\n"
            "Planejar revisão de gastos com merenda, manutenção predial, "
            "material pedagógico e transporte. Preparar módulo expansível "
            "para empenhos, processos administrativos e fornecedores.",
            largura=48,
            altura=13
        )
        area2.pack(fill="both", expand=True, padx=14, pady=(12, 14))

    # --------------------------------------------------------
    # MERENDA
    # --------------------------------------------------------
    def _pagina_merenda(self):
        page = self.paginas["Merenda e Estoque"]
        self.titulo_pagina(page, "Merenda e Estoque", "Controle de entrada, saída, validade e consumo")

        frame = ttk.Frame(page, style="Card.TFrame")
        frame.pack(fill="both", expand=True, padx=18, pady=8)
        ttk.Label(frame, text="Estoque prioritário", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))

        dados = [
            ("Arroz", "124 kg", "Mínimo", "Atenção"),
            ("Feijão", "98 kg", "Regular", "Ok"),
            ("Macarrão", "70 kg", "Regular", "Ok"),
            ("Leite", "35 caixas", "Baixo", "Atenção"),
            ("Gás", "2 unidades", "Crítico", "Prioridade"),
        ]
        tree = self.criar_tree(frame, ("Item", "Quantidade", "Nível", "Situação"), dados, altura=12)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    # --------------------------------------------------------
    # INFRAESTRUTURA
    # --------------------------------------------------------
    def _pagina_infraestrutura(self):
        page = self.paginas["Infraestrutura e Manutenção"]
        self.titulo_pagina(page, "Infraestrutura e Manutenção", "Salas, equipamentos, chamados e prioridades")

        frame = ttk.Frame(page, style="Card.TFrame")
        frame.pack(fill="both", expand=True, padx=18, pady=8)
        ttk.Label(frame, text="Demandas de manutenção", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))

        dados = [
            ("Sala 03", "Ventilador", "Troca", "Média"),
            ("Biblioteca", "Iluminação", "Revisão elétrica", "Alta"),
            ("Banheiro B", "Torneira", "Conserto", "Baixa"),
            ("Pátio", "Piso", "Avaliação", "Média"),
            ("Acesso principal", "Rampa", "Adequação", "Alta"),
        ]
        tree = self.criar_tree(frame, ("Setor", "Item", "Serviço", "Prioridade"), dados, altura=12)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    # --------------------------------------------------------
    # MODELOS
    # --------------------------------------------------------
    def _pagina_modelos(self):
        page = self.paginas["Modelos Oficiais"]
        self.titulo_pagina(page, "Modelos Oficiais", "Biblioteca institucional de ofícios, declarações, memorandos e formulários")

        base = ttk.Frame(page, style="Main.TFrame")
        base.pack(fill="both", expand=True, padx=18, pady=8)
        base.grid_columnconfigure(0, weight=2)
        base.grid_columnconfigure(1, weight=3)
        base.grid_rowconfigure(0, weight=1)

        lista = ttk.Frame(base, style="Card.TFrame")
        lista.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=8)
        editor = ttk.Frame(base, style="Card.TFrame")
        editor.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=8)

        ttk.Label(lista, text="Biblioteca de modelos", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(lista, ("Modelo", "Setor"), self.modelos_demo, altura=14)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        ttk.Label(editor, text="Pré-visualização do modelo", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))
        area = ScrolledText(editor, wrap="word", font=("Segoe UI", 10))
        area.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        area.insert(
            "1.0",
            "MODELO DE OFÍCIO\n\n"
            "À ______________________________________\n\n"
            "Assunto: _______________________________________________\n\n"
            "Venho por meio deste...\n\n"
            "Atenciosamente,\n\n"
            "______________________________________\n"
            "Escola Enéas Ferreira Nobre"
        )

    # --------------------------------------------------------
    # ARQUIVO DIGITAL
    # --------------------------------------------------------
    def _pagina_arquivo(self):
        page = self.paginas["Arquivo Escolar Digital"]
        self.titulo_pagina(page, "Arquivo Escolar Digital", "Digitalização, preservação documental e acervo escolar")

        topo = ttk.Frame(page, style="Main.TFrame")
        topo.pack(fill="x", padx=18, pady=8)

        ttk.Button(topo, text="Registrar digitalização", command=lambda: self._msg("Digitalização", "Na versão real, este botão abrirá o fluxo completo de escaneamento e indexação.")).pack(side="left", padx=4)
        ttk.Button(topo, text="Importar PDF", command=lambda: self._msg("Importação", "Na versão real, este botão anexará PDFs ao arquivo escolar digital.")).pack(side="left", padx=4)
        ttk.Button(topo, text="Consultar acervo", command=lambda: self._msg("Consulta", "Na versão real, esta ação filtrará por nome, ano, pasta e tipo documental.")).pack(side="left", padx=4)

        base = ttk.Frame(page, style="Main.TFrame")
        base.pack(fill="both", expand=True, padx=18, pady=8)
        base.grid_columnconfigure(0, weight=3)
        base.grid_columnconfigure(1, weight=2)
        base.grid_rowconfigure(0, weight=1)

        acervo = ttk.Frame(base, style="Card.TFrame")
        acervo.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=8)
        diretrizes = ttk.Frame(base, style="Card.TFrame")
        diretrizes.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=8)

        ttk.Label(acervo, text="Acervo digital registrado", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))
        tree = self.criar_tree(acervo, ("Pasta", "Descrição", "Formato", "Situação"), self.arquivo_demo, altura=14)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        ttk.Label(diretrizes, text="Diretrizes do Arquivo Escolar", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))
        texto = (
            "• Digitalizar pastas históricas e atuais\n"
            "• Anexar documentos por aluno e por categoria\n"
            "• Preservar a memória escolar contra perda física\n"
            "• Indexar por nome, ano, turma, responsável e tipo documental\n"
            "• Manter cópias de segurança do acervo"
        )
        ttk.Label(diretrizes, text=texto, background="#ffffff", foreground="#334155", font=("Segoe UI", 10), justify="left").pack(anchor="w", padx=14, pady=(0, 14))

        area, _ = self.caixa_texto(
            diretrizes,
            "Escaneamento e scanners",
            "A plataforma foi pensada para receber PDFs e imagens digitalizadas "
            "por scanner compatível com a secretaria escolar, permitindo o "
            "arquivamento seguro das pastas físicas de matrícula, transferências "
            "e históricos. Na fase real, esta área poderá registrar lote de "
            "digitalização, operador, data, qualidade e conferência do arquivo.",
            largura=45,
            altura=11
        )
        area.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    # --------------------------------------------------------
    # USUÁRIOS
    # --------------------------------------------------------
    def _pagina_usuarios(self):
        page = self.paginas["Usuários e Permissões"]
        self.titulo_pagina(page, "Usuários e Permissões", "Hierarquia administrativa por perfil de acesso")

        frame = ttk.Frame(page, style="Card.TFrame")
        frame.pack(fill="both", expand=True, padx=18, pady=8)
        ttk.Label(frame, text="Perfis institucionais", style="CardTitle.TLabel").pack(anchor="w", padx=14, pady=(12, 10))

        dados = [
            ("Diretora", "Acesso total", "Gestão completa"),
            ("Vice-direção", "Acesso amplo", "Gestão e apoio executivo"),
            ("Coordenação", "Pedagógico e inclusão", "Acompanhamento escolar"),
            ("Secretaria", "Cadastros e documentos", "Matrícula e arquivo"),
            ("Professor", "Turmas e registros", "Uso restrito"),
            ("Apoio administrativo", "Setores específicos", "Uso controlado"),
        ]
        tree = self.criar_tree(frame, ("Perfil", "Permissão", "Escopo"), dados, altura=12)
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    # --------------------------------------------------------
    # UTILIDADES
    # --------------------------------------------------------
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

            bat_path = desktop / "ABRIR_SIGE_EFN.bat"

            conteudo = f'''@echo off
title SIGE-EFN
cd /d "{script_path.parent}"
"{python_exe}" "{script_path}"
'''
            bat_path.write_text(conteudo, encoding="utf-8")
            self._msg("Atalho criado", f"Atalho criado com sucesso na Área de Trabalho:\n\n{bat_path}")
        except Exception as e:
            self._msg("Erro", f"Não foi possível criar o atalho.\n\n{e}")


if __name__ == "__main__":
    app = SIGEEFNDemo()
    app.mainloop()