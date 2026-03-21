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
        largura_desejada = max(event.width, 1040)
        self.canvas.itemconfigure(self.inner_id, width=largura_desejada)

    def _on_mousewheel(self, event):
        try:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except Exception:
            pass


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
            text="Voltar",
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
            text="Próximo",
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


class DeputadoV4(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("MANDATO 360 - V4 Deputado | Apresentação Guiada")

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
        self.style.configure(
            "HeaderTitle.TLabel",
            background="#111827",
            foreground="#ffffff",
            font=("Segoe UI", 18, "bold")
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

    def _dados(self):
        self.nome = "FRANZÉ CARNEIRO"

        self.cards = [
            ("Territórios", 32, "Mapeados"),
            ("Lideranças", 164, "Registradas"),
            ("Demandas", 387, "Em leitura"),
            ("Agenda", 29, "Compromissos"),
            ("Frentes", 11, "Temáticas"),
            ("Documentos", 73, "Base ativa"),
            ("Riscos", 5, "Sensíveis"),
            ("Oportunidades", 14, "Expansão"),
        ]

        self.liderancas = [
            ("Ibicuitinga", "Coordenação local", "Ativa"),
            ("Morada Nova", "Articulação regional", "Ativa"),
            ("Quixadá", "Liderança temática", "Acompanhar"),
            ("Russas", "Coordenação articulada", "Ativa"),
            ("Fortaleza", "Rede estratégica", "Prospectar"),
            ("Limoeiro do Norte", "Base regional", "Acompanhar"),
        ]

        self.proposta = [
            ("V1 Operacional", "Organização básica, demandas, agenda e base documental", "R$ 8.000 a R$ 12.000"),
            ("V2 Estratégico", "Termômetro territorial, coordenação e visão integrada", "R$ 15.000 a R$ 25.000"),
            ("V3 Inteligente", "Consultoria estratégica, sala de guerra e assistente interno", "R$ 25.000 a R$ 60.000"),
            ("Sustentação mensal", "Suporte, ajustes, leitura contínua e melhorias", "R$ 800 a R$ 2.500/mês"),
            ("Módulo adicional", "Novo eixo, novo painel, nova frente ou região", "Sob orçamento técnico"),
        ]

        self.slides = [
            {
                "title": "Bom dia.",
                "body": (
                    "Esta plataforma foi pensada para um problema caro da política:\n\n"
                    "muita gente trabalhando, muita energia sendo gasta, mas sem uma visão panorâmica que mantenha tudo conectado."
                ),
            },
            {
                "title": "O que ela resolve?",
                "body": (
                    "Campanhas e mandatos perdem força por falta de método.\n\n"
                    "Equipes se dispersam.\n"
                    "Demandas chegam e se perdem.\n"
                    "Lideranças esfriam sem acompanhamento.\n"
                    "O candidato acaba dependendo de percepção fragmentada."
                ),
            },
            {
                "title": "O que esta plataforma faz?",
                "body": (
                    "Ela organiza território, agenda, lideranças, frentes temáticas, documentos, riscos e oportunidades em um só ambiente.\n\n"
                    "Isso permite atuar em várias frentes ao mesmo tempo, sem perder o centro."
                ),
            },
            {
                "title": "Valor real para a articulação",
                "body": (
                    "O valor não está em ter um sistema.\n\n"
                    "O valor está em:\n"
                    "• coordenar melhor;\n"
                    "• enxergar onde está quente ou frio;\n"
                    "• saber onde insistir, onde abrir frente e onde ajustar presença;\n"
                    "• reduzir improviso;\n"
                    "• ganhar escala com método."
                ),
            },
            {
                "title": "Consultoria estratégica incorporada",
                "body": (
                    "Na versão avançada, a plataforma deixa de ser só painel e passa a operar como núcleo privado de inteligência.\n\n"
                    "Ela aconselha, prioriza, aponta risco, mostra oportunidade e ajuda a coordenar equipes mesmo sem presença física integral."
                ),
            },
            {
                "title": "Privilégio operacional",
                "body": (
                    "A maior vantagem é esta:\n\n"
                    "quem usa uma estrutura assim passa a enxergar mais cedo, reagir melhor e coordenar com menos ruído.\n\n"
                    "Enquanto outros operam por sensação, aqui existe termômetro técnico."
                ),
            },
            {
                "title": "Escada de implantação",
                "body": (
                    "A plataforma pode nascer em níveis.\n\n"
                    "V1 — organização operacional.\n"
                    "V2 — gestão estratégica territorial.\n"
                    "V3 — inteligência e consultoria incorporada.\n"
                    "V4 — apresentação comercial e ativação institucional.\n\n"
                    "Isso permite começar de forma viável e crescer por maturidade."
                ),
            },
            {
                "title": "Fechamento",
                "body": (
                    "A diferença entre presença dispersa e comando político com método está aqui.\n\n"
                    "A partir daqui, a apresentação segue para a visão técnica e para a carta de investimento."
                ),
            },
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
        ttk.Label(
            self.header,
            text="MANDATO 360 - V4 Deputado",
            style="HeaderTitle.TLabel"
        ).grid(row=0, column=0, padx=(18, 8), pady=(12, 2), sticky="w")

        ttk.Label(
            self.header,
            text="Apresentação guiada | Articulação, inteligência territorial e consultoria estratégica",
            style="HeaderSub.TLabel"
        ).grid(row=1, column=0, padx=(18, 8), pady=(0, 12), sticky="w")

        agora = datetime.now().strftime("%d/%m/%Y  %H:%M")

        ttk.Label(
            self.header,
            text=f"Candidato: {self.nome}   |   {agora}",
            style="HeaderSub.TLabel"
        ).grid(row=0, column=1, rowspan=2, padx=18, sticky="e")

    def _montar_sidebar(self):
        tk.Label(
            self.sidebar,
            text="Apresentação Política",
            bg="#0f172a",
            fg="#f8fafc",
            font=("Segoe UI", 14, "bold"),
            anchor="w"
        ).pack(fill="x", padx=16, pady=(18, 2))

        tk.Label(
            self.sidebar,
            text="Modo guiado com botão Próximo",
            bg="#0f172a",
            fg="#94a3b8",
            font=("Segoe UI", 9),
            anchor="w"
        ).pack(fill="x", padx=16, pady=(0, 14))

        for nome in ["Início", "Pitch Automatizado", "Visão Técnica", "Lideranças", "Carta de Investimento"]:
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
        nomes = ["Início", "Pitch Automatizado", "Visão Técnica", "Lideranças", "Carta de Investimento"]
        self.paginas = {}

        for nome in nomes:
            frame = ScrollablePage(self.main)
            frame.grid(row=0, column=0, sticky="nsew")
            self.paginas[nome] = frame

        self._pagina_inicio()
        self._pagina_pitch()
        self._pagina_visao_tecnica()
        self._pagina_liderancas()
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
            tree.column(col, width=220, anchor="w")

        for item in dados:
            tree.insert("", "end", values=item)

        return tree

    def _pagina_inicio(self):
        page = self.paginas["Início"]
        self.titulo_pagina(page, "Bem-vindo", "Apresentação silenciosa para reunião política")

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)

        txt = (
            "Esta versão foi feita para apresentação ao vivo, com o mínimo de fala improvisada.\n\n"
            "Uso sugerido:\n"
            "1. Abra o notebook.\n"
            "2. Diga apenas: Eu vou lhe mostrar uma coisa diferente.\n"
            "3. Clique em Pitch Automatizado.\n"
            "4. Conduza a reunião com o botão Próximo.\n\n"
            "Toda a leitura foi organizada para ficar limpa, completa e sem texto cortado."
        )

        area = ScrolledText(box, wrap="word", font=("Segoe UI", 12), bd=0, highlightthickness=0, height=18)
        area.pack(fill="both", expand=True, padx=18, pady=18)
        area.insert("1.0", txt)
        area.configure(state="disabled")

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
            "• leitura territorial por região;\n"
            "• acompanhamento de lideranças e frentes;\n"
            "• coordenação de agenda e demandas;\n"
            "• base para consultoria estratégica incorporada;\n"
            "• base para evolução futura com assistente interno e automações."
        )
        area.configure(state="disabled")

    def _pagina_liderancas(self):
        page = self.paginas["Lideranças"]
        self.titulo_pagina(page, "Lideranças", "Exemplo de leitura territorial e vínculo de base")

        box = self.bloco_branco(page.inner)
        box.pack(fill="both", expand=True, padx=22, pady=12)

        tree = self.criar_tree(box, ("Município", "Papel", "Status"), self.liderancas, altura=12)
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
            "Os valores são faixas de referência para apresentação. A implantação final pode variar conforme profundidade territorial, número de equipes, inteligência adicional, suporte e evolução desejada.\n\n"
            "Novas frentes, novos painéis e módulos adicionais podem ser contratados sob orçamento técnico complementar."
        )
        rodape.configure(state="disabled")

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
            bat_path = desktop / "ABRIR_MANDATO_360_V4_DEPUTADO.bat"

            conteudo = (
                "@echo off\n"
                "title Mandato 360 V4 Deputado\n"
                f'cd /d "{script_path.parent}"\n'
                f'"{python_exe}" "{script_path}"\n'
                "pause\n"
            )

            bat_path.write_text(conteudo, encoding="utf-8")
            messagebox.showinfo("Atalho criado", f"Atalho criado com sucesso na Área de Trabalho:\n\n{bat_path}")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível criar o atalho.\n\n{e}")


def main():
    app = DeputadoV4()
    app.mainloop()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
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