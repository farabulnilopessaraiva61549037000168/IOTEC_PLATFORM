import sys
import traceback
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText


# ============================================================
# COMPONENTES DE BASE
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
        largura = min(max(event.width, 1060), 1380)
        self.canvas.itemconfigure(self.inner_id, width=largura)

    def _on_mousewheel(self, event):
        try:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except Exception:
            pass


class ExecutiveCard(tk.Frame):
    def __init__(self, parent, title, value, subtitle="", accent="#fbbf24", width=240, height=110):
        super().__init__(
            parent,
            bg="#0f172a",
            bd=0,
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
            text=title,
            bg="#0f172a",
            fg="#94a3b8",
            font=("Segoe UI", 8, "bold"),
            anchor="w",
            justify="left",
            wraplength=width - 45
        ).pack(side="left", fill="x", expand=True)

        tk.Label(
            self,
            text=value,
            bg="#0f172a",
            fg="#f8fafc",
            font=("Segoe UI", 18, "bold"),
            anchor="w",
            justify="left",
            wraplength=width - 24
        ).pack(fill="x", padx=12)

        tk.Label(
            self,
            text=subtitle,
            bg="#0f172a",
            fg="#64748b",
            font=("Segoe UI", 8),
            anchor="w",
            justify="left",
            wraplength=width - 24
        ).pack(fill="x", padx=12, pady=(5, 10))


class PanelBox(tk.Frame):
    def __init__(self, parent, title, subtitle="", height=240):
        super().__init__(
            parent,
            bg="#0f172a",
            bd=0,
            highlightthickness=1,
            highlightbackground="#1f2937",
            highlightcolor="#1f2937"
        )

        head = tk.Frame(self, bg="#0f172a")
        head.pack(fill="x", padx=14, pady=(12, 8))

        tk.Label(
            head,
            text=title,
            bg="#0f172a",
            fg="#f8fafc",
            font=("Segoe UI", 11, "bold"),
            anchor="w"
        ).pack(anchor="w")

        if subtitle:
            tk.Label(
                head,
                text=subtitle,
                bg="#0f172a",
                fg="#94a3b8",
                font=("Segoe UI", 8),
                anchor="w",
                justify="left",
                wraplength=820
            ).pack(anchor="w", pady=(3, 0))

        self.body = tk.Frame(self, bg="#0f172a", height=height)
        self.body.pack(fill="both", expand=True, padx=12, pady=(0, 12))


class ReadOnlyText(tk.Frame):
    def __init__(self, parent, text, height=10):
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
        area.insert("1.0", text)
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
# APLICAÇÃO PRINCIPAL
# ============================================================

