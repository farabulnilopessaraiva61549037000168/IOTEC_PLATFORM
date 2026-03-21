from metrics.architecture_analyzer import ArchitectureAnalyzer
from metrics.market_analyzer import MarketAnalyzer
from metrics.revenue_analyzer import RevenueAnalyzer
from metrics.risk_analyzer import RiskAnalyzer


class StrategicCore:

    def __init__(self):
        self.architecture = ArchitectureAnalyzer()
        self.market = MarketAnalyzer()
        self.revenue = RevenueAnalyzer()
        self.risk = RiskAnalyzer()

    def strategic_state(self):

        architecture_score = self.architecture.score()
        market_score = self.market.score()
        revenue_score = self.revenue.score()
        risk_score = self.risk.score()

        overall = round(
            (architecture_score + market_score +
             revenue_score + risk_score) / 4, 2
        )

        return {
            "overall_score": overall,
            "architecture": self.architecture.report(),
            "market": self.market.report(),
            "revenue": self.revenue.report(),
            "risk": self.risk.report()
        }