"""
services/sesion_usuario.py
---------------------------
SesionUsuario — Patrón Singleton

Aparece en el diagrama de secuencia Login (image2):
  - getInstancia()       → retorna la única instancia
  - IniciarSesion(usuario) → guarda el usuario activo en sesión

En Flask usamos la sesión HTTP (flask.session) para persistir
el usuario entre requests. SesionUsuario actúa como wrapper
de esa sesión manteniendo la nomenclatura del diagrama.
"""

from flask import session as flask_session


class SesionUsuario:
    """
    Singleton que gestiona la sesión del usuario activo.
    Implementado sobre la sesión de Flask (cookie firmada).
    """

    _instancia = None

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
        return cls._instancia

    @staticmethod
    def getInstancia() -> "SesionUsuario":
        """Retorna la única instancia (diagrama login, paso getInstancia)."""
        return SesionUsuario()

    def IniciarSesion(self, usuario) -> None:
        """
        Guarda el usuario en la sesión Flask.
        Diagrama login, paso IniciarSesion(usuario).
        """
        flask_session["usuario_id"] = usuario.id
        flask_session["usuario_nombre"] = usuario.nombre
        flask_session["usuario_email"] = usuario.email

    def cerrarSesion(self) -> None:
        """Limpia la sesión activa."""
        flask_session.clear()

    def getUsuarioActivo(self) -> dict | None:
        """
        Retorna los datos básicos del usuario activo, o None si no hay sesión.
        Usado en múltiples diagramas: obtenerUsuarioActivo()
        """
        uid = flask_session.get("usuario_id")
        if not uid:
            return None
        return {
            "id": uid,
            "nombre": flask_session.get("usuario_nombre"),
            "email": flask_session.get("usuario_email"),
        }

    def estaAutenticado(self) -> bool:
        return "usuario_id" in flask_session
