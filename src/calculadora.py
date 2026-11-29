"""
Módulo de lógica de negocio: operaciones aritméticas básicas.

Se mantiene separado de la capa web (app.py) para que pueda probarse
de forma unitaria sin levantar el servidor.
"""


def sumar(a: float, b: float) -> float:
    """Devuelve la suma de a y b."""
    return a + b


def restar(a: float, b: float) -> float:
    """Devuelve la diferencia a - b."""
    return a - b


def multiplicar(a: float, b: float) -> float:
    """Devuelve el producto de a y b."""
    return a * b


def dividir(a: float, b: float) -> float:
    """
    Devuelve el cociente a / b.

    Lanza ValueError si b es cero, en lugar de dejar que se propague
    un ZeroDivisionError, para dar un mensaje claro al cliente.
    """
    if b == 0:
        raise ValueError("No se puede dividir para cero")
    return a / b


# Tabla de despacho: nombre de la operación -> función que la implementa.
OPERACIONES = {
    "sumar": sumar,
    "restar": restar,
    "multiplicar": multiplicar,
    "dividir": dividir,
}
