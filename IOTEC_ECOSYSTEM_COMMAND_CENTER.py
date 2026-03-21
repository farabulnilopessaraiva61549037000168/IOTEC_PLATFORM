# ============================================================
# IOTEC_ECOSYSTEM_COMMAND_CENTER.py
# IOTEC - Construtora Digital
# Plataforma Institucional de Comando, Apresentação e Governança
# Autor: OpenAI - estrutura inicial para expansão do ecossistema IOTEC
# Versão: 1.0.0
# ============================================================

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Tuple
import textwrap
import random
import traceback


# ============================================================
# MODELOS DE DADOS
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
# DADOS DE DEMONSTRAÇÃO / BASE DE EXPANSÃO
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
            "O sistema detectou tendência de ruptura em itens de uso contínuo caso o fluxo "
            "de contratação permaneça sem avanço nos próximos dias.",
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
            "A governança operacional apresenta boa estrutura visual, porém alguns processos "
            "devem ser reforçados com trilha documental e validação de etapas sensíveis.",
            "Priorizar checklist técnico antes de homologações e fechamentos administrativos.",
            "Alta",
        ),
        SpecialistOpinion(
            "Consultor de Licitações",
            "Planejamento e rito contratual",
            "A principal oportunidade está no planejamento antecipado das contratações, "
            "reduzindo atrasos por instrução incompleta ou por abertura tardia do processo.",
            "Adotar agenda preditiva por categoria de compra e matriz de criticidade.",
            "Alta",
        ),
        SpecialistOpinion(
            "Analista de Dados",
            "Padrões, gargalos e previsão",
            "A leitura dos indicadores sugere que o ganho de eficiência virá da unificação "
            "de painéis, alertas e priorização dos fluxos por risco institucional.",
            "Centralizar dados críticos em cockpit executivo com visão por secretaria.",
            "Média",
        ),
        SpecialistOpinion(
            "Assessor Estratégico",
            "Decisão do gestor",
            "O gestor se beneficia mais quando visualiza riscos, urgências e consequências "
            "administrativas sem precisar navegar por excesso de telas ou documentos dispersos.",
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
            description=(
                "Módulo voltado à governança institucional, inteligência administrativa, "
                "acompanhamento de processos, contratações, riscos, conformidade e apoio à decisão."
            ),
            applications=[
                "Prefeituras",
                "Secretarias de Saúde",
                "Secretarias de Educação",
                "Controladoria",
                "Setor de Compras",
                "Gestão de Contratos",
            ],
            public_focus=True,
            metrics=public_admin_metrics,
            alerts=public_admin_alerts,
            specialist_opinions=public_admin_opinions,
        ),
        "Arquitetura e Engenharia": SectorModule(
            name="Arquitetura e Engenharia",
            description=(
                "Monitoramento técnico, integração de projetos, suprimentos, execução, revisão de risco "
                "e leitura institucional de cronogramas e entregas."
            ),
            applications=[
                "Engenharia Civil",
                "Arquitetura",
                "Urbanismo",
                "Infraestrutura",
                "Monitoramento de Obras",
            ],
            public_focus=False,
            metrics=engineering_metrics,
            alerts=engineering_alerts,
            specialist_opinions=engineering_opinions,
        ),
        "Administração de Empresas": SectorModule(
            name="Administração de Empresas",
            description=(
                "Plataforma de inteligência operacional, integração de áreas, governança digital, "
                "padronização de fluxos e apoio a decisões estratégicas."
            ),
            applications=[
                "Empresas Privadas",
                "Grupos Empresariais",
                "Operações Comerciais",
                "Backoffice Corporativo",
            ],
            public_focus=False,
            metrics=business_metrics,
            alerts=business_alerts,
            specialist_opinions=business_opinions,
        ),
        "Agroindústria e Agronomia": SectorModule(
            name="Agroindústria e Agronomia",
            description=(
                "Leitura operacional, previsão de insumos, controle de janelas críticas, "
                "coordenação logística e inteligência para produção."
            ),
            applications=[
                "Agroindústria",
                "Agronomia",
                "Suprimentos Agrícolas",
                "Planejamento de Campo",
            ],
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
    date_str = current.strftime("%d/%m/%Y")
    time_str = current.strftime("%H:%M:%S")
    return date_str, time_str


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


def generate_sales_pitch(company_name: str, sector_name: str, client_name: str) -> str:
    base = (
        f"{company_name} apresenta uma plataforma institucional desenhada para transformar "
        f"a gestão de {sector_name.lower()} em uma operação mais clara, monitorável e orientada "
        f"por inteligência. Este ambiente foi preparado para permitir que {client_name} visualize "
        f"gargalos, riscos, prioridades e benefícios sem depender de longas explicações humanas. "
        f"O sistema se apresenta, demonstra valor, organiza o fluxo interno e orienta decisões com "
        f"apoio de especialistas virtuais embarcados."
    )

    value = (
        "A proposta comercial não se limita a software. Ela entrega presença institucional, "
        "painel executivo, leitura analítica, organização documental, visão de risco, "
        "capacidade de expansão modular e personalização por cliente."
    )

    impact = (
        "Na prática, isso reduz improviso, melhora percepção de controle, fortalece a seriedade "
        "da operação e cria um ambiente premium de confiança para gestores públicos e empresariais."
    )
    return f"{safe_wrap(base)}\n\n{safe_wrap(value)}\n\n{safe_wrap(impact)}"


def generate_specialist_consensus(module: SectorModule, client_name: str) -> str:
    parts = [
        f"Análise consolidada para {client_name}:"
    ]
    for opinion in module.specialist_opinions:
        parts.append(
            f"- {opinion.specialist}: {opinion.recommendation} "
            f"(Foco: {opinion.focus}; Prioridade: {opinion.priority})."
        )
    parts.append(
        "Síntese institucional: a melhor rota é antecipar decisões críticas, reforçar "
        "a organização interna e manter visão executiva contínua por meio do cockpit."
    )
    return "\n".join(parts)


# ============================================================
# COMPONENTES DE INTERFACE
# ============================================================

class ScrollableFrame(ttk.Frame):
    def __init__(self, master, *args, **kwargs):
        super().__init__(master, *args, **kwargs)

        self.canvas = tk.Canvas(self, highlightthickness=0, bd=0, bg="#0a1322")
        self.v_scroll = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = ttk.Frame(self)

        self.inner.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.window_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.v_scroll.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.v_scroll.pack(side="right", fill="y")

        self.canvas.bind("<Configure>", self._resize_inner)

        self._bind_mousewheel(self.canvas)

    def _resize_inner(self, event):
        self.canvas.itemconfig(self.window_id, width=event.width)

    def _bind_mousewheel(self, widget):
        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        widget.bind_all("<MouseWheel>", _on_mousewheel)


class Card(ttk.Frame):
    def __init__(self, master, title: str, subtitle: str = "", height: int = 180):
        super().__init__(master, style="Card.TFrame", padding=0)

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
            bg="#101b2e",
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
# APLICAÇÃO PRINCIPAL
# ============================================================

class IOTECCommandCenter(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("IOTEC - Construtora Digital | Command Center")
        self.geometry("1480x900")
        self.minsize(1220, 760)
        self.configure(bg="#08111e")

        self.company_name_var = tk.StringVar(value="IOTEC")
        self.company_subtitle_var = tk.StringVar(value="Construtora Digital")
        self.client_name_var = tk.StringVar(value="Cliente Institucional")
        self.selected_sector_var = tk.StringVar(value="Gestão Pública")
        self.fullscreen_var = tk.BooleanVar(value=False)

        self.sectors = build_sector_catalog()

        self._configure_styles()
        self._build_layout()
        self._bind_events()

        self.refresh_all()
        self.update_clock()

    # --------------------------------------------------------
    # CONFIGURAÇÃO VISUAL
    # --------------------------------------------------------
    def _configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        # Base
        style.configure("TFrame", background="#08111e")
        style.configure("TNotebook", background="#08111e", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(14, 8), font=("Segoe UI", 10, "bold"))
        style.map(
            "TNotebook.Tab",
            background=[("selected", "#12213b"), ("!selected", "#0e1727")],
            foreground=[("selected", "#f4f8ff"), ("!selected", "#b8c6de")],
        )

        style.configure("Sidebar.TFrame", background="#09101b")
        style.configure("Topbar.TFrame", background="#0d1729")
        style.configure("MainArea.TFrame", background="#08111e")
        style.configure("Section.TLabelframe", background="#08111e", foreground="#edf3ff")
        style.configure("Section.TLabelframe.Label", background="#08111e", foreground="#edf3ff", font=("Segoe UI", 11, "bold"))

        style.configure("Brand.TLabel", background="#09101b", foreground="#eaf2ff", font=("Segoe UI", 22, "bold"))
        style.configure("BrandSub.TLabel", background="#09101b", foreground="#7eb8ff", font=("Segoe UI", 10))
        style.configure("Nav.TLabel", background="#09101b", foreground="#b7c9e5", font=("Segoe UI", 10))
        style.configure("TopTitle.TLabel", background="#0d1729", foreground="#f3f7ff", font=("Segoe UI", 16, "bold"))
        style.configure("TopInfo.TLabel", background="#0d1729", foreground="#a8bddf", font=("Segoe UI", 10))
        style.configure("Clock.TLabel", background="#0d1729", foreground="#8fe7ff", font=("Consolas", 12, "bold"))

        style.configure("Iotec.TButton", font=("Segoe UI", 10, "bold"), padding=(12, 8), background="#19365f", foreground="#f3f7ff")
        style.map(
            "Iotec.TButton",
            background=[("active", "#234a7f"), ("pressed", "#17304f")],
            foreground=[("active", "#ffffff")],
        )

        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=(12, 8), background="#1f6aa5", foreground="#ffffff")
        style.map(
            "Accent.TButton",
            background=[("active", "#2e8ed5"), ("pressed", "#18598e")],
            foreground=[("active", "#ffffff")],
        )

        style.configure("StatCard.TFrame", background="#0f1b2f", relief="flat")
        style.configure("StatValue.TLabel", background="#0f1b2f", foreground="#ffffff", font=("Segoe UI", 22, "bold"))
        style.configure("StatTitle.TLabel", background="#0f1b2f", foreground="#9fb7d8", font=("Segoe UI", 10, "bold"))
        style.configure("StatSub.TLabel", background="#0f1b2f", foreground="#6f89ab", font=("Segoe UI", 9))

        style.configure("Card.TFrame", background="#101b2e")
        style.configure("CardHeader.TFrame", background="#12213b")
        style.configure("CardBody.TFrame", background="#101b2e")
        style.configure("CardTitle.TLabel", background="#12213b", foreground="#f4f8ff", font=("Segoe UI", 11, "bold"))
        style.configure("CardSubtitle.TLabel", background="#12213b", foreground="#94b0d8", font=("Segoe UI", 9))

        style.configure("Field.TLabel", background="#08111e", foreground="#afc2df", font=("Segoe UI", 10))
        style.configure("FieldValue.TLabel", background="#08111e", foreground="#f6fbff", font=("Segoe UI", 10, "bold"))

        style.configure("TCombobox", fieldbackground="#111d31", background="#111d31", foreground="#eff6ff")
        style.configure("TEntry", fieldbackground="#111d31", foreground="#eff6ff")

    # --------------------------------------------------------
    # LAYOUT
    # --------------------------------------------------------
    def _build_layout(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self.sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=280)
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

        intro = (
            "Ecossistema institucional com apresentação automática, cockpit executivo, "
            "especialistas embarcados, visão modular e adaptação por cliente."
        )
        self.sidebar_intro = tk.Text(
            self.sidebar,
            height=8,
            wrap="word",
            relief="flat",
            bd=0,
            font=("Segoe UI", 10),
            bg="#09101b",
            fg="#b7c9e5",
            padx=12,
            pady=8,
        )
        self.sidebar_intro.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 14))
        self.sidebar_intro.insert("1.0", safe_wrap(intro, 40))
        self.sidebar_intro.configure(state="disabled")

        ttk.Label(self.sidebar, text="Cliente / Instância", style="Nav.TLabel").grid(row=3, column=0, sticky="w", padx=18)
        self.client_entry = ttk.Entry(self.sidebar, textvariable=self.client_name_var)
        self.client_entry.grid(row=4, column=0, sticky="ew", padx=18, pady=(6, 14))

        ttk.Label(self.sidebar, text="Setor Estratégico", style="Nav.TLabel").grid(row=5, column=0, sticky="w", padx=18)
        self.sector_combo = ttk.Combobox(
            self.sidebar,
            textvariable=self.selected_sector_var,
            values=list(self.sectors.keys()),
            state="readonly",
        )
        self.sector_combo.grid(row=6, column=0, sticky="ew", padx=18, pady=(6, 16))

        self.launch_btn = ttk.Button(self.sidebar, text="Abrir / Reforçar Cockpit", style="Accent.TButton", command=self.open_cockpit_focus)
        self.launch_btn.grid(row=7, column=0, sticky="ew", padx=18, pady=(0, 10))

        self.refresh_btn = ttk.Button(self.sidebar, text="Atualizar Análise", style="Iotec.TButton", command=self.refresh_all)
        self.refresh_btn.grid(row=8, column=0, sticky="ew", padx=18, pady=(0, 10))

        self.present_btn = ttk.Button(self.sidebar, text="Apresentação Automática", style="Iotec.TButton", command=self.run_auto_presentation)
        self.present_btn.grid(row=9, column=0, sticky="ew", padx=18, pady=(0, 10))

        self.fullscreen_btn = ttk.Button(self.sidebar, text="Alternar Full Screen", style="Iotec.TButton", command=self.toggle_fullscreen)
        self.fullscreen_btn.grid(row=10, column=0, sticky="ew", padx=18, pady=(0, 14))

        notes = (
            "Modo de uso: o sistema pode ser apresentado ao gestor sem intervenção do fundador. "
            "A interface se explica, detalha benefícios, evidencia gargalos e prepara decisão."
        )
        self.sidebar_notes = tk.Text(
            self.sidebar,
            height=10,
            wrap="word",
            relief="flat",
            bd=0,
            font=("Segoe UI", 9),
            bg="#09101b",
            fg="#86a3cb",
            padx=12,
            pady=8,
        )
        self.sidebar_notes.grid(row=11, column=0, sticky="nsew", padx=12, pady=(0, 12))
        self.sidebar_notes.insert("1.0", safe_wrap(notes, 38))
        self.sidebar_notes.configure(state="disabled")

        self.sidebar.rowconfigure(11, weight=1)

    def _build_topbar(self):
        self.topbar = ttk.Frame(self.main, style="Topbar.TFrame", height=74)
        self.topbar.grid(row=0, column=0, sticky="ew")
        self.topbar.grid_propagate(False)
        self.topbar.columnconfigure(1, weight=1)

        ttk.Label(self.topbar, text="IOTEC Command Center", style="TopTitle.TLabel").grid(
            row=0, column=0, sticky="w", padx=(18, 8), pady=(10, 0)
        )
        self.top_info_lbl = ttk.Label(self.topbar, text="", style="TopInfo.TLabel")
        self.top_info_lbl.grid(row=1, column=0, sticky="w", padx=(18, 8), pady=(0, 10))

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

        self.notebook.add(self.tab_presentation, text="Apresentação")
        self.notebook.add(self.tab_cockpit, text="Cockpit")
        self.notebook.add(self.tab_specialists, text="Especialistas")
        self.notebook.add(self.tab_modules, text="Setores")
        self.notebook.add(self.tab_licensing, text="Licenciamento")
        self.notebook.add(self.tab_config, text="Configuração")

        self._build_presentation_tab()
        self._build_cockpit_tab()
        self._build_specialists_tab()
        self._build_modules_tab()
        self._build_licensing_tab()
        self._build_config_tab()

    # --------------------------------------------------------
    # TABS
    # --------------------------------------------------------
    def _build_presentation_tab(self):
        self.tab_presentation.columnconfigure(0, weight=1)
        self.tab_presentation.rowconfigure(1, weight=1)

        header = ttk.Frame(self.tab_presentation)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        header.columnconfigure(0, weight=1)

        ttk.Label(
            header,
            text="Apresentação Inteligente do Sistema",
            style="TopTitle.TLabel"
        ).grid(row=0, column=0, sticky="w")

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

        self.stat_frames: List[ttk.Frame] = []
        self.stat_title_labels: List[ttk.Label] = []
        self.stat_value_labels: List[ttk.Label] = []
        self.stat_sub_labels: List[ttk.Label] = []

        titles = ["Críticos", "Alto Risco", "Moderados", "Recomendações", "Aplicações"]
        for i, title in enumerate(titles):
            frame = ttk.Frame(stats_bar, style="StatCard.TFrame", padding=14)
            frame.grid(row=0, column=i, sticky="nsew", padx=6, pady=6)

            title_lbl = ttk.Label(frame, text=title, style="StatTitle.TLabel")
            title_lbl.pack(anchor="w")

            value_lbl = ttk.Label(frame, text="0", style="StatValue.TLabel")
            value_lbl.pack(anchor="w", pady=(4, 2))

            sub_lbl = ttk.Label(frame, text="...", style="StatSub.TLabel")
            sub_lbl.pack(anchor="w")

            self.stat_frames.append(frame)
            self.stat_title_labels.append(title_lbl)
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
        header.columnconfigure(0, weight=1)

        ttk.Label(
            header,
            text="Especialistas Embarcados",
            style="TopTitle.TLabel"
        ).grid(row=0, column=0, sticky="w")

        self.specialists_scroll = ScrollableFrame(self.tab_specialists)
        self.specialists_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        self.specialists_container = self.specialists_scroll.inner
        for i in range(2):
            self.specialists_container.columnconfigure(i, weight=1)

        self.card_consensus = Card(self.specialists_container, "Consenso Institucional", "Síntese automatizada", height=260)
        self.card_consensus.grid(row=0, column=0, columnspan=2, sticky="nsew", padx=8, pady=8)

        self.specialist_cards: List[Card] = []
        # Preenchidos dinamicamente

    def _build_modules_tab(self):
        self.tab_modules.columnconfigure(0, weight=1)
        self.tab_modules.rowconfigure(1, weight=1)

        header = ttk.Frame(self.tab_modules)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        header.columnconfigure(0, weight=1)

        ttk.Label(
            header,
            text="Setores de Expansão do Ecossistema",
            style="TopTitle.TLabel"
        ).grid(row=0, column=0, sticky="w")

        self.modules_scroll = ScrollableFrame(self.tab_modules)
        self.modules_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        self.modules_container = self.modules_scroll.inner
        for i in range(2):
            self.modules_container.columnconfigure(i, weight=1)

        self.module_cards: List[Card] = []
        row = 0
        col = 0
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
        header.columnconfigure(0, weight=1)

        ttk.Label(
            header,
            text="Licenciamento, Implantação e Entrega",
            style="TopTitle.TLabel"
        ).grid(row=0, column=0, sticky="w")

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
            wrapper,
            textvariable=self.selected_sector_var,
            values=list(self.sectors.keys()),
            state="readonly"
        ).grid(row=3, column=1, sticky="ew", pady=8)

        ttk.Button(wrapper, text="Aplicar Personalização", style="Accent.TButton", command=self.refresh_all).grid(
            row=4, column=0, columnspan=2, sticky="ew", pady=(18, 10)
        )

        explain = Card(wrapper, "Parâmetros Ativos", "Identidade, contexto e sincronização", height=260)
        explain.grid(row=5, column=0, columnspan=2, sticky="nsew", pady=(10, 0))

        wrapper.rowconfigure(5, weight=1)
        self.card_config_status = explain

    # --------------------------------------------------------
    # EVENTOS
    # --------------------------------------------------------
    def _bind_events(self):
        self.sector_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_all())

    def toggle_fullscreen(self):
        current = self.fullscreen_var.get()
        self.fullscreen_var.set(not current)
        self.attributes("-fullscreen", not current)

    def open_cockpit_focus(self):
        self.deiconify()
        self.lift()
        self.focus_force()
        self.notebook.select(self.tab_cockpit)

    # --------------------------------------------------------
    # ATUALIZAÇÕES
    # --------------------------------------------------------
    def update_clock(self):
        date_str, time_str = now_local_string()
        self.clock_lbl.configure(text=f"{date_str}   {time_str}")
        self.after(1000, self.update_clock)

    def get_current_module(self) -> SectorModule:
        sector_name = self.selected_sector_var.get().strip()
        return self.sectors.get(sector_name, self.sectors["Gestão Pública"])

    def refresh_all(self):
        try:
            company = self.company_name_var.get().strip() or "IOTEC"
            subtitle = self.company_subtitle_var.get().strip() or "Construtora Digital"
            client = self.client_name_var.get().strip() or "Cliente Institucional"
            module = self.get_current_module()

            self.title(f"{company} - {subtitle} | Command Center")
            self.top_info_lbl.configure(
                text=f"{company} | {subtitle} | Cliente: {client} | Módulo ativo: {module.name}"
            )

            self._refresh_presentation(company, subtitle, client, module)
            self._refresh_cockpit(company, client, module)
            self._refresh_specialists(client, module)
            self._refresh_modules()
            self._refresh_licensing(company, subtitle, client, module)
            self._refresh_config(company, subtitle, client, module)

        except Exception as exc:
            traceback.print_exc()
            messagebox.showerror("Erro", f"Falha ao atualizar a interface:\n{exc}")

    def _refresh_presentation(self, company: str, subtitle: str, client: str, module: SectorModule):
        intro = (
            f"{company} é uma {subtitle.lower()} voltada à construção de tecnologias institucionais "
            f"para gestão pública e setores diversos da economia. Este ambiente foi desenhado para que "
            f"{client} compreenda, sozinho, o que o sistema é, o que faz, como opera e por que sua adoção "
            f"fortalece a capacidade de comando, leitura e decisão."
        )

        value = (
            f"O módulo atual de {module.name.lower()} entrega presença institucional, apresentação automática, "
            f"visão executiva, especialistas embarcados, estrutura modular e base para expansão futura. "
            f"A proposta não é somente informatizar. É transformar dados, fluxos e sinais críticos em leitura útil."
        )

        how = (
            "1. O sistema observa o ambiente operacional.\n"
            "2. Especialistas virtuais consolidam análises.\n"
            "3. O cockpit apresenta gargalos, prioridades e caminhos recomendados.\n"
            "4. O gestor acompanha a situação com clareza, sem depender de explicações longas.\n"
            "5. A mesma arquitetura pode ser adaptada para múltiplos segmentos da economia."
        )

        demo = generate_sales_pitch(company, module.name, client)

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
            "Fluxo comercial sugerido:\n"
            "1. Demonstração elegante com dados públicos ou dados simulados.\n"
            "2. Explicação automática do sistema ao gestor.\n"
            "3. Visualização dos ganhos operacionais e institucionais.\n"
            "4. Escolha do licenciamento.\n"
            "5. Implantação do núcleo real do cliente.\n"
            "6. Evolução contínua do ecossistema."
        )

        self.card_present_intro.set_text(safe_wrap(intro))
        self.card_present_value.set_text(safe_wrap(value))
        self.card_present_how.set_text(how)
        self.card_present_demo.set_text(demo)
        self.card_present_benefits.set_text(benefits)
        self.card_present_sales.set_text(sales)

    def _refresh_cockpit(self, company: str, client: str, module: SectorModule):
        overview = calculate_overview(module)

        values = [
            overview["critical"],
            overview["high"],
            overview["moderate"],
            overview["recommendations"],
            overview["applications"],
        ]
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
            f"de {module.name.lower()}. A base atual demonstra como um ambiente institucional pode reunir "
            f"alertas, métricas, recomendações e expansão modular sem poluição visual. A intenção é fornecer "
            f"ao gestor uma visão de comando: o que está fluindo, o que preocupa e onde a decisão executiva "
            f"produz maior impacto."
        )

        alerts_text_lines = []
        for idx, alert in enumerate(module.alerts, start=1):
            alerts_text_lines.append(
                f"{idx}. [{alert.level}] {alert.title}\n"
                f"Detalhe: {alert.detail}\n"
                f"Recomendação: {alert.recommendation}\n"
            )
        alerts_text = "\n".join(alerts_text_lines) if alerts_text_lines else "Nenhum alerta relevante cadastrado."

        metrics_lines = []
        for metric in module.metrics:
            metrics_lines.append(f"- {metric.title}: {metric.value} | {metric.subtitle}")
        metrics_text = "\n".join(metrics_lines) if metrics_lines else "Sem métricas registradas."

        decision_text = (
            "Decisões prioritárias sugeridas:\n"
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
            "- registro de identidade do cliente e do setor;\n"
            "- espaço para governança, conformidade, histórico e evolução;\n"
            "- desenho preparado para migração de demonstração para operação real."
        )

        expansion_text = (
            "Expansão prevista:\n"
            "- gestão pública;\n"
            "- engenharia, arquitetura e urbanismo;\n"
            "- administração de empresas;\n"
            "- biomedicina e saúde avançada;\n"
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
        # Limpar cards dinâmicos antigos
        for card in self.specialist_cards:
            card.destroy()
        self.specialist_cards.clear()

        consensus = generate_specialist_consensus(module, client)
        self.card_consensus.set_text(consensus)

        row = 1
        col = 0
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
        for card, (sector_name, module) in zip(self.module_cards, self.sectors.items()):
            content = (
                f"Descrição:\n{safe_wrap(module.description)}\n\n"
                f"Aplicações:\n- " + "\n- ".join(module.applications) + "\n\n"
                f"Foco público: {'Sim' if module.public_focus else 'Não'}\n"
                f"Métricas disponíveis: {len(module.metrics)}\n"
                f"Alertas demonstrativos: {len(module.alerts)}\n"
                f"Especialistas ativos: {len(module.specialist_opinions)}"
            )
            card.set_text(content)

    def _refresh_licensing(self, company: str, subtitle: str, client: str, module: SectorModule):
        model = (
            f"{company} se posiciona como {subtitle.lower()}, vendendo não apenas software, "
            f"mas construção de tecnologia institucional. O modelo ideal combina demonstração "
            f"premium, licenciamento, implantação do núcleo real, personalização por cliente "
            f"e evolução contínua dos módulos."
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
            f"O ecossistema foi desenhado para trocar nome, identidade, contexto e setor principal. "
            f"Assim, a mesma base pode atender prefeitura, empresa privada, unidade técnica, setor de "
            f"engenharia, saúde, agroindústria e outros ambientes. O módulo atual em destaque é {module.name}."
        )

        self.card_license_model.set_text(safe_wrap(model))
        self.card_license_plans.set_text(plans)
        self.card_license_implant.set_text(implant)
        self.card_license_white.set_text(safe_wrap(white))

    def _refresh_config(self, company: str, subtitle: str, client: str, module: SectorModule):
        date_str, time_str = now_local_string()
        status = (
            f"Empresa ativa: {company}\n"
            f"Subtítulo: {subtitle}\n"
            f"Cliente / organização: {client}\n"
            f"Setor principal: {module.name}\n"
            f"Data do sistema: {date_str}\n"
            f"Hora do sistema: {time_str}\n\n"
            "Observação: este ambiente usa o relógio do computador para exibição de data e hora, "
            "mantendo coerência visual com o sistema operacional."
        )
        self.card_config_status.set_text(status)

    # --------------------------------------------------------
    # APRESENTAÇÃO AUTOMÁTICA
    # --------------------------------------------------------
    def run_auto_presentation(self):
        module = self.get_current_module()
        company = self.company_name_var.get().strip() or "IOTEC"
        client = self.client_name_var.get().strip() or "Cliente Institucional"

        pitch = generate_sales_pitch(company, module.name, client)
        consensus = generate_specialist_consensus(module, client)

        combined = (
            f"Bem-vindo ao ambiente institucional da {company}.\n\n"
            f"{pitch}\n\n"
            f"{consensus}\n\n"
            "O próximo passo recomendado é navegar pelo Cockpit, observar os alertas, "
            "examinar o módulo de Especialistas e então avaliar o modelo de licenciamento."
        )

        self.notebook.select(self.tab_presentation)
        self.card_present_demo.set_text(combined)
        messagebox.showinfo(
            "Apresentação Automática",
            "A apresentação inteligente foi reforçada no módulo de Apresentação."
        )


# ============================================================
# INICIALIZAÇÃO SEGURA
# ============================================================

def main():
    try:
        app = IOTECCommandCenter()
        app.mainloop()
    except Exception as exc:
        traceback.print_exc()
        messagebox.showerror("Erro fatal", f"O sistema encontrou um erro fatal:\n{exc}")


if __name__ == "__main__":
    main()