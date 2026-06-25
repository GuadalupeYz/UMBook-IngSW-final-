"""
services/autenticacion_service.py
-----------------------------------
AutenticacionService — Patrón Singleton

Diagrama de secuencia Login (image2):
  LoginController → AutenticacionService.autenticar(email, contraseña)
      → validar(email, contraseña)          [self-call]
      → UsuarioRepository.BuscarPorMail(email)
      → UsuarioRepository.ObtenerEstado()
      → SesionUsuario.getInstancia()
      → SesionUsuario.IniciarSesion(usuario)
      → OK()
"""

from repositories.usuario_repository import UsuarioRepository
from services.sesion_usuario import SesionUsuario
from services.usuario_service import UsuarioService


class AutenticacionService:
    """
    Servicio de autenticación.
    Singleton: una sola instancia en todo el sistema.
    """

    _instancia = None

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._repo = UsuarioRepository()
            cls._instancia._usuario_svc = UsuarioService.getInstance()
        return cls._instancia

    @staticmethod
    def getInstance() -> "AutenticacionService":
        return AutenticacionService()

    def autenticar(self, email: str, contrasena: str) -> dict:
        """
        Flujo completo del diagrama de secuencia Login:
          1. validar(email, contraseña)          → ErrorFormato si falla
          2. BuscarPorMail(email)                → ErrorCredenciales si no existe
          3. validar(contraseña)  [hash compare] → ErrorCredenciales si no coincide
          4. ObtenerEstado()                     → ErrorEstado si deshabilitado
          5. getInstancia() + IniciarSesion()    → OK()
        """
        # Paso 1 — validar formato
        error = self._validar(email, contrasena)
        if error:
            return {"ok": False, "error": error, "codigo": "ErrorFormato"}

        # Paso 2 — BuscarPorMail
        usuario = self._repo.BuscarPorMail(email)
        if not usuario:
            return {"ok": False, "error": "Usuario o contraseña incorrectos.", "codigo": "ErrorCredenciales"}

        # Paso 3 — validar contraseña
        if not self._usuario_svc.verificarContrasena(contrasena, usuario.contrasena):
            return {"ok": False, "error": "Usuario o contraseña incorrectos.", "codigo": "ErrorCredenciales"}

        # Paso 4 — ObtenerEstado
        estado = self._repo.ObtenerEstado(usuario.id)
        if estado in ("restringido", "deshabilitado"):
            return {"ok": False, "error": f"Tu cuenta está {estado}.", "codigo": "ErrorEstado"}

        # Paso 5 — IniciarSesion
        sesion = SesionUsuario.getInstancia()
        sesion.IniciarSesion(usuario)

        return {"ok": True, "usuario": usuario.to_dict()}

    def _validar(self, email: str, contrasena: str) -> str | None:
        """Valida que email y contraseña no estén vacíos y tengan formato mínimo."""
        if not email or not contrasena:
            return "Email y contraseña son obligatorios."
        if "@" not in email:
            return "El email no tiene un formato válido."
        return None
