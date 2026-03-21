import sys
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from pathlib import Path
from datetime import datetime


class ScrollablePage(ttk.Frame):
    def __init__(self, parent, bg="#e5e7eb"):
        super().__init__(parent)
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
        largura_desejada = min(max(event.width, 1040), 1280)
        self.canvas.itemconfigure(self.inner_id, width=largura_desejada)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


class PitchDeck(ttk.Frame):
    def __init__(self, parent, slides, title, subtitle):
        super().__init__(parent, style="Main.TFrame")
        self.slides = slides
        self.index = 0

        top = ttk.Frame(self, style="Main.TFrame")
        top.pack(fill="x", padx=22, pady=(18, 10))
        ttk.Label(top, text=title, style="PageTitle.TLabel").pack(anchor="w")
        ttk.Label(top, text=subtitle, style="Info.TLabel").pack(anchor="w", pady=(4, 0))

        self.card = tk.Frame(
            self,
            bg="#ffffff",
            bd=1,
            relief="solid",
            highlightthickness=1,
            highlightbackground="#dbe3ea",
            highlightcolor="#dbe3ea"
        )
        self.card.pack(fill="both", expand=True, padx=22, pady=10)

        self.slide_title = tk.Label(
            self.card,
            text="",
            bg="#ffffff",
            fg="#0f172a",
            font=("Segoe UI", 18, "bold"),
            anchor="w",
            justify="left",
            wraplength=980
        )
        self.slide_title.pack(fill="x", padx=20, pady=(18, 8))

        self.slide_body = ScrolledText(
            self.card,
            wrap="word",
            font=("Segoe UI", 12),
            bd=0,
            highlightthickness=0
        )
        self.slide_body.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        nav = tk.Frame(self, bg="#e5e7eb")
        nav.pack(fill="x", padx=22, pady=(0, 18))

        self.progress = tk.Label(
            nav,
            text="",
            bg="#e5e7eb",
            fg="#475569",
            font=("Segoe UI", 10, "bold")
        )
        self.progress.pack(side="left")

        tk.Button(
            nav,
            text="⟵ Voltar",
            font=("Segoe UI", 10, "bold"),
            bg="#cbd5e1",
            fg="#111827",
            relief="flat",
            padx=16,
            pady=10,
            command=self.prev_slide
        ).pack(side="right", padx=(8, 0))

        tk.Button(
            nav,
            text="Próximo ⟶",
            font=("Segoe UI", 10, "bold"),
            bg="#fbbf24",
            fg="#111827",
            relief="flat",
            padx=16,
            pady=10,
            command=self.next_slide
        ).pack(side="right")

        self.render()

    def render(self):
        slide = self.slides[self.index]
        self.slide_title.config(text=slide["title"])
        self.slide_body.delete("1.0", "end")
        self.slide_body.insert("1.0", slide["body"])
        self.progress.config(text=f"Etapa {self.index + 1} de {len(self.slides)}")

    def next_slide(self):
        if self.index < len(self.slides) - 1:
            self.index += 1
            self.render()

    def prev_slide(self):
        if self.index > 0:
            self.index -= 1
            self.render()


class HoverCard(tk.Frame):
    def __init__(self, parent, title, value, subtitle="", width=220, height=105):
        super().__init__(parent, bg="#ffffff", bd=1, relief="solid", highlightthickness=0)

        self.default_bg = "#ffffff"
        self.hover_bg = "#f8fafc"
        self.default_bd = "#dbe3ea"
        self.hover_bd = "#7c93b5"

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


