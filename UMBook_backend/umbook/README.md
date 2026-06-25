# UMBook — Backend

Red social universitaria · Ingeniería de Software · Proceso Unificado

---

## Casos de uso implementados

| CU | Nombre | Clases clave |
|---|---|---|
| CU01 | Enviar notificación de solicitud de amistad | SolicitudAmistadService → SolicitudAmistadRepository → NotificacionesFactory |
| CU02 | Cumpleaños próximos en página principal | CumpleañosService → UsuarioRepository → GrupoAmigosRepository → NotificacionesFactory |
| CU03 | Notificación de comentario en foto | ComentariosService → ComentarioRepository → FotoRepository → NotificacionesFactory |
| — | Registrarse | UsuarioService → UsuarioRepository → Usuario |
| — | Iniciar sesión | AutenticacionService → UsuarioRepository → SesionUsuario |

## Patrones de diseño utilizados

- **Singleton** → UsuarioService, AutenticacionService, SolicitudAmistadService, CumpleañosService, ComentariosService, SesionUsuario
- **Repository** → UsuarioRepository, SolicitudAmistadRepository, GrupoAmigosRepository, FotoRepository, ComentarioRepository, NotiRepository
- **Factory** → NotificacionesFactory (crea Notificacion según tipo: amistad / cumpleanos / comentario)

## Estructura del proyecto

```
umbook/
├── app.py                          ← Punto de entrada Flask
├── requirements.txt
├── database/
│   ├── conexion.py                 ← get_conexion(), inicializar_db()
│   └── schema.sql                  ← Tablas (del diagrama de clases de análisis)
├── models/                         ← Entidades (del diagrama de clases)
│   ├── usuario.py
│   ├── solicitud_amistad.py
│   ├── notificacion.py
│   └── foto_comentario.py          ← Foto + Comentario
├── repositories/                   ← Patrón Repository (acceso a BD)
│   ├── usuario_repository.py
│   ├── solicitud_amistad_repository.py
│   └── otros_repositories.py       ← GrupoAmigosRepository, FotoRepository,
│                                      ComentarioRepository, NotiRepository
├── services/                       ← Lógica de negocio (Singleton)
│   ├── usuario_service.py
│   ├── autenticacion_service.py
│   ├── sesion_usuario.py           ← Singleton de sesión Flask
│   ├── solicitud_amistad_service.py
│   ├── cumpleanos_service.py
│   ├── comentarios_service.py
│   └── notificaciones_factory.py   ← Patrón Factory
├── controllers/                    ← Endpoints Flask (Blueprints)
│   ├── auth_controllers.py         ← /api/registro, /api/login
│   └── cu_controllers.py           ← /api/solicitudes, /api/home, /api/comentarios
└── tests/
    └── test_umbook.py              ← 23 tests con unittest
```

## Instalación y ejecución

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Ejecutar el servidor
python app.py
# → Servidor en http://localhost:5000

# 3. Ejecutar tests
UMBOOK_TEST=1 python tests/test_umbook.py
# → 23 tests OK
```

## Endpoints disponibles

| Método | URL | Descripción | CU |
|---|---|---|---|
| POST | /api/registro | Registrar usuario | Registro |
| POST | /api/login | Iniciar sesión | Login |
| POST | /api/logout | Cerrar sesión | — |
| GET  | /api/sesion | Ver sesión activa | — |
| POST | /api/solicitudes/enviar | Enviar solicitud de amistad | CU01 |
| GET  | /api/solicitudes/pendientes | Ver solicitudes pendientes | CU01 |
| GET  | /api/home | Página principal + cumpleaños | CU02 |
| POST | /api/comentarios | Comentar foto | CU03 |
| GET  | /api/notificaciones | Ver notificaciones | — |
| PATCH| /api/notificaciones/{id}/leer | Marcar como leída | — |

## Ejemplos de uso (curl)

```bash
# Registrarse
curl -X POST http://localhost:5000/api/registro \
  -H "Content-Type: application/json" \
  -d '{"nombre":"Ana","apellido":"García","email":"ana@test.com",
       "contrasena":"Test1234","confirmar_contrasena":"Test1234"}'

# Iniciar sesión
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -c cookies.txt \
  -d '{"email":"ana@test.com","contrasena":"Test1234"}'

# Enviar solicitud de amistad (CU01)
curl -X POST http://localhost:5000/api/solicitudes/enviar \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{"destinatario_id": 2}'

# Ver cumpleaños próximos (CU02)
curl http://localhost:5000/api/home -b cookies.txt

# Comentar foto (CU03)
curl -X POST http://localhost:5000/api/comentarios \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{"foto_id": 1, "texto": "¡Qué linda foto!"}'
```

## Trazabilidad (Requisito → Código)

```
Requisito: "El sistema debe enviar una notificación cuando un usuario reciba solicitud de amistad"
    ↓
Caso de Uso: CU01 – Enviar notificación de solicitud de amistad
    ↓
Análisis: PantallaSolicitudAmistad → ControlSolicitudAmistad → SolicitudAmistad / Notificación
    ↓
Diseño: SolicitudAmistadService (Singleton) → SolicitudAmistadRepository → NotificacionesFactory
    ↓
Código: services/solicitud_amistad_service.py :: registrarSolicitud()
        repositories/solicitud_amistad_repository.py :: create()
        services/notificaciones_factory.py :: create() + enviar()
```
