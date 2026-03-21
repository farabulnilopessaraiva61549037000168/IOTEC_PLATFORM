from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional, Any
import hashlib
import json

from nicegui import ui


# ============================================================
# PLATFORM COMMAND CENTER UNIFIED
# Painel unificado de:
# - execução estratégica
# - monetização
# - entrega/estorno
# - crescimento estrutural
# ============================================================

BASE_DIR = Path.cwd()
REPORT_DIR = BASE_DIR / "_platform_command_center_reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

STATE_FILE = REPORT_DIR / "platform_command_center_state.json"


# ============================================================
# MODELOS
# ============================================================

@dataclass
class SystemGap:
    name: str
    description: str
    severity: str                 # low | medium | high | critical
    domain: str                   # technical | legal | commercial | infra
    resolved: bool = False


@dataclass
class SolutionPath:
    gap_name: str
    solution: str
    approach: str                 # automate | hire | integrate
    estimated_cost: float
    priority: str
    notes: List[str] = field(default_factory=list)


@dataclass
class PaymentReadiness:
    gateway_configured: bool = False
    webhook_active: bool = False
    bank_account_ready: bool = False
    checkout_interface_ready: bool = False
    license_flow_ready: bool = False
    invoice_flow_ready: bool = False


@dataclass
class CommercialReadiness:
    product_defined: bool = False
    pricing_defined: bool = False
    catalog_ready: bool = False
    sales_interface_ready: bool = False
    proposal_flow_ready: bool = False
    contract_flow_ready: bool = False


@dataclass
class OperatingEconomics:
    fixed_cost_monthly: float = 0.0
    variable_cost_per_client: float = 0.0
    average_ticket: float = 0.0
    average_recurring_revenue: float = 0.0
    estimated_retention_months: float = 0.0
    estimated_conversion_rate: float = 0.0
    estimated_leads_per_month: int = 0
    estimated_cac: float = 0.0


@dataclass
class ModuleRevenueRecord:
    module_name: str
    category: str
    monetizable: bool = False
    monetization_type: str = "none"
    pricing_ready: bool = False
    delivery_ready: bool = False
    payment_ready: bool = False
    commercial_score: float = 0.0
    financial_score: float = 0.0
    monetization_score: float = 0.0
    notes: List[str] = field(default_factory=list)


@dataclass
class RevenueScenario:
    name: str
    leads: int
    conversion_rate: float
    average_ticket: float
    recurring_factor: float
    estimated_revenue: float = 0.0
    estimated_clients: float = 0.0
    notes: List[str] = field(default_factory=list)


@dataclass
class CustomerProfile:
    customer_id: str
    name: str
    email: str
    total_orders: int = 0
    total_refunds: int = 0
    fraud_flags: int = 0
    risk_score: float = 0.0
    notes: List[str] = field(default_factory=list)


@dataclass
class DeliveryRecord:
    order_id: str
    customer_id: str
    product_name: str
    delivery_type: str = "digital_document"
    preview_generated: bool = False
    preview_approved: bool = False
    final_delivery_released: bool = False
    final_download_confirmed: bool = False
    preview_path: str = ""
    final_path: str = ""
    final_hash_sha256: str = ""
    delivery_confirmed_at: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
    notes: List[str] = field(default_factory=list)