class PrefeitoV4(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CIGM - V4 Prefeito | Apresentação Guiada")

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
        self._dados()
        self._layout_principal()
        self._criar_paginas()
        self.mostrar_pagina("Início")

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

    def _dados(self):
        self.municipio = "Ibicuitinga"

        self.cards = [
            ("Folha consolidada", "R$ 3,12 mi", "Resumo público"),
            ("Secretarias", 8, "Monitoradas"),
            ("Obras", 5, "Em atenção"),
            ("Alertas", 6, "Executivos"),
            ("Áreas críticas", 4, "Prioridades"),
            ("Veículos", 18, "Monitorados"),
            ("Riscos", 3, "Sensíveis"),
            ("Atos", 12, "Publicações recentes"),
        ]

        self.secretarias = [
            ("Planejamento e Finanças", "Controle fiscal", "Alta"),
            ("Saúde", "Pressão assistencial", "Alta"),
            ("Educação", "Integração escolar", "Alta"),
            ("Infraestrutura", "Obras e manutenção", "Alta"),
            ("Assistência Social", "Vulnerabilidade", "Média"),
            ("Agricultura", "Interior produtivo", "Média"),
        ]

        self.slides = [
            {
                "title": "Bom dia, prefeito.",
                "body": (
                    "Esta não é uma plataforma comum.\n\n"
                    "Ela foi pensada para funcionar como centro de comando da gestão municipal.\n\n"
                    "O objetivo não é apenas mostrar dados. O objetivo é transformar informação espalhada em visão executiva, prioridade e decisão."
                ),
            },
            {
                "title": "Qual problema ela resolve?",
                "body": (
                    "Hoje, boa parte da gestão pública sofre com três problemas caros:\n\n"
                    "1. informação espalhada;\n"
                    "2. gargalos que só aparecem quando já viraram crise;\n"
                    "3. excesso de dependência de repasse verbal e memória das equipes.\n\n"
                    "Quando isso acontece, o gestor decide tarde, reage mais do que antecipa e perde capacidade de comando."
                ),
            },
            {
                "title": "O que muda com esta plataforma?",
                "body": (
                    "A plataforma organiza secretarias, obras, áreas críticas, alertas, atos e sinais operacionais em um ambiente único.\n\n"
                    "Ela permite que o prefeito veja o município como um sistema integrado, e não como peças isoladas."
                ),
            },
            {
                "title": "Valor real para a gestão",
                "body": (
                    "O valor não está no software em si.\n\n"
                    "O valor está em:\n"
                    "• antecipar problemas;\n"
                    "• reduzir cegueira administrativa;\n"
                    "• melhorar o despacho;\n"
                    "• integrar secretarias;\n"
                    "• priorizar o que precisa de ação agora."
                ),
            },
            {
                "title": "Inteligência e consultoria interna",
                "body": (
                    "Na versão avançada, a plataforma passa a funcionar como assistente estratégico privado.\n\n"
                    "Ela lê o ambiente operacional, identifica risco, emite alertas e sugere ação.\n\n"
                    "Isso reduz improviso e aumenta a qualidade da decisão."
                ),
            },
            {
                "title": "Governança com menos ruído",
                "body": (
                    "Nem toda decisão precisa nascer de reunião longa ou repasse confuso.\n\n"
                    "Com uma plataforma desse tipo, o gestor consegue saber:\n"
                    "• onde está o maior problema;\n"
                    "• qual secretaria exige foco;\n"
                    "• qual obra, área ou setor está em risco;\n"
                    "• o que precisa ser tratado primeiro."
                ),
            },
            {
                "title": "Investimento e implantação",
                "body": (
                    "A solução pode ser implantada por níveis.\n\n"
                    "V1 Operacional — organização e controle inicial.\n"
                    "V2 Estratégico — gestão integrada com painéis executivos.\n"
                    "V3 Inteligente — automação, alertas e consultoria interna.\n"
                    "V4 Apresentação Institucional — demonstração guiada e ativação comercial.\n\n"
                    "Isso permite iniciar de forma viável e evoluir por maturidade."
                ),
            },
            {
                "title": "Fechamento",
                "body": (
                    "A diferença entre reagir tarde e antecipar com método está aqui.\n\n"
                    "Mais do que informatizar a prefeitura, esta plataforma propõe elevar a capacidade de gestão.\n\n"
                    "Obrigado pelo tempo. A partir daqui, a apresentação segue para a visão técnica e para a carta de investimento."
                ),
            },
        ]

        self.proposta = [
            ("V1 Operacional", "Organização inicial, cadastros, controle, central documental", "R$ 8.000 a R$ 12.000"),
            ("V2 Estratégico", "Painéis executivos, leitura integrada, monitoramento setorial", "R$ 15.000 a R$ 25.000"),
            ("V3 Inteligente", "Alertas automáticos, consultoria interna, assistente estratégico", "R$ 25.000 a R$ 60.000"),
            ("Sustentação mensal", "Suporte, ajustes, pequenas evoluções, manutenção técnica", "R$ 800 a R$ 2.500/mês"),
            ("Módulo adicional", "Nova secretaria, novo painel ou nova rotina estratégica", "Sob orçamento técnico"),
        ]

    def _layout_principal(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header = ttk.Frame(self, style="Header.TFrame")
        self.header.grid(row=0, column=0, columnspan=2, sticky="nsew")
        self.header.grid_columnconfigure(1, weight=1)

        self.sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=315)
        self.sidebar.grid(row=1, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.main = ttk.Frame(self, style="Main.TFrame")
        self.main.grid(row=1, column=1, sticky="nsew")
        self.main.grid_rowconfigure(0, weight=1)
        self.main.grid_columnconfigure(0, weight=1)

        self._montar_header()
        self._montar_sidebar()

    def _montar_header(self):
        ttk.Label(self.header, text="CIGM - V4 Prefeito", style="HeaderTitle.TLabel").grid(row=0, column=0, padx=(18, 8), pady=(12, 2), sticky="w")
        ttk.Label(self.header, text="Apresentação guiada de alto impacto | Centro Integrado de Gestão Municipal", style="HeaderSub.TLabel").grid(row=1, column=0, padx=(18, 8), pady=(0, 12), sticky="w")
        agora = datetime.now().strftime("%d/%m/%Y  %H:%M")
        ttk.Label(self.header, text=f"Município: {self.municipio}   |   {agora}", style="HeaderSub.TLabel").grid(row=0, column=1, rowspan=2, padx=18, sticky="e")

    def _montar_sidebar(self):
        tk.Label(self.sidebar, text="Apresentação Executiva", bg="#0f172a", fg="#f8fafc", font=("Segoe UI", 14, "bold"), anchor="w").pack(fill="x", padx=16, pady=(18, 2))
        tk.Label(self.sidebar, text="Modo guiado com botão Próximo", bg="#0f172a", fg="#94a3b8", font=("Segoe UI", 9), anchor="w").pack(fill="x", padx=16, pady=(0, 14))

        for nome in ["Início", "Pitch Automatizado", "Visão Técnica", "Secretarias", "Carta de Investimento"]:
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

    def _criar_paginas(self):
        nomes = ["Início", "Pitch Automatizado", "Visão Técnica", "Secretarias", "Carta de Investimento"]
        self.paginas = {}
        for nome in nomes:
            frame = ScrollablePage(self.main)
            frame.grid(row=0, column=0, sticky="nsew")
            self.paginas[nome] = frame

        self._pagina_inicio()
        self._pagina_pitch()
        self._pagina_visao_tecnica()
        self._pagina_secretarias()
        self._pagina_proposta()

    def mostrar_pagina(self, nome):
        self.paginas[nome].tkraise()

    def titulo_pagina(self, page, titulo, subtitulo=""):
        topo = ttk.Frame(page.inner, style="Main.TFrame")
        topo.pack(fill="x", padx=20, pady=(20, 10))
        ttk.Label(topo, text=titulo, style="PageTitle.TLabel").pack(anchor="w")
        if subtitulo:
            ttk.Label(topo, text=subtitulo, style="Info.TLabel").pack(anchor="w", pady=(4, 0))

    def bloco_branco(self, parent):
        return tk.Frame(parent, bg="#ffffff", bd=1, relief="solid", highlightthickness=1, highlightbackground="#dbe3ea", highlightcolor="#dbe3ea")

    def criar_tree(self, parent, colunas, dados, altura=8):
        tree = ttk.Treeview(parent, columns=colunas, show="headings", height=altura)
        for col in colunas:
            tree.heading(col, text=col)
            tree.column(col, width=220, anchor="w")
        for item in dados:
            tree.insert("", "end", values=item)
        return tree

    def _pagina_inicio(self):
        page = self.paginas["Início"]
        self.titulo_pagina(page, "Bem-vindo", "Apresentação silenciosa para reunião com gestor")

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)

        txt = (
            "Esta versão foi pensada para apresentação ao vivo.\n\n"
            "Uso sugerido:\n"
            "1. Abra o notebook.\n"
            "2. Diga apenas: “Prefeito, eu vou lhe mostrar uma coisa diferente.”\n"
            "3. Clique em Pitch Automatizado.\n"
            "4. Avance pelos slides no seu ritmo.\n\n"
            "Toda a apresentação foi organizada para não depender de improviso, sem cortes de texto e com leitura limpa."
        )

        area = ScrolledText(box, wrap="word", font=("Segoe UI", 12), bd=0, highlightthickness=0, height=18)
        area.pack(fill="both", expand=True, padx=18, pady=18)
        area.insert("1.0", txt)

    def _pagina_pitch(self):
        page = self.paginas["Pitch Automatizado"]
        deck = PitchDeck(page.inner, self.slides, "Pitch Automatizado", "Roteiro guiado com botão Próximo")
        deck.pack(fill="both", expand=True)

    def _pagina_visao_tecnica(self):
        page = self.paginas["Visão Técnica"]
        self.titulo_pagina(page, "Visão Técnica", "O que a plataforma mostra na prática")

        cards_frame = tk.Frame(page.inner, bg="#e5e7eb")
        cards_frame.pack(fill="x", padx=20, pady=5)
        for i, (t, v, s) in enumerate(self.cards):
            row = i // 4
            col = i % 4
            card = HoverCard(cards_frame, t, v, s, width=220, height=100)
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            cards_frame.grid_columnconfigure(col, weight=1)

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)
        area = ScrolledText(box, wrap="word", font=("Segoe UI", 11), bd=0, highlightthickness=0, height=16)
        area.pack(fill="both", expand=True, padx=18, pady=18)
        area.insert(
            "1.0",
            "Resumo técnico:\n\n"
            "• visão consolidada de áreas críticas;\n"
            "• leitura de sinais administrativos;\n"
            "• organização por secretaria;\n"
            "• apoio a despacho e priorização;\n"
            "• base para integração futura com APIs, banco de dados e rotinas automatizadas.\n\n"
            "A plataforma pode evoluir de um painel executivo para um assistente estratégico interno."
        )

    def _pagina_secretarias(self):
        page = self.paginas["Secretarias"]
        self.titulo_pagina(page, "Secretarias", "Exemplo de organização setorial e leitura de prioridade")

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)
        tree = self.criar_tree(box, ("Secretaria", "Foco", "Prioridade"), self.secretarias, altura=12)
        tree.pack(fill="both", expand=True, padx=18, pady=18)

    def _pagina_proposta(self):
        page = self.paginas["Carta de Investimento"]
        self.titulo_pagina(page, "Carta Técnica de Implantação e Investimento", "Apresentação elegante dos níveis, manutenção e expansão")

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)
        tree = self.criar_tree(box, ("Nível / Serviço", "O que entrega", "Investimento"), self.proposta, altura=12)
        tree.pack(fill="both", expand=True, padx=18, pady=(18, 10))

        rodape = ScrolledText(box, wrap="word", font=("Segoe UI", 10), bd=0, highlightthickness=0, height=8)
        rodape.pack(fill="both", expand=False, padx=18, pady=(0, 18))
        rodape.insert(
            "1.0",
            "Observação:\n"
            "Os valores são faixas de referência para apresentação. A implantação final pode ser ajustada conforme escopo, número de áreas atendidas, integrações, suporte e maturidade da operação.\n\n"
            "Expansões modulares, novas secretarias e inteligência adicional podem ser contratadas sob orçamento técnico complementar."
        )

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
            bat_path = desktop / "ABRIR_CIGM_V4_PREFEITO.bat"

            conteudo = (
                "@echo off\n"
                "title CIGM V4 Prefeito\n"
                f'cd /d "{script_path.parent}"\n'
                f'"{python_exe}" "{script_path}"\n'
            )
            bat_path.write_text(conteudo, encoding="utf-8")
            messagebox.showinfo("Atalho criado", f"Atalho criado com sucesso na Área de Trabalho:\n\n{bat_path}")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível criar o atalho.\n\n{e}")


if __name__ == "__main__":
    app = PrefeitoV4()
    app.mainloop()