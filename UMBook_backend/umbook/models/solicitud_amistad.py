"""
models/solicitud_amistad.py
---------------------------
Entidad SolicitudAmistad.
Del Diagrama de Clases de Análisis:
    - id: Int
    - remitente: user
    - destinatario: user
    - fechaCreacion()
    + eliminar()
"""


class SolicitudAmistad:
    def __init__(
        self,
        id: int = None,
        remitente_id: int = None,
        destinatario_id: int = None,
        fecha_creacion: str = None,
        estado: str = "pendiente",
    ):
        self.id = id
        self.remitente_id = remitente_id
        self.destinatario_id = destinatario_id
        self.fecha_creacion = fecha_creacion
        self.estado = estado   # pendiente / aceptada / rechazada

    def eliminar(self):
        """Placeholder: la lógica de eliminación está en SolicitudAmistadRepository."""
        pass

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "remitente_id": self.remitente_id,
            "destinatario_id": self.destinatario_id,
            "fecha_creacion": self.fecha_creacion,
            "estado": self.estado,
        }

    @staticmethod
    def from_row(row) -> "SolicitudAmistad":
        return SolicitudAmistad(
            id=row["id"],
            remitente_id=row["remitente_id"],
            destinatario_id=row["destinatario_id"],
            fecha_creacion=row["fecha_creacion"],
            estado=row["estado"],
        )
