"""
models/usuario.py
-----------------
Clase de ENTIDAD Usuario.
Atributos y métodos tomados exactamente del Diagrama de Clases de Análisis.

Diagrama (análisis):
    Usuario
    - id: Int
    - nombre: String
    - apellido: String
    - email: String
    - contraseña: String
    - nombreUsuario: String
    - fechaNac: Date
    - diasCumpleañosconfig: int
    - estado: string
    + registrarse()
    + iniciarSesion()
    + cerrarSesion()
    + editarPerfil()
    + buscarUsuario(nombre, apellido)
    + enviarSolicitudAmistad(usuario)
    + aceptarSolicitud(solicitud)
    + rechazarSolicitud(solicitud)
    + eliminarAmigo(usuario)
"""


class Usuario:
    """Entidad Usuario. Representa a un usuario registrado en UMBook."""

    def __init__(
        self,
        id: int = None,
        nombre: str = "",
        apellido: str = "",
        email: str = "",
        contrasena: str = "",
        nombre_usuario: str = "",
        fecha_nac: str = None,
        dias_cumple_config: int = 7,
        estado: str = "activo",
    ):
        self.id = id
        self.nombre = nombre
        self.apellido = apellido
        self.email = email
        self.contrasena = contrasena          # hash bcrypt en persistencia
        self.nombre_usuario = nombre_usuario
        self.fecha_nac = fecha_nac            # "YYYY-MM-DD"
        self.dias_cumple_config = dias_cumple_config
        self.estado = estado

    # ── Métodos del diagrama de análisis ─────────────────────────────────────

    def registrarse(self):
        """Placeholder: la lógica real está en UsuarioService.registrarUsuario()."""
        pass

    def iniciarSesion(self):
        """Placeholder: la lógica real está en AutenticacionService.autenticar()."""
        pass

    def cerrarSesion(self):
        """Placeholder: la lógica real está en SesionUsuario."""
        pass

    def editarPerfil(self):
        """Placeholder: fuera del alcance de los CU asignados."""
        pass

    def to_dict(self) -> dict:
        """Serialización para respuestas JSON (sin exponer la contraseña)."""
        return {
            "id": self.id,
            "nombre": self.nombre,
            "apellido": self.apellido,
            "email": self.email,
            "nombre_usuario": self.nombre_usuario,
            "fecha_nac": self.fecha_nac,
            "dias_cumple_config": self.dias_cumple_config,
            "estado": self.estado,
        }

    @staticmethod
    def from_row(row) -> "Usuario":
        """Construye un Usuario a partir de una fila de la BD (sqlite3.Row)."""
        return Usuario(
            id=row["id"],
            nombre=row["nombre"],
            apellido=row["apellido"],
            email=row["email"],
            contrasena=row["contrasena"],
            nombre_usuario=row["nombre_usuario"],
            fecha_nac=row["fecha_nac"],
            dias_cumple_config=row["dias_cumple_config"],
            estado=row["estado"],
        )
