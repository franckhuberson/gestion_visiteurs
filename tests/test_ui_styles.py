import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

from src.gui.widgets.client_form import ClientForm
from src.gui.widgets.demande_form import DemandeForm
from src.gui.pages.settings_page import SettingsPage


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance() or QApplication([])
    return app


def test_client_form_save_button_has_primary_style(qapp):
    form = ClientForm()
    assert "background-color: #2563EB" in form.btn_save.styleSheet()
    assert "color: white" in form.btn_save.styleSheet()


def test_client_form_inputs_use_modern_focus_style(qapp):
    form = ClientForm()
    sheet = form.input_nom.styleSheet()
    assert "QLineEdit:focus" in sheet or "QWidget:focus" in sheet
    assert "border: 2px solid #2563EB" in sheet


def test_demande_form_buttons_have_consistent_styles(qapp):
    form = DemandeForm()
    assert "background-color: #2563EB" in form.btn_save.styleSheet()
    assert "background-color: #F1F5F9" in form.btn_cancel.styleSheet()


def test_settings_page_buttons_use_shared_theme(qapp):
    page = SettingsPage()
    stylesheet = page.styleSheet()
    assert "QPushButton#saveBtn" in stylesheet
    assert "background-color: #2563EB" in stylesheet
    assert "background-color: #F1F5F9" in stylesheet
