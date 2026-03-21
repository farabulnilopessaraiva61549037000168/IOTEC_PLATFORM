# ==========================================================
# INTERFACE FULLSCREEN - LABORATÓRIO AUTOMÁTICO DE PROJETOS
# Bruno Lopes - Protótipo v1
# ==========================================================

import sys
import subprocess
import importlib
import traceback
from datetime import datetime
from random import randint, uniform


# ==========================================================
# AUTO-INSTALADOR DE BIBLIOTECAS
# ==========================================================

REQUIRED_PACKAGES = [
    ("PySide6", "PySide6"),
    ("pyqtgraph", "pyqtgraph"),
]

def ensure_package(import_name: str, pip_name: str) -> None:
    try:
        importlib.import_module(import_name)
    except ImportError:
        print(f"[INFO] Biblioteca ausente: {pip_name}")
        print(f"[INFO] Instalando {pip_name}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])
        print(f"[OK] {pip_name} instalada com sucesso.")

for import_name, pip_name in REQUIRED_PACKAGES:
    ensure_package(import_name, pip_name)


# ==========================================================
# IMPORTS APÓS GARANTIR INSTALAÇÃO
# ==========================================================

from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QColor, QFont, QAction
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
    QProgressBar,
    QListWidget,
    QListWidgetItem,
    QSizePolicy,
)
import pyqtgraph as pg


# ==========================================================
# ESTILO GLOBAL
# ==========================================================

APP_STYLE = """
QMainWindow, QWidget {
    background-color: #0b0f14;
    color: #e6edf3;
    font-family: Segoe UI, Arial, sans-serif;
    font-size: 12px;
}

QFrame#Card {
    background-color: #111821;
    border: 1px solid #1f2a37;
    border-radius: 16px;
}

QLabel#Title {
    font-size: 18px;
    font-weight: 700;
    color: #f8fafc;
}

QLabel#Subtitle {
    font-size: 11px;
    color: #94a3b8;
}

QLabel#MetricValue {
    font-size: 28px;
    font-weight: 700;
    color: #e2e8f0;
}

QLabel#MetricLabel {
    font-size: 11px;
    color: #94a3b8;
    text-transform: uppercase;
}

QTextEdit {
    background-color: #0f1720;
    border: 1px solid #1f2a37;
    border-radius: 12px;
    padding: 8px;
    color: #dbe4ee;
}

QListWidget {
    background-color: #0f1720;
    border: 1px solid #1f2a37;
    border-radius: 12px;
    padding: 6px;
}

QListWidget::item {
    padding: 8px;
    border-radius: 8px;
    margin: 3px 0;
}

QListWidget::item:selected {
    background-color: #1e293b;
}

QPushButton {
    background-color: #17212b;
    border: 1px solid #243244;
    border-radius: 10px;
    padding: 10px 14px;
    color: #e6edf3;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #1c2733;
}

QPushButton:pressed {
    background-color: #111821;
}

QProgressBar {
    background-color: #0f1720;
    border: 1px solid #243244;
    border-radius: 10px;
    text-align: center;
    color: #dbe4ee;
}

QProgressBar::chunk {
    border-radius: 9px;
    background-color: #3b82f6;
}
"""


# ==========================================================
# HELPERS DE UI
# ==========================================================

def make_card(title: str, subtitle: str = ""):
    frame = QFrame()
    frame.setObjectName("Card")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(16, 14, 16, 14)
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
    layout.setSpacing(4)

    lbl_value = QLabel(value)
    lbl_value.setObjectName("MetricValue")

    lbl_label = QLabel(label)
    lbl_label.setObjectName("MetricLabel")

    layout.addWidget(lbl_value)
    layout.addWidget(lbl_label)
    layout.addStretch()

    return card, lbl_value


# ==========================================================
# JANELA PRINCIPAL
# ==========================================================

class FullscreenLabWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("LABORATÓRIO AUTOMÁTICO DE PROJETOS PÚBLICOS")
        self.resize(1600, 900)

        self.project_count = 12
        self.api_count = 7
        self.integrity_score = 96
        self.pipeline_progress = 34

        self._build_ui()
        self._build_menu()
        self._configure_timers()
        self._populate_initial_data()

    # ------------------------------------------------------
    # UI
    # ------------------------------------------------------
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(12)

        # Topo
        header = self._build_header()
        root.addWidget(header, 0)

        # Grade principal fullscreen
        grid = QGridLayout()
        grid.setSpacing(12)
        root.addLayout(grid, 1)

        grid.setColumnStretch(0, 2)
        grid.setColumnStretch(1, 2)
        grid.setColumnStretch(2, 2)
        grid.setColumnStretch(3, 2)

        grid.setRowStretch(0, 2)
        grid.setRowStretch(1, 3)
        grid.setRowStretch(2, 3)

        # Linha 0 - métricas
        self.card_projects, self.metric_projects = make_metric_card("Projetos gerados", str(self.project_count))
        self.card_apis, self.metric_apis = make_metric_card("APIs ativas", str(self.api_count))
        self.card_integrity, self.metric_integrity = make_metric_card("Integridade do núcleo", f"{self.integrity_score}%")
        self.card_lang, self.metric_lang = make_metric_card("Idioma / adaptação", "PT-BR")

        grid.addWidget(self.card_projects, 0, 0)
        grid.addWidget(self.card_apis, 0, 1)
        grid.addWidget(self.card_integrity, 0, 2)
        grid.addWidget(self.card_lang, 0, 3)

        # Linha 1
        self.pipeline_card = self._build_pipeline_card()
        self.chart_card = self._build_chart_card()
        self.projects_card = self._build_projects_card()
        self.actions_card = self._build_actions_card()

        grid.addWidget(self.pipeline_card, 1, 0)
        grid.addWidget(self.chart_card, 1, 1, 1, 2)
        grid.addWidget(self.actions_card, 1, 3)

        # Linha 2
        self.logs_card = self._build_logs_card()
        self.status_card = self._build_status_card()
        self.audit_card = self._build_audit_card()

        grid.addWidget(self.logs_card, 2, 0, 1, 2)
        grid.addWidget(self.projects_card, 2, 2)
        grid.addWidget(self.status_card, 2, 3)

        # audit flutuando dentro de status?
        # vamos adicionar no final do card de status
        self.status_layout.addWidget(self.audit_card)

    def _build_header(self):
        card, layout = make_card(
            "Centro de Comando — Laboratório Automático de Projetos Públicos",
            "Tela operacional em modo full screen para geração, análise, adaptação e auditoria de projetos, estudos, relatórios, TCCs e estruturas acadêmicas por setor."
        )

        top_line = QHBoxLayout()
        top_line.setSpacing(10)

        self.lbl_datetime = QLabel(self._now_text())
        self.lbl_datetime.setObjectName("Subtitle")

        self.lbl_mode = QLabel("MODO: OPERACIONAL / NÚCLEO ATIVO")
        self.lbl_mode.setObjectName("Subtitle")

        top_line.addWidget(self.lbl_datetime)
        top_line.addStretch()
        top_line.addWidget(self.lbl_mode)

        layout.addLayout(top_line)
        return card

    def _build_pipeline_card(self):
        card, layout = make_card(
            "Pipeline de produção",
            "Fluxo interno do laboratório: intenção → estrutura → base científica → modelagem → redação → auditoria → exportação."
        )

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(self.pipeline_progress)
        self.progress.setFormat("%p% concluído")

        self.pipeline_log = QTextEdit()
        self.pipeline_log.setReadOnly(True)
        self.pipeline_log.setMinimumHeight(220)

        layout.addWidget(self.progress)
        layout.addWidget(self.pipeline_log)
        return card

    def _build_chart_card(self):
        card, layout = make_card(
            "Modelagem de impacto",
            "Curva simulada de maturação do projeto no ambiente institucional."
        )

        self.plot = pg.PlotWidget()
        self.plot.setBackground("#0f1720")
        self.plot.showGrid(x=True, y=True, alpha=0.2)
        self.plot.setLabel("left", "Impacto")
        self.plot.setLabel("bottom", "Tempo")
        self.plot.getAxis("left").setTextPen("#94a3b8")
        self.plot.getAxis("bottom").setTextPen("#94a3b8")

        pen = pg.mkPen(width=3, color=QColor("#3b82f6"))
        x_data, y_data = self._generate_curve()
        self.curve = self.plot.plot(x_data, y_data, pen=pen)

        layout.addWidget(self.plot)
        return card

    def _build_projects_card(self):
        card, layout = make_card(
            "Biblioteca setorial",
            "Projetos, estudos e documentos-modelo do laboratório."
        )

        self.project_list = QListWidget()
        layout.addWidget(self.project_list)
        return card

    def _build_actions_card(self):
        card, layout = make_card(
            "Ações rápidas",
            "Controles internos para simular o laboratório em operação."
        )

        btn1 = QPushButton("Gerar projeto")
        btn2 = QPushButton("Executar auditoria")
        btn3 = QPushButton("Atualizar APIs")
        btn4 = QPushButton("Exportar estrutura")
        btn5 = QPushButton("Alternar simetria")
        btn6 = QPushButton("Tela cheia / normal")

        btn1.clicked.connect(self._simulate_project_generation)
        btn2.clicked.connect(self._simulate_audit)
        btn3.clicked.connect(self._simulate_api_refresh)
        btn4.clicked.connect(self._simulate_export)
        btn5.clicked.connect(self._toggle_density)
        btn6.clicked.connect(self._toggle_fullscreen)

        layout.addWidget(btn1)
        layout.addWidget(btn2)
        layout.addWidget(btn3)
        layout.addWidget(btn4)
        layout.addWidget(btn5)
        layout.addWidget(btn6)
        layout.addStretch()
        return card

    def _build_logs_card(self):
        card, layout = make_card(
            "Logs do núcleo",
            "Registro técnico do comportamento interno do laboratório."
        )

        self.logs = QTextEdit()
        self.logs.setReadOnly(True)
        layout.addWidget(self.logs)
        return card

    def _build_status_card(self):
        card, layout = make_card(
            "Status institucional",
            "Painel de conformidade, adaptação e confiança operacional."
        )

        self.status_layout = layout

        self.status_text = QTextEdit()
        self.status_text.setReadOnly(True)
        self.status_text.setMaximumHeight(180)

        layout.addWidget(self.status_text)
        return card

    def _build_audit_card(self):
        card, layout = make_card(
            "Auditoria e conformidade",
            "Critérios simulados de robustez técnica do projeto."
        )

        self.audit_list = QListWidget()
        layout.addWidget(self.audit_list)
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

    # ------------------------------------------------------
    # Timers
    # ------------------------------------------------------
    def _configure_timers(self):
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self._update_clock)
        self.clock_timer.start(1000)

        self.sim_timer = QTimer(self)
        self.sim_timer.timeout.connect(self._heartbeat)
        self.sim_timer.start(2800)

    # ------------------------------------------------------
    # Dados iniciais
    # ------------------------------------------------------
    def _populate_initial_data(self):
        projetos = [
            "Saúde pública escolar — intervenção integrada",
            "Inclusão e suporte a alunos atípicos",
            "Saúde mental docente e clima organizacional",
            "Programa de formação de cuidadores",
            "Painel epidemiológico municipal escolar",
            "Diagnóstico institucional de aprendizagem",
            "Projeto técnico para secretaria de educação",
            "Relatório de impacto e viabilidade financeira",
        ]
        for item in projetos:
            self.project_list.addItem(QListWidgetItem(item))

        auditoria = [
            "Referencial teórico estruturado",
            "Modelagem quantitativa verificável",
            "Risco institucional mapeado",
            "Viabilidade técnica formalizada",
            "Viabilidade financeira registrada",
            "Estrutura de expansão prevista",
            "Adaptação por público-alvo ativada",
        ]
        for item in auditoria:
            self.audit_list.addItem(QListWidgetItem(item))

        self._log("Núcleo visual inicializado.")
        self._log("Bibliotecas de interface carregadas.")
        self._log("Grade fullscreen distribuída em quadrantes.")
        self._pipeline("Pipeline preparado para produção setorial.")
        self._status("Sistema apto para gerar projetos, relatórios e estruturas acadêmicas com adaptação técnica por demanda.")

    # ------------------------------------------------------
    # Funções internas
    # ------------------------------------------------------
    def _generate_curve(self):
        x = list(range(1, 13))
        y = [8, 12, 18, 27, 39, 54, 67, 76, 83, 89, 93, 96]
        return x, y

    def _now_text(self):
        return datetime.now().strftime("DATA/HORA: %d/%m/%Y %H:%M:%S")

    def _update_clock(self):
        self.lbl_datetime.setText(self._now_text())

    def _heartbeat(self):
        self.integrity_score = min(99, max(91, self.integrity_score + randint(-1, 1)))
        self.metric_integrity.setText(f"{self.integrity_score}%")

        if randint(0, 1):
            self._log("Monitoramento contínuo do núcleo executado.")
        else:
            self._pipeline("Leitura contextual do pedido institucional atualizada.")

    def _log(self, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.logs.append(f"[{timestamp}] {message}")

    def _pipeline(self, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.pipeline_log.append(f"[{timestamp}] {message}")

    def _status(self, message: str):
        self.status_text.append(f"• {message}")

    # ------------------------------------------------------
    # Ações simuladas
    # ------------------------------------------------------
    def _simulate_project_generation(self):
        self.project_count += 1
        self.metric_projects.setText(str(self.project_count))
        self.pipeline_progress = min(100, self.pipeline_progress + randint(6, 14))
        self.progress.setValue(self.pipeline_progress)

        nome = f"Projeto institucional #{self.project_count}"
        self.project_list.insertItem(0, QListWidgetItem(nome))

        self._log("Solicitação recebida para novo projeto setorial.")
        self._pipeline("Classificação de nível do projeto concluída.")
        self._pipeline("Estrutura acadêmica definida automaticamente.")
        self._pipeline("Biblioteca científica setorial consultada.")
        self._pipeline("Redação técnica e modelagem em execução.")
        self._status("Novo projeto incorporado à biblioteca do laboratório.")

    def _simulate_audit(self):
        pontos = [
            "Consistência matemática aprovada.",
            "Coerência metodológica validada.",
            "Distribuição estrutural das seções confirmada.",
            "Nível de credibilidade institucional elevado.",
            "Conformidade documental mantida.",
        ]
        self._log("Rotina de auditoria acionada.")
        self._status(pontos[randint(0, len(pontos) - 1)])

    def _simulate_api_refresh(self):
        self.api_count = max(1, self.api_count + randint(-1, 2))
        self.metric_apis.setText(str(self.api_count))
        self._log("Verificação de APIs externas executada.")
        self._pipeline("Módulo detectou dependências e atualizou conexões disponíveis.")

    def _simulate_export(self):
        self._log("Estrutura documental exportada para motor externo.")
        self._pipeline("Rotina de exportação para DOCX/PDF preparada.")
        self._status("Motor pronto para integração com gerador de projetos do núcleo.")

    def _toggle_density(self):
        current = self.centralWidget().layout().contentsMargins()
        if current.left() == 12:
            self.centralWidget().layout().setContentsMargins(22, 22, 22, 22)
            self.centralWidget().layout().setSpacing(18)
            self._log("Modo visual ampliado ativado.")
        else:
            self.centralWidget().layout().setContentsMargins(12, 12, 12, 12)
            self.centralWidget().layout().setSpacing(12)
            self._log("Modo visual compacto ativado.")

    def _toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
            self._log("Janela restaurada para modo normal.")
        else:
            self.showFullScreen()
            self._log("Janela expandida para tela cheia.")

    # ------------------------------------------------------
    # Eventos
    # ------------------------------------------------------
    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            if self.isFullScreen():
                self.showNormal()
                self._log("ESC detectado: saindo do fullscreen.")
            else:
                self.close()
        elif event.key() == Qt.Key_F11:
            self._toggle_fullscreen()
        else:
            super().keyPressEvent(event)


# ==========================================================
# BOOT
# ==========================================================

def main():
    try:
        app = QApplication(sys.argv)
        app.setStyleSheet(APP_STYLE)

        window = FullscreenLabWindow()
        window.showFullScreen()

        sys.exit(app.exec())
    except Exception as exc:
        print("ERRO AO INICIAR A INTERFACE:")
        print(exc)
        print(traceback.format_exc())


if __name__ == "__main__":
    main()