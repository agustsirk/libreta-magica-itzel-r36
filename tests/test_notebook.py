# -*- coding: utf-8 -*-
"""
Pruebas unitarias y de integración headless para 'La Libreta Mágica de Itzel'.
Verifica:
1. Integridad matemática del temario (cuadrados mágicos, decimales, fracciones, mosaicos, gráficas).
2. Contratos POO de todas las páginas (herencia de PaginaBase, render 720x720 sin errores).
3. Transiciones Strategy (Hoja y Portal Mágico).
4. Persistencia JSON (dibujos, cuadrículas 7x7, sellos y perfil).
"""

from __future__ import annotations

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
from config import COLOR_BY_ID, SCREEN_H, SCREEN_W
from game.curriculum import RepositorioTemario
from game.input_mgr import InputFrame
from game.notebook import LibretaApp
from game.pages.base import PaginaBase, comparar_numero_str


class TestCurriculumIntegrity(unittest.TestCase):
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

    def test_comparar_numero_str(self) -> None:
        self.assertTrue(comparar_numero_str("143.10", "143.1"))
        self.assertTrue(comparar_numero_str("56.90", "56.9"))
        self.assertTrue(comparar_numero_str("71", "71"))
        self.assertFalse(comparar_numero_str("14.31", "143.1"))
        self.assertFalse(comparar_numero_str("", "0"))


class TestNotebookAppHeadless(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.app = LibretaApp(base_dir=self.tmpdir.name, headless=True)

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def test_todas_las_paginas_heredan_y_renderizan(self) -> None:
        self.assertGreaterEqual(len(self.app.paginas), 15)
        surf = pygame.Surface((SCREEN_W, SCREEN_H))
        for idx, pag in enumerate(self.app.paginas):
            self.assertIsInstance(pag, PaginaBase)
            self.app.render_pagina_a_superficie(idx, surf)

    def test_transiciones_hoja_y_portal(self) -> None:
        # Portal por defecto
        self.assertEqual(self.app.transiciones.modo, "portal")
        self.app.ir_a_pagina(2, direccion=1)
        self.assertTrue(self.app.transiciones.activa)
        for _ in range(35):
            self.app.step(0.02, InputFrame())
        self.assertFalse(self.app.transiciones.activa)
        self.assertEqual(self.app.pagina_idx, 2)

        # Alternar a Vuelta de Hoja y retroceder
        self.app.step(0.02, InputFrame(l2=True))
        self.assertEqual(self.app.transiciones.modo, "hoja")
        self.app.ir_a_pagina(1, direccion=-1)
        self.assertTrue(self.app.transiciones.activa)
        for _ in range(35):
            self.app.step(0.02, InputFrame())
        self.assertFalse(self.app.transiciones.activa)
        self.assertEqual(self.app.pagina_idx, 1)

    def test_persistencia_dibujo_y_sellos(self) -> None:
        self.app.ir_a_pagina_id("dibujo_libre")
        for _ in range(35):
            self.app.step(0.02, InputFrame())
        # Pintar un punto y salir de la página para auto-guardar
        self.app.step(0.02, InputFrame(a=True, a_held=True))
        self.app.step(0.02, InputFrame(a=False, a_held=False))
        self.app.progreso.registrar_sello("decimales", estrellas_bonus=3)
        self.app.pagina_actual.on_leave()

        # Reabrir aplicación desde el mismo directorio temporal
        app2 = LibretaApp(base_dir=self.tmpdir.name, headless=True)
        self.assertTrue(app2.progreso.tiene_sello("decimales"))
        self.assertGreaterEqual(app2.progreso.perfil.estrellas_totales, 3)
        dibujo2 = next(p for p in app2.paginas if p.page_id == "dibujo_libre")
        pintados = sum(1 for row in dibujo2.grid for c in row if c != ".")
        self.assertGreater(pintados, 0)


if __name__ == "__main__":
    unittest.main()
