# -*- coding: utf-8 -*-
"""
Fábrica de plantillas de objetos dibujables en cuadrícula fina (72×52 cuadros pequeños).

Concepto POO (Patrón Factory / Fábrica):
`FabricaPlantillasDibujo` genera matrices limpias de 72×52 celdas con contornos
negros cerrados para que Itzel pueda colorear cada objeto (Casita, Carro, Flor,
Mariposa, Perrito, Cohete, Portal) con el Bote de Relleno o el Pincel, y añadir
sus propios detalles alrededor.
"""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

CANVAS_COLS = 72
CANVAS_ROWS = 52


class FabricaPlantillasDibujo:
    """Genera lienzos 72×52 con contornos cerrados listos para colorear."""

    CATALOGO: Tuple[Tuple[str, str, str], ...] = (
        ("blanco", "Lienzo en Blanco", "Dibuja libre lo que imagines"),
        ("casita", "Casita", "Casa, techo, arbolito y sol"),
        ("carro", "Carro", "Auto, llantas y carretera"),
        ("flor", "Flor", "Flor grande en macetita"),
        ("mariposa", "Mariposa", "Alas simétricas para pintar"),
        ("perrito", "Perrito", "Perrito tierno con corazón"),
        ("cohete", "Cohete", "Cohete espacial y estrellas"),
        ("portal", "Portal Mágico", "Anillos de portal y astros"),
    )

    @staticmethod
    def _vacia() -> List[List[str]]:
        return [["." for _ in range(CANVAS_COLS)] for _ in range(CANVAS_ROWS)]

    @staticmethod
    def _put(g: List[List[str]], x: int, y: int, col: str = "negro") -> None:
        if 0 <= x < CANVAS_COLS and 0 <= y < CANVAS_ROWS:
            g[y][x] = col

    @classmethod
    def _line(cls, g: List[List[str]], x0: int, y0: int, x1: int, y1: int, col: str = "negro") -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            cls._put(g, x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    @classmethod
    def _rect(cls, g: List[List[str]], x: int, y: int, w: int, h: int, col: str = "negro") -> None:
        cls._line(g, x, y, x + w - 1, y, col)
        cls._line(g, x, y + h - 1, x + w - 1, y + h - 1, col)
        cls._line(g, x, y, x, y + h - 1, col)
        cls._line(g, x + w - 1, y, x + w - 1, y + h - 1, col)

    @classmethod
    def _circle(cls, g: List[List[str]], cx: int, cy: int, r: int, col: str = "negro") -> None:
        steps = max(24, r * 12)
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            px = int(round(cx + math.cos(ang) * r))
            py = int(round(cy + math.sin(ang) * r))
            cls._put(g, px, py, col)

    @classmethod
    def _ellipse(cls, g: List[List[str]], cx: int, cy: int, rx: int, ry: int, col: str = "negro") -> None:
        steps = max(32, max(rx, ry) * 12)
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            px = int(round(cx + math.cos(ang) * rx))
            py = int(round(cy + math.sin(ang) * ry))
            cls._put(g, px, py, col)

    @classmethod
    def crear(cls, plantilla_id: str) -> List[List[str]]:
        g = cls._vacia()
        if plantilla_id == "casita":
            # Suelo
            cls._line(g, 0, 44, 71, 44)
            # Cuerpo de la casa
            cls._rect(g, 16, 23, 28, 22)
            # Techo triangular cerrado
            cls._line(g, 12, 23, 30, 8)
            cls._line(g, 30, 8, 48, 23)
            cls._line(g, 12, 23, 48, 23)
            # Chimenea
            cls._rect(g, 37, 10, 5, 8)
            # Puerta y ventanas
            cls._rect(g, 26, 33, 8, 12)
            cls._put(g, 32, 39)
            cls._rect(g, 19, 27, 5, 5)
            cls._rect(g, 36, 27, 5, 5)
            # Arbolito a la derecha
            cls._rect(g, 56, 32, 4, 13)
            cls._circle(g, 58, 25, 7)
            # Sol arriba derecha
            cls._circle(g, 62, 9, 5)
            for dx, dy in ((0, -7), (0, 7), (-7, 0), (7, 0), (-5, -5), (5, -5), (-5, 5), (5, 5)):
                cls._put(g, 62 + dx, 9 + dy)
            # Nubecita izquierda
            cls._ellipse(g, 10, 9, 6, 3)

        elif plantilla_id == "carro":
            # Carretera
            cls._line(g, 0, 41, 71, 41)
            for dx in range(4, 68, 12):
                cls._line(g, dx, 46, dx + 5, 46)
            # Carrocería inferior
            cls._rect(g, 10, 26, 52, 11)
            # Cabina superior trapecio
            cls._line(g, 19, 26, 26, 15)
            cls._line(g, 26, 15, 46, 15)
            cls._line(g, 46, 15, 54, 26)
            # Ventanas
            cls._line(g, 36, 15, 36, 26)
            cls._rect(g, 25, 18, 9, 6)
            cls._rect(g, 38, 18, 9, 6)
            # Faros
            cls._rect(g, 59, 28, 3, 4)
            cls._rect(g, 10, 28, 3, 4)
            # 2 Llantas grandes (limpiando centro primero)
            for wx in (22, 50):
                for yy in range(32, 42):
                    for xx in range(wx - 5, wx + 6):
                        if (xx - wx) ** 2 + (yy - 37) ** 2 <= 25:
                            cls._put(g, xx, yy, ".")
                cls._circle(g, wx, 37, 5)
                cls._circle(g, wx, 37, 2)
            # Sol arriba izquierda
            cls._circle(g, 10, 8, 4)

        elif plantilla_id == "flor":
            # Maceta
            cls._line(g, 27, 38, 45, 38)
            cls._line(g, 27, 38, 30, 48)
            cls._line(g, 45, 38, 42, 48)
            cls._line(g, 30, 48, 42, 48)
            # Tallo
            cls._rect(g, 35, 22, 3, 17)
            # Hojas
            cls._ellipse(g, 28, 31, 6, 3)
            cls._ellipse(g, 44, 31, 6, 3)
            # 6 pétalos grandes alrededor del centro
            cx, cy = 36, 16
            for k in range(6):
                ang = k * math.pi / 3.0
                px = int(round(cx + math.cos(ang) * 9))
                py = int(round(cy + math.sin(ang) * 9))
                cls._circle(g, px, py, 5)
            # Centro limpio de la flor
            for yy in range(cy - 4, cy + 5):
                for xx in range(cx - 4, cx + 5):
                    if (xx - cx) ** 2 + (yy - cy) ** 2 <= 18:
                        cls._put(g, xx, yy, ".")
            cls._circle(g, cx, cy, 5)

        elif plantilla_id == "mariposa":
            cx, cy = 36, 26
            # Alas superiores e inferiores grandes
            cls._ellipse(g, cx - 15, cy - 8, 13, 10)
            cls._ellipse(g, cx + 15, cy - 8, 13, 10)
            cls._ellipse(g, cx - 12, cy + 9, 10, 8)
            cls._ellipse(g, cx + 12, cy + 9, 10, 8)
            # Detalles circulares dentro de las alas
            cls._circle(g, cx - 16, cy - 8, 4)
            cls._circle(g, cx + 16, cy - 8, 4)
            cls._circle(g, cx - 12, cy + 9, 3)
            cls._circle(g, cx + 12, cy + 9, 3)
            # Cuerpo central alargado
            for yy in range(cy - 12, cy + 14):
                for xx in range(cx - 2, cx + 3):
                    cls._put(g, xx, yy, ".")
            cls._ellipse(g, cx, cy, 3, 13)
            # Antenas
            cls._line(g, cx - 1, cy - 13, cx - 7, cy - 20)
            cls._line(g, cx + 1, cy - 13, cx + 7, cy - 20)
            cls._circle(g, cx - 7, cy - 20, 1)
            cls._circle(g, cx + 7, cy - 20, 1)

        elif plantilla_id == "perrito":
            # Cabeza y hocico estilo perrito del cuaderno
            cls._ellipse(g, 34, 21, 14, 10)
            # Oreja grande colgante
            cls._ellipse(g, 22, 24, 5, 9)
            # Nariz y ojo
            cls._circle(g, 48, 19, 2)
            cls._circle(g, 36, 18, 2)
            # Cuerpo sentado y colita
            cls._ellipse(g, 31, 37, 11, 9)
            cls._line(g, 19, 36, 14, 31)
            # Collar
            cls._rect(g, 27, 29, 11, 3)
            # Corazón arriba derecha
            cls._circle(g, 56, 12, 3)
            cls._circle(g, 61, 12, 3)
            cls._line(g, 53, 14, 58, 20)
            cls._line(g, 64, 14, 58, 20)

        elif plantilla_id == "cohete":
            # Cuerpo del cohete
            cls._rect(g, 29, 15, 14, 22)
            # Punta triangular
            cls._line(g, 29, 15, 36, 5)
            cls._line(g, 36, 5, 42, 15)
            # Ventanilla redonda
            cls._circle(g, 36, 23, 4)
            # Aletas laterales
            cls._line(g, 29, 28, 21, 37)
            cls._line(g, 21, 37, 29, 37)
            cls._line(g, 42, 28, 50, 37)
            cls._line(g, 50, 37, 42, 37)
            # Flama abajo
            cls._line(g, 31, 37, 36, 47)
            cls._line(g, 40, 37, 36, 47)
            # Estrellas y planeta
            cls._circle(g, 14, 14, 5)
            cls._line(g, 7, 14, 21, 14)
            for sx, sy in ((58, 12), (56, 30), (14, 36)):
                cls._line(g, sx - 2, sy, sx + 2, sy)
                cls._line(g, sx, sy - 2, sx, sy + 2)

        elif plantilla_id == "portal":
            cx, cy = 36, 26
            for rad in (21, 15, 9, 4):
                cls._circle(g, cx, cy, rad)
            # Rayos / estrellas alrededor
            for k in range(8):
                ang = k * math.pi / 4.0
                sx = int(round(cx + math.cos(ang) * 25))
                sy = int(round(cy + math.sin(ang) * 22))
                cls._circle(g, sx, sy, 2)

        return g

    @classmethod
    def nombre_de(cls, plantilla_id: str) -> str:
        for pid, nombre, _ in cls.CATALOGO:
            if pid == plantilla_id:
                return nombre
        return "Dibujo Libre"
