import database.conexion as _cx
"""
repositories/grupo_amigos_repository.py
----------------------------------------
GrupoAmigosRepository — Patrón Repository

Métodos del diagrama de secuencia CU02 (image12):
  5: getAmigos()        → lista de amigos del usuario activo
  7: filtrarPorFecha()  → amigos cuyo cumpleaños cae en los próximos n días
"""

from database.conexion import get_conexion
from models.usuario import Usuario
from datetime import date, timedelta


class GrupoAmigosRepository:
    """Acceso a datos para la relación de Amistad."""

    def getAmigos(self, usuario_id: int) -> list[Usuario]:
        """
        Retorna la lista de amigos de un usuario.
        Diagrama CU02, paso 5: getAmigos()
        """
        conn = get_conexion()
        rows = conn.execute(
            """SELECT u.* FROM usuario u
               INNER JOIN amistad a ON (a.usuario1_id = u.id OR a.usuario2_id = u.id)
               WHERE (a.usuario1_id = ? OR a.usuario2_id = ?)
               AND u.id != ?""",
            (usuario_id, usuario_id, usuario_id),
        ).fetchall()
        _cx._close(conn)
        return [Usuario.from_row(r) for r in rows]

    def filtrarPorFecha(self, amigos: list[Usuario], n_dias: int) -> list[Usuario]:
        """
        Filtra la lista de amigos cuyo cumpleaños cae en los próximos n_dias.
        Diagrama CU02, paso 7: filtrarPorFecha()
        """
        hoy = date.today()
        limite = hoy + timedelta(days=n_dias)
        cumpleaneros = []
        for amigo in amigos:
            if not amigo.fecha_nac:
                continue
            try:
                # Comparar mes-día ignorando el año
                nac = date.fromisoformat(amigo.fecha_nac)
                cumple_este_año = nac.replace(year=hoy.year)
                if cumple_este_año < hoy:
                    cumple_este_año = nac.replace(year=hoy.year + 1)
                if hoy <= cumple_este_año <= limite:
                    cumpleaneros.append(amigo)
            except ValueError:
                continue
        return cumpleaneros


# ─────────────────────────────────────────────────────────────────────────────

"""
repositories/foto_repository.py
---------------------------------
FotoRepository — Patrón Repository

Métodos del diagrama CU03 (image10):
  5: getFoto()   → obtener datos de la foto para saber el propietario
"""

from models.foto_comentario import Foto, Comentario


class FotoRepository:
    """Acceso a datos para la entidad Foto."""

    def getFoto(self, foto_id: int) -> Foto | None:
        """
        Retorna los datos de una foto por su id.
        Diagrama CU03, paso 5: getFoto()
        """
        conn = get_conexion()
        row = conn.execute(
            "SELECT * FROM foto WHERE id = ?", (foto_id,)
        ).fetchone()
        _cx._close(conn)
        return Foto.from_row(row) if row else None


class ComentarioRepository:
    """Acceso a datos para la entidad Comentario."""

    def createComentario(self, comentario: Comentario) -> Comentario:
        """
        Persiste un nuevo comentario.
        Diagrama CU03, paso 3: createComentario()
        """
        conn = get_conexion()
        cursor = conn.execute(
            """INSERT INTO comentario (texto, autor_id, foto_id)
               VALUES (?, ?, ?)""",
            (comentario.texto, comentario.autor_id, comentario.foto_id),
        )
        conn.commit()
        comentario.id = cursor.lastrowid
        _cx._close(conn)
        return comentario


class NotiRepository:
    """
    Acceso a datos para la entidad Notificacion.
    Usado desde ComentariosService (CU03) vía NotiService.
    """

    def guardar(self, notificacion) -> None:
        """
        Persiste una notificación en la BD.
        Diagrama CU03, paso guardar(notificacion)
        """
        conn = get_conexion()
        conn.execute(
            """INSERT INTO notificacion
               (destinatario_id, contenido, leida, tipo)
               VALUES (?, ?, 0, ?)""",
            (notificacion.destinatario_id, notificacion.contenido, notificacion.tipo),
        )
        conn.commit()
        _cx._close(conn)

    def obtenerPorUsuario(self, usuario_id: int) -> list:
        """Retorna todas las notificaciones de un usuario, ordenadas por fecha desc."""
        from models.notificacion import Notificacion
        conn = get_conexion()
        rows = conn.execute(
            """SELECT * FROM notificacion
               WHERE destinatario_id = ?
               ORDER BY fecha_creacion DESC""",
            (usuario_id,),
        ).fetchall()
        _cx._close(conn)
        return [Notificacion.from_row(r) for r in rows]

    def marcarComoLeida(self, notificacion_id: int) -> None:
        """Marca una notificación como leída."""
        conn = get_conexion()
        conn.execute(
            "UPDATE notificacion SET leida = 1 WHERE id = ?", (notificacion_id,)
        )
        conn.commit()
        _cx._close(conn)
