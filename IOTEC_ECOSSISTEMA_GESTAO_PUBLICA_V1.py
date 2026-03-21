import sys
import traceback
from pathlib import Path
from datetime import datetime

try:
    import tkinter as tk
    from tkinter import ttk, messagebox
    from tkinter.scrolledtext import ScrolledText
except Exception as e:
    print("ERRO AO IMPORTAR TKINTER:")
    print(e)
    input("Pressione ENTER para fechar...")
    raise


# ============================================================
# COMPONENTES VISUAIS
# ============================================================

class ScrollablePage(ttk.Frame):
    def __init__(self, parent, bg="#e5e7eb"):
        super().__init__(parent)

        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.v_scroll = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.h_scroll = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)

        self.inner = ttk.Frame(self, style="Main.TFrame")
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

        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.inner.bind("<MouseWheel>", self._on_mousewheel)

    def _on_inner_configure(self, event=None):
        bbox = self.canvas.bbox("all")
        if bbox:
            self.canvas.configure(scrollregion=bbox)

    def _on_canvas_configure(self, event):
        largura_desejada = min(max(event.width, 1120), 1650)
        self.canvas.itemconfigure(self.inner_id, width=largura_desejada)

    def _on_mousewheel(self, event):
        try:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except Exception:
            pass


class HoverCard(tk.Frame):
    def __init__(self, parent, title, value, subtitle="", width=250, height=108):
        super().__init__(parent, bg="#ffffff", bd=1, relief="solid", highlightthickness=1)

        self.default_bg = "#ffffff"
        self.hover_bg = "#f8fafc"
        self.default_bd = "#dbe3ea"
        self.hover_bd = "#7c93b5"

        self.configure(
            bg=self.default_bg,
            highlightbackground=self.default_bd,
            highlightcolor=self.default_bd,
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
            wraplength=210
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
            wraplength=210
        )
        self.lbl_sub.pack(fill="x", padx=12, pady=(2, 8))

        for widget in (self, self.lbl_title, self.lbl_value, self.lbl_sub):
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)

    def _on_enter(self, event=None):
        self.configure(
            bg=self.hover_bg,
            highlightbackground=self.hover_bd,
            highlightcolor=self.hover_bd
        )
        self.lbl_title.configure(bg=self.hover_bg)
        self.lbl_value.configure(bg=self.hover_bg)
        self.lbl_sub.configure(bg=self.hover_bg)

    def _on_leave(self, event=None):
        self.configure(
            bg=self.default_bg,
            highlightbackground=self.default_bd,
            highlightcolor=self.default_bd
        )
        self.lbl_title.configure(bg=self.default_bg)
        self.lbl_value.configure(bg=self.default_bg)
        self.lbl_sub.configure(bg=self.default_bg)


class InfoPanel(tk.Frame):
    def __init__(self, parent, title, body, height=10):
        super().__init__(parent, bg="#ffffff", bd=1, relief="solid", highlightthickness=1)
        self.configure(highlightbackground="#dbe3ea", highlightcolor="#dbe3ea")

        tk.Label(
            self,
            text=title,
            bg="#ffffff",
            fg="#0f172a",
            font=("Segoe UI", 12, "bold"),
            anchor="w",
            justify="left"
        ).pack(fill="x", padx=16, pady=(14, 6))

        area = ScrolledText(
            self,
            wrap="word",
            font=("Segoe UI", 10),
            bd=0,
            highlightthickness=0,
            height=height
        )
        area.pack(fill="both", expand=True, padx=16, pady=(0, 14))
        area.insert("1.0", body)
        area.configure(state="disabled")


# ============================================================
# APLICAÇÃO PRINCIPAL
# ============================================================

