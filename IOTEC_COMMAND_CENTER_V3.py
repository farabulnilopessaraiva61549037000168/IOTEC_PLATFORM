# ============================================================
# IOTEC_COMMAND_CENTER_V3.py
# IOTEC - Construtora Digital
# Plataforma Institucional de Comando, Apresentação e Governança
# VERSÃO 3
# Recursos:
# - Splash screen cinematográfica
# - Login institucional
# - Persistência local em JSON
# - Banco SQLite
# - Modo Prefeitura / Empresa / Saúde
# - Lançador para Área de Trabalho
# - Cockpit com especialistas embarcados
# ============================================================

from __future__ import annotations

import json
import os
import sqlite3
import sys
import textwrap
import traceback
import tkinter as tk
from dataclasses import dataclass, field, asdict
from datetime import datetime
from tkinter import ttk, messagebox
from typing import Dict, List, Tuple


# ============================================================
# IDENTIDADE E CAMINHOS
# ============================================================

APP_NAME = "IOTEC Command Center V3"
APP_FOLDER = "IOTEC_COMMAND_CENTER"
CONFIG_FILE = "iotec_config.json"
DB_FILE = "iotec_data.db"


def get_app_dir() -> str:
    base = os.path.join(os.path.expanduser("~"), "Documents", APP_FOLDER)
    os.makedirs(base, exist_ok=True)
    return base


def get_config_path() -> str:
    return os.path.join(get_app_dir(), CONFIG_FILE)


def get_db_path() -> str:
    return os.path.join(get_app_dir(), DB_FILE)


def get_desktop_path() -> str:
    candidates = [
        os.path.join(os.path.expanduser("~"), "Desktop"),
        os.path.join(os.path.expanduser("~"), "Área de Trabalho"),
    ]
    for c in candidates:
        if os.path.isdir(c):
            return c
    return os.path.expanduser("~")


# ============================================================
# MODELOS
# ============================================================

@dataclass
class Metric:
    title: str
    value: str
    subtitle: str


@dataclass
class AlertItem:
    level: str
    title: str
    detail: str
    recommendation: str


@dataclass
class SpecialistOpinion:
    specialist: str
    focus: str
    analysis: str
    recommendation: str
    priority: str


@dataclass
class SectorModule:
    name: str
    description: str
    applications: List[str]
    public_focus: bool
    metrics: List[Metric] = field(default_factory=list)
    alerts: List[AlertItem] = field(default_factory=list)
    specialist_opinions: List[SpecialistOpinion] = field(default_factory=list)


# ============================================================
# CONFIGURAÇÃO PERSISTENTE
# ============================================================

DEFAULT_CONFIG = {
    "company_name": "IOTEC",
    "company_subtitle": "Construtora Digital",
    "client_name": "Cliente Institucional",
    "selected_sector": "Gestão Pública",
    "selected_mode": "Prefeitura",
    "theme_variant": "institucional",
    "last_user": "Administrador",
    "window_geometry": "1520x930",
}


def load_config() -> dict:
    path = get_config_path()
    if not os.path.exists(path):
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        merged = DEFAULT_CONFIG.copy()
        merged.update(data)
        return merged
    except Exception:
        return DEFAULT_CONFIG.copy()


def save_config(data: dict) -> None:
    path = get_config_path()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ============================================================
# BANCO SQLITE
# ============================================================

