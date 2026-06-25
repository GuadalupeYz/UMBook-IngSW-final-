"""
app.py
------
Punto de entrada de la aplicación Flask – UMBook.

Registra todos los Blueprints (controllers) y configura Flask.
"""

from flask import Flask
from controllers.auth_controllers import registro_bp, login_bp
from controllers.cu_controllers import (
    solicitud_bp,
    home_bp,
    comentarios_bp,
    notif_bp,
)

def create_app() -> Flask:
    app = Flask(__name__)

    # Clave secreta para firmar las cookies de sesión
    app.secret_key = "umbook_clave_secreta_2026"

    # ── Registrar Blueprints ──────────────────────────────────────────────────
    # Cada Blueprint corresponde a un Controller del diagrama de paquetes
    app.register_blueprint(registro_bp, url_prefix="/api")   # RegistroController
    app.register_blueprint(login_bp,    url_prefix="/api")   # LoginController
    app.register_blueprint(solicitud_bp,url_prefix="/api")   # SolicitudAmistadService (CU01)
    app.register_blueprint(home_bp,     url_prefix="/api")   # CumpleañosService (CU02)
    app.register_blueprint(comentarios_bp, url_prefix="/api")# ComentariosService (CU03)
    app.register_blueprint(notif_bp,    url_prefix="/api")   # Notificaciones

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
