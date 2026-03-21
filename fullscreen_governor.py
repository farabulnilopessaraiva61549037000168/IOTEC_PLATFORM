# ==========================================================
# FULLSCREEN GOVERNOR
# Controle global de tela cheia para PySide6
# Atua sobre janelas atuais e futuras do núcleo
# ==========================================================

from __future__ import annotations

import weakref
from typing import Optional

from PySide6.QtCore import QObject, QEvent, Qt
from PySide6.QtWidgets import QApplication, QWidget


class FullscreenGovernor(QObject):
    """
    Governador global de fullscreen para o núcleo.

    Recursos:
    - registra janelas automaticamente
    - intercepta showFullScreen()
    - ESC sai do fullscreen da janela atual
    - F11 alterna fullscreen da janela atual
    - Ctrl+Shift+F sai do fullscreen de todas as janelas
    """

    _instance: Optional["FullscreenGovernor"] = None

    def __init__(self, app: QApplication) -> None:
        super().__init__()
        self.app = app
        self._tracked_windows: "weakref.WeakSet[QWidget]" = weakref.WeakSet()
        self._fullscreen_windows: "weakref.WeakSet[QWidget]" = weakref.WeakSet()
        self._patched = False
        self._original_show_fullscreen = None

    # ------------------------------------------------------
    # Singleton
    # ------------------------------------------------------
    @classmethod
    def install(cls, app: QApplication) -> "FullscreenGovernor":
        if cls._instance is None:
            cls._instance = cls(app)
            cls._instance._bootstrap()
        return cls._instance

    @classmethod
    def instance(cls) -> Optional["FullscreenGovernor"]:
        return cls._instance

    # ------------------------------------------------------
    # Inicialização
    # ------------------------------------------------------
    def _bootstrap(self) -> None:
        self.app.installEventFilter(self)
        self._register_existing_windows()
        self._patch_show_fullscreen()

    def _register_existing_windows(self) -> None:
        for widget in QApplication.topLevelWidgets():
            self.register_window(widget)

    def _patch_show_fullscreen(self) -> None:
        if self._patched:
            return

        self._original_show_fullscreen = QWidget.showFullScreen
        governor = self

        def patched_show_fullscreen(widget: QWidget):
            governor.register_window(widget)
            governor._fullscreen_windows.add(widget)
            return governor._original_show_fullscreen(widget)

        QWidget.showFullScreen = patched_show_fullscreen
        self._patched = True

    # ------------------------------------------------------
    # Registro
    # ------------------------------------------------------
    def register_window(self, widget: QWidget) -> None:
        if widget is None:
            return
        self._tracked_windows.add(widget)

    def unregister_window(self, widget: QWidget) -> None:
        if widget in self._tracked_windows:
            self._tracked_windows.discard(widget)
        if widget in self._fullscreen_windows:
            self._fullscreen_windows.discard(widget)

    # ------------------------------------------------------
    # Operações
    # ------------------------------------------------------
    def toggle_window_fullscreen(self, widget: QWidget) -> None:
        if widget is None:
            return

        self.register_window(widget)

        if widget.isFullScreen():
            widget.showNormal()
            self._fullscreen_windows.discard(widget)
        else:
            widget.showFullScreen()
            self._fullscreen_windows.add(widget)

    def exit_window_fullscreen(self, widget: QWidget) -> None:
        if widget is None:
            return
        self.register_window(widget)
        if widget.isFullScreen():
            widget.showNormal()
        self._fullscreen_windows.discard(widget)

    def exit_all_fullscreen(self) -> int:
        count = 0

        # Junta rastreadas + top-level atuais
        current_widgets = set(self._tracked_windows)
        current_widgets.update(QApplication.topLevelWidgets())

        for widget in current_widgets:
            try:
                if widget is not None and widget.isFullScreen():
                    widget.showNormal()
                    count += 1
            except RuntimeError:
                # Widget já destruído
                pass

        self._fullscreen_windows.clear()
        return count

    def enter_all_fullscreen(self) -> int:
        count = 0
        current_widgets = set(self._tracked_windows)
        current_widgets.update(QApplication.topLevelWidgets())

        for widget in current_widgets:
            try:
                if widget is not None and widget.isVisible() and not widget.isFullScreen():
                    widget.showFullScreen()
                    self._fullscreen_windows.add(widget)
                    count += 1
            except RuntimeError:
                pass

        return count

    # ------------------------------------------------------
    # Event Filter global
    # ------------------------------------------------------
    def eventFilter(self, obj, event):
        # Registra janelas top-level conforme aparecem
        if isinstance(obj, QWidget):
            if obj.isWindow():
                self.register_window(obj)

        if event.type() == QEvent.KeyPress:
            key = event.key()
            mods = event.modifiers()

            # Ctrl+Shift+F -> sair fullscreen de todas
            if key == Qt.Key_F and mods == (Qt.ControlModifier | Qt.ShiftModifier):
                self.exit_all_fullscreen()
                return True

            # ESC -> sair fullscreen da janela atual
            if key == Qt.Key_Escape and isinstance(obj, QWidget):
                window = obj.window()
                if window and window.isFullScreen():
                    self.exit_window_fullscreen(window)
                    return True

            # F11 -> alternar fullscreen da janela atual
            if key == Qt.Key_F11 and isinstance(obj, QWidget):
                window = obj.window()
                if window:
                    self.toggle_window_fullscreen(window)
                    return True

        # Limpa registro ao fechar
        if event.type() == QEvent.Close and isinstance(obj, QWidget):
            self.unregister_window(obj)

        return super().eventFilter(obj, event)


# ==========================================================
# Funções utilitárias
# ==========================================================

def install_fullscreen_governor(app: QApplication) -> FullscreenGovernor:
    return FullscreenGovernor.install(app)


def register_window(widget: QWidget) -> None:
    gov = FullscreenGovernor.instance()
    if gov is not None:
        gov.register_window(widget)


def exit_all_fullscreen() -> int:
    gov = FullscreenGovernor.instance()
    if gov is None:
        return 0
    return gov.exit_all_fullscreen()


def toggle_window_fullscreen(widget: QWidget) -> None:
    gov = FullscreenGovernor.instance()
    if gov is not None:
        gov.toggle_window_fullscreen(widget)


def exit_window_fullscreen(widget: QWidget) -> None:
    gov = FullscreenGovernor.instance()
    if gov is not None:
        gov.exit_window_fullscreen(widget)