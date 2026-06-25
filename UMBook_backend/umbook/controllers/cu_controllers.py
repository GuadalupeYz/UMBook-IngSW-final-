"""
controllers/solicitud_amistad_controller.py   (CU01)
controllers/cumpleanos_controller.py           (CU02)
controllers/comentarios_controller.py          (CU03)

Cada controller corresponde exactamente a la PantallaXxx del diagrama.
Reciben la request HTTP y delegan en el Service correspondiente.
"""

from flask import Blueprint, request, jsonify
from services.sesion_usuario import SesionUsuario
from services.solicitud_amistad_service import SolicitudAmistadService
from services.cumpleanos_service import CumpleañosService
from services.comentarios_service import ComentariosService
from repositories.otros_repositories import NotiRepository


# ═══════════════════════════════════════════════════════════════
# CU01 — PantallaSolicitudAmistad → SolicitudAmistadService
# Diagrama secuencia image11
# ═══════════════════════════════════════════════════════════════

solicitud_bp = Blueprint("solicitud", __name__)
_solicitud_svc = SolicitudAmistadService.getInstance()


def _usuario_activo_o_error():
    """Helper: retorna el usuario activo o un error 401."""
    sesion = SesionUsuario.getInstancia()
    usuario = sesion.getUsuarioActivo()
    if not usuario:
        return None, (jsonify({"ok": False, "error": "Sesión no iniciada."}), 401)
    return usuario, None


@solicitud_bp.route("/solicitudes/enviar", methods=["POST"])
def enviarSolicitud():
    """
    CU01 – paso 1: enviarSolicitud()
    Body JSON: { "destinatario_id": int }
    """
    usuario, err = _usuario_activo_o_error()
    if err:
        return err

    datos = request.get_json() or {}
    destinatario_id = datos.get("destinatario_id")
    if not destinatario_id:
        return jsonify({"ok": False, "error": "Falta destinatario_id."}), 400

    # paso 2: registrarSolicitud() → servicio
    resultado = _solicitud_svc.registrarSolicitud(
        remitente_id=usuario["id"],
        destinatario_id=int(destinatario_id),
    )

    code = 201 if resultado["ok"] else 400
    return jsonify(resultado), code


@solicitud_bp.route("/solicitudes/pendientes", methods=["GET"])
def obtenerPendientes():
    """Retorna solicitudes pendientes para el usuario activo."""
    usuario, err = _usuario_activo_o_error()
    if err:
        return err

    from repositories.solicitud_amistad_repository import SolicitudAmistadRepository
    repo = SolicitudAmistadRepository()
    solicitudes = repo.buscarPendientesPara(usuario["id"])
    return jsonify({"ok": True, "solicitudes": [s.to_dict() for s in solicitudes]}), 200


# ═══════════════════════════════════════════════════════════════
# CU02 — PantallaHOME → CumpleañosService
# Diagrama secuencia image12
# ═══════════════════════════════════════════════════════════════

home_bp = Blueprint("home", __name__)
_cumple_svc = CumpleañosService.getInstance()


@home_bp.route("/home", methods=["GET"])
def abrirPaginaHome():
    """
    CU02 – paso 1: abrirPaginaHome()
    Llama verificarCumpleaños() y retorna los cumpleañeros próximos.
    """
    usuario, err = _usuario_activo_o_error()
    if err:
        return err

    # paso 2: verificarCumpleaños()
    resultado = _cumple_svc.verificarCumpleaños(usuario["id"])
    return jsonify(resultado), 200


# ═══════════════════════════════════════════════════════════════
# CU03 — PantallaComentarios → ComentariosService
# Diagrama secuencia image10
# ═══════════════════════════════════════════════════════════════

comentarios_bp = Blueprint("comentarios", __name__)
_comentarios_svc = ComentariosService.getInstance()


@comentarios_bp.route("/comentarios", methods=["POST"])
def publicarComentario():
    """
    CU03 – paso 1: publicarComentario()
    Body JSON: { "foto_id": int, "texto": str }
    """
    usuario, err = _usuario_activo_o_error()
    if err:
        return err

    datos = request.get_json() or {}
    foto_id = datos.get("foto_id")
    texto = datos.get("texto", "")

    if not foto_id:
        return jsonify({"ok": False, "error": "Falta foto_id."}), 400

    # paso 2: registrarComentario()
    resultado = _comentarios_svc.registrarComentario(
        autor_id=usuario["id"],
        foto_id=int(foto_id),
        texto=texto,
    )
    code = 201 if resultado["ok"] else 400
    return jsonify(resultado), code


# ═══════════════════════════════════════════════════════════════
# Notificaciones — ver y marcar como leídas
# ═══════════════════════════════════════════════════════════════

notif_bp = Blueprint("notificaciones", __name__)
_noti_repo = NotiRepository()


@notif_bp.route("/notificaciones", methods=["GET"])
def obtenerNotificaciones():
    """Retorna todas las notificaciones del usuario activo."""
    usuario, err = _usuario_activo_o_error()
    if err:
        return err

    notifs = _noti_repo.obtenerPorUsuario(usuario["id"])
    return jsonify({"ok": True, "notificaciones": [n.to_dict() for n in notifs]}), 200


@notif_bp.route("/notificaciones/<int:nid>/leer", methods=["PATCH"])
def marcarLeida(nid: int):
    """Marca una notificación como leída."""
    usuario, err = _usuario_activo_o_error()
    if err:
        return err
    _noti_repo.marcarComoLeida(nid)
    return jsonify({"ok": True}), 200
