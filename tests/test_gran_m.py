"""Pruebas unitarias e integración HTTP para el motor Gran M de SoundPay Bolivia."""

from __future__ import annotations

import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from gran_m import default_payload, resolver_gran_m
from server import SoundPayHandler


class TestGranM(unittest.TestCase):
    def test_caso_base_pdf_min_costo(self) -> None:
        res = resolver_gran_m(default_payload())

        self.assertEqual(res["estado"], "optimo")
        self.assertEqual(len(res["iteraciones"]), 4)

        paso0 = res["iteraciones"][0]
        self.assertEqual(paso0["entra"], "x3")
        self.assertEqual(paso0["sale"], "A3")
        self.assertEqual(paso0["fila_z"][-1], "-200M")

        final = res["iteraciones"][-1]
        self.assertEqual(final["fila_z"][-1], "-97400")

        r = res["resumen"]
        self.assertEqual(r["cantidades"], {"x1": 100.0, "x2": 60.0, "x3": 40.0})
        self.assertEqual(r["total_equipos"], 200.0)
        self.assertEqual(r["valor_objetivo"], 97400.0)
        self.assertEqual(r["costo_envios"], 6000.0)
        self.assertEqual(r["inversion_total"], 103400.0)
        self.assertEqual(r["horas_usadas"], 190.0)
        self.assertEqual(r["holgura_taller"], 60.0)
        self.assertEqual(r["holgura_envios"], 1500.0)
        self.assertEqual(r["ingreso_mensual"], 36800.0)
        self.assertEqual(r["payback_meses"], 2.81)
        self.assertEqual(r["payback_dias"], 84)

    def test_modo_gerencial_max_comision(self) -> None:
        payload = default_payload()
        payload["modo"] = "max_comision"
        res = resolver_gran_m(payload)

        self.assertEqual(res["estado"], "optimo")
        r = res["resumen"]
        self.assertEqual(r["cantidades"], {"x1": 100.0, "x2": 60.0, "x3": 70.0})
        self.assertEqual(r["valor_objetivo"], 50300.0)
        self.assertEqual(r["holgura_taller"], 0.0)
        self.assertEqual(r["holgura_envios"], 600.0)

    def test_problema_infactible(self) -> None:
        payload = default_payload()
        payload["horas_taller"] = 100
        res = resolver_gran_m(payload)
        self.assertEqual(res["estado"], "infactible")

    def test_cuotas_cero(self) -> None:
        payload = default_payload()
        for m in payload["modelos"]:
            m["cuota_minima"] = 0
        res = resolver_gran_m(payload)
        self.assertEqual(res["estado"], "optimo")
        self.assertEqual(res["resumen"]["valor_objetivo"], 0.0)

    def test_validacion_parametros_negativos(self) -> None:
        payload = default_payload()
        payload["horas_taller"] = -10
        with self.assertRaises(ValueError):
            resolver_gran_m(payload)


class TestServidorHTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), SoundPayHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def test_get_index_y_default(self) -> None:
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/") as resp:
            self.assertEqual(resp.status, 200)
            html = resp.read().decode("utf-8")
            self.assertIn("SoundPay Bolivia", html)

        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/api/default") as resp:
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["horas_taller"], 250)

    def test_post_resolver(self) -> None:
        body = json.dumps(default_payload()).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/resolver",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["resumen"]["valor_objetivo"], 97400.0)

    def test_post_error_400(self) -> None:
        payload = default_payload()
        payload["presupuesto_envio"] = 0
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/resolver",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
