"""
controllers/registro_controller.py
------------------------------------
RegistroController

Diagrama de secuencia Registro (image3):
  PantallaRegistro → RegistroController.enviarDatos(email, contraseña)
    → UsuarioService.registrarUsuario(datosFormulario)
    ← OK() / mostrarMensajeError()
"""

from flask import Blueprint, request, jsonify, session
from services.usuario_service import UsuarioService

registro_bp = Blueprint("registro", __name__)
_service = UsuarioService.getInstance()


@registro_bp.route("/registro", methods=["POST"])
def enviarDatos():
    """
    Recibe los datos del formulario de registro.
    Nombre del método tomado del diagrama de secuencia: enviarDatos(email, contraseña)
    """
    datos = request.get_json()
    if not datos:
        return jsonify({"ok": False, "error": "No se recibieron datos."}), 400

    resultado = _service.registrarUsuario(datos)

    if resultado["ok"]:
        return jsonify(resultado), 201          # mostrarExito → 201 Created
    else:
        return jsonify(resultado), 400          # mostrarMensajeError → 400


# ─────────────────────────────────────────────────────────────────────────────

"""
controllers/login_controller.py
---------------------------------
LoginController

Diagrama de secuencia Login (image2):
  PantallaInicioSesion → LoginController.EnviarCredenciales(email, contraseña)
    → AutenticacionService.autenticar(email, contraseña)
    ← OK() / mostrarMensajeError()
"""

from flask import Blueprint, request, jsonify
from services.autenticacion_service import AutenticacionService

login_bp = Blueprint("login", __name__)
_auth_service = AutenticacionService.getInstance()


@login_bp.route("/login", methods=["POST"])
def EnviarCredenciales():
    """
    Nombre del método tomado del diagrama: EnviarCredenciales(email, contraseña)
    """
    datos = request.get_json()
    if not datos:
        return jsonify({"ok": False, "error": "No se recibieron datos."}), 400

    email = datos.get("email", "")
    contrasena = datos.get("contrasena", "")

    resultado = _auth_service.autenticar(email, contrasena)

    if resultado["ok"]:
        return jsonify(resultado), 200
    else:
        return jsonify(resultado), 401


@login_bp.route("/logout", methods=["POST"])
def cerrarSesion():
    from services.sesion_usuario import SesionUsuario
    SesionUsuario.getInstancia().cerrarSesion()
    return jsonify({"ok": True, "mensaje": "Sesión cerrada."}), 200


@login_bp.route("/sesion", methods=["GET"])
def getSesionActual():
    """Retorna el usuario activo. Útil para el frontend."""
    from services.sesion_usuario import SesionUsuario
    usuario = SesionUsuario.getInstancia().getUsuarioActivo()
    if usuario:
        return jsonify({"ok": True, "usuario": usuario}), 200
    return jsonify({"ok": False, "error": "No hay sesión activa."}), 401
