from dataclasses import dataclass, field
from typing import List, Dict
from datetime import datetime


# ============================================================
# STRATEGIC EXECUTION ENGINE
# Mentoria + Auditoria + Planejamento de Go-Live
# ============================================================

@dataclass
class SystemGap:
    name: str
    description: str
    severity: str           # low | medium | high | critical
    domain: str             # technical | legal | commercial | infra
    resolved: bool = False


@dataclass
class SolutionPath:
    gap_name: str
    solution: str
    approach: str           # automate | hire | integrate
    estimated_cost: float
    priority: str
    notes: List[str] = field(default_factory=list)


@dataclass
class ExecutionPlan:
    generated_at: str
    gaps: List[SystemGap] = field(default_factory=list)
    solutions: List[SolutionPath] = field(default_factory=list)
    readiness_score: float = 0.0
    go_live_ready: bool = False


# ============================================================
# ENGINE
# ============================================================

class StrategicExecutionEngine:

    def __init__(self):
        self.plan = ExecutionPlan(
            generated_at=datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        )

    # --------------------------------------------------------
    # DIAGNÓSTICO
    # --------------------------------------------------------

    def add_gap(self, name, description, severity, domain):
        self.plan.gaps.append(SystemGap(
            name=name,
            description=description,
            severity=severity,
            domain=domain
        ))

    # --------------------------------------------------------
    # DECISÃO ESTRATÉGICA
    # --------------------------------------------------------

    def generate_solutions(self):
        for gap in self.plan.gaps:

            if gap.domain == "technical":
                approach = "hire"
                cost = 500.0
            elif gap.domain == "infra":
                approach = "integrate"
                cost = 100.0
            elif gap.domain == "commercial":
                approach = "automate"
                cost = 0.0
            else:
                approach = "hire"
                cost = 300.0

            priority = gap.severity

            solution = SolutionPath(
                gap_name=gap.name,
                solution=f"Resolver: {gap.description}",
                approach=approach,
                estimated_cost=cost,
                priority=priority
            )

            if approach == "hire":
                solution.notes.append("Buscar profissional externo")
            elif approach == "integrate":
                solution.notes.append("Usar API ou serviço pronto")
            else:
                solution.notes.append("Resolver internamente via código")

            self.plan.solutions.append(solution)

    # --------------------------------------------------------
    # SCORE DE PRONTIDÃO
    # --------------------------------------------------------

    def compute_readiness(self):
        total = len(self.plan.gaps)
        if total == 0:
            self.plan.readiness_score = 100
            self.plan.go_live_ready = True
            return

        unresolved = len([g for g in self.plan.gaps if not g.resolved])
        score = max(0, 100 - (unresolved / total) * 100)

        self.plan.readiness_score = round(score, 2)
        self.plan.go_live_ready = score > 80

    # --------------------------------------------------------
    # RESUMO
    # --------------------------------------------------------

    def summary(self):
        return {
            "readiness_score": self.plan.readiness_score,
            "go_live_ready": self.plan.go_live_ready,
            "total_gaps": len(self.plan.gaps),
            "solutions": [
                {
                    "gap": s.gap_name,
                    "approach": s.approach,
                    "cost": s.estimated_cost,
                    "priority": s.priority
                }
                for s in self.plan.solutions
            ]
        }


# ============================================================
# EXEMPLO
# ============================================================

if __name__ == "__main__":

    engine = StrategicExecutionEngine()

    # Diagnóstico realista do seu cenário
    engine.add_gap("deploy_cloud", "Sistema não está em servidor online", "critical", "infra")
    engine.add_gap("payment_gateway", "Gateway não validado", "critical", "technical")
    engine.add_gap("contracts", "Modelo de contrato não definido", "high", "legal")
    engine.add_gap("sales_flow", "Fluxo de venda não estruturado", "high", "commercial")

    engine.generate_solutions()
    engine.compute_readiness()

    print(engine.summary())