class IOTECWarRoomV4(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("IOTEC | WAR ROOM CONCIERGE GOV V4")
        self.configure(bg="#020617")

        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        ww = int(sw * 0.88)
        wh = int(sh * 0.88)
        px = (sw - ww) // 2
        py = (sh - wh) // 2

        self.geometry(f"{ww}x{wh}+{px}+{py}")
        self.minsize(1320, 820)
        self.fullscreen = False
        self.label_hora = None

        self._dados()
        self._layout_principal()
        self._criar_paginas()
        self.mostrar_pagina("WAR ROOM")
        self.atualizar_relogio()

        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", self.sair_fullscreen)

    # --------------------------------------------------------
    # DADOS
    # --------------------------------------------------------
    def _dados(self):
        self.empresa = "IOTEC"
        self.municipio = "Ibicuitinga - Ceará"

        self.kpis = [
            ("STATUS FISCAL", "ESTÁVEL", "Leitura executiva do caixa municipal", "#22c55e"),
            ("RISCO JURÍDICO", "3 ALERTAS", "1 ocorrência em nível crítico", "#ef4444"),
            ("DEPENDÊNCIA DE REPASSES", "78%", "Concentração elevada de transferências", "#f59e0b"),
            ("RECEITA PRÓPRIA", "22%", "Participação simulada da arrecadação local", "#38bdf8"),
            ("FOLHA", "EM DIA", "Sem atraso previsto no cenário atual", "#a78bfa"),
            ("ARRECADAÇÃO", "MONITORADA", "Conciliação ativa por setor", "#14b8a6"),
            ("LICITAÇÕES", "6 ATIVAS", "2 contratos exigem observação", "#fb7185"),
            ("MODO DO SISTEMA", "CONCIERGE ATIVO", "IA interna em leitura e triagem", "#fbbf24"),
        ]

        self.alertas = [
            ("Jurídico", "Passivo antigo requer vigilância preventiva", "ALTO"),
            ("Arrecadação", "Conciliação recomendada em fluxo de taxas", "MÉDIO"),
            ("Licitação", "2 vigências próximas do vencimento", "MÉDIO"),
            ("Contabilidade", "Pressão futura de caixa sob observação", "MÉDIO"),
            ("Gabinete", "Dependência de transferências permanece elevada", "ALTO"),
            ("Controladoria", "Revisão documental sugerida em eixo sensível", "MÉDIO"),
        ]

        self.receitas = [
            ("ISS", "Receita Própria", "Serviços"),
            ("IPTU", "Receita Própria", "Tributação urbana"),
            ("ITBI", "Receita Própria", "Transmissão de bens"),
            ("Taxas / Alvarás", "Receita Própria", "Poder de polícia e serviços"),
            ("FPM", "Transferência", "Repasse constitucional"),
            ("FUNDEB", "Transferência", "Educação"),
            ("ICMS - cota-parte", "Transferência", "Repasse estadual"),
            ("IPVA - cota-parte", "Transferência", "Repasse estadual"),
            ("Convênios / Programas", "Transferência", "Recursos vinculados"),
        ]

        self.modulos = [
            ("NÚCLEO CONCIERGE", "Leitura automática, priorização e consultoria"),
            ("PAINEL DO PREFEITO", "Visão executiva central da gestão"),
            ("EIXO FISCAL", "Receitas, despesas, percentuais e pressão de caixa"),
            ("ARRECADAÇÃO", "Conciliação, rastreabilidade e integridade"),
            ("RH", "Folha, vínculos, alertas de pessoal"),
            ("LICITAÇÃO", "Contratos, prazos e processos"),
            ("JURÍDICO", "Passivos, risco legal e execuções"),
            ("CONTROLADORIA", "Conformidade, prevenção e blindagem"),
            ("SALA DE CRISE", "Comando de resposta para eventos críticos"),
            ("TRANSPARÊNCIA", "Acompanhamento institucional"),
        ]

        self.precos = [
            ("PLANO EXECUTIVE BASE", "Centro de comando institucional", "R$ 25.000 a R$ 45.000"),
            ("PLANO GESTÃO INTEGRADA", "Módulos centrais + eixo fiscal", "R$ 50.000 a R$ 110.000"),
            ("PLANO CONCIERGE INTELIGENTE", "IA interna + auditoria + observação", "R$ 120.000 a R$ 300.000"),
            ("IMPLANTAÇÃO PREMIUM", "Entrega parametrizada e ativação", "Sob escopo"),
            ("SUSTENTAÇÃO MENSAL", "Suporte, evolução e manutenção", "R$ 3.000 a R$ 20.000/mês"),
        ]

        self.consultoria_texto = (
            "LEITURA AUTOMÁTICA DO SISTEMA\n\n"
            "1. O município precisa manter observação permanente sobre a dependência de transferências.\n"
            "2. A arrecadação própria deve ser acompanhada com foco em consistência, rastreabilidade e evolução.\n"
            "3. O eixo jurídico-financeiro precisa operar com leitura antecipada para evitar surpresa institucional.\n"
            "4. Gabinete, contabilidade, arrecadação, jurídico e controladoria devem funcionar como estrutura integrada.\n"
            "5. O sistema foi concebido para entregar leitura pronta, priorização e orientação ao gestor.\n\n"
            "A lógica do concierge é simples:\n"
            "o gestor não procura informação dispersa;\n"
            "o sistema entrega o município em formato de comando."
        )

        self.briefing_texto = (
            "BRIEFING EXECUTIVO DO DIA\n\n"
            "• Situação fiscal permanece sob controle observacional.\n"
            "• Dependência de repasses segue como eixo estrutural relevante.\n"
            "• Há recomendações de vigilância no jurídico e na arrecadação.\n"
            "• Licitações sensíveis devem ser observadas com antecedência.\n"
            "• O sistema recomenda manutenção da controladoria como camada de blindagem.\n\n"
            "Resultado esperado:\n"
            "mais previsibilidade,\n"
            "menos ruído,\n"
            "melhor capacidade de decisão."
        )

        self.implantacao_texto = (
            "IMPLANTAÇÃO CONCIERGE PREMIUM\n\n"
            "FASE 1 — ENTREGA INSTITUCIONAL\n"
            "• ambiente executivo pronto\n"
            "• painéis e identidade premium\n"
            "• visão comercial e técnica consolidada\n\n"
            "FASE 2 — PARAMETRIZAÇÃO\n"
            "• setores liberados conforme contrato\n"
            "• acessos e perfis definidos\n"
            "• menus personalizados por cliente\n\n"
            "FASE 3 — OPERAÇÃO PRIVADA\n"
            "• usuários por setor\n"
            "• observação automática ativa\n"
            "• trilha de auditoria e logs\n\n"
            "FASE 4 — INTEGRAÇÃO REAL\n"
            "• conexão com dados autorizados\n"
            "• segurança institucional\n"
            "• uso remoto controlado\n"
            "• monitoramento contínuo"
        )

        self.seguranca_texto = (
            "SEGURANÇA INSTITUCIONAL\n\n"
            "A operação real deve trabalhar com:\n"
            "• autenticação individual por usuário\n"
            "• perfis de acesso por função\n"
            "• criptografia de tráfego\n"
            "• logs completos de uso\n"
            "• separação entre visualização e edição\n"
            "• isolamento por cliente / município\n"
            "• backups e recuperação\n"
            "• núcleo privado e fechado\n\n"
            "A demonstração pode ser local.\n"
            "O ambiente real deve ser privado, seguro e controlado."
        )

    # --------------------------------------------------------
    # LAYOUT PRINCIPAL
    # --------------------------------------------------------
    def _layout_principal(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.header = tk.Frame(self, bg="#020617", height=72)
        self.header.grid(row=0, column=0, columnspan=2, sticky="nsew")
        self.header.grid_columnconfigure(1, weight=1)

        self.top_status = tk.Frame(self, bg="#0b1220", height=40)
        self.top_status.grid(row=1, column=0, columnspan=2, sticky="nsew")
        self.top_status.grid_columnconfigure(6, weight=1)

        self.sidebar = tk.Frame(self, bg="#0f172a", width=300)
        self.sidebar.grid(row=2, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.main = tk.Frame(self, bg="#08111f")
        self.main.grid(row=2, column=1, sticky="nsew")
        self.main.grid_rowconfigure(0, weight=1)
        self.main.grid_columnconfigure(0, weight=1)

        self._montar_header()
        self._montar_statusbar()
        self._montar_sidebar()

    def _montar_header(self):
        left = tk.Frame(self.header, bg="#020617")
        left.grid(row=0, column=0, sticky="w", padx=18, pady=10)

        tk.Label(
            left,
            text="IOTEC | WAR ROOM CONCIERGE GOV V4",
            bg="#020617",
            fg="#f8fafc",
            font=("Segoe UI", 16, "bold"),
            anchor="w"
        ).pack(anchor="w")

        tk.Label(
            left,
            text="Centro de comando municipal | observação contínua | consultoria automática avançada",
            bg="#020617",
            fg="#94a3b8",
            font=("Segoe UI", 9),
            anchor="w"
        ).pack(anchor="w", pady=(2, 0))

        right = tk.Frame(self.header, bg="#020617")
        right.grid(row=0, column=1, sticky="e", padx=18, pady=10)

        tk.Label(
            right,
            text=f"Município demonstrativo: {self.municipio}",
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

    def _status_pill(self, parent, text, fg="#e5e7eb", bg="#111827"):
        lbl = tk.Label(
            parent,
            text=text,
            bg=bg,
            fg=fg,
            font=("Segoe UI", 8, "bold"),
            padx=8,
            pady=5
        )
        lbl.pack(side="left", padx=5, pady=5)

    def _montar_statusbar(self):
        self._status_pill(self.top_status, "WAR ROOM ONLINE", fg="#22c55e", bg="#0f172a")
        self._status_pill(self.top_status, "CONCIERGE ATIVO", fg="#fbbf24", bg="#0f172a")
        self._status_pill(self.top_status, "AUDITORIA AUTOMÁTICA", fg="#38bdf8", bg="#0f172a")
        self._status_pill(self.top_status, "AMBIENTE EXECUTIVO", fg="#c4b5fd", bg="#0f172a")
        self._status_pill(self.top_status, "MÓDULOS FLEXÍVEIS", fg="#fb7185", bg="#0f172a")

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
            text="NÚCLEO EXECUTIVO",
            bg="#0f172a",
            fg="#f8fafc",
            font=("Segoe UI", 13, "bold"),
            anchor="w"
        ).pack(fill="x", padx=15, pady=(18, 4))

        tk.Label(
            self.sidebar,
            text="Sistema premium de comando e consultoria",
            bg="#0f172a",
            fg="#94a3b8",
            font=("Segoe UI", 8),
            anchor="w"
        ).pack(fill="x", padx=15, pady=(0, 14))

        for nome in [
            "WAR ROOM",
            "PAINEL DO PREFEITO",
            "EIXO FISCAL",
            "MÓDULOS",
            "CONSULTORIA IA",
            "IMPLANTAÇÃO",
            "SEGURANÇA",
            "COMANDA DE PREÇOS",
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
            "PAINEL DO PREFEITO",
            "EIXO FISCAL",
            "MÓDULOS",
            "CONSULTORIA IA",
            "IMPLANTAÇÃO",
            "SEGURANÇA",
            "COMANDA DE PREÇOS",
        ]

        self.paginas = {}
        for nome in nomes:
            frame = ScrollablePage(self.main, bg="#08111f")
            frame.grid(row=0, column=0, sticky="nsew")
            self.paginas[nome] = frame

        self._pagina_war_room()
        self._pagina_prefeito()
        self._pagina_fiscal()
        self._pagina_modulos()
        self._pagina_consultoria()
        self._pagina_implantacao()
        self._pagina_seguranca()
        self._pagina_precos()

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
            wraplength=1150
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
    def _pagina_war_room(self):
        page = self.paginas["WAR ROOM"]
        self._titulo_pagina(
            page,
            "WAR ROOM",
            "Command center premium com leitura executiva, alertas centrais, briefing institucional e aparência de sistema de alto valor."
        )

        cards = tk.Frame(page.inner, bg="#08111f")
        cards.pack(fill="x", padx=16, pady=6)

        for i, (t, v, s, c) in enumerate(self.kpis):
            row = i // 4
            col = i % 4
            card = ExecutiveCard(cards, t, v, s, accent=c, width=240, height=110)
            card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
            cards.grid_columnconfigure(col, weight=1)

        linha1 = tk.Frame(page.inner, bg="#08111f")
        linha1.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha1,
            "CONSULTORIA AUTOMÁTICA",
            "Leitura produzida pela IA interna com foco na alta gestão.",
            height=280
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ReadOnlyText(left.body, self.consultoria_texto, height=14).pack(fill="both", expand=True)

        right = PanelBox(
            linha1,
            "QUADRO DE ALERTAS",
            "Ocorrências sensíveis para observação imediata.",
            height=280
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        tree = self._tree_dark(right.body, ("SETOR", "OCORRÊNCIA", "NÍVEL"), self.alertas, altura=8)
        tree.pack(fill="both", expand=True)

        linha2 = tk.Frame(page.inner, bg="#08111f")
        linha2.pack(fill="both", expand=True, padx=16, pady=(6, 18))

        center = PanelBox(
            linha2,
            "COMANDOS EXECUTIVOS",
            "Ações rápidas para navegação entre os eixos centrais do ecossistema.",
            height=120
        )
        center.pack(fill="x", expand=True)

        bar = tk.Frame(center.body, bg="#0f172a")
        bar.pack(fill="x", pady=8)

        ActionButton(bar, "Abrir Painel do Prefeito", command=lambda: self.mostrar_pagina("PAINEL DO PREFEITO"), primary=True).pack(side="left", padx=6)
        ActionButton(bar, "Abrir Eixo Fiscal", command=lambda: self.mostrar_pagina("EIXO FISCAL")).pack(side="left", padx=6)
        ActionButton(bar, "Abrir Consultoria IA", command=lambda: self.mostrar_pagina("CONSULTORIA IA")).pack(side="left", padx=6)
        ActionButton(bar, "Abrir Comanda de Preços", command=lambda: self.mostrar_pagina("COMANDA DE PREÇOS")).pack(side="left", padx=6)

    def _pagina_prefeito(self):
        page = self.paginas["PAINEL DO PREFEITO"]
        self._titulo_pagina(
            page,
            "PAINEL DO PREFEITO",
            "Visão central e estratégica da máquina pública: o gestor enxerga tudo o que importa sem operar os setores."
        )

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(linha, "BRIEFING EXECUTIVO", "Resumo pronto para leitura direta do gestor.", height=300)
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ReadOnlyText(left.body, self.briefing_texto, height=14).pack(fill="both", expand=True)

        right = PanelBox(linha, "AÇÕES PRIORITÁRIAS", "Recomendações automáticas do núcleo interno.", height=300)
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        ReadOnlyText(
            right.body,
            "1. Reforçar a integração entre gabinete, contabilidade e jurídico.\n"
            "2. Manter observação constante da arrecadação própria.\n"
            "3. Antecipar leitura do eixo jurídico-financeiro.\n"
            "4. Consolidar a controladoria como blindagem institucional.\n"
            "5. Observar licitações sensíveis com antecedência suficiente.\n\n"
            "Resultado: mais tranquilidade administrativa e mais previsibilidade.",
            height=14
        ).pack(fill="both", expand=True)

    def _pagina_fiscal(self):
        page = self.paginas["EIXO FISCAL"]
        self._titulo_pagina(
            page,
            "EIXO FISCAL",
            "Centro de leitura das entradas, saídas, percentuais, pressão de caixa e dependência estrutural de transferências."
        )

        cards = tk.Frame(page.inner, bg="#08111f")
        cards.pack(fill="x", padx=16, pady=6)

        fiscal_cards = [
            ("RECEITA PRÓPRIA", "22%", "Participação simulada", "#38bdf8"),
            ("TRANSFERÊNCIAS", "78%", "Dependência simulada", "#f59e0b"),
            ("EQUILÍBRIO OPERACIONAL", "CONTROLADO", "Sem colapso previsto", "#22c55e"),
            ("PRESSÃO DA FOLHA", "MODERADA", "Acompanhamento recomendado", "#a78bfa"),
        ]

        for i, (t, v, s, c) in enumerate(fiscal_cards):
            card = ExecutiveCard(cards, t, v, s, accent=c, width=250, height=112)
            card.grid(row=0, column=i, padx=6, pady=6, sticky="nsew")
            cards.grid_columnconfigure(i, weight=1)

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(linha, "FONTES DE RECEITA", "Relação estrutural das entradas municipais.", height=320)
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        tree = self._tree_dark(left.body, ("FONTE", "GRUPO", "DESCRIÇÃO"), self.receitas, altura=9)
        tree.pack(fill="both", expand=True)

        right = PanelBox(linha, "LEITURA FISCAL AUTOMÁTICA", "Interpretação do sistema sobre o comportamento do caixa.", height=320)
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        ReadOnlyText(
            right.body,
            "O sistema deve responder em linguagem executiva:\n\n"
            "• quanto entrou;\n"
            "• de onde entrou;\n"
            "• quanto saiu;\n"
            "• onde a máquina está sendo pressionada;\n"
            "• se existe sobra operacional;\n"
            "• se o município depende demais de repasses.\n\n"
            "O diferencial premium é transformar números em visão de governo.",
            height=14
        ).pack(fill="both", expand=True)

    def _pagina_modulos(self):
        page = self.paginas["MÓDULOS"]
        self._titulo_pagina(
            page,
            "MÓDULOS",
            "Ecossistema modular: o cliente ativa, expande ou reduz de acordo com a necessidade institucional."
        )

        box = PanelBox(
            page.inner,
            "ARQUITETURA MODULAR",
            "Cada módulo pode ser contratado, ativado ou retirado conforme o escopo e a maturidade da operação.",
            height=380
        )
        box.pack(fill="both", expand=True, padx=16, pady=6)
        tree = self._tree_dark(box.body, ("MÓDULO", "FUNÇÃO"), self.modulos, altura=10)
        tree.pack(fill="both", expand=True)

    def _pagina_consultoria(self):
        page = self.paginas["CONSULTORIA IA"]
        self._titulo_pagina(
            page,
            "CONSULTORIA IA",
            "IA interna do sistema atuando como concierge institucional, observador automático e consultoria profissional avançada."
        )

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(linha, "MOTOR CONCIERGE", "Camada que observa, interpreta, prioriza e aconselha.", height=320)
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ReadOnlyText(
            left.body,
            "O concierge automático deve:\n\n"
            "• observar continuamente a gestão;\n"
            "• detectar sinais de vulnerabilidade;\n"
            "• produzir leitura resumida;\n"
            "• aconselhar tecnicamente;\n"
            "• reduzir ruído administrativo;\n"
            "• entregar o município em formato de comando.",
            height=14
        ).pack(fill="both", expand=True)

        right = PanelBox(linha, "RESULTADO ESPERADO", "O gestor recebe estrutura pronta e leitura executiva sem esforço operacional pesado.", height=320)
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        ReadOnlyText(
            right.body,
            "O sistema precisa agir como serviço premium:\n\n"
            "• leitura pronta;\n"
            "• auditoria automatizada;\n"
            "• centro de observações;\n"
            "• consultoria embarcada;\n"
            "• comandos executivos claros;\n"
            "• interface com cara de solução cara.",
            height=14
        ).pack(fill="both", expand=True)

    def _pagina_implantacao(self):
        page = self.paginas["IMPLANTAÇÃO"]
        self._titulo_pagina(
            page,
            "IMPLANTAÇÃO",
            "Entrega concierge: o cliente recebe o centro de comando pronto para uso e evolução."
        )

        box = PanelBox(page.inner, "MODELO DE IMPLANTAÇÃO PREMIUM", "Fluxo de entrega, ativação e maturação institucional.", height=400)
        box.pack(fill="both", expand=True, padx=16, pady=6)
        ReadOnlyText(box.body, self.implantacao_texto, height=16).pack(fill="both", expand=True)

    def _pagina_seguranca(self):
        page = self.paginas["SEGURANÇA"]
        self._titulo_pagina(
            page,
            "SEGURANÇA",
            "Núcleo privado, fechado e adequado à futura integração com dados sensíveis do município."
        )

        box = PanelBox(page.inner, "SEGURANÇA INSTITUCIONAL", "Proteção do ambiente real de operação.", height=400)
        box.pack(fill="both", expand=True, padx=16, pady=6)
        ReadOnlyText(box.body, self.seguranca_texto, height=16).pack(fill="both", expand=True)

    def _pagina_precos(self):
        page = self.paginas["COMANDA DE PREÇOS"]
        self._titulo_pagina(
            page,
            "COMANDA DE PREÇOS",
            "Estrutura comercial premium para apresentação institucional do ecossistema."
        )

        box = PanelBox(page.inner, "TABELA COMERCIAL", "Planos referenciais para demonstração da solução.", height=380)
        box.pack(fill="both", expand=True, padx=16, pady=6)
        tree = self._tree_dark(box.body, ("PLANO", "ENTREGA", "FAIXA"), self.precos, altura=9)
        tree.pack(fill="both", expand=True)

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
            bat_path = desktop / "ABRIR_IOTEC_WAR_ROOM_V4.bat"

            conteudo = (
                "@echo off\n"
                "title IOTEC WAR ROOM V4\n"
                f'cd /d "{script_path.parent}"\n'
                f'"{python_exe}" "{script_path}"\n'
                "pause\n"
            )
            bat_path.write_text(conteudo, encoding="utf-8")
            messagebox.showinfo("Atalho criado", f"Atalho criado com sucesso na Área de Trabalho:\n\n{bat_path}")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível criar o atalho.\n\n{e}")


def main():
    app = IOTECWarRoomV4()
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