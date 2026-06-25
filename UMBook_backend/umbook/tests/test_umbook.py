"""
tests/test_umbook.py
Tests unitarios con unittest — UMBook
Cubre los 5 CU implementados.
"""

import unittest
import sys
import os
import sqlite3
import hashlib
from unittest.mock import patch, MagicMock

# ── Apuntar al raíz del proyecto ──────────────────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# ── BD en memoria para tests aislados ─────────────────────────────────────
import database.conexion as _cx
_TEST_CONN = None

def _get_test_conn():
    global _TEST_CONN
    if _TEST_CONN is None:
        _TEST_CONN = sqlite3.connect(":memory:", check_same_thread=False)
        _TEST_CONN.row_factory = sqlite3.Row
        _TEST_CONN.execute("PRAGMA foreign_keys = ON")
        schema = open(os.path.join(os.path.dirname(os.path.dirname(__file__)),
                                   "database", "schema.sql")).read()
        _TEST_CONN.executescript(schema)
        _TEST_CONN.commit()
    return _TEST_CONN

# Monkey-patch para que todo el sistema use la BD en memoria
_cx.get_conexion = _get_test_conn
_cx.inicializar_db = lambda: None

# ── Importar después del patch ─────────────────────────────────────────────
from services.usuario_service import UsuarioService
from services.autenticacion_service import AutenticacionService
from services.solicitud_amistad_service import SolicitudAmistadService
from services.cumpleanos_service import CumpleañosService
from services.comentarios_service import ComentariosService
from services.notificaciones_factory import NotificacionesFactory
from repositories.otros_repositories import NotiRepository

# ── Helpers ────────────────────────────────────────────────────────────────
_uid_counter = 0

def _insertar_usuario(nombre, apellido="Test", fecha_nac=None):
    global _uid_counter
    _uid_counter += 1
    email = f"test_{_uid_counter}_{nombre.lower()}@umbook.com"
    username = f"user_{_uid_counter}"
    pwd = hashlib.sha256("Test1234".encode()).hexdigest()
    conn = _get_test_conn()
    cur = conn.execute(
        """INSERT INTO usuario
           (nombre,apellido,email,contrasena,nombre_usuario,fecha_nac,dias_cumple_config,estado)
           VALUES (?,?,?,?,?,?,7,'activo')""",
        (nombre, apellido, email, pwd, username, fecha_nac)
    )
    conn.commit()
    return cur.lastrowid, email

def _insertar_amistad(u1, u2):
    conn = _get_test_conn()
    conn.execute("INSERT INTO amistad (usuario1_id,usuario2_id) VALUES (?,?)", (u1, u2))
    conn.commit()

def _insertar_foto(creador_id):
    conn = _get_test_conn()
    conn.execute("INSERT INTO album (nombre,creador_id) VALUES ('Album Test',?)", (creador_id,))
    alb_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    conn.execute("INSERT INTO foto (url,creador_id,album_id) VALUES ('http://foto.jpg',?,?)",
                 (creador_id, alb_id))
    foto_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    conn.commit()
    return foto_id

def _reset_singletons():
    UsuarioService._instancia = None
    AutenticacionService._instancia = None
    SolicitudAmistadService._instancia = None
    CumpleañosService._instancia = None
    ComentariosService._instancia = None


# ══════════════════════════════════════════════════════════════════════════════
class TestRegistro(unittest.TestCase):
    def setUp(self):
        _reset_singletons()
        self.svc = UsuarioService.getInstance()

    def _datos(self, sfx):
        global _uid_counter
        _uid_counter += 1
        return {
            "nombre": "Pablo", "apellido": "Gomez",
            "email": f"reg_{sfx}_{_uid_counter}@gmail.com",
            "contrasena": "Test1234!", "confirmar_contrasena": "Test1234!",
            "nombre_usuario": f"pgomez_{_uid_counter}",
            "fecha_nac": "2000-05-15",
        }

    def test_CP01_registro_exitoso(self):
        """CP-01: Registro con datos válidos → ok=True."""
        res = self.svc.registrarUsuario(self._datos("ok"))
        self.assertTrue(res["ok"])
        self.assertIn("usuario", res)

    def test_CP02_email_duplicado(self):
        """CP-02: Email ya registrado → ErrorDuplicado."""
        d = self._datos("dup")
        self.svc.registrarUsuario(d)
        res = self.svc.registrarUsuario(d)
        self.assertFalse(res["ok"])
        self.assertEqual(res["codigo"], "ErrorDuplicado")

    def test_CP03_campo_vacio(self):
        """CP-03: nombre vacío → ErrorCampoVacio."""
        d = self._datos("vac"); d["nombre"] = ""
        res = self.svc.registrarUsuario(d)
        self.assertFalse(res["ok"])
        self.assertEqual(res["codigo"], "ErrorCampoVacio")

    def test_CP04_contrasenas_distintas(self):
        """CP-04: Contraseñas distintas → error."""
        d = self._datos("pwd"); d["confirmar_contrasena"] = "Diferente99"
        res = self.svc.registrarUsuario(d)
        self.assertFalse(res["ok"])

    def test_CP05_contrasena_corta(self):
        """CP-05: Contraseña < 6 caracteres → error."""
        d = self._datos("short"); d["contrasena"] = "123"; d["confirmar_contrasena"] = "123"
        res = self.svc.registrarUsuario(d)
        self.assertFalse(res["ok"])


