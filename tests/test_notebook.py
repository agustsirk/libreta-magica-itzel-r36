# -*- coding: utf-8 -*-
"""
Pruebas unitarias y de integración headless para 'La Libreta Mágica de Itzel'.
Verifica:
1. Exactitud matemática (usando `decimal.Decimal`) de las 25 multiplicaciones con decimales (Niveles 1-5).
2. Integridad del temario (cuadrados mágicos, mosaicos, cuadrículas 7x7).
3. Plantillas de dibujo 72x52 (Casita, Carro, Flor, Mariposa, Perrito, Cohete, Portal).
4. Contratos POO de todas las páginas (render 720x720 sin errores, incluyendo Negro y Azul).
5. Transiciones Strategy (Hoja y Portal Mágico).
6. Persistencia JSON de múltiples dibujos en Galería, sellos y exportación PNG/HTML de Impresión.
"""

from __future__ import annotations

from decimal import Decimal
import os
import sys
import tempfile
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pygame
from config import COLOR_BY_ID, SCREEN_H, SCREEN_W, THEMES
from game.curriculum import RepositorioTemario
from game.drawing_templates import CANVAS_COLS, CANVAS_ROWS, FabricaPlantillasDibujo
from game.input_mgr import InputFrame
from game.notebook import LibretaApp
from game.pages.art_pages import PaginaDibujoLibre
from game.pages.base import PaginaBase, comparar_numero_str


class TestCurriculumIntegrity(unittest.TestCase):
    def test_multiplicaciones_decimales_exactitud_total(self) -> None:
        ejercicios = RepositorioTemario.multiplicaciones_decimales()
        self.assertEqual(len(ejercicios), 25)
        niveles = {e.nivel for e in ejercicios}
        self.assertEqual(niveles, {1, 2, 3, 4, 5})
        for ej in ejercicios:
            esperado = Decimal(ej.factor_a) * Decimal(ej.factor_b)
            self.assertEqual(esperado, Decimal(ej.respuesta), f"{ej.factor_a} * {ej.factor_b}")
            da = len(ej.factor_a.split(".")[1]) if "." in ej.factor_a else 0
            db = len(ej.factor_b.split(".")[1]) if "." in ej.factor_b else 0
            self.assertEqual(da + db, ej.cifras_decimales)
            ent_a = int(ej.factor_a.replace(".", ""))
            ent_b = int(ej.factor_b.replace(".", ""))
            self.assertEqual(str(ent_a * ent_b), ej.producto_entero)

    def test_cuadrados_magicos_validos(self) -> None:
        for cm in RepositorioTemario.cuadrados_magicos():
            t = cm.suma_objetivo
            for r in range(3):
                self.assertEqual(sum(cm.solucion[r]), t, cm.titulo)
            for c in range(3):
                self.assertEqual(sum(cm.solucion[r][c] for r in range(3)), t, cm.titulo)
            d1 = cm.solucion[0][0] + cm.solucion[1][1] + cm.solucion[2][2]
            d2 = cm.solucion[0][2] + cm.solucion[1][1] + cm.solucion[2][0]
            self.assertEqual(d1, t, cm.titulo)
            self.assertEqual(d2, t, cm.titulo)

    def test_mosaicos_colores_y_opciones(self) -> None:
        for fn in (
            RepositorioTemario.mosaico_planeta,
            RepositorioTemario.mosaico_frida,
            RepositorioTemario.mosaico_artista,
        ):
            zonas = fn()
            self.assertGreaterEqual(len(zonas), 6)
            for z in zonas:
                self.assertIn(z.color_id, COLOR_BY_ID)
                self.assertIn(z.respuesta_correcta, z.opciones)

    def test_patrones_pixel_7x7_dimensiones(self) -> None:
        for pat in RepositorioTemario.patrones_pixel_7x7():
            self.assertEqual(len(pat.filas), 7, pat.id)
            for row in pat.filas:
                self.assertEqual(len(row), 7, pat.id)
                for ch in row:
                    if ch != ".":
                        self.assertIn(ch, pat.leyenda)
                        self.assertIn(pat.leyenda[ch], COLOR_BY_ID)

    def test_plantillas_dibujo_72x52(self) -> None:
        self.assertGreaterEqual(len(FabricaPlantillasDibujo.CATALOGO), 8)
        for pid, _, _ in FabricaPlantillasDibujo.CATALOGO:
            grid = FabricaPlantillasDibujo.crear(pid)
            self.assertEqual(len(grid), CANVAS_ROWS)
            self.assertTrue(all(len(row) == CANVAS_COLS for row in grid))
            if pid != "blanco":
                pintados = sum(1 for r in grid for c in r if c != ".")
                self.assertGreater(pintados, 40, pid)

    def test_comparar_numero_str(self) -> None:
        self.assertTrue(comparar_numero_str("143.10", "143.1"))
        self.assertTrue(comparar_numero_str("39.22", "39.22"))
        self.assertTrue(comparar_numero_str("5.00", "5"))
        self.assertFalse(comparar_numero_str("14.31", "143.1"))
        self.assertFalse(comparar_numero_str("", "0"))


