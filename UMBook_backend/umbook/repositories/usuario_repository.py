"""
repositories/usuario_repository.py
------------------------------------
UsuarioRepository — Patrón Repository
Responsabilidad: acceso a datos de la tabla `usuario`.

Métodos presentes en los diagramas de secuencia:
  - Registro (image3):  existeMail(email), validarDominio(email), guardar(usuario)
  - Login    (image2):  BuscarPorMail(email), ObtenerEstado()
  - CU02     (image12): getConfigDias(), getAmigos()  ← via GrupoAmigosRepository
"""

import database.conexion as _cx
from database.conexion import get_conexion
from models.usuario import Usuario


class UsuarioRepository:
    """Acceso a datos para la entidad Usuario."""

    # ── Métodos del diagrama de secuencia: Registro ───────────────────────────

    def existeMail(self, email: str) -> bool:
        """Verifica si un email ya está registrado (diagrama registro, paso existeMail)."""
        conn = get_conexion()
        row = conn.execute(
            "SELECT id FROM usuario WHERE email = ?", (email,)
        ).fetchone()
        _cx._close(conn)
        return row is not None

    def validarDominio(self, email: str) -> bool:
        """
        Verifica que el email tenga un dominio válido.
        (diagrama registro, paso validarDominio)
        Actualmente acepta cualquier dominio con formato correcto.
        """
        return "@" in email and "." in email.split("@")[-1]

    def guardar(self, usuario: Usuario) -> Usuario:
        """Persiste un nuevo usuario y retorna la instancia con el id asignado."""
        conn = get_conexion()
        cursor = conn.execute(
            """INSERT INTO usuario
               (nombre, apellido, email, contrasena, nombre_usuario, fecha_nac,
                dias_cumple_config, estado)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                usuario.nombre,
                usuario.apellido,
                usuario.email,
                usuario.contrasena,
                usuario.nombre_usuario,
                usuario.fecha_nac,
                usuario.dias_cumple_config,
                usuario.estado,
            ),
        )
        conn.commit()
        usuario.id = cursor.lastrowid
        _cx._close(conn)
        return usuario

    # ── Métodos del diagrama de secuencia: Login ──────────────────────────────

    def BuscarPorMail(self, email: str) -> Usuario | None:
        """Busca un usuario por email (diagrama login, paso BuscarPorMail)."""
        conn = get_conexion()
        row = conn.execute(
            "SELECT * FROM usuario WHERE email = ?", (email,)
        ).fetchone()
        _cx._close(conn)
        return Usuario.from_row(row) if row else None

    def ObtenerEstado(self, usuario_id: int) -> str:
        """Retorna el estado del usuario (diagrama login, paso ObtenerEstado)."""
        conn = get_conexion()
        row = conn.execute(
            "SELECT estado FROM usuario WHERE id = ?", (usuario_id,)
        ).fetchone()
        _cx._close(conn)
        return row["estado"] if row else None

    # ── Métodos del diagrama de secuencia: CU02 ───────────────────────────────

    def getConfigDias(self, usuario_id: int) -> int:
        """Retorna la cantidad de días configurados para cumpleaños (CU02, paso 3)."""
        conn = get_conexion()
        row = conn.execute(
            "SELECT dias_cumple_config FROM usuario WHERE id = ?", (usuario_id,)
        ).fetchone()
        _cx._close(conn)
        return row["dias_cumple_config"] if row else 7

    def buscarPorId(self, usuario_id: int) -> Usuario | None:
        """Busca un usuario por su id."""
        conn = get_conexion()
        row = conn.execute(
            "SELECT * FROM usuario WHERE id = ?", (usuario_id,)
        ).fetchone()
        _cx._close(conn)
        return Usuario.from_row(row) if row else None
