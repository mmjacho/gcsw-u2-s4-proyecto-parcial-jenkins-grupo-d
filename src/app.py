"""
Aplicación web (Flask) que expone la calculadora mediante una API REST.

Endpoints:
    GET /              -> información del servicio
    GET /health        -> verificación de estado (usada en la etapa Deploy)
    GET /api/<op>?a=&b= -> ejecuta la operación <op> (sumar, restar, multiplicar, dividir)
"""
import os

from flask import Flask, jsonify, request

from src.calculadora import OPERACIONES

app = Flask(__name__)

# Versión de la aplicación; Jenkins puede sobrescribirla con el número de build.
VERSION = os.getenv("APP_VERSION", "1.0.0")


@app.get("/")
def inicio():
    """Devuelve información general del servicio."""
    return jsonify(
        servicio="Calculadora CI/CD - Grupo D",
        version=VERSION,
        operaciones=sorted(OPERACIONES.keys()),
    )


@app.get("/health")
def health():
    """Endpoint de salud: responde 200 si la aplicación está en ejecución."""
    return jsonify(estado="ok", version=VERSION)


@app.get("/api/<operacion>")
def calcular(operacion: str):
    """Ejecuta la operación solicitada con los parámetros a y b de la URL."""
    funcion = OPERACIONES.get(operacion)
    if funcion is None:
        return jsonify(error=f"Operación no soportada: {operacion}"), 404

    try:
        a = float(request.args["a"])
        b = float(request.args["b"])
    except (KeyError, ValueError):
        return jsonify(error="Los parámetros 'a' y 'b' son obligatorios y numéricos"), 400

    try:
        resultado = funcion(a, b)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400

    return jsonify(operacion=operacion, a=a, b=b, resultado=resultado)


if __name__ == "__main__":
    # Escucha en 0.0.0.0 para que sea accesible desde fuera del contenedor Docker.
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
