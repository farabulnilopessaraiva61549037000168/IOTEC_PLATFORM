# ==========================================================
# INTRACAMARATY ENGINE - FULLSCREEN COMMAND CENTER
# ==========================================================

import sys
import subprocess
import importlib
import traceback
from datetime import datetime
from random import randint


REQUIRED_PACKAGES = [
    ("PySide6", "PySide6"),
    ("pyqtgraph", "pyqtgraph"),
]

def ensure_package(import_name: str, pip_name: str) -> None:
    try:
        importlib.import_module(import_name)
    except ImportError:
        print(f"[INFO] Instalando {pip_name} ...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])
        print(f"[OK] {pip_name} instalado com sucesso.")

for import_name, pip_name in REQUIRED_PACKAGES:
    ensure_package(import_name, pip_name)

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QAction
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QFrame,
    QTextEdit,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QProgressBar,
)
import pyqtgraph as pg


APP_STYLE = """
QMainWindow, QWidget {
    background-color: #081018;
    color: #e6edf3;
    font-family: Segoe UI, Arial, sans-serif;
    font-size: 12px;
}

QFrame#Card {
    background-color: #0d1722;
    border: 1px solid #1b2a3a;
    border-radius: 16px;
}

QLabel#Title {
    font-size: 18px;
    font-weight: 700;
    color: #f8fafc;
}

QLabel#Subtitle {
    font-size: 11px;
    color: #9fb3c8;
}

QLabel#MetricValue {
    font-size: 26px;
    font-weight: 700;
    color: #dce8f5;
}

QLabel#MetricLabel {
    font-size: 11px;
    color: #9fb3c8;
    text-transform: uppercase;
}

QTextEdit, QListWidget {
    background-color: #09131d;
    border: 1px solid #203346;
    border-radius: 12px;
    padding: 6px;
    color: #dbe4ee;
}

QPushButton {
    background-color: #13324b;
    border: 1px solid #1e4d6d;
    border-radius: 10px;
    padding: 10px 12px;
    color: #eaf2f9;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #17405f;
}

QProgressBar {
    background-color: #09131d;
    border: 1px solid #203346;
    border-radius: 10px;
    text-align: center;
}

QProgressBar::chunk {
    border-radius: 9px;
    background-color: #2c7a7b;
}
"""


def make_card(title: str, subtitle: str = ""):
    frame = QFrame()
    frame.setObjectName("Card")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(14, 14, 14, 14)
    layout.setSpacing(10)

    lbl_title = QLabel(title)
    lbl_title.setObjectName("Title")
    layout.addWidget(lbl_title)

    if subtitle:
        lbl_sub = QLabel(subtitle)
        lbl_sub.setObjectName("Subtitle")
        lbl_sub.setWordWrap(True)
        layout.addWidget(lbl_sub)

    return frame, layout


def make_metric_card(label: str, value: str):
    card, layout = make_card("")
    lbl_value = QLabel(value)
    lbl_value.setObjectName("MetricValue")
    lbl_label = QLabel(label)
    lbl_label.setObjectName("MetricLabel")
    layout.addWidget(lbl_value)
    layout.addWidget(lbl_label)
    layout.addStretch()
    return card, lbl_value


class IntracamaratyWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("INTRACAMARATY ENGINE")
        self.resize(1600, 900)

        self.country_count = 42
        self.block_count = 8
        self.alert_count = 5
        self.integrity = 97
        self.pipeline_progress = 41

        self._build_ui()
        self._build_menu()
        self._configure_timers()
        self._populate_initial_data()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(12)

        header = self._build_header()
        root.addWidget(header)

        grid = QGridLayout()
        grid.setSpacing(12)
        root.addLayout(grid, 1)

        for i in range(3):
            grid.setColumnStretch(i, 1)
        for i in range(3):
            grid.setRowStretch(i, 1)

        self.metric_countries, self.lbl_countries = make_metric_card("Países monitorados", str(self.country_count))
        self.metric_blocks, self.lbl_blocks = make_metric_card("Blocos analisados", str(self.block_count))
        self.metric_integrity, self.lbl_integrity = make_metric_card("Integridade analítica", f"{self.integrity}%")

        grid.addWidget(self.metric_countries, 0, 0)
        grid.addWidget(self.metric_blocks, 0, 1)
        grid.addWidget(self.metric_integrity, 0, 2)

        self.countries_card = self._build_countries_card()
        self.network_card = self._build_network_card()
        self.alerts_card = self._build_alerts_card()
        self.blocks_card = self._build_blocks_card()
        self.indicators_card = self._build_indicators_card()
        self.relations_card = self._build_relations_card()
        self.logs_card = self._build_logs_card()
        self.pipeline_card = self._build_pipeline_card()
        self.reports_card = self._build_reports_card()

        grid.addWidget(self.countries_card, 1, 0)
        grid.addWidget(self.network_card, 1, 1)
        grid.addWidget(self.alerts_card, 1, 2)

        grid.addWidget(self.blocks_card, 2, 0)
        grid.addWidget(self.indicators_card, 2, 1)
        grid.addWidget(self.relations_card, 2, 2)

        bottom = QHBoxLayout()
        bottom.setSpacing(12)
        bottom.addWidget(self.logs_card, 2)
        bottom.addWidget(self.pipeline_card, 2)
        bottom.addWidget(self.reports_card, 1)

        root.addLayout(bottom)

    def _build_header(self):
        card, layout = make_card(
            "INTRACAMARATY ENGINE — Centro de Relações Internacionais e Políticas Públicas",
            "Módulo estratégico para observação institucional externa, comparação de políticas públicas, análise bilateral, blocos multilaterais, cenários e produção de relatórios técnicos."
        )

        row = QHBoxLayout()
        self.lbl_datetime = QLabel(self._now_text())
        self.lbl_datetime.setObjectName("Subtitle")

        self.lbl_mode = QLabel("MODO: FULLSCREEN / DIPLOMATIC ANALYSIS CORE")
        self.lbl_mode.setObjectName("Subtitle")

        row.addWidget(self.lbl_datetime)
        row.addStretch()
        row.addWidget(self.lbl_mode)
        layout.addLayout(row)

        return card

    def _build_countries_card(self):
        card, layout = make_card("Países e perfis", "Perfis nacionais, prioridades e posicionamentos.")
        self.country_list = QListWidget()
        layout.addWidget(self.country_list)
        return card

    def _build_network_card(self):
        card, layout = make_card("Rede geopolítica", "Curva e rede sintética de interação estratégica.")
        self.plot = pg.PlotWidget()
        self.plot.setBackground("#09131d")
        self.plot.showGrid(x=True, y=True, alpha=0.2)
        self.plot.getAxis("left").setTextPen("#9fb3c8")
        self.plot.getAxis("bottom").setTextPen("#9fb3c8")
        self.plot.setLabel("left", "Intensidade")
        self.plot.setLabel("bottom", "Tempo")
        pen = pg.mkPen(width=3, color=QColor("#2c7a7b"))
        x = list(range(1, 13))
        y = [12, 18, 23, 30, 39, 48, 55, 61, 70, 77, 83, 91]
        self.plot.plot(x, y, pen=pen)
        layout.addWidget(self.plot)
        return card

    def _build_alerts_card(self):
        card, layout = make_card("Alertas e eventos", "Ocorrências diplomáticas, institucionais e setoriais.")
        self.alerts = QListWidget()
        layout.addWidget(self.alerts)
        return card

    def _build_blocks_card(self):
        card, layout = make_card("Blocos e organizações", "Agrupamentos multilaterais e sua influência comparativa.")
        self.blocks = QListWidget()
        layout.addWidget(self.blocks)
        return card

    def _build_indicators_card(self):
        card, layout = make_card("Indicadores comparados", "Painel sintético de análise pública e institucional.")
        self.indicators = QTextEdit()
        self.indicators.setReadOnly(True)
        layout.addWidget(self.indicators)
        return card

    def _build_relations_card(self):
        card, layout = make_card("Relações bilaterais", "Cooperação, intercâmbio, tensão, oportunidades e interface externa.")
        self.relations = QTextEdit()
        self.relations.setReadOnly(True)
        layout.addWidget(self.relations)
        return card

    def _build_logs_card(self):
        card, layout = make_card("Logs do núcleo", "Registro operacional do módulo.")
        self.logs = QTextEdit()
        self.logs.setReadOnly(True)
        layout.addWidget(self.logs)
        return card

    def _build_pipeline_card(self):
        card, layout = make_card("Pipeline analítico", "Fluxo: coleta → perfil → comparação → cenário → relatório.")
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(self.pipeline_progress)
        self.progress.setFormat("%p%")
        self.pipeline = QTextEdit()
        self.pipeline.setReadOnly(True)
        layout.addWidget(self.progress)
        layout.addWidget(self.pipeline)
        return card

    def _build_reports_card(self):
        card, layout = make_card("Relatórios e ações", "Comandos rápidos do módulo.")
        btn1 = QPushButton("Gerar relatório")
        btn2 = QPushButton("Atualizar cenários")
        btn3 = QPushButton("Executar observação")
        btn4 = QPushButton("Tela cheia / normal")

        btn1.clicked.connect(self._simulate_report)
        btn2.clicked.connect(self._simulate_scenario)
        btn3.clicked.connect(self._simulate_observer)
        btn4.clicked.connect(self._toggle_fullscreen)

        layout.addWidget(btn1)
        layout.addWidget(btn2)
        layout.addWidget(btn3)
        layout.addWidget(btn4)
        layout.addStretch()
        return card

    def _build_menu(self):
        menu = self.menuBar()
        view_menu = menu.addMenu("Visualização")

        act_full = QAction("Alternar tela cheia", self)
        act_full.triggered.connect(self._toggle_fullscreen)
        view_menu.addAction(act_full)

        act_exit = QAction("Sair", self)
        act_exit.triggered.connect(self.close)
        view_menu.addAction(act_exit)

    def _configure_timers(self):
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self._update_clock)
        self.clock_timer.start(1000)

        self.sim_timer = QTimer(self)
        self.sim_timer.timeout.connect(self._heartbeat)
        self.sim_timer.start(3000)

    def _populate_initial_data(self):
        countries = [
            "Brasil", "Estados Unidos", "China", "França",
            "Alemanha", "Índia", "Japão", "África do Sul"
        ]
        for item in countries:
            self.country_list.addItem(QListWidgetItem(item))

        alerts = [
            "Monitoramento de cooperação tecnológica atualizado.",
            "Evento institucional externo classificado.",
            "Cenário regional reprocessado.",
            "Perfil bilateral recalculado.",
            "Observação multilateral em andamento."
        ]
        for item in alerts:
            self.alerts.addItem(QListWidgetItem(item))

        blocks = ["Mercosul", "BRICS", "G20", "ONU", "União Europeia", "OCDE"]
        for item in blocks:
            self.blocks.addItem(QListWidgetItem(item))

        self.indicators.setPlainText(
            "• Educação comparada\n"
            "• Saúde pública comparada\n"
            "• Capacidade institucional\n"
            "• Cooperação tecnológica\n"
            "• Ambiente regulatório\n"
            "• Estabilidade setorial"
        )

        self.relations.setPlainText(
            "Brasil ↔ França: cooperação educacional e cultural\n"
            "Brasil ↔ Índia: potencial tecnológico e saúde\n"
            "Brasil ↔ Alemanha: inovação e indústria\n"
            "Brasil ↔ África do Sul: agenda sul-sul"
        )

        self._log("Módulo intracamaraty inicializado.")
        self._log("Perfis nacionais carregados.")
        self._pipeline("Estrutura de observação diplomática preparada.")
        self._pipeline("Comparação de políticas públicas habilitada.")

    def _heartbeat(self):
        self.integrity = min(99, max(93, self.integrity + randint(-1, 1)))
        self.lbl_integrity.setText(f"{self.integrity}%")

        if randint(0, 1):
            self._log("Leitura contextual internacional atualizada.")
        else:
            self._pipeline("Cenário externo reavaliado pelo simulador.")

    def _simulate_report(self):
        self.pipeline_progress = min(100, self.pipeline_progress + randint(5, 12))
        self.progress.setValue(self.pipeline_progress)
        self._log("Relatório estratégico solicitado.")
        self._pipeline("Compilação de perfis, blocos e relações em andamento.")

    def _simulate_scenario(self):
        self._log("Simulação de cenário bilateral/multilateral executada.")
        self._pipeline("Matriz de risco e oportunidade recalculada.")

    def _simulate_observer(self):
        self.alert_count += 1
        self._log("Rotina de observação institucional externa acionada.")
        self._pipeline("Observador consular e diplomático sincronizado.")

    def _log(self, message: str):
        ts = datetime.now().strftime("%H:%M:%S")
        self.logs.append(f"[{ts}] {message}")

    def _pipeline(self, message: str):
        ts = datetime.now().strftime("%H:%M:%S")
        self.pipeline.append(f"[{ts}] {message}")

    def _now_text(self):
        return datetime.now().strftime("DATA/HORA: %d/%m/%Y %H:%M:%S")

    def _update_clock(self):
        self.lbl_datetime.setText(self._now_text())

    def _toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_F11:
            self._toggle_fullscreen()
        elif event.key() == Qt.Key_Escape and self.isFullScreen():
            self.showNormal()
        else:
            super().keyPressEvent(event)


def main():
    try:
        app = QApplication(sys.argv)
        app.setStyleSheet(APP_STYLE)

        window = IntracamaratyWindow()
        window.showFullScreen()

        sys.exit(app.exec())
    except Exception as exc:
        print("ERRO AO INICIAR O INTRACAMARATY ENGINE")
        print(exc)
        print(traceback.format_exc())


if __name__ == "__main__":
    main()