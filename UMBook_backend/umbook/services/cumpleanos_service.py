"""
services/cumpleanos_service.py
--------------------------------
CumpleañosService — Patrón Singleton

Diagrama de secuencia CU02 – CUMPLEAÑOS PRÓXIMOS (image12):
  PantallaHOME
    → 1: abrirPaginaHome()
    → 2: verificarCumpleaños()         [CumpleañosService]
    → 3: getConfigDias()               [UsuarioRepository]
    ← 4: n dias
    → 5: getAmigos()                   [UsuarioRepository → GrupoAmigosRepository]
    ← 6: listaAmigos
    → 7: filtrarPorFecha()             [GrupoAmigosRepository]
    ← 8: listaCumpleañeros
    → 9: generarNotificacion()         [NotificacionesFactory]
    ← (create Notificacion)
    → 11: mostrarEnPagina()
    ← 12: paginaCargada()
"""

from repositories.usuario_repository import UsuarioRepository
from repositories.otros_repositories import GrupoAmigosRepository, NotiRepository
from services.notificaciones_factory import NotificacionesFactory


class CumpleañosService:
    """
    Lógica de negocio para mostrar cumpleaños próximos de amigos.
    Singleton.
    """

    _instancia = None

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._usuario_repo = UsuarioRepository()
            cls._instancia._grupo_repo = GrupoAmigosRepository()
            cls._instancia._noti_repo = NotiRepository()
        return cls._instancia

    @staticmethod
    def getInstance() -> "CumpleañosService":
        return CumpleañosService()

    def verificarCumpleaños(self, usuario_id: int) -> dict:
        """
        Flujo completo CU02:
          - Paso 3: getConfigDias()     → UsuarioRepository
          - Paso 5: getAmigos()         → GrupoAmigosRepository
          - Paso 7: filtrarPorFecha()   → GrupoAmigosRepository
          - Paso 9: generarNotificacion() → NotificacionesFactory
          - Paso 11: mostrarEnPagina()  → retorno al controller
        Retorna: {"ok": True, "cumpleaneros": [...]}
        """
        # Paso 3 — getConfigDias()
        n_dias = self._usuario_repo.getConfigDias(usuario_id)

        # Paso 5 — getAmigos()
        amigos = self._grupo_repo.getAmigos(usuario_id)

        # Paso 7 — filtrarPorFecha()
        cumpleaneros = self._grupo_repo.filtrarPorFecha(amigos, n_dias)

        # Paso 9 — generarNotificacion() para cada cumpleañero
        for amigo in cumpleaneros:
            notif = NotificacionesFactory.create(
                tipo="cumpleanos",
                destinatario_id=usuario_id,
                amigo_nombre=f"{amigo.nombre} {amigo.apellido}",
            )
            NotificacionesFactory.enviar(notif, self._noti_repo)

        # Paso 11 — mostrarEnPagina() → retorno
        return {
            "ok": True,
            "n_dias": n_dias,
            "cumpleaneros": [a.to_dict() for a in cumpleaneros],
        }
