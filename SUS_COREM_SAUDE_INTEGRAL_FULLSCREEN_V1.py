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
        largura = min(max(event.width, 1180), 1500)
        self.canvas.itemconfigure(self.inner_id, width=largura)

    def _on_mousewheel(self, event):
        try:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except Exception:
            pass


class KpiCard(tk.Frame):
    def __init__(self, parent, titulo, valor, subtitulo="", accent="#fbbf24", width=240, height=118):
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

        head = tk.Frame(self, bg="#0f172a")
        head.pack(fill="x", padx=12, pady=(10, 5))

        tk.Frame(head, bg=accent, width=8, height=8).pack(side="left", padx=(0, 7))
        tk.Label(
            head,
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
    def __init__(self, parent, titulo, subtitulo="", height=240):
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

class SUSCoremSaudeIntegral(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("SUS COREM | SAÚDE INTEGRAL FULLSCREEN")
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
        self.mostrar_pagina("CENTRO DE COMANDO")
        self.atualizar_relogio()

        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", self.sair_fullscreen)

    # --------------------------------------------------------
    # DADOS
    # --------------------------------------------------------
    def _dados(self):
        self.municipio = "Ibicuitinga - Ceará"

        self.kpis = [
            ("SECRETARIA", "NÚCLEO CENTRAL", "Cérebro do ecossistema de saúde", "#22c55e"),
            ("PSFs / TERRITÓRIO", "MONITORADOS", "Cobertura de campo e atenção básica", "#38bdf8"),
            ("REGULAÇÃO", "ATIVA", "Filas, exames, cirurgias e encaminhamentos", "#f59e0b"),
            ("PACIENTES SENSÍVEIS", "PRIORIDADE", "Oncologia, hemodiálise, TARV e crônicos graves", "#ef4444"),
            ("IDOSOS / GERIATRIA", "EIXO CRÍTICO", "Fragilidade, visitas e risco assistencial", "#a78bfa"),
            ("DIABETES / INSULINA", "OBSERVAÇÃO", "Tipo 1, tipo 2, insumos e continuidade", "#14b8a6"),
            ("VIGILÂNCIA", "AMPLIADA", "IST, dengue, chagas e surtos", "#fb7185"),
            ("CRISE SANITÁRIA", "MONITORADA", "Capacidade, colapso e calamidade", "#fbbf24"),
        ]

        self.alertas = [
            ("Regulação", "Fila de procedimentos especializados exige acompanhamento fino", "ALTO"),
            ("Diabetes", "Risco de ruptura de insumos impacta continuidade terapêutica", "ALTO"),
            ("Geriatria", "Idosos frágeis demandam rastreio territorial constante", "MÉDIO"),
            ("Gestantes", "Pré-natal e alto risco exigem acompanhamento sem falha", "ALTO"),
            ("IST", "Faixa jovem requer vigilância epidemiológica agregada", "MÉDIO"),
            ("Dengue", "Sazonalidade aumenta pressão sobre a rede local", "ALTO"),
            ("Capacidade", "Estrutura hospitalar limitada exige articulação regional", "ALTO"),
        ]

        self.regulacao = [
            ("Consulta especializada", "Em fila", "Monitorar tempo de espera"),
            ("Exames de imagem", "Sensível", "Ressonância / tomografia / alta demanda"),
            ("Cirurgia SUS", "Crítico", "Risco de demora prolongada"),
            ("Policlínica", "Externo", "Dependência de agenda e convênio"),
            ("Capital / Fortaleza", "TFD", "Tratamento fora do domicílio"),
            ("Retornos", "Pendência", "Não perder seguimento"),
        ]

        self.pacientes_sensiveis = [
            ("Oncológicos", "Acompanhamento contínuo", "Alta prioridade"),
            ("Hemodiálise", "Rota externa / regional", "Alta prioridade"),
            ("Antirretrovirais", "Seguimento sigiloso e contínuo", "Alta prioridade"),
            ("Crônicos graves", "Risco assistencial elevado", "Alta prioridade"),
            ("Cirurgias pendentes", "Fila prolongada", "Prioridade variável"),
        ]

        self.territorio = [
            ("PSFs", "Atenção básica", "Cadastro, seguimento, território"),
            ("Agentes de saúde", "Coleta em campo", "Busca ativa e atualização"),
            ("Hospital / unidade mista", "Primeiro atendimento", "Limite estrutural local"),
            ("Secretaria", "Centro de decisão", "Recebe, cruza e interpreta dados"),
        ]

        self.estoque = [
            ("Insulina", "Essencial", "Risco crítico se faltar"),
            ("Insumos diabéticos", "Essencial", "Fitas, seringas, agulhas"),
            ("Vacinas", "Essencial", "Cobertura e rede de frio"),
            ("Medicamentos básicos", "Contínuo", "Consumo regular"),
            ("Medicamentos de alto custo", "Sensível", "Dependência externa / judicialização"),
        ]

        self.vigilancia = [
            ("IST", "Sífilis, HIV e outras", "Faixas etárias e padrão agregado"),
            ("Dengue", "Sazonalidade / chuva", "Risco de surto"),
            ("Dengue grave", "Casos críticos", "Risco de internação e óbito"),
            ("Doença de Chagas", "Territorial / vetorial", "Monitoramento epidemiológico"),
            ("Outros surtos", "Vigilância ampliada", "Leitura por crescimento de casos"),
        ]

        self.estrutura = [
            ("Leitos locais", "Capacidade limitada", "Monitorar saturação"),
            ("Unidade mista", "Base local", "Sem estrutura plena de hospital de alta complexidade"),
            ("Transferência regional", "Necessária", "Casos fora da capacidade local"),
            ("Capital", "Retaguarda", "Casos graves ou especializados"),
            ("Oxigênio / insumos críticos", "Estratégico", "Monitorar em crise"),
        ]

        self.concierge_texto = (
            "LEITURA EXECUTIVA DO ECOSSISTEMA DE SAÚDE\n\n"
            "1. A secretaria precisa funcionar como núcleo integrador de dados vindos do hospital, PSFs, agentes, regulação e farmácia.\n"
            "2. O sistema não pode perder pacientes dentro da espera, do retorno, do tratamento externo ou da fila de cirurgia.\n"
            "3. Idosos, diabéticos, gestantes, pacientes oncológicos, hemodiálise e antirretrovirais formam o bloco de maior sensibilidade assistencial.\n"
            "4. Estoque de insulina, insumos, vacinas e medicação de alto custo deve ser rastreado como eixo crítico.\n"
            "5. IST, dengue, chagas e surtos precisam de leitura epidemiológica agregada, territorial e sazonal.\n"
            "6. A capacidade real do município precisa ser medida para saber quando a rede entra em pressão, alerta ou colapso.\n\n"
            "O sistema deve funcionar como centro de comando, observação, consultoria e priorização."
        )

        self.secretaria_texto = (
            "SECRETARIA DE SAÚDE COMO CÉREBRO DO SISTEMA\n\n"
            "A secretaria recebe o dado da ponta, organiza, cruza, interpreta e devolve decisão.\n\n"
            "Fluxo estrutural:\n"
            "• agentes trazem informação do campo;\n"
            "• PSFs acompanham famílias, crônicos, gestantes, idosos e território;\n"
            "• hospital / unidade mista registra atendimento e limitação local;\n"
            "• regulação acompanha consultas, exames, cirurgias e encaminhamentos;\n"
            "• farmácia / estoque acompanha insumos e medicamentos;\n"
            "• vigilância observa padrões epidemiológicos.\n\n"
            "Tudo converge para a secretaria como centro de comando."
        )

        self.filas_texto = (
            "REGULAÇÃO, FILA E ESPERA ASSISTENCIAL\n\n"
            "O sistema deve rastrear:\n"
            "• quem espera por consulta;\n"
            "• quem espera por exame;\n"
            "• quem espera por cirurgia;\n"
            "• quem depende de policlínica;\n"
            "• quem depende de capital ou hospital regional;\n"
            "• há quanto tempo espera;\n"
            "• qual risco de agravamento;\n"
            "• se o retorno foi perdido.\n\n"
            "Problema central:\n"
            "o paciente não pode desaparecer dentro da espera."
        )

        self.geriatria_texto = (
            "GERIATRIA, IDOSOS E FRAGILIDADE\n\n"
            "Acompanhar idosos não é detalhe. É eixo crítico.\n\n"
            "O sistema deve considerar:\n"
            "• idosos acamados;\n"
            "• múltiplas comorbidades;\n"
            "• uso contínuo de medicação;\n"
            "• visitas e acompanhamento domiciliar;\n"
            "• risco de internação;\n"
            "• risco social / abandono;\n"
            "• fragilidade crescente.\n\n"
            "O concierge precisa destacar quem está mais vulnerável."
        )

        self.diabetes_texto = (
            "DIABETES, INSULINA E INSUMOS\n\n"
            "O sistema deve monitorar:\n"
            "• diabéticos tipo 1 e tipo 2;\n"
            "• dependência de insulina;\n"
            "• insumos (fita, seringa, agulha etc.);\n"
            "• continuidade terapêutica;\n"
            "• risco de desabastecimento;\n"
            "• risco de agravamento por interrupção.\n\n"
            "Isso exige integração entre cadastro do paciente, farmácia, estoque e seguimento clínico."
        )

        self.gestantes_texto = (
            "GESTANTES E ALTO RISCO\n\n"
            "O sistema deve acompanhar:\n"
            "• gestantes cadastradas;\n"
            "• pré-natal em dia;\n"
            "• exames pendentes;\n"
            "• gestação de alto risco;\n"
            "• encaminhamento externo;\n"
            "• risco de abandono do acompanhamento;\n"
            "• proximidade do parto;\n"
            "• necessidade de transporte / retaguarda.\n\n"
            "Essa é uma área sensível porque impacta mãe, bebê e a própria natalidade municipal."
        )

        self.vigilancia_texto = (
            "VIGILÂNCIA EPIDEMIOLÓGICA AMPLIADA\n\n"
            "O sistema deve trabalhar com dados agregados e leitura populacional.\n\n"
            "Eixos:\n"
            "• IST em jovens;\n"
            "• sífilis, HIV e outras infecções;\n"
            "• dengue e dengue grave;\n"
            "• doença de Chagas;\n"
            "• sazonalidade no período chuvoso;\n"
            "• risco de surto / boom de casos;\n"
            "• padrão territorial por área / PSF.\n\n"
            "Princípio:\n"
            "monitorar sem expor indivíduos."
        )

        self.crise_texto = (
            "CAPACIDADE, COLAPSO E CALAMIDADE\n\n"
            "O sistema deve responder:\n"
            "• até onde a rede local suporta;\n"
            "• quando entra em pressão;\n"
            "• quando entra em alerta;\n"
            "• quando começa a colapsar;\n"
            "• quando necessita intensificar transferências;\n"
            "• quando o cenário é compatível com emergência sanitária.\n\n"
            "Níveis sugeridos:\n"
            "• normal;\n"
            "• atenção;\n"
            "• alerta;\n"
            "• crítico;\n"
            "• colapso.\n\n"
            "A plataforma não decreta. Ela lê tecnicamente e orienta."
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
            text="SUS COREM | SAÚDE INTEGRAL FULLSCREEN",
            bg="#020617",
            fg="#f8fafc",
            font=("Segoe UI", 16, "bold"),
            anchor="w"
        ).pack(anchor="w")

        tk.Label(
            left,
            text="Secretaria + território + regulação + pacientes sensíveis + vigilância + crise sanitária",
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
        self._pill(self.status, "SAÚDE INTEGRAL", "#22c55e")
        self._pill(self.status, "REGULAÇÃO ATIVA", "#fbbf24")
        self._pill(self.status, "PACIENTES SENSÍVEIS", "#ef4444")
        self._pill(self.status, "VIGILÂNCIA AMPLIADA", "#38bdf8")
        self._pill(self.status, "CRISE SANITÁRIA", "#c4b5fd")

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
            text="NÚCLEO SAÚDE",
            bg="#0f172a",
            fg="#f8fafc",
            font=("Segoe UI", 13, "bold"),
            anchor="w"
        ).pack(fill="x", padx=15, pady=(18, 4))

        tk.Label(
            self.sidebar,
            text="Ecossistema municipal detalhado",
            bg="#0f172a",
            fg="#94a3b8",
            font=("Segoe UI", 8),
            anchor="w"
        ).pack(fill="x", padx=15, pady=(0, 14))

        for nome in [
            "CENTRO DE COMANDO",
            "SECRETARIA E TERRITÓRIO",
            "REGULAÇÃO E FILAS",
            "PACIENTES SENSÍVEIS",
            "IDOSOS E GERIATRIA",
            "DIABETES E INSULINA",
            "GESTANTES E PRÉ-NATAL",
            "ESTOQUE E FARMÁCIA",
            "VIGILÂNCIA EPIDEMIOLÓGICA",
            "CRISE SANITÁRIA",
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
            "CENTRO DE COMANDO",
            "SECRETARIA E TERRITÓRIO",
            "REGULAÇÃO E FILAS",
            "PACIENTES SENSÍVEIS",
            "IDOSOS E GERIATRIA",
            "DIABETES E INSULINA",
            "GESTANTES E PRÉ-NATAL",
            "ESTOQUE E FARMÁCIA",
            "VIGILÂNCIA EPIDEMIOLÓGICA",
            "CRISE SANITÁRIA",
        ]

        self.paginas = {}
        for nome in nomes:
            frame = ScrollablePage(self.main, bg="#08111f")
            frame.grid(row=0, column=0, sticky="nsew")
            self.paginas[nome] = frame

        self._pagina_centro()
        self._pagina_secretaria()
        self._pagina_regulacao()
        self._pagina_sensiveis()
        self._pagina_idosos()
        self._pagina_diabetes()
        self._pagina_gestantes()
        self._pagina_estoque()
        self._pagina_vigilancia()
        self._pagina_crise()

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
    def _pagina_centro(self):
        page = self.paginas["CENTRO DE COMANDO"]
        self._titulo_pagina(
            page,
            "CENTRO DE COMANDO",
            "Visão consolidada e densa do ecossistema de saúde municipal, sem reduzir a complexidade do domínio."
        )

        cards = tk.Frame(page.inner, bg="#08111f")
        cards.pack(fill="x", padx=16, pady=6)

        for i, (t, v, s, c) in enumerate(self.kpis):
            row = i // 4
            col = i % 4
            card = KpiCard(cards, t, v, s, c, width=240, height=118)
            card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
            cards.grid_columnconfigure(col, weight=1)

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha,
            "LEITURA EXECUTIVA DO CONCIERGE",
            "Síntese estruturante do sistema de saúde integral.",
            height=320
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ReadOnlyText(left.body, self.concierge_texto, height=16).pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "ALERTAS PRIORITÁRIOS",
            "Pontos de atenção que não podem ficar invisíveis dentro da secretaria.",
            height=320
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        tree = self._tree_dark(right.body, ("EIXO", "OCORRÊNCIA", "NÍVEL"), self.alertas, altura=9)
        tree.pack(fill="both", expand=True)

    def _pagina_secretaria(self):
        page = self.paginas["SECRETARIA E TERRITÓRIO"]
        self._titulo_pagina(
            page,
            "SECRETARIA E TERRITÓRIO",
            "A secretaria é o cérebro; PSFs, agentes, hospital e território são as camadas de coleta e execução."
        )

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha,
            "SECRETARIA COMO NÚCLEO CENTRAL",
            "Organização, cruzamento e devolução de decisão.",
            height=360
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ReadOnlyText(left.body, self.secretaria_texto, height=18).pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "TERRITÓRIO E PONTA ASSISTENCIAL",
            "Quem coleta, acompanha e abastece o cérebro do sistema.",
            height=360
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        tree = self._tree_dark(right.body, ("ESTRUTURA", "FUNÇÃO", "LEITURA"), self.territorio, altura=10)
        tree.pack(fill="both", expand=True)

    def _pagina_regulacao(self):
        page = self.paginas["REGULAÇÃO E FILAS"]
        self._titulo_pagina(
            page,
            "REGULAÇÃO E FILAS",
            "Consulta, exame, cirurgia, policlínica e capital: o paciente não pode se perder dentro da espera."
        )

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha,
            "FILA, ESPERA E ENCAMINHAMENTO",
            "Descrição do problema regulatório e do risco assistencial.",
            height=340
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ReadOnlyText(left.body, self.filas_texto, height=16).pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "ITENS DE REGULAÇÃO",
            "Blocos que exigem rastreio detalhado.",
            height=340
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        tree = self._tree_dark(right.body, ("EIXO", "STATUS", "LEITURA"), self.regulacao, altura=9)
        tree.pack(fill="both", expand=True)

    def _pagina_sensiveis(self):
        page = self.paginas["PACIENTES SENSÍVEIS"]
        self._titulo_pagina(
            page,
            "PACIENTES SENSÍVEIS",
            "Oncologia, hemodiálise, antirretrovirais e crônicos graves exigem trilha contínua e prioridade alta."
        )

        box = PanelBox(
            page.inner,
            "BLOCO DE MAIOR SENSIBILIDADE ASSISTENCIAL",
            "Pacientes que não podem perder seguimento, tratamento ou acesso.",
            height=420
        )
        box.pack(fill="both", expand=True, padx=16, pady=6)
        tree = self._tree_dark(box.body, ("GRUPO", "LEITURA", "PRIORIDADE"), self.pacientes_sensiveis, altura=10)
        tree.pack(fill="both", expand=True)

    def _pagina_idosos(self):
        page = self.paginas["IDOSOS E GERIATRIA"]
        self._titulo_pagina(
            page,
            "IDOSOS E GERIATRIA",
            "Acompanhamento de fragilidade, comorbidade, acamados, visitas, risco social e agravamento."
        )

        box = PanelBox(
            page.inner,
            "GERIATRIA E FRAGILIDADE",
            "Os idosos precisam de monitoramento próprio e mais elaborado.",
            height=380
        )
        box.pack(fill="both", expand=True, padx=16, pady=6)
        ReadOnlyText(box.body, self.geriatria_texto, height=18).pack(fill="both", expand=True)

    def _pagina_diabetes(self):
        page = self.paginas["DIABETES E INSULINA"]
        self._titulo_pagina(
            page,
            "DIABETES E INSULINA",
            "Cadastro clínico, continuidade terapêutica, insulina, insumos e risco de interrupção."
        )

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha,
            "CONTINUIDADE TERAPÊUTICA",
            "O sistema deve impedir que a falta de insulina ou insumo desorganize o cuidado.",
            height=340
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ReadOnlyText(left.body, self.diabetes_texto, height=16).pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "ESTOQUES RELACIONADOS",
            "Itens indispensáveis ao cuidado contínuo.",
            height=340
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        tree = self._tree_dark(right.body, ("ITEM", "NATUREZA", "LEITURA"), self.estoque[:2], altura=8)
        tree.pack(fill="both", expand=True)

    def _pagina_gestantes(self):
        page = self.paginas["GESTANTES E PRÉ-NATAL"]
        self._titulo_pagina(
            page,
            "GESTANTES E PRÉ-NATAL",
            "Pré-natal, exames, alto risco, encaminhamento e proteção da linha materno-infantil."
        )

        box = PanelBox(
            page.inner,
            "GESTAÇÃO E ALTO RISCO",
            "Acompanhamento sensível e contínuo para não perder tempo clínico.",
            height=380
        )
        box.pack(fill="both", expand=True, padx=16, pady=6)
        ReadOnlyText(box.body, self.gestantes_texto, height=18).pack(fill="both", expand=True)

    def _pagina_estoque(self):
        page = self.paginas["ESTOQUE E FARMÁCIA"]
        self._titulo_pagina(
            page,
            "ESTOQUE E FARMÁCIA",
            "Medicamentos, vacinas, insulina, insumos e itens de alto custo precisam ser rastreados como eixo crítico."
        )

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha,
            "ITENS CRÍTICOS DE ESTOQUE",
            "O que não pode faltar sem impactar diretamente a assistência.",
            height=340
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        tree = self._tree_dark(left.body, ("ITEM", "NATUREZA", "LEITURA"), self.estoque, altura=9)
        tree.pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "LÓGICA DA FARMÁCIA",
            "Entrada, saída, validade, continuidade e risco de ruptura.",
            height=340
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        ReadOnlyText(
            right.body,
            "A farmácia não é um apêndice.\n\n"
            "Ela é um eixo vital do sistema.\n\n"
            "O módulo deve acompanhar:\n"
            "• entrada;\n"
            "• saída;\n"
            "• consumo;\n"
            "• validade;\n"
            "• cobertura;\n"
            "• ruptura;\n"
            "• vínculo com paciente sensível e grupos prioritários.",
            height=16
        ).pack(fill="both", expand=True)

    def _pagina_vigilancia(self):
        page = self.paginas["VIGILÂNCIA EPIDEMIOLÓGICA"]
        self._titulo_pagina(
            page,
            "VIGILÂNCIA EPIDEMIOLÓGICA",
            "IST, dengue, chagas, surtos e sazonalidade: leitura agregada, territorial e preventiva."
        )

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha,
            "VIGILÂNCIA AMPLIADA",
            "Dados agregados, padrão territorial e leitura de crescimento.",
            height=360
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ReadOnlyText(left.body, self.vigilancia_texto, height=18).pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "EIXOS EPIDEMIOLÓGICOS",
            "Doenças e padrões que exigem monitoramento constante.",
            height=360
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        tree = self._tree_dark(right.body, ("EIXO", "LEITURA", "FOCO"), self.vigilancia, altura=10)
        tree.pack(fill="both", expand=True)

    def _pagina_crise(self):
        page = self.paginas["CRISE SANITÁRIA"]
        self._titulo_pagina(
            page,
            "CRISE SANITÁRIA",
            "Capacidade hospitalar, saturação, transferência, colapso e cenários compatíveis com emergência sanitária."
        )

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha,
            "CAPACIDADE, PRESSÃO E COLAPSO",
            "A rede local precisa saber até onde suporta antes de quebrar.",
            height=360
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ReadOnlyText(left.body, self.crise_texto, height=18).pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "LIMITES ESTRUTURAIS",
            "O sistema precisa saber o que a rede municipal suporta de fato.",
            height=360
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        tree = self._tree_dark(right.body, ("ITEM", "STATUS", "LEITURA"), self.estrutura, altura=10)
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
            bat_path = desktop / "ABRIR_SUS_COREM_SAUDE_INTEGRAL.bat"

            conteudo = (
                "@echo off\n"
                "title SUS COREM SAUDE INTEGRAL\n"
                f'cd /d "{script_path.parent}"\n'
                f'"{python_exe}" "{script_path}"\n'
                "pause\n"
            )
            bat_path.write_text(conteudo, encoding="utf-8")
            messagebox.showinfo("Atalho criado", f"Atalho criado com sucesso na Área de Trabalho:\n\n{bat_path}")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível criar o atalho.\n\n{e}")


def main():
    app = SUSCoremSaudeIntegral()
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