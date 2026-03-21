import os
import json
import base64
import traceback
import subprocess
from pathlib import Path
from datetime import datetime
from urllib import request, error

import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText


# ============================================================
# CONFIG
# ============================================================

APP_TITLE = "IOTEC | DEPLOY COPILOT FULLSCREEN V1"
BASE_DIR = Path(__file__).resolve().parent
CONFIG_DIR = BASE_DIR / ".iotec_deploy"
CONFIG_DIR.mkdir(exist_ok=True)

CONFIG_FILE = CONFIG_DIR / "copilot_config.json"
LOG_FILE = CONFIG_DIR / "copilot_log.txt"


# ============================================================
# HELPERS
# ============================================================

def now_str() -> str:
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")


def safe_write_log(text: str) -> None:
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{now_str()}] {text}\n")


def read_json_file(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def write_json_file(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def mask_secret(secret: str) -> str:
    if not secret:
        return ""
    if len(secret) <= 8:
        return "*" * len(secret)
    return secret[:4] + "*" * (len(secret) - 8) + secret[-4:]


def encode_secret(secret: str) -> str:
    if not secret:
        return ""
    return base64.b64encode(secret.encode("utf-8")).decode("utf-8")


def decode_secret(secret: str) -> str:
    if not secret:
        return ""
    try:
        return base64.b64decode(secret.encode("utf-8")).decode("utf-8")
    except Exception:
        return ""


def run_command(cmd, cwd=None):
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=20,
            shell=False
        )
        return {
            "ok": result.returncode == 0,
            "code": result.returncode,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
        }
    except FileNotFoundError:
        return {"ok": False, "code": -1, "stdout": "", "stderr": "Comando não encontrado no sistema."}
    except subprocess.TimeoutExpired:
        return {"ok": False, "code": -2, "stdout": "", "stderr": "Tempo excedido na execução."}
    except Exception as e:
        return {"ok": False, "code": -3, "stdout": "", "stderr": str(e)}


def github_api_get(token: str, endpoint: str):
    req = request.Request(
        url=f"https://api.github.com{endpoint}",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "User-Agent": "IOTEC-Deploy-Copilot"
        },
        method="GET"
    )
    try:
        with request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return {"ok": True, "status": resp.status, "data": data}
    except error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        return {"ok": False, "status": e.code, "error": body}
    except Exception as e:
        return {"ok": False, "status": 0, "error": str(e)}


def vercel_api_get(token: str, endpoint: str):
    req = request.Request(
        url=f"https://api.vercel.com{endpoint}",
        headers={
            "Authorization": f"Bearer {token}",
            "User-Agent": "IOTEC-Deploy-Copilot"
        },
        method="GET"
    )
    try:
        with request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return {"ok": True, "status": resp.status, "data": data}
    except error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        return {"ok": False, "status": e.code, "error": body}
    except Exception as e:
        return {"ok": False, "status": 0, "error": str(e)}


# ============================================================
# UI COMPONENTS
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
        largura = min(max(event.width, 1140), 1480)
        self.canvas.itemconfigure(self.inner_id, width=largura)

    def _on_mousewheel(self, event):
        try:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except Exception:
            pass


class MetricCard(tk.Frame):
    def __init__(self, parent, title, value, subtitle="", accent="#fbbf24", width=245, height=118):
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
            wraplength=width - 40
        ).pack(side="left", fill="x", expand=True)

        self.value_label = tk.Label(
            self,
            text=str(value),
            bg="#0f172a",
            fg="#f8fafc",
            font=("Segoe UI", 18, "bold"),
            anchor="w",
            justify="left",
            wraplength=width - 24
        )
        self.value_label.pack(fill="x", padx=12)

        self.sub_label = tk.Label(
            self,
            text=subtitle,
            bg="#0f172a",
            fg="#64748b",
            font=("Segoe UI", 8),
            anchor="w",
            justify="left",
            wraplength=width - 24
        )
        self.sub_label.pack(fill="x", padx=12, pady=(4, 10))

    def set_value(self, value, subtitle=None):
        self.value_label.config(text=str(value))
        if subtitle is not None:
            self.sub_label.config(text=subtitle)


class PanelBox(tk.Frame):
    def __init__(self, parent, title, subtitle="", height=260):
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
                wraplength=920
            ).pack(anchor="w", pady=(3, 0))

        self.body = tk.Frame(self, bg="#0f172a", height=height)
        self.body.pack(fill="both", expand=True, padx=12, pady=(0, 12))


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


