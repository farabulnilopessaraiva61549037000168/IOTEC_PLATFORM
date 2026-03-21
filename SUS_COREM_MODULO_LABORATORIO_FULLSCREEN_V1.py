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
# APLICAÇÃO PRINCIPAL
# ============================================================

class SUSCoremModuloLaboratorio(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("SUS COREM | MÓDULO LABORATÓRIO FULLSCREEN")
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
            ("FILA LABORATORIAL", "ATIVA", "Pedidos, marcações e coletas em fluxo contínuo", "#22c55e"),
            ("TEMPO DE ESPERA", "CRÍTICO", "Intervalo entre pedido, coleta e laudo exige controle", "#ef4444"),
            ("PRIORIDADE CLÍNICA", "NECESSÁRIA", "Nem todo exame pode seguir só por ordem de chegada", "#f59e0b"),
            ("RESULTADO / RETORNO", "SENSÍVEL", "Laudo sem retorno útil também é gargalo", "#38bdf8"),
            ("LABORATÓRIO MUNICIPAL", "OPERANTE", "Exames básicos e análises clínicas da rede", "#a78bfa"),
            ("EXAMES DE IST", "INCLUÍDOS", "Parte da vigilância e do cuidado clínico", "#fb7185"),
            ("GARGALOS OCULTOS", "ALTOS", "Demora invisível compromete o cuidado", "#14b8a6"),
            ("CONCIERGE LAB", "ATIVO", "Leitura automática do tempo assistencial", "#fbbf24"),
        ]

        self.alertas = [
            ("Marcação", "Janela longa entre pedido e data disponível", "ALTO"),
            ("Coleta", "Atraso entre agendamento e efetiva realização", "MÉDIO"),
            ("Processamento", "Tempo de laudo acima do desejável", "ALTO"),
            ("Retorno médico", "Exame liberado sem garantir revisão clínica", "MÉDIO"),
            ("Exame prioritário", "Urgência pode estar sendo tratada como fila comum", "ALTO"),
            ("Laboratório", "Capacidade local pode não acompanhar a demanda", "MÉDIO"),
        ]

        self.tipos_exame = [
            ("Hemograma completo", "Clínico básico", "Alta demanda"),
            ("Urina", "Análise clínica", "Rotina e investigação"),
            ("Fezes", "Análise clínica", "Rotina e investigação"),
            ("Glicemia / bioquímica", "Clínico", "Acompanhamento crônico"),
            ("Exames de IST", "Sensível", "Parte do cuidado e vigilância"),
            ("Exames prioritários", "Crítico", "Necessitam triagem clínica"),
        ]

        self.ciclo_exame = [
            ("1. Pedido médico", "Solicitação registrada", "Início da linha do tempo"),
            ("2. Marcação", "Entrada em fila / agenda", "Primeiro gargalo possível"),
            ("3. Coleta", "Material recolhido", "Paciente ainda aguarda"),
            ("4. Processamento", "Laboratório executa", "Segundo gargalo possível"),
            ("5. Resultado", "Laudo disponível", "Ainda precisa retornar ao cuidado"),
            ("6. Retorno clínico", "Avaliação do laudo", "Fechamento do ciclo assistencial"),
        ]

        self.indicadores_tempo = [
            ("Tempo até marcação", "Dias entre pedido e vaga"),
            ("Tempo até coleta", "Dias entre marcação e coleta"),
            ("Tempo até laudo", "Dias entre coleta e resultado"),
            ("Tempo total do exame", "Pedido até resultado"),
            ("Tempo até retorno clínico", "Resultado até uso assistencial"),
        ]

        self.conceito_texto = (
            "CONCEITO DO MÓDULO LABORATÓRIO\n\n"
            "O problema não é apenas realizar o exame.\n"
            "O problema é o tempo total do ciclo assistencial.\n\n"
            "O sistema precisa monitorar:\n"
            "• pedido;\n"
            "• marcação;\n"
            "• espera;\n"
            "• coleta;\n"
            "• processamento;\n"
            "• laudo;\n"
            "• retorno ao cuidado.\n\n"
            "Se esse ciclo fica lento, o paciente adoece esperando.\n"
            "Por isso, o módulo de laboratório precisa ser uma central de tempo assistencial e não apenas uma agenda de exames."
        )

        self.concierge_texto = (
            "LEITURA EXECUTIVA DO CONCIERGE LABORATORIAL\n\n"
            "1. O laboratório municipal é eixo crítico do cuidado porque muitos diagnósticos dependem de exames básicos para andamento clínico.\n"
            "2. O verdadeiro gargalo não está só na coleta, mas no tempo completo entre solicitação e retorno do resultado ao médico.\n"
            "3. Exames prioritários não podem ser absorvidos apenas pela lógica da fila comum.\n"
            "4. O sistema deve detectar atraso excessivo, saturação de agenda, demora de laudo e perda de retorno clínico.\n"
            "5. O módulo precisa conversar com recepção, médico, regulação, laboratório e secretaria para transformar fila invisível em gestão visível.\n\n"
            "Resultado esperado:\n"
            "• mais controle do tempo;\n"
            "• menos atraso invisível;\n"
            "• mais prioridade clínica;\n"
            "• mais utilidade real do exame."
        )

        self.prioridade_texto = (
            "PRIORIDADE CLÍNICA\n\n"
            "Nem todo exame deve seguir apenas por ordem de chegada.\n\n"
            "O sistema precisa comportar pelo menos três níveis:\n"
            "• normal;\n"
            "• prioritário;\n"
            "• urgente.\n\n"
            "Isso permite antecipar exames quando há risco de agravamento,\n"
            "suspeita clínica importante ou necessidade de decisão rápida.\n\n"
            "Sem isso, exames potencialmente sensíveis entram na mesma velocidade de rotinas simples."
        )

        self.retorno_texto = (
            "RESULTADO E RETORNO CLÍNICO\n\n"
            "Exame concluído não significa cuidado concluído.\n\n"
            "O sistema precisa garantir:\n"
            "• resultado liberado;\n"
            "• paciente localizado;\n"
            "• retorno ao médico / equipe;\n"
            "• decisão clínica a partir do laudo.\n\n"
            "Sem esse fechamento, o laboratório produz dado, mas não necessariamente produz cuidado."
        )

        self.capacidade_texto = (
            "CAPACIDADE LABORATORIAL E GARGALOS\n\n"
            "O sistema deve responder:\n"
            "• quantos exames o laboratório suporta por período;\n"
            "• quais tipos concentram mais demanda;\n"
            "• onde a fila está travando;\n"
            "• qual etapa está mais lenta;\n"
            "• qual o tempo médio por tipo de exame;\n"
            "• quando a capacidade local está sendo pressionada.\n\n"
            "Isso permite saber se o problema está na agenda, na coleta, no processamento ou no retorno."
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
            text="SUS COREM | MÓDULO LABORATÓRIO FULLSCREEN",
            bg="#020617",
            fg="#f8fafc",
            font=("Segoe UI", 16, "bold"),
            anchor="w"
        ).pack(anchor="w")

        tk.Label(
            left,
            text="Pedido + marcação + coleta + processamento + resultado + retorno clínico",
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
        self._pill(self.status, "LABORATÓRIO MUNICIPAL", "#22c55e")
        self._pill(self.status, "TEMPO ASSISTENCIAL", "#fbbf24")
        self._pill(self.status, "PRIORIDADE CLÍNICA", "#ef4444")
        self._pill(self.status, "EXAMES BÁSICOS", "#38bdf8")
        self._pill(self.status, "RESULTADO E RETORNO", "#c4b5fd")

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
            text="NÚCLEO LABORATÓRIO",
            bg="#0f172a",
            fg="#f8fafc",
            font=("Segoe UI", 13, "bold"),
            anchor="w"
        ).pack(fill="x", padx=15, pady=(18, 4))

        tk.Label(
            self.sidebar,
            text="Tempo, fila e utilidade assistencial",
            bg="#0f172a",
            fg="#94a3b8",
            font=("Segoe UI", 8),
            anchor="w"
        ).pack(fill="x", padx=15, pady=(0, 14))

        for nome in [
            "CENTRO DE COMANDO",
            "CICLO DO EXAME",
            "TIPOS DE EXAME",
            "PRIORIDADE CLÍNICA",
            "TEMPO E GARGALOS",
            "RESULTADO E RETORNO",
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
            "CICLO DO EXAME",
            "TIPOS DE EXAME",
            "PRIORIDADE CLÍNICA",
            "TEMPO E GARGALOS",
            "RESULTADO E RETORNO",
        ]

        self.paginas = {}
        for nome in nomes:
            frame = ScrollablePage(self.main, bg="#08111f")
            frame.grid(row=0, column=0, sticky="nsew")
            self.paginas[nome] = frame

        self._pagina_centro()
        self._pagina_ciclo()
        self._pagina_tipos()
        self._pagina_prioridade()
        self._pagina_tempo()
        self._pagina_resultado()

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
            "Visão densa do laboratório municipal como eixo de tempo assistencial, priorização e fechamento do ciclo diagnóstico."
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
            "LEITURA EXECUTIVA DO CONCIERGE LAB",
            "Síntese do que o sistema precisa observar para que o exame produza cuidado real.",
            height=320
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ReadOnlyText(left.body, self.concierge_texto, height=16).pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "ALERTAS PRIORITÁRIOS",
            "Pontos de atenção na operação do laboratório e no uso assistencial do laudo.",
            height=320
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        tree = self._tree_dark(right.body, ("EIXO", "OCORRÊNCIA", "NÍVEL"), self.alertas, altura=9)
        tree.pack(fill="both", expand=True)

    def _pagina_ciclo(self):
        page = self.paginas["CICLO DO EXAME"]
        self._titulo_pagina(
            page,
            "CICLO DO EXAME",
            "O exame precisa ser monitorado como linha do tempo completa, e não apenas como data de coleta."
        )

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha,
            "CONCEITO DO MÓDULO",
            "Atraso invisível acontece quando ninguém mede o ciclo inteiro do exame.",
            height=340
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ReadOnlyText(left.body, self.conceito_texto, height=16).pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "LINHA DO TEMPO LABORATORIAL",
            "Etapas mínimas que o sistema deve rastrear.",
            height=340
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        tree = self._tree_dark(right.body, ("ETAPA", "STATUS", "LEITURA"), self.ciclo_exame, altura=9)
        tree.pack(fill="both", expand=True)

    def _pagina_tipos(self):
        page = self.paginas["TIPOS DE EXAME"]
        self._titulo_pagina(
            page,
            "TIPOS DE EXAME",
            "O laboratório municipal precisa enxergar demanda por tipo de exame para saber onde a fila e o esforço se concentram."
        )

        box = PanelBox(
            page.inner,
            "MAPA DE EXAMES",
            "Relação demonstrativa dos blocos de exames com maior impacto operacional.",
            height=420
        )
        box.pack(fill="both", expand=True, padx=16, pady=6)
        tree = self._tree_dark(box.body, ("EXAME", "GRUPO", "LEITURA"), self.tipos_exame, altura=11)
        tree.pack(fill="both", expand=True)

    def _pagina_prioridade(self):
        page = self.paginas["PRIORIDADE CLÍNICA"]
        self._titulo_pagina(
            page,
            "PRIORIDADE CLÍNICA",
            "Nem toda solicitação laboratorial pode entrar no mesmo ritmo de uma rotina simples."
        )

        box = PanelBox(
            page.inner,
            "TRIAGEM DE PRIORIDADE",
            "O sistema deve permitir antecipação quando o quadro clínico justificar.",
            height=380
        )
        box.pack(fill="both", expand=True, padx=16, pady=6)
        ReadOnlyText(box.body, self.prioridade_texto, height=18).pack(fill="both", expand=True)

    def _pagina_tempo(self):
        page = self.paginas["TEMPO E GARGALOS"]
        self._titulo_pagina(
            page,
            "TEMPO E GARGALOS",
            "O laboratório só fica inteligível quando o sistema mede onde o tempo está sendo consumido."
        )

        linha = tk.Frame(page.inner, bg="#08111f")
        linha.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(
            linha,
            "INDICADORES DE TEMPO",
            "Métricas mínimas para transformar fila em gestão visível.",
            height=340
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        tree = self._tree_dark(left.body, ("INDICADOR", "LEITURA"), self.indicadores_tempo, altura=9)
        tree.pack(fill="both", expand=True)

        right = PanelBox(
            linha,
            "CAPACIDADE E GARGALOS",
            "O sistema precisa mostrar onde o processo laboratorial trava.",
            height=340
        )
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        ReadOnlyText(right.body, self.capacidade_texto, height=16).pack(fill="both", expand=True)

    def _pagina_resultado(self):
        page = self.paginas["RESULTADO E RETORNO"]
        self._titulo_pagina(
            page,
            "RESULTADO E RETORNO",
            "Laudo sem uso assistencial não fecha o cuidado; por isso o sistema precisa monitorar a volta do exame para a clínica."
        )

        box = PanelBox(
            page.inner,
            "FECHAMENTO DO CICLO ASSISTENCIAL",
            "Resultado liberado ainda precisa virar decisão clínica.",
            height=380
        )
        box.pack(fill="both", expand=True, padx=16, pady=6)
        ReadOnlyText(box.body, self.retorno_texto, height=18).pack(fill="both", expand=True)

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
            bat_path = desktop / "ABRIR_SUS_COREM_MODULO_LABORATORIO.bat"

            conteudo = (
                "@echo off\n"
                "title SUS COREM MODULO LABORATORIO\n"
                f'cd /d "{script_path.parent}"\n'
                f'"{python_exe}" "{script_path}"\n'
                "pause\n"
            )
            bat_path.write_text(conteudo, encoding="utf-8")
            messagebox.showinfo("Atalho criado", f"Atalho criado com sucesso na Área de Trabalho:\n\n{bat_path}")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível criar o atalho.\n\n{e}")


def main():
    app = SUSCoremModuloLaboratorio()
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