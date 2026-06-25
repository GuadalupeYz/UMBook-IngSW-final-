"""
services/usuario_service.py
----------------------------
UsuarioService — Patrón Singleton

Aparece en los diagramas de secuencia:
  Registro (image3): registrarUsuario(datosFormulario) → validar() → existeMail() →
                     validarDominio() → new Usuario(datosFormulario) → guardar(usuario)
  Login    (image2): (usado desde AutenticacionService)
"""

import hashlib
from models.usuario import Usuario
from repositories.usuario_repository import UsuarioRepository


class UsuarioService:
    """
    Lógica de negocio para el Usuario.
    Singleton: una sola instancia en todo el sistema.
    """

    _instancia = None

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._repo = UsuarioRepository()
        return cls._instancia

    @staticmethod
    def getInstance() -> "UsuarioService":
        return UsuarioService()

    # ── Registro (image3) ─────────────────────────────────────────────────────

    def registrarUsuario(self, datos: dict) -> dict:
        """
        Flujo completo del diagrama de secuencia Registro:
          1. validar(datosFormulario)
          2. existeMail(email)           → ErrorDuplicado si ya existe
          3. validarDominio(email)       → ErrorDominio si falla
          4. new Usuario(datosFormulario)
          5. guardar(usuario)
          6. confirmarGuardado()
        Retorna: {"ok": True, "usuario": ...} o {"ok": False, "error": "..."}
        """
        # Paso 1 — validar campos vacíos
        error = self._validarCampos(datos)
        if error:
            return {"ok": False, "error": error, "codigo": "ErrorCampoVacio"}

        # Paso 2 — existeMail
        if self._repo.existeMail(datos["email"]):
            return {"ok": False, "error": "El email ya está registrado.", "codigo": "ErrorDuplicado"}

        # Paso 3 — validarDominio
        if not self._repo.validarDominio(datos["email"]):
            return {"ok": False, "error": "El dominio del email no es válido.", "codigo": "ErrorDominio"}

        # Contraseñas coinciden
        if datos["contrasena"] != datos["confirmar_contrasena"]:
            return {"ok": False, "error": "Las contraseñas no coinciden.", "codigo": "ErrorContrasena"}

        # Paso 4 — new Usuario(datosFormulario)
        nuevo_usuario = Usuario(
            nombre=datos["nombre"].strip(),
            apellido=datos["apellido"].strip(),
            email=datos["email"].strip().lower(),
            contrasena=self._hashContrasena(datos["contrasena"]),
            nombre_usuario=datos.get("nombre_usuario", datos["email"].split("@")[0]),
            fecha_nac=datos.get("fecha_nac"),
            dias_cumple_config=7,
            estado="activo",
        )

        # Paso 5 — guardar(usuario)
        usuario_guardado = self._repo.guardar(nuevo_usuario)

        # Paso 6 — confirmarGuardado → retornar OK
        return {"ok": True, "usuario": usuario_guardado.to_dict()}

    def _validarCampos(self, datos: dict) -> str | None:
        """Valida que los campos obligatorios estén presentes."""
        obligatorios = ["nombre", "apellido", "email", "contrasena", "confirmar_contrasena"]
        for campo in obligatorios:
            if not datos.get(campo, "").strip():
                return f"El campo '{campo}' es obligatorio."
        if len(datos["contrasena"]) < 6:
            return "La contraseña debe tener al menos 6 caracteres."
        return None

    def _hashContrasena(self, contrasena: str) -> str:
        """Hash SHA-256 de la contraseña. En producción usar bcrypt."""
        return hashlib.sha256(contrasena.encode()).hexdigest()

    def verificarContrasena(self, contrasena_plain: str, hash_guardado: str) -> bool:
        return self._hashContrasena(contrasena_plain) == hash_guardado

    def buscarPorId(self, usuario_id: int) -> Usuario | None:
        return self._repo.buscarPorId(usuario_id)