class ReadOnlyText(tk.Frame):
    def __init__(self, parent, height=12):
        super().__init__(parent, bg="#0f172a")

        self.area = ScrolledText(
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
        self.area.pack(fill="both", expand=True)
        self.area.configure(state="disabled")

    def set_text(self, text: str):
        self.area.configure(state="normal")
        self.area.delete("1.0", "end")
        self.area.insert("1.0", text)
        self.area.configure(state="disabled")

    def append_text(self, text: str):
        self.area.configure(state="normal")
        self.area.insert("end", text + "\n")
        self.area.see("end")
        self.area.configure(state="disabled")


# ============================================================
# APP
# ============================================================

class IOTECDeployCopilot(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title(APP_TITLE)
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
        self.stop_requested = False
        self.config_data = {}

        self._dados()
        self._layout_principal()
        self._criar_paginas()
        self._carregar_config()
        self.mostrar_pagina("PAINEL")
        self.atualizar_relogio()

        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", self.sair_fullscreen)

    # --------------------------------------------------------
    # DADOS
    # --------------------------------------------------------
    def _dados(self):
        self.github_ok = "NÃO TESTADO"
        self.vercel_ok = "NÃO TESTADO"
        self.project_ok = "NÃO LIDO"
        self.deploy_ok = "AGUARDANDO"

        self.texto_conceito = (
            "CONCEITO DO DEPLOY COPILOT\n\n"
            "Este módulo foi pensado para reduzir o atrito técnico entre o núcleo e as plataformas externas.\n\n"
            "Ele não depende de navegação cega por interfaces complexas. "
            "A lógica é preparar, validar, organizar e conduzir a publicação do projeto para ambientes como GitHub e Vercel.\n\n"
            "Funções centrais:\n"
            "• armazenar configuração local do projeto;\n"
            "• validar tokens;\n"
            "• testar comunicação com GitHub e Vercel;\n"
            "• verificar prontidão do diretório do projeto;\n"
            "• produzir uma camada de apoio operacional para deploy.\n\n"
            "O botão de parada serve para suspender qualquer fluxo interno disparado por este copiloto."
        )

        self.texto_fluxo = (
            "FLUXO IDEAL DE USO\n\n"
            "1. Informar o diretório do projeto.\n"
            "2. Inserir token do GitHub.\n"
            "3. Inserir token da Vercel.\n"
            "4. Informar repositório, projeto e dados auxiliares.\n"
            "5. Validar credenciais.\n"
            "6. Ler prontidão do projeto.\n"
            "7. Preparar a subida para web.\n\n"
            "O copiloto não substitui a decisão humana. Ele reduz o peso técnico do processo."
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
            text="IOTEC | DEPLOY COPILOT FULLSCREEN",
            bg="#020617",
            fg="#f8fafc",
            font=("Segoe UI", 16, "bold"),
            anchor="w"
        ).pack(anchor="w")

        tk.Label(
            left,
            text="GitHub + Vercel + projeto local + apoio operacional de publicação",
            bg="#020617",
            fg="#94a3b8",
            font=("Segoe UI", 9),
            anchor="w"
        ).pack(anchor="w", pady=(2, 0))

        right = tk.Frame(self.header, bg="#020617")
        right.grid(row=0, column=1, sticky="e", padx=18, pady=10)

        tk.Label(
            right,
            text="Copiloto técnico de deploy",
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

    def _pill(self, parent, text, fg="#e5e7eb"):
        tk.Label(
            parent,
            text=text,
            bg="#0f172a",
            fg=fg,
            font=("Segoe UI", 8, "bold"),
            padx=8,
            pady=5
        ).pack(side="left", padx=5, pady=5)

    def _montar_status(self):
        self._pill(self.status, "COPILOTO ONLINE", "#22c55e")
        self._pill(self.status, "GITHUB", "#38bdf8")
        self._pill(self.status, "VERCEL", "#fbbf24")
        self._pill(self.status, "PROJETO LOCAL", "#c4b5fd")
        self._pill(self.status, "BOTÃO DE PARADA", "#ef4444")

    def _sidebar_button(self, name):
        tk.Button(
            self.sidebar,
            text=name,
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
            command=lambda n=name: self.mostrar_pagina(n),
            cursor="hand2"
        ).pack(fill="x", padx=10, pady=2)

    def _montar_sidebar(self):
        tk.Label(
            self.sidebar,
            text="NÚCLEO DEPLOY",
            bg="#0f172a",
            fg="#f8fafc",
            font=("Segoe UI", 13, "bold"),
            anchor="w"
        ).pack(fill="x", padx=15, pady=(18, 4))

        tk.Label(
            self.sidebar,
            text="Automação assistida de publicação",
            bg="#0f172a",
            fg="#94a3b8",
            font=("Segoe UI", 8),
            anchor="w"
        ).pack(fill="x", padx=15, pady=(0, 14))

        for name in [
            "PAINEL",
            "CREDENCIAIS",
            "PROJETO",
            "VALIDAÇÃO",
            "LOG OPERACIONAL",
        ]:
            self._sidebar_button(name)

        ttk.Separator(self.sidebar).pack(fill="x", padx=14, pady=14)

        ActionButton(self.sidebar, "Criar atalho na Área de Trabalho", command=self.criar_atalho_desktop, primary=True).pack(fill="x", padx=10, pady=4)
        ActionButton(self.sidebar, "Alternar Fullscreen (F11)", command=self.toggle_fullscreen).pack(fill="x", padx=10, pady=4)
        ActionButton(self.sidebar, "PARAR COPILOTO", command=self.stop_copilot).pack(fill="x", padx=10, pady=4)

    # --------------------------------------------------------
    # PÁGINAS
    # --------------------------------------------------------
    def _criar_paginas(self):
        names = ["PAINEL", "CREDENCIAIS", "PROJETO", "VALIDAÇÃO", "LOG OPERACIONAL"]
        self.paginas = {}

        for name in names:
            frame = ScrollablePage(self.main, bg="#08111f")
            frame.grid(row=0, column=0, sticky="nsew")
            self.paginas[name] = frame

        self._pagina_painel()
        self._pagina_credenciais()
        self._pagina_projeto()
        self._pagina_validacao()
        self._pagina_log()

    def mostrar_pagina(self, name):
        self.paginas[name].tkraise()

    def _titulo_pagina(self, page, title, subtitle):
        top = tk.Frame(page.inner, bg="#08111f")
        top.pack(fill="x", padx=20, pady=(20, 10))

        tk.Label(
            top,
            text=title,
            bg="#08111f",
            fg="#f8fafc",
            font=("Segoe UI", 20, "bold"),
            anchor="w"
        ).pack(anchor="w")

        tk.Label(
            top,
            text=subtitle,
            bg="#08111f",
            fg="#94a3b8",
            font=("Segoe UI", 9),
            anchor="w",
            justify="left",
            wraplength=1180
        ).pack(anchor="w", pady=(4, 0))

    # --------------------------------------------------------
    # PAGE: PAINEL
    # --------------------------------------------------------
    def _pagina_painel(self):
        page = self.paginas["PAINEL"]
        self._titulo_pagina(
            page,
            "PAINEL",
            "Visão central do copiloto técnico para GitHub, Vercel e prontidão do projeto."
        )

        cards = tk.Frame(page.inner, bg="#08111f")
        cards.pack(fill="x", padx=16, pady=6)

        self.card_github = MetricCard(cards, "GITHUB", self.github_ok, "Validação de token e identidade", "#38bdf8")
        self.card_github.grid(row=0, column=0, padx=6, pady=6, sticky="nsew")

        self.card_vercel = MetricCard(cards, "VERCEL", self.vercel_ok, "Validação de token e acesso", "#fbbf24")
        self.card_vercel.grid(row=0, column=1, padx=6, pady=6, sticky="nsew")

        self.card_project = MetricCard(cards, "PROJETO", self.project_ok, "Leitura do diretório e arquivos-base", "#a78bfa")
        self.card_project.grid(row=0, column=2, padx=6, pady=6, sticky="nsew")

        self.card_deploy = MetricCard(cards, "DEPLOY", self.deploy_ok, "Situação operacional do copiloto", "#ef4444")
        self.card_deploy.grid(row=0, column=3, padx=6, pady=6, sticky="nsew")

        for i in range(4):
            cards.grid_columnconfigure(i, weight=1)

        line = tk.Frame(page.inner, bg="#08111f")
        line.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(line, "CONCEITO DO COPILOTO", "Base do módulo e da automação assistida.", height=320)
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ro1 = ReadOnlyText(left.body, height=16)
        ro1.pack(fill="both", expand=True)
        ro1.set_text(self.texto_conceito)

        right = PanelBox(line, "FLUXO DE USO", "Como esse módulo deve ser utilizado no núcleo.", height=320)
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        ro2 = ReadOnlyText(right.body, height=16)
        ro2.pack(fill="both", expand=True)
        ro2.set_text(self.texto_fluxo)

    # --------------------------------------------------------
    # PAGE: CREDENCIAIS
    # --------------------------------------------------------
    def _pagina_credenciais(self):
        page = self.paginas["CREDENCIAIS"]
        self._titulo_pagina(
            page,
            "CREDENCIAIS",
            "Campos de configuração do copiloto. Tokens ficam salvos localmente no diretório do módulo."
        )

        box = PanelBox(page.inner, "CONFIGURAÇÃO DE ACESSO", "Preencha os campos e salve localmente.", height=520)
        box.pack(fill="both", expand=True, padx=16, pady=6)

        form = tk.Frame(box.body, bg="#0f172a")
        form.pack(fill="both", expand=True)

        labels = [
            "Diretório do projeto",
            "GitHub token",
            "Vercel token",
            "Repositório (owner/repo)",
            "Projeto Vercel",
            "Team ID Vercel (opcional)",
            "Branch principal",
            "Domínio/URL desejada (opcional)",
        ]

        self.entry_project_dir = self._build_entry(form, labels[0], 0, show=None)
        self.entry_github_token = self._build_entry(form, labels[1], 1, show="*")
        self.entry_vercel_token = self._build_entry(form, labels[2], 2, show="*")
        self.entry_repo = self._build_entry(form, labels[3], 3, show=None)
        self.entry_vercel_project = self._build_entry(form, labels[4], 4, show=None)
        self.entry_vercel_team = self._build_entry(form, labels[5], 5, show=None)
        self.entry_branch = self._build_entry(form, labels[6], 6, show=None)
        self.entry_domain = self._build_entry(form, labels[7], 7, show=None)

        button_bar = tk.Frame(form, bg="#0f172a")
        button_bar.grid(row=8, column=0, columnspan=2, sticky="w", padx=10, pady=(18, 8))

        ActionButton(button_bar, "Salvar configuração local", command=self.salvar_config, primary=True).pack(side="left", padx=6)
        ActionButton(button_bar, "Recarregar configuração", command=self._carregar_config).pack(side="left", padx=6)
        ActionButton(button_bar, "Limpar campos", command=self.limpar_campos).pack(side="left", padx=6)

        info = tk.Label(
            form,
            text="Os tokens são salvos localmente neste módulo em arquivo JSON com codificação base64 simples. "
                 "Isso evita exibição direta na interface, mas não substitui um cofre criptográfico profissional.",
            bg="#0f172a",
            fg="#94a3b8",
            font=("Segoe UI", 8),
            justify="left",
            wraplength=960,
            anchor="w"
        )
        info.grid(row=9, column=0, columnspan=2, sticky="w", padx=10, pady=(4, 0))

    def _build_entry(self, parent, label, row, show=None):
        tk.Label(
            parent,
            text=label,
            bg="#0f172a",
            fg="#cbd5e1",
            font=("Segoe UI", 9, "bold"),
            anchor="w"
        ).grid(row=row, column=0, sticky="w", padx=10, pady=8)

        entry = tk.Entry(
            parent,
            show=show,
            bg="#0b1220",
            fg="#f8fafc",
            insertbackground="#f8fafc",
            relief="flat",
            font=("Segoe UI", 9),
            width=90
        )
        entry.grid(row=row, column=1, sticky="ew", padx=10, pady=8)

        parent.grid_columnconfigure(1, weight=1)
        return entry

    # --------------------------------------------------------
    # PAGE: PROJETO
    # --------------------------------------------------------
    def _pagina_projeto(self):
        page = self.paginas["PROJETO"]
        self._titulo_pagina(
            page,
            "PROJETO",
            "Leitura local do projeto alvo para saber se o núcleo está pronto para sair do nível local e entrar no nível web."
        )

        line = tk.Frame(page.inner, bg="#08111f")
        line.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(line, "VERIFICAÇÃO DO DIRETÓRIO", "Leitura da pasta indicada para deploy.", height=420)
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        self.project_output = ReadOnlyText(left.body, height=22)
        self.project_output.pack(fill="both", expand=True)

        right = PanelBox(line, "AÇÕES DE PROJETO", "Comandos de leitura e prontidão.", height=420)
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))

        bar = tk.Frame(right.body, bg="#0f172a")
        bar.pack(fill="x", pady=(0, 10))
        ActionButton(bar, "Ler projeto", command=self.ler_projeto, primary=True).pack(side="left", padx=6)
        ActionButton(bar, "Gerar requirements.txt básico", command=self.gerar_requirements).pack(side="left", padx=6)
        ActionButton(bar, "Gerar vercel.json básico", command=self.gerar_vercel_json).pack(side="left", padx=6)

        info = ReadOnlyText(right.body, height=18)
        info.pack(fill="both", expand=True)
        info.set_text(
            "Nesta área o copiloto verifica:\n\n"
            "• se o diretório existe;\n"
            "• se há arquivos Python;\n"
            "• se existem sinais de portal web;\n"
            "• se já há requirements.txt;\n"
            "• se já há vercel.json;\n"
            "• se o projeto está minimamente pronto para publicação.\n\n"
            "As ações desta tela não publicam nada sozinhas. Elas preparam o terreno."
        )

    # --------------------------------------------------------
    # PAGE: VALIDAÇÃO
    # --------------------------------------------------------
    def _pagina_validacao(self):
        page = self.paginas["VALIDAÇÃO"]
        self._titulo_pagina(
            page,
            "VALIDAÇÃO",
            "Testes reais de comunicação com GitHub e Vercel a partir dos tokens informados."
        )

        line = tk.Frame(page.inner, bg="#08111f")
        line.pack(fill="both", expand=True, padx=16, pady=6)

        left = PanelBox(line, "TESTES DE ACESSO", "Validação de conectividade e identidade.", height=420)
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))

        btns = tk.Frame(left.body, bg="#0f172a")
        btns.pack(fill="x", pady=(0, 10))
        ActionButton(btns, "Validar GitHub", command=self.validar_github, primary=True).pack(side="left", padx=6)
        ActionButton(btns, "Validar Vercel", command=self.validar_vercel).pack(side="left", padx=6)
        ActionButton(btns, "Validar tudo", command=self.validar_tudo).pack(side="left", padx=6)

        self.validation_output = ReadOnlyText(left.body, height=18)
        self.validation_output.pack(fill="both", expand=True)

        right = PanelBox(line, "TESTES DE AMBIENTE", "Leitura local de git, python e estrutura de comando.", height=420)
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))

        btns2 = tk.Frame(right.body, bg="#0f172a")
        btns2.pack(fill="x", pady=(0, 10))
        ActionButton(btns2, "Checar git", command=self.checar_git).pack(side="left", padx=6)
        ActionButton(btns2, "Checar python", command=self.checar_python).pack(side="left", padx=6)
        ActionButton(btns2, "Checar pip", command=self.checar_pip).pack(side="left", padx=6)

        self.env_output = ReadOnlyText(right.body, height=18)
        self.env_output.pack(fill="both", expand=True)

    # --------------------------------------------------------
    # PAGE: LOG
    # --------------------------------------------------------
    def _pagina_log(self):
        page = self.paginas["LOG OPERACIONAL"]
        self._titulo_pagina(
            page,
            "LOG OPERACIONAL",
            "Registro de tudo o que o copiloto faz, valida, sugere e bloqueia."
        )

        box = PanelBox(page.inner, "TRILHA DO COPILOTO", "Acompanhe aqui o comportamento do módulo.", height=520)
        box.pack(fill="both", expand=True, padx=16, pady=6)

        topbar = tk.Frame(box.body, bg="#0f172a")
        topbar.pack(fill="x", pady=(0, 10))
        ActionButton(topbar, "Atualizar log", command=self.atualizar_log, primary=True).pack(side="left", padx=6)
        ActionButton(topbar, "Limpar log", command=self.limpar_log).pack(side="left", padx=6)

        self.log_output = ReadOnlyText(box.body, height=24)
        self.log_output.pack(fill="both", expand=True)
        self.atualizar_log()

    # --------------------------------------------------------
    # CONFIG
    # --------------------------------------------------------
    def salvar_config(self):
        data = {
            "project_dir": self.entry_project_dir.get().strip(),
            "github_token_b64": encode_secret(self.entry_github_token.get().strip()),
            "vercel_token_b64": encode_secret(self.entry_vercel_token.get().strip()),
            "repo": self.entry_repo.get().strip(),
            "vercel_project": self.entry_vercel_project.get().strip(),
            "vercel_team": self.entry_vercel_team.get().strip(),
            "branch": self.entry_branch.get().strip(),
            "domain": self.entry_domain.get().strip(),
            "saved_at": now_str(),
        }
        write_json_file(CONFIG_FILE, data)
        safe_write_log("Configuração local salva.")
        self.atualizar_log()
        messagebox.showinfo("Configuração", f"Configuração salva em:\n{CONFIG_FILE}")

    def _carregar_config(self):
        self.config_data = read_json_file(CONFIG_FILE)

        if hasattr(self, "entry_project_dir"):
            self.entry_project_dir.delete(0, "end")
            self.entry_project_dir.insert(0, self.config_data.get("project_dir", ""))

            self.entry_github_token.delete(0, "end")
            self.entry_github_token.insert(0, decode_secret(self.config_data.get("github_token_b64", "")))

            self.entry_vercel_token.delete(0, "end")
            self.entry_vercel_token.insert(0, decode_secret(self.config_data.get("vercel_token_b64", "")))

            self.entry_repo.delete(0, "end")
            self.entry_repo.insert(0, self.config_data.get("repo", ""))

            self.entry_vercel_project.delete(0, "end")
            self.entry_vercel_project.insert(0, self.config_data.get("vercel_project", ""))

            self.entry_vercel_team.delete(0, "end")
            self.entry_vercel_team.insert(0, self.config_data.get("vercel_team", ""))

            self.entry_branch.delete(0, "end")
            self.entry_branch.insert(0, self.config_data.get("branch", "main"))

            self.entry_domain.delete(0, "end")
            self.entry_domain.insert(0, self.config_data.get("domain", ""))

        safe_write_log("Configuração local recarregada.")
        self.atualizar_log()

    def limpar_campos(self):
        for entry in [
            self.entry_project_dir,
            self.entry_github_token,
            self.entry_vercel_token,
            self.entry_repo,
            self.entry_vercel_project,
            self.entry_vercel_team,
            self.entry_branch,
            self.entry_domain,
        ]:
            entry.delete(0, "end")
        safe_write_log("Campos de credenciais/configuração limpos na interface.")
        self.atualizar_log()

    # --------------------------------------------------------
    # PROJETO
    # --------------------------------------------------------
    def ler_projeto(self):
        project_dir = self.entry_project_dir.get().strip()
        if not project_dir:
            messagebox.showwarning("Projeto", "Informe o diretório do projeto.")
            return

        path = Path(project_dir)
        if not path.exists() or not path.is_dir():
            self.project_output.set_text("Diretório inválido ou inexistente.")
            self.card_project.set_value("ERRO", "Diretório não encontrado")
            safe_write_log(f"Leitura de projeto falhou: diretório inválido -> {project_dir}")
            self.atualizar_log()
            return

        py_files = list(path.rglob("*.py"))
        req_exists = (path / "requirements.txt").exists()
        vercel_exists = (path / "vercel.json").exists()
        git_exists = (path / ".git").exists()

        report = [
            f"DIRETÓRIO: {path}",
            "",
            f"Arquivos Python encontrados: {len(py_files)}",
            f"requirements.txt: {'SIM' if req_exists else 'NÃO'}",
            f"vercel.json: {'SIM' if vercel_exists else 'NÃO'}",
            f".git presente: {'SIM' if git_exists else 'NÃO'}",
            "",
            "Primeiros arquivos Python detectados:",
        ]

        for f in py_files[:20]:
            report.append(f"• {f.relative_to(path)}")

        if len(py_files) > 20:
            report.append(f"... e mais {len(py_files) - 20} arquivo(s)")

        if len(py_files) > 0:
            status = "LIDO"
            subtitle = f"{len(py_files)} arquivos Python encontrados"
        else:
            status = "FRACO"
            subtitle = "Projeto sem .py detectado"

        self.project_output.set_text("\n".join(report))
        self.card_project.set_value(status, subtitle)
        safe_write_log(f"Projeto lido: {project_dir} | py={len(py_files)} | req={req_exists} | vercel={vercel_exists}")
        self.atualizar_log()

    def gerar_requirements(self):
        project_dir = self.entry_project_dir.get().strip()
        if not project_dir:
            messagebox.showwarning("Projeto", "Informe o diretório do projeto.")
            return

        path = Path(project_dir)
        if not path.exists():
            messagebox.showerror("Projeto", "Diretório não encontrado.")
            return

        req = path / "requirements.txt"
        if not req.exists():
            req.write_text("flask\n", encoding="utf-8")
            safe_write_log(f"requirements.txt básico gerado em {req}")
            messagebox.showinfo("requirements.txt", f"Arquivo criado:\n{req}")
        else:
            safe_write_log(f"requirements.txt já existia em {req}")
            messagebox.showinfo("requirements.txt", "O arquivo já existe.")
        self.atualizar_log()

    def gerar_vercel_json(self):
        project_dir = self.entry_project_dir.get().strip()
        if not project_dir:
            messagebox.showwarning("Projeto", "Informe o diretório do projeto.")
            return

        path = Path(project_dir)
        if not path.exists():
            messagebox.showerror("Projeto", "Diretório não encontrado.")
            return

        vercel_path = path / "vercel.json"
        if not vercel_path.exists():
            data = {
                "version": 2,
                "builds": [{"src": "app.py", "use": "@vercel/python"}],
                "routes": [{"src": "/(.*)", "dest": "app.py"}]
            }
            write_json_file(vercel_path, data)
            safe_write_log(f"vercel.json básico gerado em {vercel_path}")
            messagebox.showinfo("vercel.json", f"Arquivo criado:\n{vercel_path}")
        else:
            safe_write_log(f"vercel.json já existia em {vercel_path}")
            messagebox.showinfo("vercel.json", "O arquivo já existe.")
        self.atualizar_log()

    # --------------------------------------------------------
    # VALIDAÇÕES
    # --------------------------------------------------------
    def validar_github(self):
        token = self.entry_github_token.get().strip()
        if not token:
            self.validation_output.set_text("Token do GitHub não informado.")
            self.card_github.set_value("AUSENTE", "Token não informado")
            safe_write_log("Validação GitHub falhou: token ausente.")
            self.atualizar_log()
            return

        result = github_api_get(token, "/user")
        if result["ok"]:
            login = result["data"].get("login", "desconhecido")
            name = result["data"].get("name", "")
            text = (
                "GITHUB VALIDADO COM SUCESSO\n\n"
                f"Login: {login}\n"
                f"Nome : {name}\n"
                f"ID   : {result['data'].get('id')}\n"
                f"Token: {mask_secret(token)}\n"
            )
            self.validation_output.set_text(text)
            self.card_github.set_value("OK", f"Usuário: {login}")
            safe_write_log(f"GitHub validado com sucesso para usuário {login}.")
        else:
            text = (
                "FALHA NA VALIDAÇÃO DO GITHUB\n\n"
                f"Status: {result.get('status')}\n"
                f"Erro  : {result.get('error')}\n"
                f"Token : {mask_secret(token)}"
            )
            self.validation_output.set_text(text)
            self.card_github.set_value("ERRO", f"Status {result.get('status')}")
            safe_write_log(f"GitHub falhou na validação. Status={result.get('status')}")
        self.atualizar_log()

    def validar_vercel(self):
        token = self.entry_vercel_token.get().strip()
        if not token:
            self.validation_output.set_text("Token da Vercel não informado.")
            self.card_vercel.set_value("AUSENTE", "Token não informado")
            safe_write_log("Validação Vercel falhou: token ausente.")
            self.atualizar_log()
            return

        result = vercel_api_get(token, "/v2/user")
        if result["ok"]:
            user = result["data"].get("user", {})
            username = user.get("username", "desconhecido")
            email = user.get("email", "")
            text = (
                "VERCEL VALIDADA COM SUCESSO\n\n"
                f"Usuário: {username}\n"
                f"E-mail : {email}\n"
                f"ID     : {user.get('id')}\n"
                f"Token  : {mask_secret(token)}\n"
            )
            self.validation_output.set_text(text)
            self.card_vercel.set_value("OK", f"Usuário: {username}")
            safe_write_log(f"Vercel validada com sucesso para usuário {username}.")
        else:
            text = (
                "FALHA NA VALIDAÇÃO DA VERCEL\n\n"
                f"Status: {result.get('status')}\n"
                f"Erro  : {result.get('error')}\n"
                f"Token : {mask_secret(token)}"
            )
            self.validation_output.set_text(text)
            self.card_vercel.set_value("ERRO", f"Status {result.get('status')}")
            safe_write_log(f"Vercel falhou na validação. Status={result.get('status')}")
        self.atualizar_log()

    def validar_tudo(self):
        self.stop_requested = False
        self.validar_github()
        if self.stop_requested:
            return
        self.validar_vercel()
        if self.stop_requested:
            return
        self.ler_projeto()
        self.card_deploy.set_value("PRONTO?", "Validação composta executada")
        safe_write_log("Validação completa executada: GitHub + Vercel + Projeto.")
        self.atualizar_log()

    # --------------------------------------------------------
    # AMBIENTE
    # --------------------------------------------------------
    def checar_git(self):
        result = run_command(["git", "--version"])
        self.env_output.set_text(
            "CHECAGEM DO GIT\n\n"
            f"OK    : {result['ok']}\n"
            f"CODE  : {result['code']}\n"
            f"STDOUT:\n{result['stdout'] or '(vazio)'}\n\n"
            f"STDERR:\n{result['stderr'] or '(vazio)'}"
        )
        safe_write_log(f"Checagem git executada. ok={result['ok']} code={result['code']}")
        self.atualizar_log()

    def checar_python(self):
        result = run_command(["python", "--version"])
        self.env_output.set_text(
            "CHECAGEM DO PYTHON\n\n"
            f"OK    : {result['ok']}\n"
            f"CODE  : {result['code']}\n"
            f"STDOUT:\n{result['stdout'] or '(vazio)'}\n\n"
            f"STDERR:\n{result['stderr'] or '(vazio)'}"
        )
        safe_write_log(f"Checagem python executada. ok={result['ok']} code={result['code']}")
        self.atualizar_log()

    def checar_pip(self):
        result = run_command(["pip", "--version"])
        self.env_output.set_text(
            "CHECAGEM DO PIP\n\n"
            f"OK    : {result['ok']}\n"
            f"CODE  : {result['code']}\n"
            f"STDOUT:\n{result['stdout'] or '(vazio)'}\n\n"
            f"STDERR:\n{result['stderr'] or '(vazio)'}"
        )
        safe_write_log(f"Checagem pip executada. ok={result['ok']} code={result['code']}")
        self.atualizar_log()

    # --------------------------------------------------------
    # LOG
    # --------------------------------------------------------
    def atualizar_log(self):
        if not LOG_FILE.exists():
            self.log_output.set_text("Log ainda não criado.")
            return
        try:
            self.log_output.set_text(LOG_FILE.read_text(encoding="utf-8"))
        except Exception as e:
            self.log_output.set_text(f"Falha ao ler log:\n{e}")

    def limpar_log(self):
        try:
            LOG_FILE.write_text("", encoding="utf-8")
            self.atualizar_log()
            safe_write_log("Log reiniciado.")
            self.atualizar_log()
        except Exception as e:
            messagebox.showerror("Log", str(e))

    # --------------------------------------------------------
    # CONTROLE
    # --------------------------------------------------------
    def stop_copilot(self):
        self.stop_requested = True
        self.card_deploy.set_value("PAUSADO", "Parada solicitada manualmente")
        safe_write_log("PARADA solicitada manualmente pelo operador.")
        self.atualizar_log()
        messagebox.showinfo("Copiloto", "Parada solicitada. O copiloto foi marcado como pausado.")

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
            bat_path = desktop / "ABRIR_IOTEC_DEPLOY_COPILOT.bat"

            conteudo = (
                "@echo off\n"
                "title IOTEC DEPLOY COPILOT\n"
                f'cd /d "{script_path.parent}"\n'
                f'"{python_exe}" "{script_path}"\n'
                "pause\n"
            )
            bat_path.write_text(conteudo, encoding="utf-8")
            messagebox.showinfo("Atalho criado", f"Atalho criado com sucesso na Área de Trabalho:\n\n{bat_path}")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível criar o atalho.\n\n{e}")


def main():
    app = IOTECDeployCopilot()
    app.mainloop()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print(traceback.format_exc())
        input("Pressione ENTER para fechar...")