# ══════════════════════════════════════════════════════════════════════════════
class TestLogin(unittest.TestCase):
    def setUp(self):
        _reset_singletons()
        self.u_svc = UsuarioService.getInstance()
        global _uid_counter; _uid_counter += 1
        self.email = f"login_{_uid_counter}@test.com"
        self.pwd = "LoginPass1"
        self.u_svc.registrarUsuario({
            "nombre": "Log", "apellido": "In", "email": self.email,
            "contrasena": self.pwd, "confirmar_contrasena": self.pwd,
            "nombre_usuario": f"login_u_{_uid_counter}",
        })
        self.auth_svc = AutenticacionService.getInstance()

    def _auth(self, email, pwd):
        with patch("services.autenticacion_service.SesionUsuario") as m:
            m.getInstancia.return_value = MagicMock()
            return self.auth_svc.autenticar(email, pwd)

    def test_CP06_login_exitoso(self):
        """CP-06: Credenciales correctas → ok=True."""
        self.assertTrue(self._auth(self.email, self.pwd)["ok"])

    def test_CP07_contrasena_incorrecta(self):
        """CP-07: Contraseña incorrecta → ErrorCredenciales."""
        r = self._auth(self.email, "WrongPass"); self.assertFalse(r["ok"]); self.assertEqual(r["codigo"],"ErrorCredenciales")

    def test_CP08_usuario_no_existe(self):
        """CP-08: Email no registrado → ErrorCredenciales."""
        r = self._auth("noexiste@x.com", "Abc"); self.assertFalse(r["ok"])

    def test_CP09_campo_vacio(self):
        """CP-09: Email vacío → ErrorFormato."""
        r = self._auth("", "Abc"); self.assertFalse(r["ok"]); self.assertEqual(r["codigo"],"ErrorFormato")


# ══════════════════════════════════════════════════════════════════════════════
class TestCU01_SolicitudAmistad(unittest.TestCase):
    def setUp(self):
        _reset_singletons()
        self.u1, _ = _insertar_usuario("Carlos")
        self.u2, _ = _insertar_usuario("Maria")
        self.svc = SolicitudAmistadService.getInstance()

    def test_CP10_solicitud_exitosa_genera_notificacion(self):
        """CP-10: Solicitud válida → ok=True y notificación al destinatario."""
        r = self.svc.registrarSolicitud(self.u1, self.u2)
        self.assertTrue(r["ok"])
        notifs = NotiRepository().obtenerPorUsuario(self.u2)
        self.assertTrue(any(n.tipo == "amistad" for n in notifs))

    def test_CP11_solicitud_duplicada(self):
        """CP-11: Segunda solicitud pendiente → error."""
        self.svc.registrarSolicitud(self.u1, self.u2)
        r = self.svc.registrarSolicitud(self.u1, self.u2)
        self.assertFalse(r["ok"])

    def test_CP12_solicitud_a_si_mismo(self):
        """CP-12: Solicitud a sí mismo → error."""
        r = self.svc.registrarSolicitud(self.u1, self.u1)
        self.assertFalse(r["ok"])