class TestNotebookAppHeadless(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.app = LibretaApp(base_dir=self.tmpdir.name, headless=True)

    def tearDown(self) -> None:
        self.app.impresora.detener_servidor()
        self.tmpdir.cleanup()

    def test_tema_predeterminado_negro_y_azul(self) -> None:
        self.assertEqual(THEMES[0]["id"], "negro_azul_itzel")
        self.assertEqual(self.app.theme["id"], "negro_azul_itzel")

    def test_todas_las_paginas_heredan_y_renderizan(self) -> None:
        self.assertGreaterEqual(len(self.app.paginas), 17)
        surf = pygame.Surface((SCREEN_W, SCREEN_H))
        for idx, pag in enumerate(self.app.paginas):
            self.assertIsInstance(pag, PaginaBase)
            self.app.render_pagina_a_superficie(idx, surf)

    def test_transiciones_hoja_y_portal(self) -> None:
        self.assertEqual(self.app.transiciones.modo, "portal")
        self.app.ir_a_pagina(2, direccion=1)
        self.assertTrue(self.app.transiciones.activa)
        for _ in range(35):
            self.app.step(0.02, InputFrame())
        self.assertFalse(self.app.transiciones.activa)
        self.assertEqual(self.app.pagina_idx, 2)

        self.app.step(0.02, InputFrame(l2=True))
        self.assertEqual(self.app.transiciones.modo, "hoja")
        self.app.ir_a_pagina(1, direccion=-1)
        self.assertTrue(self.app.transiciones.activa)
        for _ in range(35):
            self.app.step(0.02, InputFrame())
        self.assertFalse(self.app.transiciones.activa)
        self.assertEqual(self.app.pagina_idx, 1)

    def test_galeria_objetos_persistencia_e_impresion(self) -> None:
        self.app.abrir_estudio_dibujo("objetos")
        for _ in range(35):
            self.app.step(0.02, InputFrame())

        dibujo = self.app.pagina_actual
        self.assertIsInstance(dibujo, PaginaDibujoLibre)
        # Crear un Carro desde el selector de objetos
        dibujo._crear_nuevo_desde_objeto("carro")
        self.assertGreaterEqual(len(dibujo.galeria), 2)

        # Exportar e imprimir (verifica PNG de alta resolución y HTML de impresión)
        dibujo._imprimir_dibujo(dibujo.grid, dibujo.dibujo_actual_titulo)
        res = dibujo.ultimo_impresion
        self.assertIsNotNone(res)
        self.assertTrue(os.path.exists(res.png_path))
        self.assertTrue(os.path.exists(os.path.join(self.app.impresora.out_dir, "index.html")))

        # Renderizar vistas Objetos, Galería e Imprimir sin errores
        surf = pygame.Surface((SCREEN_W, SCREEN_H))
        for vista in ("lienzo", "objetos", "galeria", "menu", "imprimir"):
            dibujo.vista = vista
            self.app.render_pagina_a_superficie(self.app.pagina_idx, surf)

        # Reabrir aplicación y verificar que la galería se guardó en JSON
        app2 = LibretaApp(base_dir=self.tmpdir.name, headless=True)
        dibujo2 = next(p for p in app2.paginas if p.page_id == "dibujo_libre")
        self.assertIsInstance(dibujo2, PaginaDibujoLibre)
        self.assertGreaterEqual(len(dibujo2.galeria), 2)
        app2.impresora.detener_servidor()


if __name__ == "__main__":
    unittest.main()
