"""
services/notificaciones_factory.py
------------------------------------
NotificacionesFactory — Patrón Factory

Aparece en los diagramas de secuencia:
  CU01 (image11), paso 5-6:  createNotificacion() → enviar()
  CU02 (image12), paso 9:    generar­Notificacion() → create(Notificacion)
  CU03 (image10), paso 7-8:  generarNotificacion() → create(Notificacion)

Responsabilidad: crear instancias de Notificacion según el tipo de evento,
sin que los servicios conozcan los detalles de construcción.
"""

from models.notificacion import Notificacion


class NotificacionesFactory:
    """
    Factory para crear Notificaciones.
    Desacopla la construcción de la notificación del servicio que la solicita.
    """

    @staticmethod
    def create(tipo: str, destinatario_id: int, **kwargs) -> Notificacion:
        """
        Crea una Notificacion según el tipo indicado.

        Tipos soportados:
          - 'amistad'    → CU01
          - 'cumpleanos' → CU02
          - 'comentario' → CU03

        Parámetros extra (kwargs) varían según el tipo:
          amistad:    remitente_nombre
          cumpleanos: amigo_nombre
          comentario: comentador_nombre, foto_id
        """
        if tipo == "amistad":
            contenido = (
                f"{kwargs.get('remitente_nombre', 'Un usuario')} "
                f"te envió una solicitud de amistad."
            )
        elif tipo == "cumpleanos":
            contenido = (
                f"¡{kwargs.get('amigo_nombre', 'Tu amigo')} "
                f"cumple años pronto!"
            )
        elif tipo == "comentario":
            contenido = (
                f"{kwargs.get('comentador_nombre', 'Un usuario')} "
                f"comentó una de tus fotos."
            )
        else:
            contenido = kwargs.get("contenido", "Tienes una nueva notificación.")

        return Notificacion(
            destinatario_id=destinatario_id,
            contenido=contenido,
            leida=False,
            tipo=tipo,
        )

    @staticmethod
    def enviar(notificacion: Notificacion, noti_repository) -> None:
        """
        Persiste la notificación usando el repositorio.
        Diagrama CU01, paso 6: enviar()
        """
        noti_repository.guardar(notificacion)
