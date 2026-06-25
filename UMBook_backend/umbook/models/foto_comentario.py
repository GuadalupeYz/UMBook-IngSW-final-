"""
models/foto.py
--------------
Entidad Foto. Del Diagrama de Clases de Análisis:
    - id: Int
    - url: String
    - creador: User
    - fechaSubida: date
    + visualizarFoto()
    + eliminarFoto()
"""


class Foto:
    def __init__(
        self,
        id: int = None,
        url: str = "",
        creador_id: int = None,
        album_id: int = None,
        fecha_subida: str = None,
    ):
        self.id = id
        self.url = url
        self.creador_id = creador_id
        self.album_id = album_id
        self.fecha_subida = fecha_subida

    def visualizarFoto(self):
        pass

    def eliminarFoto(self):
        pass

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "url": self.url,
            "creador_id": self.creador_id,
            "album_id": self.album_id,
            "fecha_subida": self.fecha_subida,
        }

    @staticmethod
    def from_row(row) -> "Foto":
        return Foto(
            id=row["id"],
            url=row["url"],
            creador_id=row["creador_id"],
            album_id=row["album_id"],
            fecha_subida=row["fecha_subida"],
        )


# ─────────────────────────────────────────────────────────────────────────────

"""
models/comentario.py
--------------------
Entidad Comentario. Del Diagrama de Clases de Análisis:
    - Id: Long
    - texto: String
    - autor: User
    - fechaCreacion: date
    + eliminar()
"""


class Comentario:
    def __init__(
        self,
        id: int = None,
        texto: str = "",
        autor_id: int = None,
        foto_id: int = None,
        fecha_creacion: str = None,
    ):
        self.id = id
        self.texto = texto
        self.autor_id = autor_id
        self.foto_id = foto_id
        self.fecha_creacion = fecha_creacion

    def eliminar(self):
        pass

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "texto": self.texto,
            "autor_id": self.autor_id,
            "foto_id": self.foto_id,
            "fecha_creacion": self.fecha_creacion,
        }

    @staticmethod
    def from_row(row) -> "Comentario":
        return Comentario(
            id=row["id"],
            texto=row["texto"],
            autor_id=row["autor_id"],
            foto_id=row["foto_id"],
            fecha_creacion=row["fecha_creacion"],
        )
