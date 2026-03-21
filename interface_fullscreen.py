import sys
import subprocess
import importlib


def ensure(pkg):

    try:
        importlib.import_module(pkg)
    except:
        subprocess.check_call([sys.executable,"-m","pip","install",pkg])

ensure("PySide6")

from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from intracamaraty_engine import IntracamaratyEngine
from reports import generate_report


class Window(QMainWindow):

    def __init__(self):

        super().__init__()

        self.engine = IntracamaratyEngine()

        self.setWindowTitle("INTRACAMARATY ENGINE")

        self.showFullScreen()

        layout = QVBoxLayout()

        title = QLabel("Centro de Relações Internacionais")
        title.setStyleSheet("font-size:28px")

        layout.addWidget(title)

        self.country_list = QListWidget()

        for c in self.engine.country_profiles():

            self.country_list.addItem(
                f'{c["name"]} - {c["region"]}'
            )

        layout.addWidget(self.country_list)

        self.relations = QTextEdit()

        for r in self.engine.bilateral_matrix():

            self.relations.append(r)

        layout.addWidget(self.relations)

        btn = QPushButton("Gerar Relatório")

        btn.clicked.connect(self.report)

        layout.addWidget(btn)

        w = QWidget()
        w.setLayout(layout)

        self.setCentralWidget(w)

    def report(self):

        file = generate_report(self.engine)

        QMessageBox.information(self,"Relatório",f"Gerado: {file}")


app = QApplication(sys.argv)

win = Window()

win.show()

sys.exit(app.exec())