@dataclass
class RefundDecision:
    order_id: str
    customer_id: str
    decision: str
    reason: str
    requested_at: str = field(default_factory=lambda: datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
    risk_score: float = 0.0
    notes: List[str] = field(default_factory=list)


@dataclass
class RefundPolicyConfig:
    auto_approve_if_final_not_released: bool = True
    manual_review_if_final_released: bool = True
    block_if_download_confirmed_after_hours: int = 24
    high_risk_threshold: float = 70.0
    refund_rate_alert_threshold: float = 3.0


@dataclass
class StructuralMetrics:
    construction_percent_before: float = 20.0
    construction_percent_after: float = 20.0
    maximum_potential_percent: float = 82.0
    total_modules: int = 0
    generated_modules: int = 0
    monetizable_modules: int = 0


@dataclass
class CommandCenterState:
    generated_at: str
    gaps: List[SystemGap] = field(default_factory=list)
    solutions: List[SolutionPath] = field(default_factory=list)
    payment: PaymentReadiness = field(default_factory=PaymentReadiness)
    commercial: CommercialReadiness = field(default_factory=CommercialReadiness)
    economics: OperatingEconomics = field(default_factory=OperatingEconomics)
    module_records: List[ModuleRevenueRecord] = field(default_factory=list)
    scenarios: List[RevenueScenario] = field(default_factory=list)
    customers: List[CustomerProfile] = field(default_factory=list)
    deliveries: List[DeliveryRecord] = field(default_factory=list)
    refunds: List[RefundDecision] = field(default_factory=list)
    refund_policy: RefundPolicyConfig = field(default_factory=RefundPolicyConfig)
    structural: StructuralMetrics = field(default_factory=StructuralMetrics)
    readiness_score: float = 0.0
    monetization_viability_score: float = 0.0
    unit_margin: float = 0.0
    break_even_clients: float = 0.0
    ltv: float = 0.0
    ltv_cac_ratio: float = 0.0
    estimated_mrr: float = 0.0
    profitable: bool = False
    notes: List[str] = field(default_factory=list)


# ============================================================
# NÚCLEO
# ============================================================

class PlatformCommandCenterUnified:
    def __init__(self) -> None:
        self.state = CommandCenterState(
            generated_at=datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        )
        self._seed_demo_data()
        self.recalculate_all()

    # --------------------------------------------------------
    # DADOS INICIAIS
    # --------------------------------------------------------

    def _seed_demo_data(self) -> None:
        self.state.gaps = [
            SystemGap("deploy_cloud", "Sistema ainda não está com deploy profissional completo", "critical", "infra"),
            SystemGap("payment_gateway", "Gateway de pagamento ainda precisa validação final", "critical", "technical"),
            SystemGap("contracts", "Modelo contratual e termos de licença precisam fechamento", "high", "legal"),
            SystemGap("sales_flow", "Fluxo comercial ainda precisa acabamento operacional", "high", "commercial"),
        ]

        self.state.payment = PaymentReadiness(
            gateway_configured=True,
            webhook_active=True,
            bank_account_ready=True,
            checkout_interface_ready=True,
            license_flow_ready=True,
            invoice_flow_ready=False,
        )

        self.state.commercial = CommercialReadiness(
            product_defined=True,
            pricing_defined=True,
            catalog_ready=True,
            sales_interface_ready=True,
            proposal_flow_ready=True,
            contract_flow_ready=False,
        )

        self.state.economics = OperatingEconomics(
            fixed_cost_monthly=4000.0,
            variable_cost_per_client=60.0,
            average_ticket=300.0,
            average_recurring_revenue=240.0,
            estimated_retention_months=14.0,
            estimated_conversion_rate=0.05,
            estimated_leads_per_month=300,
            estimated_cac=350.0,
        )

        self.state.module_records = [
            self._make_module("fiscal_engine", "governance", "service", True, True, True),
            self._make_module("catalog_service", "catalog", "product", True, True, True),
            self._make_module("connector_registry", "integration", "hybrid", True, False, True),
            self._make_module("diagnostics_lab", "diagnostics", "recurring", True, True, False),
            self._make_module("fullscreen_interface_engine", "visual", "product", True, True, False),
        ]

        self.state.customers = [
            CustomerProfile("C001", "Cliente Exemplo", "cliente@exemplo.com", 8, 1, 0, 10.0, ["Cliente em faixa normal."]),
            CustomerProfile("C002", "Cliente Crítico", "risco@exemplo.com", 4, 2, 1, 60.0, ["Cliente exige atenção."]),
        ]

        delivery = DeliveryRecord(
            order_id="ORD-001",
            customer_id="C001",
            product_name="Relatório Fiscal Premium",
            delivery_type="digital_document",
            preview_generated=True,
            preview_approved=True,
            final_delivery_released=True,
            final_download_confirmed=True,
            preview_path=str(REPORT_DIR / "ORD-001_preview.txt"),
            final_path=str(REPORT_DIR / "ORD-001_final.txt"),
            final_hash_sha256=self._hash_text("RELATÓRIO FINAL COMPLETO"),
            delivery_confirmed_at=(datetime.now() - timedelta(hours=30)).strftime("%d/%m/%Y %H:%M:%S"),
            notes=["Preview gerado.", "Preview aprovado.", "Entrega final confirmada."],
        )
        self.state.deliveries = [delivery]

        self.state.refunds = [
            RefundDecision(
                order_id="ORD-001",
                customer_id="C001",
                decision="blocked",
                reason="Entrega final confirmada e prazo excedido.",
                risk_score=10.0,
                notes=["Documento digital já entregue e confirmado."],
            )
        ]

        self.state.structural = StructuralMetrics(
            construction_percent_before=20.0,
            construction_percent_after=47.0,
            maximum_potential_percent=82.0,
            total_modules=18,
            generated_modules=7,
            monetizable_modules=5,
        )

    def _make_module(
        self,
        module_name: str,
        category: str,
        monetization_type: str,
        pricing_ready: bool,
        delivery_ready: bool,
        payment_ready: bool,
    ) -> ModuleRevenueRecord:
        commercial_score = self._score_flags([pricing_ready, delivery_ready])
        financial_score = self._score_flags([pricing_ready, payment_ready])
        monetization_score = round((commercial_score + financial_score) / 2.0, 2)
        return ModuleRevenueRecord(
            module_name=module_name,
            category=category,
            monetizable=monetization_type != "none",
            monetization_type=monetization_type,
            pricing_ready=pricing_ready,
            delivery_ready=delivery_ready,
            payment_ready=payment_ready,
            commercial_score=commercial_score,
            financial_score=financial_score,
            monetization_score=monetization_score,
            notes=[],
        )

    # --------------------------------------------------------
    # CÁLCULOS
    # --------------------------------------------------------

    def recalculate_all(self) -> None:
        self._generate_solutions()
        self._generate_scenarios()
        self._compute_readiness()
        self._compute_financials()
        self._save_state()

    def _score_flags(self, flags: List[bool]) -> float:
        if not flags:
            return 0.0
        return round((sum(1 for x in flags if x) / len(flags)) * 100.0, 2)

    def _generate_solutions(self) -> None:
        self.state.solutions = []
        for gap in self.state.gaps:
            if gap.domain == "technical":
                approach = "hire"
                cost = 500.0
            elif gap.domain == "infra":
                approach = "integrate"
                cost = 150.0
            elif gap.domain == "commercial":
                approach = "automate"
                cost = 0.0
            else:
                approach = "hire"
                cost = 300.0

            notes = []
            if approach == "hire":
                notes.append("Buscar profissional externo ou mentoria especializada.")
            elif approach == "integrate":
                notes.append("Usar serviço pronto ou infraestrutura terceirizada.")
            else:
                notes.append("Resolver via motor interno e automação.")

            self.state.solutions.append(
                SolutionPath(
                    gap_name=gap.name,
                    solution=gap.description,
                    approach=approach,
                    estimated_cost=cost,
                    priority=gap.severity,
                    notes=notes,
                )
            )

    def _compute_readiness(self) -> None:
        total = len(self.state.gaps)
        unresolved = len([g for g in self.state.gaps if not g.resolved])
        if total == 0:
            self.state.readiness_score = 100.0
        else:
            self.state.readiness_score = round(max(0.0, 100.0 - (unresolved / total) * 100.0), 2)

    def _generate_scenarios(self) -> None:
        eco = self.state.economics
        scenarios = [
            RevenueScenario(
                name="conservador",
                leads=max(1, int(eco.estimated_leads_per_month * 0.5)),
                conversion_rate=max(0.001, eco.estimated_conversion_rate * 0.5),
                average_ticket=max(1.0, eco.average_ticket * 0.8),
                recurring_factor=1.0,
            ),
            RevenueScenario(
                name="moderado",
                leads=eco.estimated_leads_per_month,
                conversion_rate=eco.estimated_conversion_rate,
                average_ticket=eco.average_ticket,
                recurring_factor=1.0,
            ),
            RevenueScenario(
                name="agressivo",
                leads=max(1, int(eco.estimated_leads_per_month * 1.8)),
                conversion_rate=eco.estimated_conversion_rate * 1.4,
                average_ticket=eco.average_ticket * 1.2,
                recurring_factor=1.15,
            ),
        ]

        for scenario in scenarios:
            scenario.estimated_clients = round(scenario.leads * scenario.conversion_rate, 2)
            scenario.estimated_revenue = round(
                scenario.estimated_clients * scenario.average_ticket * scenario.recurring_factor,
                2,
            )
            if scenario.estimated_revenue > eco.fixed_cost_monthly:
                scenario.notes.append("Supera custo fixo mensal.")
            else:
                scenario.notes.append("Ainda abaixo do custo fixo mensal.")

        self.state.scenarios = scenarios

    def _compute_financials(self) -> None:
        payment_score = self._score_flags([
            self.state.payment.gateway_configured,
            self.state.payment.webhook_active,
            self.state.payment.bank_account_ready,
            self.state.payment.checkout_interface_ready,
            self.state.payment.license_flow_ready,
            self.state.payment.invoice_flow_ready,
        ])

        commercial_score = self._score_flags([
            self.state.commercial.product_defined,
            self.state.commercial.pricing_defined,
            self.state.commercial.catalog_ready,
            self.state.commercial.sales_interface_ready,
            self.state.commercial.proposal_flow_ready,
            self.state.commercial.contract_flow_ready,
        ])

        monetizable = [m for m in self.state.module_records if m.monetizable]
        delivery_score = round(sum(m.commercial_score for m in monetizable) / len(monetizable), 2) if monetizable else 0.0

        months = self.state.economics.estimated_retention_months
        retention_score = 100.0 if months >= 24 else round((months / 24.0) * 100.0, 2) if months > 0 else 0.0

        unit_margin = round(
            self.state.economics.average_ticket - self.state.economics.variable_cost_per_client,
            2,
        )

        break_even = round(self.state.economics.fixed_cost_monthly / unit_margin, 2) if unit_margin > 0 else 0.0

        ltv = round(
            self.state.economics.average_recurring_revenue * self.state.economics.estimated_retention_months,
            2,
        )

        ltv_cac = round(ltv / self.state.economics.estimated_cac, 2) if self.state.economics.estimated_cac > 0 else 0.0

        estimated_mrr = round(
            self.state.economics.estimated_leads_per_month *
            self.state.economics.estimated_conversion_rate *
            self.state.economics.average_recurring_revenue,
            2,
        )

        viability = round(
            (
                commercial_score * 0.28 +
                payment_score * 0.28 +
                delivery_score * 0.20 +
                retention_score * 0.12 +
                self._margin_score(unit_margin) * 0.12
            ),
            2,
        )

        profitable = (
            unit_margin > 0 and
            estimated_mrr > self.state.economics.fixed_cost_monthly * 0.5 and
            commercial_score >= 50 and
            payment_score >= 50
        )

        self.state.monetization_viability_score = viability
        self.state.unit_margin = unit_margin
        self.state.break_even_clients = break_even
        self.state.ltv = ltv
        self.state.ltv_cac_ratio = ltv_cac
        self.state.estimated_mrr = estimated_mrr
        self.state.profitable = profitable

        self.state.notes = []
        self.state.notes.append(
            "Capacidade matemática condicional de monetização detectada."
            if profitable else
            "A plataforma ainda precisa elevar os mínimos matemáticos de monetização."
        )
        self.state.notes.append(f"Ponto de equilíbrio estimado em {break_even} clientes.")
        self.state.notes.append(f"Crescimento estrutural atual: {self.state.structural.construction_percent_before}% -> {self.state.structural.construction_percent_after}%.")

    def _margin_score(self, unit_margin: float) -> float:
        ticket = self.state.economics.average_ticket
        if ticket <= 0 or unit_margin <= 0:
            return 0.0
        return round(min(100.0, (unit_margin / ticket) * 100.0), 2)

    def _hash_text(self, value: str) -> str:
        return hashlib.sha256(value.encode("utf-8")).hexdigest()

    def refund_rate(self) -> float:
        total_orders = len(self.state.deliveries)
        if total_orders == 0:
            return 0.0
        return round((len(self.state.refunds) / total_orders) * 100.0, 2)

    def rank_modules(self) -> List[ModuleRevenueRecord]:
        return sorted(self.state.module_records, key=lambda x: x.monetization_score, reverse=True)

    def _save_state(self) -> None:
        STATE_FILE.write_text(
            json.dumps(asdict(self.state), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    # --------------------------------------------------------
    # AÇÕES DE UI
    # --------------------------------------------------------

    def mark_gap_resolved(self, gap_name: str) -> None:
        for gap in self.state.gaps:
            if gap.name == gap_name:
                gap.resolved = True
        self.recalculate_all()

    def add_refund_request(self, order_id: str, customer_id: str, decision: str, reason: str) -> None:
        self.state.refunds.append(
            RefundDecision(
                order_id=order_id,
                customer_id=customer_id,
                decision=decision,
                reason=reason,
                risk_score=self._customer_risk(customer_id),
                notes=["Registro adicionado manualmente no painel."],
            )
        )
        self.recalculate_all()

    def _customer_risk(self, customer_id: str) -> float:
        customer = next((c for c in self.state.customers if c.customer_id == customer_id), None)
        return customer.risk_score if customer else 0.0


core = PlatformCommandCenterUnified()


# ============================================================
# TEMA
# ============================================================

ui.colors(
    primary='#0F4C5C',
    secondary='#FFFFFF',
    accent='#1F7A8C',
    positive='#2E8B57',
    negative='#B33939',
    warning='#C98C00',
    info='#457B9D',
)

ui.add_head_html("""
<style>
body {
    background: linear-gradient(135deg, #ffffff 0%, #e7eef2 40%, rgba(15,76,92,0.14) 100%);
    color: #0f172a;
}
.main-shell {
    width: 100vw;
    min-height: 100vh;
    padding: 14px;
    gap: 14px;
}
.glass {
    background: rgba(255,255,255,0.84);
    border: 1px solid rgba(15,76,92,0.10);
    box-shadow: 0 14px 40px rgba(15,76,92,0.10);
    backdrop-filter: blur(10px);
    border-radius: 20px;
}
.panel-dark {
    background: linear-gradient(180deg, rgba(15,23,42,0.96) 0%, rgba(15,76,92,0.95) 100%);
    color: #f8fafc;
    border-radius: 20px;
    border: 1px solid rgba(255,255,255,0.08);
    box-shadow: 0 16px 42px rgba(2,8,23,0.26);
}
.title-xl {
    font-size: 2rem;
    font-weight: 800;
    letter-spacing: .02em;
}
.soft {
    color: #64748b;
}
</style>
""")


# ============================================================
# AÇÕES
# ============================================================

def reload_ui() -> None:
    ui.navigate.reload()

async def enter_fullscreen() -> None:
    await ui.run_javascript('document.documentElement.requestFullscreen?.()')

async def exit_fullscreen() -> None:
    await ui.run_javascript('document.exitFullscreen?.()')

def resolve_gap(gap_name: str) -> None:
    core.mark_gap_resolved(gap_name)
    ui.notify('Gap marcado como resolvido.')
    reload_ui()

def add_manual_refund() -> None:
    core.add_refund_request(
        order_id="ORD-MANUAL",
        customer_id="C002",
        decision="manual_review",
        reason="Solicitação manual adicionada pelo operador.",
    )
    ui.notify('Registro manual de estorno adicionado.')
    reload_ui()


# ============================================================
# COMPONENTES
# ============================================================

def build_topbar() -> None:
    with ui.row().classes('glass w-full items-center justify-between px-5 py-4'):
        with ui.column().classes('gap-0'):
            ui.label('Platform Command Center Unified').classes('title-xl')
            ui.label('Execução estratégica, monetização, crescimento estrutural e proteção de entrega').classes('soft')

        with ui.row().classes('items-center gap-2'):
            ui.button('Tela cheia', on_click=enter_fullscreen).props('outline')
            ui.button('Sair', on_click=exit_fullscreen).props('flat')
            ui.button('Recalcular', on_click=lambda: (core.recalculate_all(), reload_ui())).props('unelevated')

def build_overview() -> None:
    with ui.row().classes('w-full gap-4'):
        with ui.card().classes('panel-dark w-1/5 p-4'):
            ui.label('Prontidão').classes('text-lg font-bold')
            ui.label(str(core.state.readiness_score)).classes('text-3xl font-black')

        with ui.card().classes('glass w-1/5 p-4'):
            ui.label('Viabilidade').classes('font-bold')
            ui.label(str(core.state.monetization_viability_score)).classes('text-3xl font-black text-info')

        with ui.card().classes('glass w-1/5 p-4'):
            ui.label('Break-even').classes('font-bold')
            ui.label(str(core.state.break_even_clients)).classes('text-3xl font-black')

        with ui.card().classes('glass w-1/5 p-4'):
            ui.label('MRR estimado').classes('font-bold')
            ui.label(str(core.state.estimated_mrr)).classes('text-3xl font-black')

        with ui.card().classes('glass w-1/5 p-4'):
            ui.label('Estorno %').classes('font-bold')
            ui.label(str(core.refund_rate())).classes('text-3xl font-black text-warning')

def build_growth_panel() -> None:
    s = core.state.structural
    with ui.card().classes('glass w-full p-4'):
        ui.label('Crescimento Estrutural').classes('text-xl font-bold mb-3')
        with ui.row().classes('w-full gap-4'):
            with ui.card().classes('w-1/4 p-4'):
                ui.label('Antes')
                ui.label(f'{s.construction_percent_before}%').classes('text-2xl font-black')
            with ui.card().classes('w-1/4 p-4'):
                ui.label('Agora')
                ui.label(f'{s.construction_percent_after}%').classes('text-2xl font-black')
            with ui.card().classes('w-1/4 p-4'):
                ui.label('Potencial')
                ui.label(f'{s.maximum_potential_percent}%').classes('text-2xl font-black')
            with ui.card().classes('w-1/4 p-4'):
                ui.label('Módulos monetizáveis')
                ui.label(str(s.monetizable_modules)).classes('text-2xl font-black')

def build_gaps_panel() -> None:
    with ui.card().classes('glass w-full p-4'):
        ui.label('Mentoria e Auditoria Estratégica').classes('text-xl font-bold mb-3')
        for gap in core.state.gaps:
            with ui.card().classes('w-full mb-3 p-4'):
                with ui.row().classes('w-full justify-between items-start'):
                    with ui.column():
                        ui.label(gap.name).classes('font-bold')
                        ui.label(gap.description).classes('soft')
                        ui.label(f'Domínio: {gap.domain} | Severidade: {gap.severity}').classes('text-sm')
                    ui.badge('Resolvido' if gap.resolved else 'Aberto', color='positive' if gap.resolved else 'warning')
                if not gap.resolved:
                    ui.button('Marcar resolvido', on_click=lambda g=gap.name: resolve_gap(g)).props('outline')

def build_solutions_panel() -> None:
    with ui.card().classes('glass w-full p-4'):
        ui.label('Mapa de Resolução').classes('text-xl font-bold mb-3')
        for item in core.state.solutions:
            with ui.card().classes('w-full mb-3 p-4'):
                ui.label(item.gap_name).classes('font-bold')
                ui.label(item.solution).classes('soft')
                ui.label(f'Abordagem: {item.approach} | Custo: {item.estimated_cost} | Prioridade: {item.priority}').classes('text-sm')

def build_financial_panel() -> None:
    with ui.card().classes('glass w-full p-4'):
        ui.label('Garantias Matemáticas Condicionais').classes('text-xl font-bold mb-3')
        with ui.grid(columns=3).classes('w-full gap-4'):
            for title, value in [
                ('Margem unitária', core.state.unit_margin),
                ('LTV', core.state.ltv),
                ('LTV/CAC', core.state.ltv_cac_ratio),
                ('MRR estimado', core.state.estimated_mrr),
                ('Viabilidade', core.state.monetization_viability_score),
                ('Lucrativo?', 'sim' if core.state.profitable else 'não'),
            ]:
                with ui.card().classes('p-4'):
                    ui.label(title).classes('font-bold')
                    ui.label(str(value)).classes('text-2xl font-black')

def build_scenarios_panel() -> None:
    with ui.card().classes('glass w-full p-4'):
        ui.label('Cenários de Monetização').classes('text-xl font-bold mb-3')
        with ui.row().classes('w-full gap-4'):
            for s in core.state.scenarios:
                with ui.card().classes('w-1/3 p-4'):
                    ui.label(s.name.title()).classes('font-bold')
                    ui.label(f'Leads: {s.leads}')
                    ui.label(f'Conversão: {s.conversion_rate}')
                    ui.label(f'Clientes: {s.estimated_clients}')
                    ui.label(f'Receita: {s.estimated_revenue}').classes('text-lg font-black')
                    for note in s.notes:
                        ui.label(note).classes('soft text-sm')

def build_modules_panel() -> None:
    with ui.card().classes('glass w-full p-4'):
        ui.label('Ranking de Módulos Monetizáveis').classes('text-xl font-bold mb-3')
        for m in core.rank_modules():
            with ui.card().classes('w-full mb-3 p-4'):
                ui.label(m.module_name).classes('font-bold')
                ui.label(f'Tipo: {m.monetization_type} | Categoria: {m.category}').classes('text-sm')
                ui.label(f'Score: {m.monetization_score}').classes('text-lg font-black')
                ui.label(f'Preço pronto: {m.pricing_ready} | Entrega pronta: {m.delivery_ready} | Pagamento pronto: {m.payment_ready}').classes('soft')

def build_delivery_panel() -> None:
    with ui.card().classes('glass w-full p-4'):
        ui.label('Entrega Digital Protegida').classes('text-xl font-bold mb-3')
        for d in core.state.deliveries:
            with ui.card().classes('w-full mb-3 p-4'):
                ui.label(d.order_id).classes('font-bold')
                ui.label(f'Produto: {d.product_name}').classes('text-sm')
                ui.label(f'Preview: {d.preview_generated} | Aprovado: {d.preview_approved}').classes('text-sm')
                ui.label(f'Entrega final: {d.final_delivery_released} | Download confirmado: {d.final_download_confirmed}').classes('text-sm')
                ui.label(f'Hash: {d.final_hash_sha256[:24]}...').classes('soft text-sm')

def build_refund_panel() -> None:
    with ui.card().classes('glass w-full p-4'):
        ui.label('Política Inteligente de Estorno').classes('text-xl font-bold mb-3')
        ui.button('Adicionar revisão manual', on_click=add_manual_refund).props('outline')
        for r in core.state.refunds:
            with ui.card().classes('w-full mt-3 p-4'):
                ui.label(r.order_id).classes('font-bold')
                ui.label(f'Decisão: {r.decision}').classes('text-lg')
                ui.label(f'Motivo: {r.reason}').classes('soft')
                ui.label(f'Risco: {r.risk_score}').classes('text-sm')

def build_notes_panel() -> None:
    with ui.card().classes('panel-dark w-full p-4'):
        ui.label('Conclusões do Núcleo').classes('text-xl font-bold mb-3')
        for note in core.state.notes:
            ui.label(note).classes('text-sm')
            ui.separator().classes('opacity-20')


# ============================================================
# PÁGINA
# ============================================================

@ui.page('/')
def home() -> None:
    with ui.column().classes('main-shell'):
        build_topbar()
        build_overview()

        with ui.row().classes('w-full gap-4 no-wrap'):
            with ui.column().classes('w-[70%] gap-4'):
                build_growth_panel()
                build_gaps_panel()
                build_solutions_panel()
                build_financial_panel()
                build_scenarios_panel()
                build_modules_panel()

            with ui.column().classes('w-[30%] gap-4'):
                build_delivery_panel()
                build_refund_panel()
                build_notes_panel()


# ============================================================
# EXECUÇÃO
# ============================================================

ui.run(
    host='0.0.0.0',
    port=8082,
    title='Platform Command Center Unified',
    reload=False,
    favicon='🧠',
)