# ══════════════════════════════════════════════════════════════════════════════
class TestCU02_Cumpleanos(unittest.TestCase):
    def setUp(self):
        _reset_singletons()
        from datetime import date, timedelta
        manana = (date.today() + timedelta(days=1)).isoformat()
        lejano  = (date.today() + timedelta(days=30)).isoformat()
        self.host, _   = _insertar_usuario("Host")
        self.pronto, _ = _insertar_usuario("Pronto", fecha_nac=manana)
        self.lejos, _  = _insertar_usuario("Lejos",  fecha_nac=lejano)
        _insertar_amistad(self.host, self.pronto)
        _insertar_amistad(self.host, self.lejos)
        self.svc = CumpleañosService.getInstance()

    def test_CP13_muestra_proximos(self):
        """CP-13: Amigo con cumpleaños mañana → aparece en lista."""
        r = self.svc.verificarCumpleaños(self.host)
        self.assertTrue(r["ok"])
        nombres = [c["nombre"] for c in r["cumpleaneros"]]
        self.assertIn("Pronto", nombres)

    def test_CP14_no_muestra_lejanos(self):
        """CP-14: Amigo con cumpleaños en 30 días (config=7) → no aparece."""
        r = self.svc.verificarCumpleaños(self.host)
        nombres = [c["nombre"] for c in r["cumpleaneros"]]
        self.assertNotIn("Lejos", nombres)

    def test_CP15_sin_amigos_lista_vacia(self):
        """CP-15: Usuario sin amigos → lista vacía, sin error."""
        solo, _ = _insertar_usuario("Solo")
        r = self.svc.verificarCumpleaños(solo)
        self.assertTrue(r["ok"])
        self.assertEqual(r["cumpleaneros"], [])


# ══════════════════════════════════════════════════════════════════════════════
class TestCU03_Comentarios(unittest.TestCase):
    def setUp(self):
        _reset_singletons()
        self.prop_id, _ = _insertar_usuario("Propietario")
        self.com_id, _  = _insertar_usuario("Comentador")
        self.foto_id    = _insertar_foto(self.prop_id)
        self.svc = ComentariosService.getInstance()

    def test_CP16_comentario_exitoso_genera_notificacion(self):
        """CP-16: Comentario válido → ok=True y notificación al propietario."""
        r = self.svc.registrarComentario(self.com_id, self.foto_id, "¡Qué foto!")
        self.assertTrue(r["ok"])
        notifs = NotiRepository().obtenerPorUsuario(self.prop_id)
        self.assertTrue(any(n.tipo == "comentario" for n in notifs))

    def test_CP17_comentario_vacio(self):
        """CP-17: Texto vacío → ErrorValidacion."""
        r = self.svc.registrarComentario(self.com_id, self.foto_id, "")
        self.assertFalse(r["ok"])
        self.assertEqual(r["codigo"], "ErrorValidacion")

    def test_CP18_foto_inexistente(self):
        """CP-18: foto_id que no existe → error."""
        r = self.svc.registrarComentario(self.com_id, 99999, "Texto")
        self.assertFalse(r["ok"])

    def test_CP19_propietario_no_se_notifica_a_si_mismo(self):
        """CP-19: Propietario comenta su propia foto → no genera notificación."""
        antes = len(NotiRepository().obtenerPorUsuario(self.prop_id))
        self.svc.registrarComentario(self.prop_id, self.foto_id, "Mi foto")
        despues = len(NotiRepository().obtenerPorUsuario(self.prop_id))
        self.assertEqual(antes, despues)


# ══════════════════════════════════════════════════════════════════════════════
class TestNotificacionesFactory(unittest.TestCase):
    def test_crea_tipo_amistad(self):
        n = NotificacionesFactory.create("amistad", 1, remitente_nombre="Juan")
        self.assertEqual(n.tipo, "amistad")
        self.assertIn("Juan", n.contenido)

    def test_crea_tipo_cumpleanos(self):
        n = NotificacionesFactory.create("cumpleanos", 2, amigo_nombre="Ana")
        self.assertEqual(n.tipo, "cumpleanos")
        self.assertIn("Ana", n.contenido)

    def test_crea_tipo_comentario(self):
        n = NotificacionesFactory.create("comentario", 3, comentador_nombre="Luis")
        self.assertEqual(n.tipo, "comentario")
        self.assertIn("Luis", n.contenido)

    def test_no_leida_por_defecto(self):
        n = NotificacionesFactory.create("amistad", 1, remitente_nombre="X")
        self.assertFalse(n.leida)


if __name__ == "__main__":
    unittest.main(verbosity=2)
