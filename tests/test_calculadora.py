"""Pruebas unitarias de la lógica de negocio (src/calculadora.py)."""
import pytest

from src.calculadora import dividir, multiplicar, restar, sumar


def test_sumar():
    assert sumar(2, 3) == 5


def test_restar():
    assert restar(10, 4) == 6


def test_multiplicar():
    assert multiplicar(3, 4) == 12


def test_dividir():
    assert dividir(10, 4) == 2.5


def test_dividir_para_cero_lanza_error():
    with pytest.raises(ValueError):
        dividir(1, 0)