class LocalDatabase:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_db()

    def connect(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        conn = self.connect()
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS app_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_time TEXT NOT NULL,
                category TEXT NOT NULL,
                message TEXT NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS saved_context (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key_name TEXT NOT NULL UNIQUE,
                value_text TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS login_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_name TEXT NOT NULL,
                mode_name TEXT NOT NULL,
                login_time TEXT NOT NULL
            )
        """)

        conn.commit()
        conn.close()

    def log(self, category: str, message: str) -> None:
        conn = self.connect()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO app_log (event_time, category, message) VALUES (?, ?, ?)",
            (datetime.now().isoformat(), category, message),
        )
        conn.commit()
        conn.close()

    def save_context(self, key_name: str, value_text: str) -> None:
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO saved_context (key_name, value_text, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(key_name) DO UPDATE SET
                value_text=excluded.value_text,
                updated_at=excluded.updated_at
        """, (key_name, value_text, datetime.now().isoformat()))
        conn.commit()
        conn.close()

    def get_context(self, key_name: str, default: str = "") -> str:
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("SELECT value_text FROM saved_context WHERE key_name = ?", (key_name,))
        row = cur.fetchone()
        conn.close()
        return row[0] if row else default

    def register_login(self, user_name: str, mode_name: str) -> None:
        conn = self.connect()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO login_history (user_name, mode_name, login_time) VALUES (?, ?, ?)",
            (user_name, mode_name, datetime.now().isoformat()),
        )
        conn.commit()
        conn.close()

    def latest_logs(self, limit: int = 20) -> List[Tuple[str, str, str]]:
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("""
            SELECT event_time, category, message
            FROM app_log
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))
        rows = cur.fetchall()
        conn.close()
        return rows


# ============================================================
# DADOS DE DEMONSTRAÇÃO
# ============================================================

def build_sector_catalog() -> Dict[str, SectorModule]:
    public_admin_metrics = [
        Metric("Processos Monitorados", "124", "Demandas ativas em análise estrutural"),
        Metric("Licitações Sensíveis", "11", "Processos com risco de atraso ou conflito"),
        Metric("Contratos Próximos do Vencimento", "08", "Acompanhamento preventivo"),
        Metric("Score de Conformidade", "92%", "Aderência estimada ao fluxo institucional"),
    ]
    public_admin_alerts = [
        AlertItem(
            "CRÍTICO",
            "Risco de desabastecimento em saúde",
            "O sistema detectou tendência de ruptura em itens de uso contínuo caso o fluxo de contratação permaneça sem avanço nos próximos dias.",
            "Iniciar rito de contratação preventiva, revisar estoque e validar prioridade executiva.",
        ),
        AlertItem(
            "ALTO",
            "Licitação com pendência documental",
            "Há indício de incompletude no conjunto documental exigido para avanço do processo.",
            "Submeter o processo à conferência técnica interna antes da próxima etapa.",
        ),
        AlertItem(
            "MODERADO",
            "Contrato próximo da vigência final",
            "Contrato relevante com janela curta para renovação, substituição ou nova contratação.",
            "Abrir análise estratégica e cronograma de decisão para evitar descontinuidade.",
        ),
    ]
    public_admin_opinions = [
        SpecialistOpinion(
            "Auditor Virtual",
            "Conformidade e rastreabilidade",
            "A governança operacional apresenta boa estrutura visual, porém alguns processos devem ser reforçados com trilha documental e validação de etapas sensíveis.",
            "Priorizar checklist técnico antes de homologações e fechamentos administrativos.",
            "Alta",
        ),
        SpecialistOpinion(
            "Consultor de Licitações",
            "Planejamento e rito contratual",
            "A principal oportunidade está no planejamento antecipado das contratações, reduzindo atrasos por instrução incompleta ou por abertura tardia do processo.",
            "Adotar agenda preditiva por categoria de compra e matriz de criticidade.",
            "Alta",
        ),
        SpecialistOpinion(
            "Analista de Dados",
            "Padrões, gargalos e previsão",
            "A leitura dos indicadores sugere que o ganho de eficiência virá da unificação de painéis, alertas e priorização dos fluxos por risco institucional.",
            "Centralizar dados críticos em cockpit executivo com visão por secretaria.",
            "Média",
        ),
        SpecialistOpinion(
            "Assessor Estratégico",
            "Decisão do gestor",
            "O gestor se beneficia mais quando visualiza riscos, urgências e consequências administrativas sem precisar navegar por excesso de telas ou documentos dispersos.",
            "Entregar decisão orientada, clara e acompanhada de justificativa técnica.",
            "Alta",
        ),
    ]

    engineering_metrics = [
        Metric("Projetos Estruturados", "38", "Portfólio técnico em evolução"),
        Metric("Obras com Monitoramento", "14", "Acompanhamento físico-operacional"),
        Metric("Risco de Replanejamento", "06", "Frentes com provável revisão técnica"),
        Metric("Eficiência de Entrega", "88%", "Estimativa operacional do ecossistema"),
    ]
    engineering_alerts = [
        AlertItem(
            "ALTO",
            "Divergência entre escopo e execução",
            "O módulo detectou diferença entre fase projetada e avanço registrado.",
            "Executar revisão do cronograma, escopo e documentação de medição.",
        ),
        AlertItem(
            "MODERADO",
            "Pressão orçamentária na fase de aquisição",
            "Custos de aquisição indicam necessidade de validação comparativa.",
            "Reforçar matriz de suprimentos e planejamento preventivo.",
        ),
    ]
    engineering_opinions = [
        SpecialistOpinion(
            "Arquiteto de Sistemas",
            "Integração multidisciplinar",
            "O setor técnico ganha desempenho com dados centralizados e leitura visual do ciclo de projeto.",
            "Unificar projeto, suprimentos, cronograma e risco em um painel único.",
            "Alta",
        ),
        SpecialistOpinion(
            "Consultor de Engenharia",
            "Execução e controle",
            "Os melhores resultados surgem quando a gestão visual antecipa gargalos construtivos.",
            "Criar gatilhos de revisão para etapas com atraso ou incompatibilidade.",
            "Média",
        ),
    ]

    business_metrics = [
        Metric("Operações Integradas", "57", "Fluxos empresariais em acompanhamento"),
        Metric("Decisões Prioritárias", "09", "Demandas com necessidade executiva"),
        Metric("Risco Operacional", "13%", "Exposição estimada do cenário atual"),
        Metric("Consistência de Dados", "95%", "Nível interno de organização"),
    ]
    business_alerts = [
        AlertItem(
            "MODERADO",
            "Concentração excessiva de decisões em poucos agentes",
            "A operação mostra dependência de poucos pontos humanos de validação.",
            "Distribuir checkpoints e automatizar rotinas repetitivas.",
        ),
        AlertItem(
            "ALTO",
            "Falta de cockpit unificado por área",
            "As decisões estão sendo tomadas com dados fragmentados.",
            "Adotar painel executivo transversal com leitura financeira, operacional e estratégica.",
        ),
    ]
    business_opinions = [
        SpecialistOpinion(
            "Consultor Empresarial",
            "Escala e padronização",
            "A expansão sustentável depende de automação, padronização e leitura de risco.",
            "Implantar núcleo de governança digital com inteligência embarcada.",
            "Alta",
        )
    ]

    health_metrics = [
        Metric("Unidades Observadas", "16", "Estruturas assistenciais em leitura dinâmica"),
        Metric("Itens de Maior Sensibilidade", "09", "Pontos críticos com impacto operacional"),
        Metric("Cobertura de Painel", "94%", "Leitura integrada do cenário de saúde"),
        Metric("Resposta Gerencial", "86%", "Estimativa de prontidão analítica"),
    ]
    health_alerts = [
        AlertItem(
            "CRÍTICO",
            "Oscilação no fluxo de abastecimento",
            "Itens sensíveis demandam reorganização de prioridade para prevenir ruptura.",
            "Consolidar painel de estoque, previsão de consumo e decisão executiva.",
        ),
        AlertItem(
            "ALTO",
            "Dependência de etapa documental",
            "A cadeia administrativa de saúde apresenta ponto de atraso concentrado.",
            "Acelerar conferência técnica e gatilho de regularização.",
        ),
    ]
    health_opinions = [
        SpecialistOpinion(
            "Especialista em Saúde Operacional",
            "Suprimento e continuidade assistencial",
            "A operação se fortalece quando o sistema antecipa rupturas e transforma sinais difusos em ação coordenada.",
            "Criar visão integrada entre consumo, suprimento e urgência assistencial.",
            "Alta",
        ),
        SpecialistOpinion(
            "Analista Biomédico de Fluxo",
            "Leitura técnica e sensibilidade operacional",
            "O painel deve refletir criticidade sem exagero visual, preservando clareza e seriedade técnica.",
            "Usar painéis sintéticos com aprofundamento gradual por unidade e categoria.",
            "Média",
        ),
    ]

    agronomy_metrics = [
        Metric("Áreas Monitoradas", "22", "Frentes produtivas acompanhadas"),
        Metric("Insumos Críticos", "05", "Itens que exigem planejamento antecipado"),
        Metric("Janela Operacional", "14 dias", "Tempo ideal para ação coordenada"),
        Metric("Rendimento Projetado", "91%", "Cenário operacional estimado"),
    ]
    agronomy_alerts = [
        AlertItem(
            "ALTO",
            "Janela técnica curta para operação crítica",
            "Há sensibilidade no tempo de resposta para preservar desempenho produtivo.",
            "Executar ação orientada por prioridade e disponibilidade logística.",
        )
    ]
    agronomy_opinions = [
        SpecialistOpinion(
            "Especialista Agroindustrial",
            "Cadeia operacional",
            "A integração entre insumos, execução e previsão reduz desperdícios e perdas.",
            "Orquestrar logística, suprimentos e inteligência preditiva em um só cockpit.",
            "Alta",
        )
    ]

    return {
        "Gestão Pública": SectorModule(
            name="Gestão Pública",
            description="Módulo voltado à governança institucional, inteligência administrativa, acompanhamento de processos, contratações, riscos, conformidade e apoio à decisão.",
            applications=["Prefeituras", "Secretarias de Saúde", "Secretarias de Educação", "Controladoria", "Setor de Compras", "Gestão de Contratos"],
            public_focus=True,
            metrics=public_admin_metrics,
            alerts=public_admin_alerts,
            specialist_opinions=public_admin_opinions,
        ),
        "Arquitetura e Engenharia": SectorModule(
            name="Arquitetura e Engenharia",
            description="Monitoramento técnico, integração de projetos, suprimentos, execução, revisão de risco e leitura institucional de cronogramas e entregas.",
            applications=["Engenharia Civil", "Arquitetura", "Urbanismo", "Infraestrutura", "Monitoramento de Obras"],
            public_focus=False,
            metrics=engineering_metrics,
            alerts=engineering_alerts,
            specialist_opinions=engineering_opinions,
        ),
        "Administração de Empresas": SectorModule(
            name="Administração de Empresas",
            description="Plataforma de inteligência operacional, integração de áreas, governança digital, padronização de fluxos e apoio a decisões estratégicas.",
            applications=["Empresas Privadas", "Grupos Empresariais", "Operações Comerciais", "Backoffice Corporativo"],
            public_focus=False,
            metrics=business_metrics,
            alerts=business_alerts,
            specialist_opinions=business_opinions,
        ),
        "Saúde e Biomedicina": SectorModule(
            name="Saúde e Biomedicina",
            description="Leitura institucional de sensibilidade operacional, suprimentos, continuidade assistencial, risco de ruptura e decisão orientada para ambientes de saúde.",
            applications=["Secretarias de Saúde", "Biomedicina", "Unidades Assistenciais", "Controle Operacional em Saúde"],
            public_focus=True,
            metrics=health_metrics,
            alerts=health_alerts,
            specialist_opinions=health_opinions,
        ),
        "Agroindústria e Agronomia": SectorModule(
            name="Agroindústria e Agronomia",
            description="Leitura operacional, previsão de insumos, controle de janelas críticas, coordenação logística e inteligência para produção.",
            applications=["Agroindústria", "Agronomia", "Suprimentos Agrícolas", "Planejamento de Campo"],
            public_focus=False,
            metrics=agronomy_metrics,
            alerts=agronomy_alerts,
            specialist_opinions=agronomy_opinions,
        ),
    }


# ============================================================
# UTILITÁRIOS
# ============================================================

def safe_wrap(text: str, width: int = 90) -> str:
    return textwrap.fill(text, width=width)


def now_local_string() -> Tuple[str, str]:
    current = datetime.now()
    return current.strftime("%d/%m/%Y"), current.strftime("%H:%M:%S")


def calculate_overview(module: SectorModule) -> Dict[str, str]:
    critical = sum(1 for a in module.alerts if a.level.upper() == "CRÍTICO")
    high = sum(1 for a in module.alerts if a.level.upper() == "ALTO")
    moderate = sum(1 for a in module.alerts if a.level.upper() == "MODERADO")
    recommendations = len(module.specialist_opinions)
    applications = len(module.applications)
    return {
        "critical": str(critical),
        "high": str(high),
        "moderate": str(moderate),
        "recommendations": str(recommendations),
        "applications": str(applications),
    }


def generate_sales_pitch(company_name: str, sector_name: str, client_name: str, mode_name: str) -> str:
    base = (
        f"{company_name} apresenta uma plataforma institucional desenhada para transformar a gestão de "
        f"{sector_name.lower()} em uma operação mais clara, monitorável e orientada por inteligência. "
        f"Este ambiente foi preparado para permitir que {client_name} visualize gargalos, riscos, prioridades "
        f"e benefícios sem depender de longas explicações humanas."
    )
    value = (
        f"No modo {mode_name.lower()}, o sistema se apresenta, demonstra valor, organiza o fluxo interno "
        "e orienta decisões com apoio de especialistas virtuais embarcados."
    )
    impact = (
        "Na prática, isso reduz improviso, melhora percepção de controle, fortalece a seriedade da operação "
        "e cria um ambiente premium de confiança para gestores públicos e empresariais."
    )
    return f"{safe_wrap(base)}\n\n{safe_wrap(value)}\n\n{safe_wrap(impact)}"


def generate_specialist_consensus(module: SectorModule, client_name: str) -> str:
    parts = [f"Análise consolidada para {client_name}:"]
    for opinion in module.specialist_opinions:
        parts.append(
            f"- {opinion.specialist}: {opinion.recommendation} "
            f"(Foco: {opinion.focus}; Prioridade: {opinion.priority})."
        )
    parts.append(
        "Síntese institucional: a melhor rota é antecipar decisões críticas, reforçar a organização interna "
        "e manter visão executiva contínua por meio do cockpit."
    )
    return "\n".join(parts)


def create_desktop_launcher(script_path: str, launcher_name: str = "IOTEC_Cockpit_V3.bat") -> str:
    desktop = get_desktop_path()
    os.makedirs(desktop, exist_ok=True)

    python_exe = sys.executable
    launcher_path = os.path.join(desktop, launcher_name)

    bat_content = f'''@echo off
title IOTEC Cockpit V3
cd /d "{os.path.dirname(script_path)}"
"{python_exe}" "{script_path}"
pause
'''
    with open(launcher_path, "w", encoding="utf-8") as f:
        f.write(bat_content)

    return launcher_path


# ============================================================
# COMPONENTES VISUAIS
# ============================================================

class ScrollableFrame(ttk.Frame):
    def __init__(self, master, canvas_bg="#09111d", *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.canvas = tk.Canvas(self, highlightthickness=0, bd=0, bg=canvas_bg)
        self.v_scroll = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = ttk.Frame(self)

        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.window_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.v_scroll.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.v_scroll.pack(side="right", fill="y")
        self.canvas.bind("<Configure>", self._resize_inner)
        self._bind_mousewheel()

    def _resize_inner(self, event):
        self.canvas.itemconfig(self.window_id, width=event.width)

    def _bind_mousewheel(self):
        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)


class HoverFrame(ttk.Frame):
    def __init__(self, master, normal_style="StatCard.TFrame", hover_style="StatCardHover.TFrame", **kwargs):
        super().__init__(master, style=normal_style, **kwargs)
        self.normal_style = normal_style
        self.hover_style = hover_style
        self._bind_recursive(self)

    def _bind_recursive(self, widget):
        widget.bind("<Enter>", self.on_enter)
        widget.bind("<Leave>", self.on_leave)
        for child in widget.winfo_children():
            self._bind_recursive(child)

    def on_enter(self, _event):
        self.configure(style=self.hover_style)

    def on_leave(self, _event):
        self.configure(style=self.normal_style)


class Card(ttk.Frame):
    def __init__(self, master, title: str, subtitle: str = "", height: int = 180, body_bg="#0f1a2c"):
        super().__init__(master, style="Card.TFrame", padding=0)
        self.body_bg = body_bg

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        header = ttk.Frame(self, style="CardHeader.TFrame")
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)

        title_lbl = ttk.Label(header, text=title, style="CardTitle.TLabel")
        title_lbl.grid(row=0, column=0, sticky="w", padx=14, pady=(10, 2))

        if subtitle:
            sub_lbl = ttk.Label(header, text=subtitle, style="CardSubtitle.TLabel")
            sub_lbl.grid(row=1, column=0, sticky="w", padx=14, pady=(0, 10))

        body = ttk.Frame(self, style="CardBody.TFrame")
        body.grid(row=1, column=0, sticky="nsew")
        body.columnconfigure(0, weight=1)
        body.rowconfigure(0, weight=1)

        self.text = tk.Text(
            body,
            wrap="word",
            relief="flat",
            bd=0,
            font=("Segoe UI", 10),
            bg=self.body_bg,
            fg="#e8f0ff",
            insertbackground="#e8f0ff",
            padx=12,
            pady=10,
            height=max(6, height // 22),
        )
        self.scroll = ttk.Scrollbar(body, orient="vertical", command=self.text.yview)
        self.text.configure(yscrollcommand=self.scroll.set)
        self.text.grid(row=0, column=0, sticky="nsew")
        self.scroll.grid(row=0, column=1, sticky="ns")
        self.text.configure(state="disabled")

    def set_text(self, content: str):
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", content)
        self.text.configure(state="disabled")


# ============================================================
# SPLASH SCREEN
# ============================================================

class SplashScreen(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("IOTEC")
        self.overrideredirect(True)
        self.configure(bg="#07101b")

        width = 760
        height = 360
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = (screen_w - width) // 2
        y = (screen_h - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")

        frame = tk.Frame(self, bg="#07101b", bd=0, highlightthickness=1, highlightbackground="#1b3557")
        frame.pack(fill="both", expand=True, padx=2, pady=2)

        tk.Label(
            frame,
            text="IOTEC",
            font=("Segoe UI", 34, "bold"),
            bg="#07101b",
            fg="#f3f8ff"
        ).pack(pady=(55, 6))

        tk.Label(
            frame,
            text="Construtora Digital",
            font=("Segoe UI", 14),
            bg="#07101b",
            fg="#8bd0ff"
        ).pack()

        tk.Label(
            frame,
            text="Plataforma institucional de comando, apresentação e governança",
            font=("Segoe UI", 11),
            bg="#07101b",
            fg="#b6c8df"
        ).pack(pady=(22, 12))

        self.progress = ttk.Progressbar(frame, mode="determinate", maximum=100, length=420)
        self.progress.pack(pady=(8, 10))

        self.status = tk.Label(
            frame,
            text="Inicializando ambiente institucional...",
            font=("Segoe UI", 10),
            bg="#07101b",
            fg="#a1bddc"
        )
        self.status.pack()

        self.value = 0
        self.after(30, self.animate)

    def animate(self):
        self.value += 2
        self.progress["value"] = self.value

        if self.value < 25:
            self.status.config(text="Carregando identidade visual...")
        elif self.value < 50:
            self.status.config(text="Inicializando especialistas embarcados...")
        elif self.value < 75:
            self.status.config(text="Sincronizando relógio e estrutura local...")
        elif self.value < 100:
            self.status.config(text="Preparando cockpit executivo...")

        if self.value < 100:
            self.after(40, self.animate)
        else:
            self.status.config(text="Ambiente pronto.")


# ============================================================
# LOGIN
# ============================================================

class LoginDialog(tk.Toplevel):
    def __init__(self, master, config_data: dict):
        super().__init__(master)
        self.title("Login Institucional")
        self.configure(bg="#09121f")
        self.resizable(False, False)
        self.result = None

        width = 520
        height = 360
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = (screen_w - width) // 2
        y = (screen_h - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")

        self.user_var = tk.StringVar(value=config_data.get("last_user", "Administrador"))
        self.mode_var = tk.StringVar(value=config_data.get("selected_mode", "Prefeitura"))
        self.password_var = tk.StringVar(value="")

        container = ttk.Frame(self, padding=22)
        container.pack(fill="both", expand=True)

        style = ttk.Style(self)
        style.configure("LoginTitle.TLabel", background="#09121f", foreground="#eef5ff", font=("Segoe UI", 22, "bold"))
        style.configure("LoginSub.TLabel", background="#09121f", foreground="#8dc9ff", font=("Segoe UI", 10))
        style.configure("LoginField.TLabel", background="#09121f", foreground="#c2d2e7", font=("Segoe UI", 10))
        style.configure("Login.TFrame", background="#09121f")
        style.configure("LoginPrimary.TButton", font=("Segoe UI", 10, "bold"), padding=(12, 8))
        style.configure("LoginCancel.TButton", font=("Segoe UI", 10), padding=(12, 8))

        ttk.Label(container, text="IOTEC", style="LoginTitle.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(6, 0))
        ttk.Label(container, text="Acesso institucional ao cockpit", style="LoginSub.TLabel").grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 20))

        ttk.Label(container, text="Usuário", style="LoginField.TLabel").grid(row=2, column=0, sticky="w", pady=8)
        ttk.Entry(container, textvariable=self.user_var, width=34).grid(row=2, column=1, sticky="ew", pady=8)

        ttk.Label(container, text="Modo", style="LoginField.TLabel").grid(row=3, column=0, sticky="w", pady=8)
        ttk.Combobox(
            container,
            textvariable=self.mode_var,
            values=["Prefeitura", "Empresa", "Saúde"],
            state="readonly",
            width=31,
        ).grid(row=3, column=1, sticky="ew", pady=8)

        ttk.Label(container, text="Senha", style="LoginField.TLabel").grid(row=4, column=0, sticky="w", pady=8)
        ttk.Entry(container, textvariable=self.password_var, show="*", width=34).grid(row=4, column=1, sticky="ew", pady=8)

        note = (
            "Login demonstrativo local. O sistema registra o histórico de acesso no banco SQLite "
            "e ajusta a narrativa institucional conforme o modo selecionado."
        )
        msg = tk.Text(container, height=5, wrap="word", relief="flat", bd=0, bg="#09121f", fg="#9ab3d2", font=("Segoe UI", 9))
        msg.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(14, 16))
        msg.insert("1.0", safe_wrap(note, 62))
        msg.configure(state="disabled")

        btns = ttk.Frame(container)
        btns.grid(row=6, column=0, columnspan=2, sticky="e")

        ttk.Button(btns, text="Entrar", style="LoginPrimary.TButton", command=self.submit).pack(side="left", padx=(0, 8))
        ttk.Button(btns, text="Cancelar", style="LoginCancel.TButton", command=self.cancel).pack(side="left")

        container.columnconfigure(1, weight=1)
        self.bind("<Return>", lambda _e: self.submit())
        self.protocol("WM_DELETE_WINDOW", self.cancel)

        self.transient(master)
        self.grab_set()
        self.focus_force()

    def submit(self):
        user = self.user_var.get().strip()
        mode = self.mode_var.get().strip()
        password = self.password_var.get()

        if not user:
            messagebox.showwarning("Login", "Informe o nome do usuário.", parent=self)
            return

        # Login demonstrativo: aceita qualquer senha não vazia ou vazia para não travar uso.
        self.result = {
            "user_name": user,
            "mode_name": mode or "Prefeitura",
            "password": password,
        }
        self.destroy()

    def cancel(self):
        self.result = None
        self.destroy()


# ============================================================
# APLICAÇÃO PRINCIPAL
# ============================================================

class IOTECCommandCenterV3(tk.Tk):
    def __init__(self):
        super().__init__()
        self.withdraw()

        self.config_data = load_config()
        self.db = LocalDatabase(get_db_path())
        self.sectors = build_sector_catalog()
        self.current_user = self.config_data.get("last_user", "Administrador")
        self.current_mode = self.config_data.get("selected_mode", "Prefeitura")

        self._show_splash()
        self._run_login()

        self.company_name_var = tk.StringVar(value=self.config_data.get("company_name", "IOTEC"))
        self.company_subtitle_var = tk.StringVar(value=self.config_data.get("company_subtitle", "Construtora Digital"))
        self.client_name_var = tk.StringVar(value=self.config_data.get("client_name", "Cliente Institucional"))
        self.selected_sector_var = tk.StringVar(value=self.config_data.get("selected_sector", "Gestão Pública"))
        self.selected_mode_var = tk.StringVar(value=self.current_mode)
        self.fullscreen_var = tk.BooleanVar(value=False)

        self.title("IOTEC - Construtora Digital | Command Center V3")
        self.geometry(self.config_data.get("window_geometry", "1520x930"))
        self.minsize(1280, 790)
        self.configure(bg="#07101c")

        self._configure_styles()
        self._build_layout()
        self._bind_events()

        self.refresh_all()
        self.update_clock()
        self.deiconify()
        self.db.log("startup", f"Sistema iniciado por {self.current_user} no modo {self.current_mode}")

    # --------------------------------------------------------
    # INICIALIZAÇÃO VISUAL
    # --------------------------------------------------------
    def _show_splash(self):
        splash = SplashScreen(self)
        self.update_idletasks()
        splash.update()
        self.after(2200, splash.destroy)
        self.wait_window(splash)

    def _run_login(self):
        dialog = LoginDialog(self, self.config_data)
        self.wait_window(dialog)

        if not dialog.result:
            self.destroy()
            raise SystemExit

        self.current_user = dialog.result["user_name"]
        self.current_mode = dialog.result["mode_name"]
        self.config_data["last_user"] = self.current_user
        self.config_data["selected_mode"] = self.current_mode
        save_config(self.config_data)
        self.db.register_login(self.current_user, self.current_mode)

    # --------------------------------------------------------
    # ESTILOS
    # --------------------------------------------------------
    def _configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("TFrame", background="#07101c")
        style.configure("TNotebook", background="#07101c", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(14, 8), font=("Segoe UI", 10, "bold"))
        style.map(
            "TNotebook.Tab",
            background=[("selected", "#15243b"), ("!selected", "#0d1727")],
            foreground=[("selected", "#f4f8ff"), ("!selected", "#afc4e2")],
        )

        style.configure("Sidebar.TFrame", background="#08111d")
        style.configure("Topbar.TFrame", background="#0c1628")
        style.configure("MainArea.TFrame", background="#07101c")
        style.configure("Brand.TLabel", background="#08111d", foreground="#eef5ff", font=("Segoe UI", 22, "bold"))
        style.configure("BrandSub.TLabel", background="#08111d", foreground="#80caff", font=("Segoe UI", 10))
        style.configure("Nav.TLabel", background="#08111d", foreground="#b7c9e5", font=("Segoe UI", 10))
        style.configure("TopTitle.TLabel", background="#0c1628", foreground="#f4f8ff", font=("Segoe UI", 16, "bold"))
        style.configure("TopInfo.TLabel", background="#0c1628", foreground="#a3b8d7", font=("Segoe UI", 10))
        style.configure("Clock.TLabel", background="#0c1628", foreground="#86f0ff", font=("Consolas", 12, "bold"))

        style.configure("Iotec.TButton", font=("Segoe UI", 10, "bold"), padding=(12, 8), background="#19365f", foreground="#f3f7ff")
        style.map("Iotec.TButton", background=[("active", "#26538e"), ("pressed", "#17304f")])

        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=(12, 8), background="#1571b8", foreground="#ffffff")
        style.map("Accent.TButton", background=[("active", "#2192e4"), ("pressed", "#105b95")])

        style.configure("StatCard.TFrame", background="#0e1a2d")
        style.configure("StatCardHover.TFrame", background="#13243d")
        style.configure("StatValue.TLabel", background="#0e1a2d", foreground="#ffffff", font=("Segoe UI", 22, "bold"))
        style.configure("StatTitle.TLabel", background="#0e1a2d", foreground="#9fb7d8", font=("Segoe UI", 10, "bold"))
        style.configure("StatSub.TLabel", background="#0e1a2d", foreground="#6f89ab", font=("Segoe UI", 9))

        style.configure("Card.TFrame", background="#0f1a2c")
        style.configure("CardHeader.TFrame", background="#12213b")
        style.configure("CardBody.TFrame", background="#0f1a2c")
        style.configure("CardTitle.TLabel", background="#12213b", foreground="#f4f8ff", font=("Segoe UI", 11, "bold"))
        style.configure("CardSubtitle.TLabel", background="#12213b", foreground="#94b0d8", font=("Segoe UI", 9))

        style.configure("Field.TLabel", background="#07101c", foreground="#afc2df", font=("Segoe UI", 10))
        style.configure("ModeBadge.TLabel", background="#0c1628", foreground="#8cd7ff", font=("Segoe UI", 10, "bold"))
        style.configure("UserBadge.TLabel", background="#0c1628", foreground="#c6d8ef", font=("Segoe UI", 10))

    # --------------------------------------------------------
    # LAYOUT
    # --------------------------------------------------------
    def _build_layout(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self.sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=295)
        self.sidebar.grid(row=0, column=0, sticky="nsw")
        self.sidebar.grid_propagate(False)
        self.sidebar.columnconfigure(0, weight=1)

        self.main = ttk.Frame(self, style="MainArea.TFrame")
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.columnconfigure(0, weight=1)
        self.main.rowconfigure(1, weight=1)

        self._build_sidebar()
        self._build_topbar()
        self._build_body()

    def _build_sidebar(self):
        ttk.Label(self.sidebar, text="IOTEC", style="Brand.TLabel").grid(row=0, column=0, sticky="w", padx=18, pady=(18, 2))
        ttk.Label(self.sidebar, text="Construtora Digital", style="BrandSub.TLabel").grid(row=1, column=0, sticky="w", padx=18, pady=(0, 18))

        self.sidebar_intro = tk.Text(
            self.sidebar, height=8, wrap="word", relief="flat", bd=0,
            font=("Segoe UI", 10), bg="#08111d", fg="#b7c9e5", padx=12, pady=8
        )
        self.sidebar_intro.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 14))
        self.sidebar_intro.insert("1.0", safe_wrap(
            "Ecossistema institucional com apresentação automática, cockpit executivo, especialistas embarcados, visão modular, SQLite local e adaptação por cliente.",
            40,
        ))
        self.sidebar_intro.configure(state="disabled")

        ttk.Label(self.sidebar, text="Cliente / Instância", style="Nav.TLabel").grid(row=3, column=0, sticky="w", padx=18)
        ttk.Entry(self.sidebar, textvariable=self.client_name_var).grid(row=4, column=0, sticky="ew", padx=18, pady=(6, 14))

        ttk.Label(self.sidebar, text="Setor Estratégico", style="Nav.TLabel").grid(row=5, column=0, sticky="w", padx=18)
        self.sector_combo = ttk.Combobox(
            self.sidebar,
            textvariable=self.selected_sector_var,
            values=list(self.sectors.keys()),
            state="readonly",
        )
        self.sector_combo.grid(row=6, column=0, sticky="ew", padx=18, pady=(6, 14))

        ttk.Label(self.sidebar, text="Modo Operacional", style="Nav.TLabel").grid(row=7, column=0, sticky="w", padx=18)
        self.mode_combo = ttk.Combobox(
            self.sidebar,
            textvariable=self.selected_mode_var,
            values=["Prefeitura", "Empresa", "Saúde"],
            state="readonly",
        )
        self.mode_combo.grid(row=8, column=0, sticky="ew", padx=18, pady=(6, 16))

        ttk.Button(self.sidebar, text="Abrir / Reforçar Cockpit", style="Accent.TButton", command=self.open_cockpit_focus)\
            .grid(row=9, column=0, sticky="ew", padx=18, pady=(0, 10))

        ttk.Button(self.sidebar, text="Atualizar Análise", style="Iotec.TButton", command=self.refresh_all)\
            .grid(row=10, column=0, sticky="ew", padx=18, pady=(0, 10))

        ttk.Button(self.sidebar, text="Apresentação Automática", style="Iotec.TButton", command=self.run_auto_presentation)\
            .grid(row=11, column=0, sticky="ew", padx=18, pady=(0, 10))

        ttk.Button(self.sidebar, text="Colar na Área de Trabalho", style="Accent.TButton", command=self.create_desktop_cockpit_launcher)\
            .grid(row=12, column=0, sticky="ew", padx=18, pady=(0, 10))

        ttk.Button(self.sidebar, text="Salvar Configuração", style="Iotec.TButton", command=self.save_current_config)\
            .grid(row=13, column=0, sticky="ew", padx=18, pady=(0, 10))

        ttk.Button(self.sidebar, text="Alternar Full Screen", style="Iotec.TButton", command=self.toggle_fullscreen)\
            .grid(row=14, column=0, sticky="ew", padx=18, pady=(0, 14))

        self.sidebar_notes = tk.Text(
            self.sidebar, height=10, wrap="word", relief="flat", bd=0,
            font=("Segoe UI", 9), bg="#08111d", fg="#86a3cb", padx=12, pady=8
        )
        self.sidebar_notes.grid(row=15, column=0, sticky="nsew", padx=12, pady=(0, 12))
        self.sidebar_notes.insert("1.0", safe_wrap(
            "Modo de uso: o sistema pode ser apresentado ao gestor sem intervenção do fundador. "
            "A interface se explica, detalha benefícios, evidencia gargalos e prepara decisão. "
            "As configurações ficam persistidas em arquivo local e banco SQLite.",
            38,
        ))
        self.sidebar_notes.configure(state="disabled")
        self.sidebar.rowconfigure(15, weight=1)

    def _build_topbar(self):
        self.topbar = ttk.Frame(self.main, style="Topbar.TFrame", height=74)
        self.topbar.grid(row=0, column=0, sticky="ew")
        self.topbar.grid_propagate(False)
        self.topbar.columnconfigure(1, weight=1)

        ttk.Label(self.topbar, text="IOTEC Command Center V3", style="TopTitle.TLabel").grid(
            row=0, column=0, sticky="w", padx=(18, 8), pady=(10, 0)
        )

        self.top_info_lbl = ttk.Label(self.topbar, text="", style="TopInfo.TLabel")
        self.top_info_lbl.grid(row=1, column=0, sticky="w", padx=(18, 8), pady=(0, 10))

        self.mode_badge = ttk.Label(self.topbar, text="", style="ModeBadge.TLabel")
        self.mode_badge.grid(row=0, column=1, sticky="e", padx=(10, 8), pady=(10, 0))

        self.user_badge = ttk.Label(self.topbar, text="", style="UserBadge.TLabel")
        self.user_badge.grid(row=1, column=1, sticky="e", padx=(10, 8), pady=(0, 10))

        self.clock_lbl = ttk.Label(self.topbar, text="", style="Clock.TLabel")
        self.clock_lbl.grid(row=0, column=2, rowspan=2, sticky="e", padx=20)

    def _build_body(self):
        body = ttk.Frame(self.main, style="MainArea.TFrame")
        body.grid(row=1, column=0, sticky="nsew")
        body.columnconfigure(0, weight=1)
        body.rowconfigure(0, weight=1)

        self.notebook = ttk.Notebook(body)
        self.notebook.grid(row=0, column=0, sticky="nsew", padx=14, pady=14)

        self.tab_presentation = ttk.Frame(self.notebook)
        self.tab_cockpit = ttk.Frame(self.notebook)
        self.tab_specialists = ttk.Frame(self.notebook)
        self.tab_modules = ttk.Frame(self.notebook)
        self.tab_licensing = ttk.Frame(self.notebook)
        self.tab_config = ttk.Frame(self.notebook)
        self.tab_logs = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_presentation, text="Apresentação")
        self.notebook.add(self.tab_cockpit, text="Cockpit")
        self.notebook.add(self.tab_specialists, text="Especialistas")
        self.notebook.add(self.tab_modules, text="Setores")
        self.notebook.add(self.tab_licensing, text="Licenciamento")
        self.notebook.add(self.tab_config, text="Configuração")
        self.notebook.add(self.tab_logs, text="Logs")

        self._build_presentation_tab()
        self._build_cockpit_tab()
        self._build_specialists_tab()
        self._build_modules_tab()
        self._build_licensing_tab()
        self._build_config_tab()
        self._build_logs_tab()

    # --------------------------------------------------------
    # TABS
    # --------------------------------------------------------
    def _build_presentation_tab(self):
        self.tab_presentation.columnconfigure(0, weight=1)
        self.tab_presentation.rowconfigure(1, weight=1)

        header = ttk.Frame(self.tab_presentation)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        ttk.Label(header, text="Apresentação Inteligente do Sistema", style="TopTitle.TLabel").grid(row=0, column=0, sticky="w")

        self.presentation_scroll = ScrollableFrame(self.tab_presentation)
        self.presentation_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        container = self.presentation_scroll.inner
        for i in range(2):
            container.columnconfigure(i, weight=1)

        self.card_present_intro = Card(container, "Visão Institucional", "O sistema se explica sozinho", height=190)
        self.card_present_intro.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        self.card_present_value = Card(container, "Proposta de Valor", "Benefícios, impacto e posicionamento", height=190)
        self.card_present_value.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)

        self.card_present_how = Card(container, "Como Funciona", "IA embarcada, especialistas e cockpit", height=220)
        self.card_present_how.grid(row=1, column=0, sticky="nsew", padx=8, pady=8)

        self.card_present_demo = Card(container, "Demonstração Narrativa", "Leitura automática para o gestor", height=220)
        self.card_present_demo.grid(row=1, column=1, sticky="nsew", padx=8, pady=8)

        self.card_present_benefits = Card(container, "Benefícios Percebidos", "Autoridade, clareza e confiança", height=220)
        self.card_present_benefits.grid(row=2, column=0, sticky="nsew", padx=8, pady=8)

        self.card_present_sales = Card(container, "Argumentação Comercial", "Licenciamento e implantação", height=220)
        self.card_present_sales.grid(row=2, column=1, sticky="nsew", padx=8, pady=8)

    def _build_cockpit_tab(self):
        self.tab_cockpit.columnconfigure(0, weight=1)
        self.tab_cockpit.rowconfigure(1, weight=1)

        stats_bar = ttk.Frame(self.tab_cockpit)
        stats_bar.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        for i in range(5):
            stats_bar.columnconfigure(i, weight=1)

        self.stat_value_labels = []
        self.stat_sub_labels = []
        titles = ["Críticos", "Alto Risco", "Moderados", "Recomendações", "Aplicações"]

        for i, title in enumerate(titles):
            frame = HoverFrame(stats_bar, padding=14)
            frame.grid(row=0, column=i, sticky="nsew", padx=6, pady=6)

            ttk.Label(frame, text=title, style="StatTitle.TLabel").pack(anchor="w")
            value_lbl = ttk.Label(frame, text="0", style="StatValue.TLabel")
            value_lbl.pack(anchor="w", pady=(4, 2))
            sub_lbl = ttk.Label(frame, text="...", style="StatSub.TLabel")
            sub_lbl.pack(anchor="w")

            self.stat_value_labels.append(value_lbl)
            self.stat_sub_labels.append(sub_lbl)

        self.cockpit_scroll = ScrollableFrame(self.tab_cockpit)
        self.cockpit_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        container = self.cockpit_scroll.inner
        for i in range(2):
            container.columnconfigure(i, weight=1)

        self.card_overview = Card(container, "Panorama Executivo", "Leitura consolidada do cenário", height=240)
        self.card_overview.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        self.card_alerts = Card(container, "Alertas Institucionais", "Gargalos, conflitos e urgências", height=240)
        self.card_alerts.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)

        self.card_metrics = Card(container, "Indicadores do Módulo", "Base analítica por setor", height=240)
        self.card_metrics.grid(row=1, column=0, sticky="nsew", padx=8, pady=8)

        self.card_decision = Card(container, "Sala de Decisão", "O que o gestor precisa decidir agora", height=240)
        self.card_decision.grid(row=1, column=1, sticky="nsew", padx=8, pady=8)

        self.card_trace = Card(container, "Trilha Institucional", "Conformidade, registro e continuidade", height=220)
        self.card_trace.grid(row=2, column=0, sticky="nsew", padx=8, pady=8)

        self.card_expansion = Card(container, "Expansão Modular", "A mesma base para múltiplos setores", height=220)
        self.card_expansion.grid(row=2, column=1, sticky="nsew", padx=8, pady=8)

    def _build_specialists_tab(self):
        self.tab_specialists.columnconfigure(0, weight=1)
        self.tab_specialists.rowconfigure(1, weight=1)

        header = ttk.Frame(self.tab_specialists)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        ttk.Label(header, text="Especialistas Embarcados", style="TopTitle.TLabel").grid(row=0, column=0, sticky="w")

        self.specialists_scroll = ScrollableFrame(self.tab_specialists)
        self.specialists_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        self.specialists_container = self.specialists_scroll.inner
        for i in range(2):
            self.specialists_container.columnconfigure(i, weight=1)

        self.card_consensus = Card(self.specialists_container, "Consenso Institucional", "Síntese automatizada", height=260)
        self.card_consensus.grid(row=0, column=0, columnspan=2, sticky="nsew", padx=8, pady=8)
        self.specialist_cards: List[Card] = []

    def _build_modules_tab(self):
        self.tab_modules.columnconfigure(0, weight=1)
        self.tab_modules.rowconfigure(1, weight=1)

        header = ttk.Frame(self.tab_modules)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        ttk.Label(header, text="Setores de Expansão do Ecossistema", style="TopTitle.TLabel").grid(row=0, column=0, sticky="w")

        self.modules_scroll = ScrollableFrame(self.tab_modules)
        self.modules_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.modules_container = self.modules_scroll.inner

        for i in range(2):
            self.modules_container.columnconfigure(i, weight=1)

        self.module_cards = []
        row, col = 0, 0
        for sector_name in self.sectors.keys():
            card = Card(self.modules_container, sector_name, "Aplicações e valor institucional", height=260)
            card.grid(row=row, column=col, sticky="nsew", padx=8, pady=8)
            self.module_cards.append(card)
            col += 1
            if col > 1:
                col = 0
                row += 1

    def _build_licensing_tab(self):
        self.tab_licensing.columnconfigure(0, weight=1)
        self.tab_licensing.rowconfigure(1, weight=1)

        header = ttk.Frame(self.tab_licensing)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        ttk.Label(header, text="Licenciamento, Implantação e Entrega", style="TopTitle.TLabel").grid(row=0, column=0, sticky="w")

        self.licensing_scroll = ScrollableFrame(self.tab_licensing)
        self.licensing_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        container = self.licensing_scroll.inner
        for i in range(2):
            container.columnconfigure(i, weight=1)

        self.card_license_model = Card(container, "Modelo Comercial", "Posicionamento premium da IOTEC", height=240)
        self.card_license_model.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        self.card_license_plans = Card(container, "Planos de Licenciamento", "Estrutura demonstrativa", height=240)
        self.card_license_plans.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)

        self.card_license_implant = Card(container, "Implantação", "Da demonstração à operação real", height=220)
        self.card_license_implant.grid(row=1, column=0, sticky="nsew", padx=8, pady=8)

        self.card_license_white = Card(container, "Adaptação por Cliente", "White label e personalização institucional", height=220)
        self.card_license_white.grid(row=1, column=1, sticky="nsew", padx=8, pady=8)

    def _build_config_tab(self):
        self.tab_config.columnconfigure(0, weight=1)
        self.tab_config.rowconfigure(0, weight=1)

        wrapper = ttk.Frame(self.tab_config)
        wrapper.grid(row=0, column=0, sticky="nsew", padx=18, pady=18)
        wrapper.columnconfigure(1, weight=1)

        ttk.Label(wrapper, text="Nome da Empresa", style="Field.TLabel").grid(row=0, column=0, sticky="w", pady=8)
        ttk.Entry(wrapper, textvariable=self.company_name_var).grid(row=0, column=1, sticky="ew", pady=8)

        ttk.Label(wrapper, text="Subtítulo", style="Field.TLabel").grid(row=1, column=0, sticky="w", pady=8)
        ttk.Entry(wrapper, textvariable=self.company_subtitle_var).grid(row=1, column=1, sticky="ew", pady=8)

        ttk.Label(wrapper, text="Cliente / Organização", style="Field.TLabel").grid(row=2, column=0, sticky="w", pady=8)
        ttk.Entry(wrapper, textvariable=self.client_name_var).grid(row=2, column=1, sticky="ew", pady=8)

        ttk.Label(wrapper, text="Setor Principal", style="Field.TLabel").grid(row=3, column=0, sticky="w", pady=8)
        ttk.Combobox(
            wrapper, textvariable=self.selected_sector_var, values=list(self.sectors.keys()), state="readonly"
        ).grid(row=3, column=1, sticky="ew", pady=8)

        ttk.Label(wrapper, text="Modo", style="Field.TLabel").grid(row=4, column=0, sticky="w", pady=8)
        ttk.Combobox(
            wrapper, textvariable=self.selected_mode_var, values=["Prefeitura", "Empresa", "Saúde"], state="readonly"
        ).grid(row=4, column=1, sticky="ew", pady=8)

        ttk.Button(wrapper, text="Aplicar Personalização", style="Accent.TButton", command=self.refresh_all)\
            .grid(row=5, column=0, columnspan=2, sticky="ew", pady=(18, 10))

        self.card_config_status = Card(wrapper, "Parâmetros Ativos", "Identidade, contexto e sincronização", height=260)
        self.card_config_status.grid(row=6, column=0, columnspan=2, sticky="nsew", pady=(10, 0))
        wrapper.rowconfigure(6, weight=1)

    def _build_logs_tab(self):
        self.tab_logs.columnconfigure(0, weight=1)
        self.tab_logs.rowconfigure(0, weight=1)

        self.card_logs = Card(self.tab_logs, "Registro Local", "Eventos recentes do banco SQLite", height=500)
        self.card_logs.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)

    # --------------------------------------------------------
    # EVENTOS
    # --------------------------------------------------------
    def _bind_events(self):
        self.sector_combo.bind("<<ComboboxSelected>>", lambda _e: self.refresh_all())
        self.mode_combo.bind("<<ComboboxSelected>>", lambda _e: self.refresh_all())
        self.bind("<Configure>", self._save_geometry_silently)

    def _save_geometry_silently(self, _event):
        try:
            if self.state() == "normal":
                self.config_data["window_geometry"] = self.geometry()
        except Exception:
            pass

    def toggle_fullscreen(self):
        current = self.fullscreen_var.get()
        self.fullscreen_var.set(not current)
        self.attributes("-fullscreen", not current)
        self.db.log("ui", f"Fullscreen alterado para {not current}")

    def open_cockpit_focus(self):
        self.deiconify()
        self.lift()
        self.focus_force()
        self.notebook.select(self.tab_cockpit)

    def create_desktop_cockpit_launcher(self):
        try:
            script_path = os.path.abspath(__file__)
            launcher_path = create_desktop_launcher(script_path)
            self.db.log("launcher", f"Lançador criado em {launcher_path}")
            messagebox.showinfo(
                "Área de Trabalho",
                f"Lançador criado com sucesso:\n\n{launcher_path}\n\nAgora você pode abrir o cockpit por ele."
            )
            self.refresh_logs()
        except Exception as exc:
            traceback.print_exc()
            messagebox.showerror("Erro", f"Não foi possível criar o lançador na Área de Trabalho.\n\n{exc}")

    def save_current_config(self):
        self.config_data.update({
            "company_name": self.company_name_var.get().strip() or "IOTEC",
            "company_subtitle": self.company_subtitle_var.get().strip() or "Construtora Digital",
            "client_name": self.client_name_var.get().strip() or "Cliente Institucional",
            "selected_sector": self.selected_sector_var.get().strip() or "Gestão Pública",
            "selected_mode": self.selected_mode_var.get().strip() or "Prefeitura",
            "last_user": self.current_user,
            "window_geometry": self.geometry(),
        })
        save_config(self.config_data)
        self.db.save_context("last_config", json.dumps(self.config_data, ensure_ascii=False))
        self.db.log("config", "Configuração salva com sucesso")
        messagebox.showinfo("Configuração", "Configuração salva com sucesso.")
        self.refresh_logs()

    # --------------------------------------------------------
    # RELÓGIO
    # --------------------------------------------------------
    def update_clock(self):
        date_str, time_str = now_local_string()
        self.clock_lbl.configure(text=f"{date_str}   {time_str}")
        self.after(1000, self.update_clock)

    # --------------------------------------------------------
    # DADOS ATIVOS
    # --------------------------------------------------------
    def get_current_module(self) -> SectorModule:
        sector_name = self.selected_sector_var.get().strip()
        return self.sectors.get(sector_name, self.sectors["Gestão Pública"])

    def get_current_mode(self) -> str:
        return self.selected_mode_var.get().strip() or "Prefeitura"

    def get_mode_narrative(self, mode_name: str) -> str:
        narratives = {
            "Prefeitura": (
                "O modo Prefeitura enfatiza governança, contratos, acompanhamento de secretarias, "
                "conformidade, gargalos administrativos e apoio direto ao gestor municipal."
            ),
            "Empresa": (
                "O modo Empresa enfatiza operações, governança corporativa, integração entre áreas, "
                "padronização, risco operacional e visão executiva para decisão empresarial."
            ),
            "Saúde": (
                "O modo Saúde enfatiza sensibilidade operacional, risco de ruptura, continuidade assistencial, "
                "priorização técnica e leitura integrada para ambientes de saúde."
            ),
        }
        return narratives.get(mode_name, narratives["Prefeitura"])

    # --------------------------------------------------------
    # REFRESH GERAL
    # --------------------------------------------------------
    def refresh_all(self):
        try:
            company = self.company_name_var.get().strip() or "IOTEC"
            subtitle = self.company_subtitle_var.get().strip() or "Construtora Digital"
            client = self.client_name_var.get().strip() or "Cliente Institucional"
            module = self.get_current_module()
            mode_name = self.get_current_mode()

            self.title(f"{company} - {subtitle} | Command Center V3")
            self.top_info_lbl.configure(text=f"{company} | {subtitle} | Cliente: {client} | Módulo ativo: {module.name}")
            self.mode_badge.configure(text=f"Modo: {mode_name}")
            self.user_badge.configure(text=f"Usuário: {self.current_user}")

            self._refresh_presentation(company, client, module, mode_name)
            self._refresh_cockpit(company, client, module, mode_name)
            self._refresh_specialists(client, module)
            self._refresh_modules()
            self._refresh_licensing(company, subtitle, client, module, mode_name)
            self._refresh_config(company, subtitle, client, module, mode_name)
            self.refresh_logs()

            self.db.log("refresh", f"Atualização executada para módulo {module.name} no modo {mode_name}")
        except Exception as exc:
            traceback.print_exc()
            messagebox.showerror("Erro", f"Falha ao atualizar a interface:\n{exc}")

    def _refresh_presentation(self, company: str, client: str, module: SectorModule, mode_name: str):
        intro = (
            f"{company} é uma construtora digital voltada à construção de tecnologias institucionais "
            f"para gestão pública e setores diversos da economia. Este ambiente foi desenhado para que "
            f"{client} compreenda, sozinho, o que o sistema é, o que faz, como opera e por que sua adoção "
            f"fortalece a capacidade de comando, leitura e decisão."
        )

        value = (
            f"O módulo atual de {module.name.lower()} entrega presença institucional, apresentação automática, "
            f"visão executiva, especialistas embarcados, estrutura modular e base para expansão futura. "
            f"No modo {mode_name.lower()}, a leitura prioriza o contexto mais adequado ao perfil do gestor."
        )

        how = (
            "1. O sistema observa o ambiente operacional.\n"
            "2. Especialistas virtuais consolidam análises.\n"
            "3. O cockpit apresenta gargalos, prioridades e caminhos recomendados.\n"
            "4. O gestor acompanha a situação com clareza, sem depender de explicações longas.\n"
            "5. A mesma arquitetura pode ser adaptada para múltiplos segmentos da economia."
        )

        demo = generate_sales_pitch(company, module.name, client, mode_name)

        benefits = (
            "Benefícios principais:\n"
            "- comunicação institucional refinada;\n"
            "- percepção de profundidade técnica;\n"
            "- organização sem interface simplória;\n"
            "- ambiente preparado para expansão por módulos;\n"
            "- adaptação por cliente, prefeitura, empresa ou setor;\n"
            "- sincronização com o relógio real do computador;\n"
            "- leitura estruturada de riscos, prioridades e oportunidades."
        )

        sales = (
            f"Fluxo comercial sugerido para o modo {mode_name.lower()}:\n"
            "1. Demonstração elegante com dados públicos ou simulados.\n"
            "2. Explicação automática do sistema ao gestor.\n"
            "3. Visualização dos ganhos operacionais e institucionais.\n"
            "4. Escolha do licenciamento.\n"
            "5. Implantação do núcleo real do cliente.\n"
            "6. Evolução contínua do ecossistema."
        )

        self.card_present_intro.set_text(safe_wrap(intro))
        self.card_present_value.set_text(safe_wrap(value))
        self.card_present_how.set_text(how)
        self.card_present_demo.set_text(demo + "\n\n" + safe_wrap(self.get_mode_narrative(mode_name)))
        self.card_present_benefits.set_text(benefits)
        self.card_present_sales.set_text(sales)

    def _refresh_cockpit(self, company: str, client: str, module: SectorModule, mode_name: str):
        overview = calculate_overview(module)

        values = [overview["critical"], overview["high"], overview["moderate"], overview["recommendations"], overview["applications"]]
        subtitles = [
            "Pontos com ação imediata",
            "Itens de atenção elevada",
            "Observação relevante",
            "Leituras técnicas ativas",
            "Frentes possíveis no módulo",
        ]

        for i in range(5):
            self.stat_value_labels[i].configure(text=values[i])
            self.stat_sub_labels[i].configure(text=subtitles[i])

        overview_text = (
            f"{company} apresenta ao cliente {client} um cockpit de leitura consolidada para o módulo "
            f"de {module.name.lower()}. No modo {mode_name.lower()}, a arquitetura destaca os pontos mais "
            f"relevantes ao contexto operacional escolhido. A intenção é fornecer ao gestor uma visão de comando: "
            f"o que está fluindo, o que preocupa e onde a decisão executiva produz maior impacto."
        )

        alerts_text = "\n\n".join(
            [
                f"{idx}. [{alert.level}] {alert.title}\nDetalhe: {alert.detail}\nRecomendação: {alert.recommendation}"
                for idx, alert in enumerate(module.alerts, start=1)
            ]
        ) if module.alerts else "Nenhum alerta relevante cadastrado."

        metrics_text = "\n".join([f"- {m.title}: {m.value} | {m.subtitle}" for m in module.metrics]) if module.metrics else "Sem métricas registradas."

        decision_text = (
            f"Decisões prioritárias sugeridas para o modo {mode_name.lower()}:\n"
            "1. Concentrar o foco nos alertas de maior criticidade.\n"
            "2. Validar a suficiência documental das frentes sensíveis.\n"
            "3. Antecipar ações para evitar ruptura, atraso ou perda de controle.\n"
            "4. Manter o gestor informado com síntese clara, sem excesso de navegação.\n"
            "5. Expandir a plataforma conforme maturidade operacional do cliente."
        )

        trace_text = (
            "Trilha institucional desta arquitetura:\n"
            "- sincronização com data e hora do computador;\n"
            "- leitura centralizada do cenário;\n"
            "- registro de identidade do cliente, usuário e modo;\n"
            "- persistência local em JSON e SQLite;\n"
            "- desenho preparado para migração de demonstração para operação real."
        )

        expansion_text = (
            "Expansão prevista:\n"
            "- gestão pública;\n"
            "- engenharia, arquitetura e urbanismo;\n"
            "- administração de empresas;\n"
            "- saúde e biomedicina;\n"
            "- agroindústria e agronomia;\n"
            "- automação, robótica, indústria e outros setores.\n\n"
            "A lógica central permanece: o sistema se apresenta, organiza dados, conversa com o gestor "
            "e estrutura inteligência institucional."
        )

        self.card_overview.set_text(safe_wrap(overview_text))
        self.card_alerts.set_text(alerts_text)
        self.card_metrics.set_text(metrics_text)
        self.card_decision.set_text(decision_text)
        self.card_trace.set_text(trace_text)
        self.card_expansion.set_text(expansion_text)

    def _refresh_specialists(self, client: str, module: SectorModule):
        for card in self.specialist_cards:
            card.destroy()
        self.specialist_cards.clear()

        self.card_consensus.set_text(generate_specialist_consensus(module, client))

        row, col = 1, 0
        for opinion in module.specialist_opinions:
            card = Card(
                self.specialists_container,
                opinion.specialist,
                f"Foco: {opinion.focus} | Prioridade: {opinion.priority}",
                height=230
            )
            content = (
                f"Análise:\n{safe_wrap(opinion.analysis)}\n\n"
                f"Recomendação:\n{safe_wrap(opinion.recommendation)}"
            )
            card.set_text(content)
            card.grid(row=row, column=col, sticky="nsew", padx=8, pady=8)
            self.specialist_cards.append(card)

            col += 1
            if col > 1:
                col = 0
                row += 1

    def _refresh_modules(self):
        for card, (_sector_name, module) in zip(self.module_cards, self.sectors.items()):
            content = (
                f"Descrição:\n{safe_wrap(module.description)}\n\n"
                f"Aplicações:\n- " + "\n- ".join(module.applications) + "\n\n"
                f"Foco público: {'Sim' if module.public_focus else 'Não'}\n"
                f"Métricas disponíveis: {len(module.metrics)}\n"
                f"Alertas demonstrativos: {len(module.alerts)}\n"
                f"Especialistas ativos: {len(module.specialist_opinions)}"
            )
            card.set_text(content)

    def _refresh_licensing(self, company: str, subtitle: str, client: str, module: SectorModule, mode_name: str):
        model = (
            f"{company} se posiciona como {subtitle.lower()}, vendendo não apenas software, mas construção "
            f"de tecnologia institucional. No modo {mode_name.lower()}, a leitura comercial e técnica é ajustada "
            f"para o contexto do cliente {client}."
        )

        plans = (
            "Planos demonstrativos:\n"
            "1. Essencial\n"
            "   - apresentação institucional\n"
            "   - cockpit base\n"
            "   - personalização inicial\n\n"
            "2. Profissional\n"
            "   - especialistas embarcados\n"
            "   - painéis analíticos\n"
            "   - módulos setoriais ampliados\n\n"
            "3. Institucional\n"
            "   - implantação completa\n"
            "   - adaptação profunda por cliente\n"
            "   - expansão do ecossistema\n"
            "   - suporte evolutivo"
        )

        implant = (
            f"Fluxo de implantação sugerido para {client}:\n"
            "1. apresentação guiada do módulo;\n"
            "2. validação executiva;\n"
            "3. definição do escopo contratual;\n"
            "4. inserção dos dados reais do cliente;\n"
            "5. ativação do cockpit operacional;\n"
            "6. expansão conforme maturidade da operação."
        )

        white = (
            f"O ecossistema foi desenhado para trocar nome, identidade, contexto, modo e setor principal. "
            f"Assim, a mesma base pode atender prefeitura, empresa privada, setor de saúde, engenharia, "
            f"agroindústria e outros ambientes. O módulo atual em destaque é {module.name}."
        )

        self.card_license_model.set_text(safe_wrap(model))
        self.card_license_plans.set_text(plans)
        self.card_license_implant.set_text(implant)
        self.card_license_white.set_text(safe_wrap(white))

    def _refresh_config(self, company: str, subtitle: str, client: str, module: SectorModule, mode_name: str):
        date_str, time_str = now_local_string()
        status = (
            f"Empresa ativa: {company}\n"
            f"Subtítulo: {subtitle}\n"
            f"Cliente / organização: {client}\n"
            f"Setor principal: {module.name}\n"
            f"Modo atual: {mode_name}\n"
            f"Usuário atual: {self.current_user}\n"
            f"Data do sistema: {date_str}\n"
            f"Hora do sistema: {time_str}\n"
            f"Configuração local: {get_config_path()}\n"
            f"Banco local: {get_db_path()}\n\n"
            "Observação: este ambiente usa o relógio do computador para exibição de data e hora, mantendo "
            "coerência visual com o sistema operacional."
        )
        self.card_config_status.set_text(status)

    def refresh_logs(self):
        rows = self.db.latest_logs(20)
        if not rows:
            content = "Nenhum log registrado ainda."
        else:
            lines = []
            for event_time, category, message in rows:
                lines.append(f"[{event_time}] {category.upper()} -> {message}")
            content = "\n\n".join(lines)
        self.card_logs.set_text(content)

    # --------------------------------------------------------
    # APRESENTAÇÃO AUTOMÁTICA
    # --------------------------------------------------------
    def run_auto_presentation(self):
        module = self.get_current_module()
        company = self.company_name_var.get().strip() or "IOTEC"
        client = self.client_name_var.get().strip() or "Cliente Institucional"
        mode_name = self.get_current_mode()

        pitch = generate_sales_pitch(company, module.name, client, mode_name)
        consensus = generate_specialist_consensus(module, client)

        combined = (
            f"Bem-vindo ao ambiente institucional da {company}.\n\n"
            f"{pitch}\n\n"
            f"{safe_wrap(self.get_mode_narrative(mode_name))}\n\n"
            f"{consensus}\n\n"
            "O próximo passo recomendado é navegar pelo Cockpit, observar os alertas, examinar o módulo de "
            "Especialistas e então avaliar o modelo de licenciamento."
        )

        self.notebook.select(self.tab_presentation)
        self.card_present_demo.set_text(combined)
        self.db.log("presentation", f"Apresentação automática executada para {client} no modo {mode_name}")
        self.refresh_logs()

        messagebox.showinfo(
            "Apresentação Automática",
            "A apresentação inteligente foi reforçada no módulo de Apresentação."
        )

    # --------------------------------------------------------
    # FECHAMENTO
    # --------------------------------------------------------
    def destroy(self):
        try:
            self.save_current_config()
        except Exception:
            pass
        super().destroy()


# ============================================================
# EXECUÇÃO
# ============================================================

def main():
    try:
        app = IOTECCommandCenterV3()
        app.mainloop()
    except SystemExit:
        pass
    except Exception as exc:
        traceback.print_exc()
        try:
            messagebox.showerror("Erro fatal", f"O sistema encontrou um erro fatal:\n{exc}")
        except Exception:
            print(f"Erro fatal: {exc}")


if __name__ == "__main__":
    main()