"""
services/solicitud_amistad_service.py
---------------------------------------
SolicitudAmistadService — Patrón Singleton

Diagrama de secuencia CU01 – ENVIAR NOTIFICACIÓN DE AMISTAD (image11):
  PantallaSolicitudAmistad
    → 1: enviarSolicitud()
    → 2: registrarSolicitud()          [SolicitudAmistadService]
    → 3: create(Solicitud)             [SolicitudAmistadRepository]
    ← 4: acepta()
    → 5: createNotificacion()          [NotificacionesFactory]
    → 6: enviar()                      [NotificacionesFactory]
    ← 7: notificacionEnviada
    ← 8: confirmarEnvio()
    ← 9: mostrarExito()
"""

from models.solicitud_amistad import SolicitudAmistad
from repositories.solicitud_amistad_repository import SolicitudAmistadRepository
from repositories.otros_repositories import NotiRepository
from repositories.usuario_repository import UsuarioRepository
from services.notificaciones_factory import NotificacionesFactory


class SolicitudAmistadService:
    """
    Lógica de negocio para enviar solicitudes de amistad y generar notificaciones.
    Singleton.
    """

    _instancia = None

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._repo = SolicitudAmistadRepository()
            cls._instancia._noti_repo = NotiRepository()
            cls._instancia._usuario_repo = UsuarioRepository()
        return cls._instancia

    @staticmethod
    def getInstance() -> "SolicitudAmistadService":
        return SolicitudAmistadService()

    def registrarSolicitud(self, remitente_id: int, destinatario_id: int) -> dict:
        """
        Flujo completo CU01:
          - Paso 3: create(Solicitud)   → SolicitudAmistadRepository
          - Paso 4: acepta()            → retorna la instancia
          - Paso 5: createNotificacion()→ NotificacionesFactory
          - Paso 6: enviar()            → NotificacionesFactory
          - Paso 7: notificacionEnviada → retorno al controller
        """
        # Validar que no sea la misma persona
        if remitente_id == destinatario_id:
            return {"ok": False, "error": "No podés enviarte una solicitud a vos mismo."}

        # Verificar que no exista ya
        if self._repo.existeSolicitud(remitente_id, destinatario_id):
            return {"ok": False, "error": "Ya existe una solicitud pendiente."}

        # Obtener nombre del remitente para el contenido de la notificación
        remitente = self._usuario_repo.buscarPorId(remitente_id)
        if not remitente:
            return {"ok": False, "error": "Usuario remitente no encontrado."}

        # Paso 3 — create(Solicitud)
        solicitud = SolicitudAmistad(
            remitente_id=remitente_id,
            destinatario_id=destinatario_id,
        )
        # Paso 4 — acepta() → repositorio persiste y retorna con id
        solicitud = self._repo.create(solicitud)

        # Paso 5 — createNotificacion()
        notificacion = NotificacionesFactory.create(
            tipo="amistad",
            destinatario_id=destinatario_id,
            remitente_nombre=f"{remitente.nombre} {remitente.apellido}",
        )

        # Paso 6 — enviar()
        NotificacionesFactory.enviar(notificacion, self._noti_repo)

        # Paso 7-8 — notificacionEnviada → confirmarEnvio
        return {
            "ok": True,
            "mensaje": "Solicitud enviada correctamente.",
            "solicitud": solicitud.to_dict(),
        }
