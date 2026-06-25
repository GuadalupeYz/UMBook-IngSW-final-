import database.conexion as _cx
"""
repositories/solicitud_amistad_repository.py
---------------------------------------------
SolicitudAmistadRepository — Patrón Repository

Métodos del diagrama de secuencia CU01 (image11):
  3: create(Solicitud)   → crear la solicitud en la BD
  4: acepta()            → retornar la instancia creada
  5: createNotificacion  → responsabilidad de NotificacionesFactory
"""

from database.conexion import get_conexion
from models.solicitud_amistad import SolicitudAmistad


class SolicitudAmistadRepository:
    """Acceso a datos para SolicitudAmistad y Amistad."""

    def create(self, solicitud: SolicitudAmistad) -> SolicitudAmistad:
        """
        Persiste una nueva solicitud de amistad.
        Diagrama CU01, paso 3: create(Solicitud)
        """
        conn = get_conexion()
        cursor = conn.execute(
            """INSERT INTO solicitud_amistad (remitente_id, destinatario_id, estado)
               VALUES (?, ?, 'pendiente')""",
            (solicitud.remitente_id, solicitud.destinatario_id),
        )
        conn.commit()
        solicitud.id = cursor.lastrowid
        _cx._close(conn)
        return solicitud   # paso 4: acepta() → retorna la instancia

    def buscarPendientesPara(self, usuario_id: int) -> list[SolicitudAmistad]:
        """Retorna todas las solicitudes pendientes dirigidas a un usuario."""
        conn = get_conexion()
        rows = conn.execute(
            """SELECT * FROM solicitud_amistad
               WHERE destinatario_id = ? AND estado = 'pendiente'""",
            (usuario_id,),
        ).fetchall()
        _cx._close(conn)
        return [SolicitudAmistad.from_row(r) for r in rows]

    def existeSolicitud(self, remitente_id: int, destinatario_id: int) -> bool:
        """Verifica si ya existe una solicitud pendiente entre dos usuarios."""
        conn = get_conexion()
        row = conn.execute(
            """SELECT id FROM solicitud_amistad
               WHERE remitente_id = ? AND destinatario_id = ? AND estado = 'pendiente'""",
            (remitente_id, destinatario_id),
        ).fetchone()
        _cx._close(conn)
        return row is not None

    def actualizarEstado(self, solicitud_id: int, nuevo_estado: str):
        """Actualiza el estado de una solicitud (aceptada / rechazada)."""
        conn = get_conexion()
        conn.execute(
            "UPDATE solicitud_amistad SET estado = ? WHERE id = ?",
            (nuevo_estado, solicitud_id),
        )
        conn.commit()
        _cx._close(conn)

    def guardarAmistad(self, usuario1_id: int, usuario2_id: int):
        """Crea el registro de Amistad entre dos usuarios."""
        conn = get_conexion()
        conn.execute(
            "INSERT INTO amistad (usuario1_id, usuario2_id) VALUES (?, ?)",
            (usuario1_id, usuario2_id),
        )
        conn.commit()
        _cx._close(conn)
