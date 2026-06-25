"""
services/comentarios_service.py
---------------------------------
ComentariosService — Patrón Singleton

Diagrama de secuencia CU03 – NOTIFICACIÓN COMENTARIO EN FOTO (image10):
  PantallaComentarios
    → 1: publicarComentario()
    → 2: registrarComentario()         [ComentariosService]
    → 3: createComentario()            [ComentarioRepository]
    ← 4: ok
    → 5: getFoto()                     [FotoRepository]
    ← 6: datosFoto
    → 7: generarNotificacion()         [NotificacionesFactory]
    → 8: create(Notificacion)          [NotificacionesFactory self-call]
    → 9: mostrarNotificacion()
    ← 10: Notificar()
"""

from models.foto_comentario import Comentario
from repositories.otros_repositories import (
    ComentarioRepository,
    FotoRepository,
    NotiRepository,
)
from repositories.usuario_repository import UsuarioRepository
from services.notificaciones_factory import NotificacionesFactory


class ComentariosService:
    """
    Lógica de negocio para comentar fotos y notificar al propietario.
    Singleton.
    """

    _instancia = None

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._comentario_repo = ComentarioRepository()
            cls._instancia._foto_repo = FotoRepository()
            cls._instancia._noti_repo = NotiRepository()
            cls._instancia._usuario_repo = UsuarioRepository()
        return cls._instancia

    @staticmethod
    def getInstance() -> "ComentariosService":
        return ComentariosService()

    def registrarComentario(self, autor_id: int, foto_id: int, texto: str) -> dict:
        """
        Flujo completo CU03:
          - Paso 3: createComentario()       → ComentarioRepository
          - Paso 4: ok
          - Paso 5: getFoto()               → FotoRepository
          - Paso 6: datosFoto
          - Paso 7: generarNotificacion()   → NotificacionesFactory
          - Paso 8: create(Notificacion)
          - Paso 9: mostrarNotificacion()   → retorno
        """
        # Validar que el texto no esté vacío
        if not texto or not texto.strip():
            return {
                "ok": False,
                "error": "El comentario no puede estar vacío.",
                "codigo": "ErrorValidacion",
            }

        # Paso 5 — getFoto() primero para validar que existe
        foto = self._foto_repo.getFoto(foto_id)
        if not foto:
            return {"ok": False, "error": "La foto no existe.", "codigo": "ErrorRecurso"}

        # Paso 3 — createComentario() (foto confirmada existente)
        comentario = Comentario(
            texto=texto.strip(),
            autor_id=autor_id,
            foto_id=foto_id,
        )
        comentario = self._comentario_repo.createComentario(comentario)

        # Paso 6 — datosFoto → sabemos quién es el propietario
        propietario_id = foto.creador_id

        # No notificar si el autor comenta su propia foto
        if autor_id != propietario_id:
            # Obtener nombre del autor del comentario
            autor = self._usuario_repo.buscarPorId(autor_id)
            nombre_autor = f"{autor.nombre} {autor.apellido}" if autor else "Un usuario"

            # Paso 7-8 — generarNotificacion() → create(Notificacion)
            notif = NotificacionesFactory.create(
                tipo="comentario",
                destinatario_id=propietario_id,
                comentador_nombre=nombre_autor,
                foto_id=foto_id,
            )
            # Paso 9 — mostrarNotificacion() → persistir
            NotificacionesFactory.enviar(notif, self._noti_repo)

        return {
            "ok": True,
            "mensaje": "Comentario publicado correctamente.",
            "comentario": comentario.to_dict(),
        }
