"""
models/notificacion.py
----------------------
Entidad Notificacion.
Del Diagrama de Clases de Análisis:
    - id: int
    - destinatario: Usuario
    - leida: boolean
    - contenido: String
    + marcarComoLeida()
    + enviarEmail()
"""


class Notificacion:
    def __init__(
        self,
        id: int = None,
        destinatario_id: int = None,
        contenido: str = "",
        leida: bool = False,
        tipo: str = "general",     # amistad / cumpleanos / comentario
        fecha_creacion: str = None,
    ):
        self.id = id
        self.destinatario_id = destinatario_id
        self.contenido = contenido
        self.leida = leida
        self.tipo = tipo
        self.fecha_creacion = fecha_creacion

    def marcarComoLeida(self):
        """Placeholder: la lógica está en NotiRepository."""
        self.leida = True

    def enviarEmail(self):
        """Placeholder: fuera del alcance de implementación actual."""
        pass

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "destinatario_id": self.destinatario_id,
            "contenido": self.contenido,
            "leida": self.leida,
            "tipo": self.tipo,
            "fecha_creacion": self.fecha_creacion,
        }

    @staticmethod
    def from_row(row) -> "Notificacion":
        return Notificacion(
            id=row["id"],
            destinatario_id=row["destinatario_id"],
            contenido=row["contenido"],
            leida=bool(row["leida"]),
            tipo=row["tipo"],
            fecha_creacion=row["fecha_creacion"],
        )