class IOTECEcossistemaGestaoPublica(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("IOTEC | Ecossistema Completo de Gestão Pública Municipal")
        self.configure(bg="#0b1220")

        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        janela_w = int(screen_w * 0.93)
        janela_h = int(screen_h * 0.92)
        pos_x = (screen_w - janela_w) // 2
        pos_y = (screen_h - janela_h) // 2

        self.geometry(f"{janela_w}x{janela_h}+{pos_x}+{pos_y}")
        self.minsize(1320, 840)

        self.fullscreen = False

        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except Exception:
            pass

        self._configurar_estilos()
        self._dados()
        self._layout_principal()
        self._criar_paginas()
        self.mostrar_pagina("Início")

        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", self.sair_fullscreen)

    # --------------------------------------------------------
    # ESTILOS
    # --------------------------------------------------------
    def _configurar_estilos(self):
        self.style.configure("Sidebar.TFrame", background="#0f172a")
        self.style.configure("Main.TFrame", background="#e5e7eb")
        self.style.configure("Header.TFrame", background="#111827")

        self.style.configure(
            "HeaderTitle.TLabel",
            background="#111827",
            foreground="#ffffff",
            font=("Segoe UI", 19, "bold")
        )

        self.style.configure(
            "HeaderSub.TLabel",
            background="#111827",
            foreground="#cbd5e1",
            font=("Segoe UI", 10)
        )

        self.style.configure(
            "PageTitle.TLabel",
            background="#e5e7eb",
            foreground="#0f172a",
            font=("Segoe UI", 18, "bold")
        )

        self.style.configure(
            "Info.TLabel",
            background="#e5e7eb",
            foreground="#334155",
            font=("Segoe UI", 10)
        )

        self.style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    # --------------------------------------------------------
    # DADOS DEMONSTRATIVOS
    # --------------------------------------------------------
    def _dados(self):
        self.municipio_demo = "Ibicuitinga - CE"
        self.empresa = "IOTEC"
        self.agora = datetime.now().strftime("%d/%m/%Y  %H:%M")

        self.cards_gerais = [
            ("Módulos centrais", 12, "Estrutura do ecossistema"),
            ("Setores integráveis", 10, "Operação municipal"),
            ("Perfis de acesso", 9, "Hierarquia controlada"),
            ("Painéis executivos", 8, "Prefeito e núcleo central"),
            ("Riscos mapeáveis", 18, "Fiscal, jurídico e operacional"),
            ("Fontes de receita", 9, "Receitas e transferências"),
            ("Modelos comerciais", 6, "Planos e expansão"),
            ("Camadas de segurança", 7, "Núcleo privado"),
        ]

        self.receitas = [
            ("ISS", "Receita Própria", "Arrecadação de serviços"),
            ("IPTU", "Receita Própria", "Tributação imobiliária urbana"),
            ("ITBI", "Receita Própria", "Transmissão de bens"),
            ("Taxas e Alvarás", "Receita Própria", "Serviços e poder de polícia"),
            ("FPM", "Transferência", "Fundo de Participação dos Municípios"),
            ("FUNDEB", "Transferência", "Educação básica"),
            ("ICMS - cota-parte", "Transferência", "Repasse estadual"),
            ("IPVA - cota-parte", "Transferência", "Repasse estadual"),
            ("Convênios e Programas", "Transferência", "Recursos vinculados"),
        ]

        self.despesas = [
            ("Folha de pagamento", "Obrigatória", "RH / Contabilidade"),
            ("Educação", "Essencial", "Secretaria / FUNDEB"),
            ("Saúde", "Essencial", "Secretaria / repasses"),
            ("Obras e infraestrutura", "Operacional", "Secretaria / contratos"),
            ("Jurídico e passivos", "Sensível", "Execuções e decisões"),
            ("Contratos e fornecedores", "Operacional", "Licitação / Contabilidade"),
            ("Energia, água e manutenção", "Custeio", "Despesas contínuas"),
            ("Encargos e retenções", "Fiscal", "Contabilidade"),
        ]

        self.setores = [
            ("Gabinete do Prefeito", "Painel executivo e decisões"),
            ("RH", "Servidores, folha e vínculos"),
            ("Arrecadação", "Receitas próprias e conciliação"),
            ("Contabilidade", "Fluxo financeiro e equilíbrio"),
            ("Licitação", "Contratos, processos e vigências"),
            ("Jurídico", "Passivos, processos e risco legal"),
            ("Controladoria", "Conformidade, checagem e prevenção"),
            ("Transparência", "Publicação e integridade informacional"),
            ("Educação", "Despesas, programas e acompanhamento"),
            ("Saúde", "Despesas, contratos e operação setorial"),
        ]

        self.perfis = [
            ("Prefeito", "Visão ampla", "Enxerga todos os painéis estratégicos"),
            ("Chefia de Gabinete", "Gestão central", "Coordenação executiva"),
            ("Controladoria", "Acesso sensível", "Checagem e auditoria interna"),
            ("Contabilidade", "Acesso técnico", "Receitas, despesas e caixa"),
            ("Jurídico", "Acesso sensível", "Riscos, processos e passivos"),
            ("Licitação", "Acesso técnico", "Processos e contratos"),
            ("RH", "Acesso setorial", "Folha e servidores"),
            ("Arrecadação", "Acesso setorial", "Receitas próprias"),
            ("Consulta Restrita", "Somente leitura", "Visualização controlada"),
        ]

        self.riscos = [
            ("Bloqueio judicial de contas", "Crítico", "Jurídico + Contabilidade"),
            ("Queda abrupta de arrecadação", "Alto", "Arrecadação + Gabinete"),
            ("Dependência excessiva de repasses", "Alto", "Contabilidade"),
            ("Falha em prestação de contas", "Alto", "Controladoria"),
            ("Extravio em arrecadação", "Crítico", "Arrecadação"),
            ("Contrato vencendo sem acompanhamento", "Médio", "Licitação"),
            ("Folha pressionando caixa", "Alto", "RH + Contabilidade"),
            ("Inconsistência documental", "Médio", "Setores + Controladoria"),
        ]

        self.planos = [
            ("V1 Institucional", "Ecossistema demonstrativo, comercial e técnico", "R$ 20.000 a R$ 40.000"),
            ("V2 Gestão Integrada", "Setores, painéis e eixo fiscal ampliado", "R$ 45.000 a R$ 95.000"),
            ("V3 Núcleo Inteligente", "Alertas, blindagem, sala de crise e visão executiva", "R$ 100.000 a R$ 280.000"),
            ("Implantação Guiada", "Configuração, parametrização e entrega", "Sob escopo"),
            ("Sustentação Mensal", "Manutenção, suporte e evolução", "R$ 2.500 a R$ 18.000/mês"),
            ("Módulo Especial Fiscal", "Previsão, conciliação e inteligência tributária", "Sob orçamento técnico"),
        ]

        self.cards_prefeito = [
            ("Saúde Fiscal", "Estável", "Caixa sob observação permanente"),
            ("Receita Própria", "22%", "Participação simulada"),
            ("Transferências", "78%", "Dependência relevante"),
            ("Folha", "Em dia", "Sem atraso previsto"),
            ("Risco Jurídico", "3 alertas", "1 em nível crítico"),
            ("Arrecadação", "Monitorada", "Conciliação em andamento"),
            ("Licitações", "6 ativas", "2 vencimentos próximos"),
            ("Crises", "Modo observação", "Nenhum colapso ativo"),
        ]

        self.texto_inicio = (
            "Esta versão foi desenhada do zero como ecossistema completo de gestão pública municipal.\n\n"
            "Ela reúne:\n"
            "• eixo institucional e comercial;\n"
            "• apresentação técnica da plataforma;\n"
            "• painel executivo do prefeito;\n"
            "• integração entre setores da prefeitura;\n"
            "• eixo fiscal com receitas, despesas e equilíbrio;\n"
            "• estrutura de riscos e blindagem da gestão;\n"
            "• comanda de preços;\n"
            "• modelo de implantação;\n"
            "• visão de segurança para operação futura em ambiente privado.\n\n"
            "A lógica central é simples:\n"
            "o prefeito deve enxergar tudo o que é estratégico,\n"
            "enquanto cada setor opera apenas aquilo que lhe compete."
        )

        self.texto_fiscal = (
            "EIXO FISCAL MUNICIPAL\n\n"
            "O módulo fiscal da plataforma deve mostrar, com clareza:\n\n"
            "1. de onde o dinheiro entra;\n"
            "2. quanto entra por fonte;\n"
            "3. quanto sai por tipo de despesa;\n"
            "4. qual o peso percentual de cada entrada;\n"
            "5. qual o peso percentual de cada saída;\n"
            "6. o nível de dependência de transferências;\n"
            "7. a saúde do caixa municipal;\n"
            "8. a pressão financeira da folha e dos setores essenciais.\n\n"
            "Esse eixo não serve apenas para visualizar números.\n"
            "Ele serve para ajudar o prefeito a compreender a estrutura financeira do município,\n"
            "identificar risco, evitar surpresa e melhorar a eficiência da gestão."
        )

        self.texto_equilibrio = (
            "EQUILÍBRIO FISCAL MUNICIPAL\n\n"
            "A plataforma precisa responder em linguagem simples:\n\n"
            "• Quanto entrou no mês?\n"
            "• Quanto saiu no mês?\n"
            "• O que veio de arrecadação própria?\n"
            "• O que veio de repasses e transferências?\n"
            "• Qual a participação percentual de cada fonte?\n"
            "• A folha está pressionando o caixa?\n"
            "• Há sobra operacional?\n"
            "• Há risco de sufocamento financeiro?\n\n"
            "A ideia não é apenas registrar valores, mas dar leitura estratégica.\n"
            "O prefeito precisa olhar e entender rapidamente onde o município está forte,\n"
            "onde está vulnerável e onde precisa agir."
        )

        self.texto_arrecadacao = (
            "ARRECADAÇÃO E CONTROLE\n\n"
            "O setor de arrecadação precisa operar com rastreabilidade:\n"
            "• taxa paga;\n"
            "• valor registrado;\n"
            "• origem do pagamento;\n"
            "• conferência com o sistema;\n"
            "• conciliação;\n"
            "• alerta em caso de diferença.\n\n"
            "A plataforma deve diminuir vulnerabilidade operacional,\n"
            "evitar desorganização e permitir auditoria interna mais forte."
        )

        self.texto_implantacao = (
            "IMPLANTAÇÃO DO ECOSSISTEMA\n\n"
            "Fase 1 — Plataforma-base\n"
            "• apresentação institucional;\n"
            "• sistema demonstrativo;\n"
            "• visão comercial e técnica.\n\n"
            "Fase 2 — Parametrização\n"
            "• estrutura por município;\n"
            "• setores;\n"
            "• perfis de acesso;\n"
            "• menus específicos.\n\n"
            "Fase 3 — Operação privada\n"
            "• ambiente fechado;\n"
            "• usuários por setor;\n"
            "• logs;\n"
            "• trilha de auditoria.\n\n"
            "Fase 4 — Integração real\n"
            "• banco de dados;\n"
            "• dados do município;\n"
            "• camadas de segurança;\n"
            "• acesso remoto seguro."
        )

        self.texto_seguranca = (
            "SEGURANÇA E NÚCLEO FECHADO\n\n"
            "Para dados reais da prefeitura, a operação correta deve ter:\n"
            "• autenticação por usuário;\n"
            "• perfis de acesso;\n"
            "• logs de acesso;\n"
            "• criptografia de tráfego;\n"
            "• ambiente privado;\n"
            "• separação entre visualização e edição;\n"
            "• isolamento por cliente/município;\n"
            "• backup;\n"
            "• trilha de auditoria.\n\n"
            "A plataforma demonstrativa pode existir localmente.\n"
            "A plataforma real deve funcionar em ambiente seguro, controlado e privado."
        )

    # --------------------------------------------------------
    # LAYOUT
    # --------------------------------------------------------
    def _layout_principal(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header = ttk.Frame(self, style="Header.TFrame")
        self.header.grid(row=0, column=0, columnspan=2, sticky="nsew")
        self.header.grid_columnconfigure(1, weight=1)

        self.sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=330)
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
            text="IOTEC | Ecossistema Completo de Gestão Pública Municipal",
            style="HeaderTitle.TLabel"
        ).grid(row=0, column=0, padx=(18, 8), pady=(12, 2), sticky="w")

        ttk.Label(
            self.header,
            text="Plataforma estrutural com eixo fiscal, visão executiva, setores e blindagem da gestão",
            style="HeaderSub.TLabel"
        ).grid(row=1, column=0, padx=(18, 8), pady=(0, 12), sticky="w")

        ttk.Label(
            self.header,
            text=f"Município demonstrativo: {self.municipio_demo}   |   {self.agora}",
            style="HeaderSub.TLabel"
        ).grid(row=0, column=1, rowspan=2, padx=18, sticky="e")

    def _menu_button(self, text, page_name):
        tk.Button(
            self.sidebar,
            text=text,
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
            command=lambda n=page_name: self.mostrar_pagina(n)
        ).pack(fill="x", padx=10, pady=2)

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
            text="Ecossistema municipal completo",
            bg="#0f172a",
            fg="#94a3b8",
            font=("Segoe UI", 9),
            anchor="w"
        ).pack(fill="x", padx=16, pady=(0, 14))

        paginas = [
            "Início",
            "Visão Comercial",
            "Painel do Prefeito",
            "Eixo Fiscal",
            "Receitas",
            "Despesas",
            "Equilíbrio Fiscal",
            "Arrecadação",
            "Setores",
            "Perfis de Acesso",
            "Riscos e Blindagem",
            "Comanda de Preços",
            "Implantação",
            "Segurança e Nuvem",
        ]

        for nome in paginas:
            self._menu_button(nome, nome)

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

    # --------------------------------------------------------
    # PÁGINAS
    # --------------------------------------------------------
    def _criar_paginas(self):
        nomes = [
            "Início",
            "Visão Comercial",
            "Painel do Prefeito",
            "Eixo Fiscal",
            "Receitas",
            "Despesas",
            "Equilíbrio Fiscal",
            "Arrecadação",
            "Setores",
            "Perfis de Acesso",
            "Riscos e Blindagem",
            "Comanda de Preços",
            "Implantação",
            "Segurança e Nuvem",
        ]

        self.paginas = {}
        for nome in nomes:
            frame = ScrollablePage(self.main)
            frame.grid(row=0, column=0, sticky="nsew")
            self.paginas[nome] = frame

        self._pagina_inicio()
        self._pagina_visao_comercial()
        self._pagina_painel_prefeito()
        self._pagina_eixo_fiscal()
        self._pagina_receitas()
        self._pagina_despesas()
        self._pagina_equilibrio_fiscal()
        self._pagina_arrecadacao()
        self._pagina_setores()
        self._pagina_perfis()
        self._pagina_riscos()
        self._pagina_precos()
        self._pagina_implantacao()
        self._pagina_seguranca()

    def mostrar_pagina(self, nome):
        self.paginas[nome].tkraise()

    # --------------------------------------------------------
    # HELPERS
    # --------------------------------------------------------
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

    def criar_tree(self, parent, colunas, dados, altura=10):
        tree = ttk.Treeview(parent, columns=colunas, show="headings", height=altura)

        for col in colunas:
            tree.heading(col, text=col)
            tree.column(col, width=280, anchor="w")

        for item in dados:
            tree.insert("", "end", values=item)

        return tree

    def criar_area_texto(self, parent, texto, altura=14):
        area = ScrolledText(
            parent,
            wrap="word",
            font=("Segoe UI", 11),
            bd=0,
            highlightthickness=0,
            height=altura
        )
        area.pack(fill="both", expand=True, padx=18, pady=18)
        area.insert("1.0", texto)
        area.configure(state="disabled")
        return area

    # --------------------------------------------------------
    # CONTEÚDO DAS PÁGINAS
    # --------------------------------------------------------
    def _pagina_inicio(self):
        page = self.paginas["Início"]
        self.titulo_pagina(
            page,
            "Início",
            "Nova base da plataforma, construída do zero para englobar todo o ecossistema"
        )

        cards_frame = tk.Frame(page.inner, bg="#e5e7eb")
        cards_frame.pack(fill="x", padx=20, pady=5)

        for i, (t, v, s) in enumerate(self.cards_gerais):
            row = i // 4
            col = i % 4
            card = HoverCard(cards_frame, t, v, s, width=250, height=108)
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            cards_frame.grid_columnconfigure(col, weight=1)

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)
        self.criar_area_texto(box, self.texto_inicio, altura=16)

    def _pagina_visao_comercial(self):
        page = self.paginas["Visão Comercial"]
        self.titulo_pagina(
            page,
            "Visão Comercial",
            "Como o sistema se apresenta, se justifica e se posiciona perante o prefeito"
        )

        linha = tk.Frame(page.inner, bg="#e5e7eb")
        linha.pack(fill="both", expand=True, padx=20, pady=8)

        InfoPanel(
            linha,
            "O que a plataforma vende",
            "Ela vende organização, previsibilidade, blindagem administrativa, visão executiva, "
            "controle fiscal e integração entre setores que normalmente operam de forma isolada.",
            height=10
        ).pack(side="left", fill="both", expand=True, padx=(0, 8))

        InfoPanel(
            linha,
            "Como apresentar ao gestor",
            "Prefeito, esta plataforma funciona como centro de comando, "
            "apoio à gestão, leitura fiscal e prevenção de surpresas institucionais.",
            height=10
        ).pack(side="left", fill="both", expand=True, padx=(8, 0))

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)
        self.criar_area_texto(
            box,
            "O valor da solução está em permitir que o município governe com mais clareza.\n\n"
            "Ela não é só software.\n"
            "Ela é estrutura de visão, organização, controle e antecipação.\n\n"
            "O prefeito passa a enxergar:\n"
            "• o eixo fiscal;\n"
            "• os riscos mais importantes;\n"
            "• a saúde da máquina pública;\n"
            "• o comportamento dos setores;\n"
            "• a pressão sobre o caixa;\n"
            "• os sinais de vulnerabilidade administrativa.",
            altura=14
        )

    def _pagina_painel_prefeito(self):
        page = self.paginas["Painel do Prefeito"]
        self.titulo_pagina(
            page,
            "Painel do Prefeito",
            "Visão ampla, central e estratégica do município"
        )

        cards_frame = tk.Frame(page.inner, bg="#e5e7eb")
        cards_frame.pack(fill="x", padx=20, pady=5)

        for i, (t, v, s) in enumerate(self.cards_prefeito):
            row = i // 4
            col = i % 4
            card = HoverCard(cards_frame, t, v, s, width=250, height=108)
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            cards_frame.grid_columnconfigure(col, weight=1)

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)
        self.criar_area_texto(
            box,
            "O prefeito deve ter acesso ao que é estratégico:\n\n"
            "• saúde fiscal do município;\n"
            "• comportamento da arrecadação;\n"
            "• peso das transferências;\n"
            "• pressão da folha e despesas essenciais;\n"
            "• riscos jurídicos e financeiros;\n"
            "• sinais de desorganização administrativa;\n"
            "• situação das licitações e contratos;\n"
            "• alertas críticos.\n\n"
            "A lógica correta é:\n"
            "visão executiva total, operação descentralizada por setor.",
            altura=15
        )

    def _pagina_eixo_fiscal(self):
        page = self.paginas["Eixo Fiscal"]
        self.titulo_pagina(
            page,
            "Eixo Fiscal",
            "Centro de inteligência para entradas, saídas, percentuais e pressão financeira"
        )

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)
        self.criar_area_texto(box, self.texto_fiscal, altura=18)

    def _pagina_receitas(self):
        page = self.paginas["Receitas"]
        self.titulo_pagina(
            page,
            "Receitas",
            "Fontes de entrada do município: arrecadação própria e transferências"
        )

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)

        tree = self.criar_tree(
            box,
            ("Receita / Fonte", "Grupo", "Descrição"),
            self.receitas,
            altura=12
        )
        tree.pack(fill="both", expand=True, padx=18, pady=(18, 10))

        self.criar_area_texto(
            box,
            "A plataforma deve mostrar o percentual de cada fonte de entrada.\n\n"
            "Exemplo de leitura esperada:\n"
            "• quanto veio de ISS;\n"
            "• quanto veio de IPTU;\n"
            "• quanto veio de FPM;\n"
            "• quanto veio de FUNDEB;\n"
            "• qual a participação de transferências no total;\n"
            "• qual a autonomia real da arrecadação própria.",
            altura=8
        )

    def _pagina_despesas(self):
        page = self.paginas["Despesas"]
        self.titulo_pagina(
            page,
            "Despesas",
            "Saídas financeiras, obrigações e pressão sobre o caixa"
        )

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)

        tree = self.criar_tree(
            box,
            ("Despesa", "Natureza", "Responsável principal"),
            self.despesas,
            altura=12
        )
        tree.pack(fill="both", expand=True, padx=18, pady=(18, 10))

        self.criar_area_texto(
            box,
            "O prefeito precisa enxergar com clareza onde o dinheiro está sendo consumido.\n\n"
            "A plataforma deve evidenciar:\n"
            "• despesas obrigatórias;\n"
            "• despesas essenciais;\n"
            "• contratos e custeio;\n"
            "• pressão da folha;\n"
            "• peso de cada bloco de despesa.",
            altura=8
        )

    def _pagina_equilibrio_fiscal(self):
        page = self.paginas["Equilíbrio Fiscal"]
        self.titulo_pagina(
            page,
            "Equilíbrio Fiscal",
            "Entrada, saída, sobra operacional e risco de sufocamento financeiro"
        )

        linha = tk.Frame(page.inner, bg="#e5e7eb")
        linha.pack(fill="both", expand=True, padx=20, pady=8)

        InfoPanel(
            linha,
            "Leitura rápida para o prefeito",
            "Entrada do mês\n"
            "Saída do mês\n"
            "Saldo operacional\n"
            "Pressão da folha\n"
            "Dependência de repasses\n"
            "Risco fiscal",
            height=10
        ).pack(side="left", fill="both", expand=True, padx=(0, 8))

        InfoPanel(
            linha,
            "Perguntas que o sistema deve responder",
            "O município está folgado ou apertado?\n"
            "O caixa comporta um imprevisto?\n"
            "Existe sobra real?\n"
            "A máquina está sendo pressionada?",
            height=10
        ).pack(side="left", fill="both", expand=True, padx=(8, 0))

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)
        self.criar_area_texto(box, self.texto_equilibrio, altura=16)

    def _pagina_arrecadacao(self):
        page = self.paginas["Arrecadação"]
        self.titulo_pagina(
            page,
            "Arrecadação",
            "Controle, conferência, rastreabilidade e conciliação de receitas"
        )

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)
        self.criar_area_texto(box, self.texto_arrecadacao, altura=16)

    def _pagina_setores(self):
        page = self.paginas["Setores"]
        self.titulo_pagina(
            page,
            "Setores",
            "Estrutura setorial integrada dentro do ecossistema municipal"
        )

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)

        tree = self.criar_tree(
            box,
            ("Setor", "Função principal"),
            self.setores,
            altura=12
        )
        tree.pack(fill="both", expand=True, padx=18, pady=(18, 10))

        self.criar_area_texto(
            box,
            "Cada setor mantém sua função.\n\n"
            "O sistema não mistura atribuições.\n"
            "Ele integra informação, cria rastreabilidade, organiza a hierarquia "
            "e leva visão executiva ao prefeito.",
            altura=7
        )

    def _pagina_perfis(self):
        page = self.paginas["Perfis de Acesso"]
        self.titulo_pagina(
            page,
            "Perfis de Acesso",
            "Hierarquia, limites de uso e visibilidade controlada"
        )

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)

        tree = self.criar_tree(
            box,
            ("Perfil", "Nível", "Uso"),
            self.perfis,
            altura=12
        )
        tree.pack(fill="both", expand=True, padx=18, pady=(18, 10))

        self.criar_area_texto(
            box,
            "O modelo correto é:\n"
            "• prefeito com visão ampla;\n"
            "• setores com acesso ao próprio ambiente;\n"
            "• núcleo técnico com acesso sensível controlado;\n"
            "• leitura restrita quando necessário.\n\n"
            "Isso organiza o sistema e protege os dados.",
            altura=8
        )

    def _pagina_riscos(self):
        page = self.paginas["Riscos e Blindagem"]
        self.titulo_pagina(
            page,
            "Riscos e Blindagem",
            "Antecipação de vulnerabilidades financeiras, jurídicas e administrativas"
        )

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)

        tree = self.criar_tree(
            box,
            ("Risco", "Nível", "Eixo de atenção"),
            self.riscos,
            altura=12
        )
        tree.pack(fill="both", expand=True, padx=18, pady=(18, 10))

        self.criar_area_texto(
            box,
            "A blindagem da gestão exige:\n\n"
            "• monitoramento do risco jurídico-financeiro;\n"
            "• checagem de passivos antigos;\n"
            "• controle de arrecadação;\n"
            "• leitura da saúde do caixa;\n"
            "• visão integrada entre gabinete, contabilidade, jurídico e controladoria.",
            altura=10
        )

    def _pagina_precos(self):
        page = self.paginas["Comanda de Preços"]
        self.titulo_pagina(
            page,
            "Comanda de Preços",
            "Estrutura comercial para apresentação da solução"
        )

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)

        tree = self.criar_tree(
            box,
            ("Plano / Serviço", "Entrega", "Faixa"),
            self.planos,
            altura=12
        )
        tree.pack(fill="both", expand=True, padx=18, pady=(18, 10))

        self.criar_area_texto(
            box,
            "Observação:\n"
            "as faixas são referenciais para apresentação institucional.\n"
            "O valor final depende do porte do município, profundidade do eixo fiscal, "
            "quantidade de módulos, segurança e implantação.",
            altura=7
        )

    def _pagina_implantacao(self):
        page = self.paginas["Implantação"]
        self.titulo_pagina(
            page,
            "Implantação",
            "Da base demonstrativa até o ambiente real do município"
        )

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)
        self.criar_area_texto(box, self.texto_implantacao, altura=18)

    def _pagina_seguranca(self):
        page = self.paginas["Segurança e Nuvem"]
        self.titulo_pagina(
            page,
            "Segurança e Nuvem",
            "Ambiente privado, dados sensíveis e operação futura remota"
        )

        linha = tk.Frame(page.inner, bg="#e5e7eb")
        linha.pack(fill="both", expand=True, padx=20, pady=8)

        InfoPanel(
            linha,
            "Operação local ou remota",
            "A fase demonstrativa pode ser local.\n"
            "A fase real precisa de autenticação, ambiente fechado, "
            "controle de usuário e tráfego protegido.",
            height=10
        ).pack(side="left", fill="both", expand=True, padx=(0, 8))

        InfoPanel(
            linha,
            "Visão correta de segurança",
            "Dados reais da prefeitura exigem núcleo privado.\n"
            "Quem entra deve entrar por usuário, perfil e trilha de acesso.",
            height=10
        ).pack(side="left", fill="both", expand=True, padx=(8, 0))

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)
        self.criar_area_texto(box, self.texto_seguranca, altura=18)

    # --------------------------------------------------------
    # AÇÕES
    # --------------------------------------------------------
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
            bat_path = desktop / "ABRIR_IOTEC_ECOSSISTEMA_GESTAO_PUBLICA_V1.bat"

            conteudo = (
                "@echo off\n"
                "title IOTEC Ecossistema Gestao Publica V1\n"
                f'cd /d "{script_path.parent}"\n'
                f'"{python_exe}" "{script_path}"\n'
                "pause\n"
            )

            bat_path.write_text(conteudo, encoding="utf-8")
            messagebox.showinfo("Atalho criado", f"Atalho criado com sucesso na Área de Trabalho:\n\n{bat_path}")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível criar o atalho.\n\n{e}")


def main():
    app = IOTECEcossistemaGestaoPublica()
    app.mainloop()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        erro = traceback.format_exc()
        print("ERRO NA EXECUÇÃO:")
        print(erro)
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Erro na execução", erro)
            root.destroy()
        except Exception:
            pass
        input("Pressione ENTER para fechar...")