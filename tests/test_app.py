"""Pruebas unitarias de la API REST (src/app.py) usando el cliente de pruebas de Flask."""
import pytest

from src.app import app


@pytest.fixture
def cliente():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_health(cliente):
    resp = cliente.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["estado"] == "ok"


def test_inicio_lista_operaciones(cliente):
    datos = cliente.get("/").get_json()
    assert "sumar" in datos["operaciones"]


def test_operacion_valida(cliente):
    resp = cliente.get("/api/sumar?a=2&b=3")
    assert resp.status_code == 200
    assert resp.get_json()["resultado"] == 5


def test_operacion_no_soportada(cliente):
    assert cliente.get("/api/potencia?a=2&b=3").status_code == 404


def test_parametros_invalidos(cliente):
    assert cliente.get("/api/sumar?a=x&b=3").status_code == 400


def test_division_para_cero(cliente):
    resp = cliente.get("/api/dividir?a=1&b=0")
    assert resp.status_code == 400
    assert "cero" in resp.get_json()["error"]
