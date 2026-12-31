# -*- coding: utf-8 -*-
"""
Portada personalizada de 'La Libreta Mágica de Itzel' (Hoja 0).

Reproduce el espíritu de su cuaderno turquesa con espiral rosa, etiqueta escolar
(Niños Héroes de Chapultepec · Guadalupe Itzel Aragón Castillo · 5° B),
mariposas animadas, su avatar con lentes magenta y un portal decorativo.
"""

from __future__ import annotations

import math
from typing import Dict, List, Tuple
import pygame

from config import (
    RAINBOW_STRIPES,
    SCHOOL_NAME,
    SCREEN_H,
    SCREEN_W,
    SPIRAL_W,
    STUDENT_GRADE,
    STUDENT_NAME,
    SUBJECT_NAME,
    THEMES,
)
from game.input_mgr import InputFrame
from game.pages.base import PaginaBase


class PaginaPortada(PaginaBase):
    """Portada interactiva del cuaderno con accesos directos y personalización."""

    page_id = "portada"
    titulo = "Portada"
    categoria = "PORTADA"
    descripcion_indice = "Portada de la libreta de Itzel"
    es_portada = True
    con_cuadricula = False

    MENU_OPCIONES: Tuple[Tuple[str, str], ...] = (
        ("mult_dec", "Multiplicación con Decimales (5 Niveles ★)"),
        ("dibujo", "Estudio de Dibujo (Objetos + Imprimir)"),
        ("galeria", "Mis Dibujos Guardados (Galería)"),
        ("indice", "Ver Índice de Todas las Hojas"),
        ("transicion", "Cambio de Hoja: "),
    )

    def __init__(self, app) -> None:
        super().__init__(app)
        self.sel: int = 0

    def footer_hints(self) -> str:
        return "↑/↓: Elegir  |  A: Entrar  |  R1: Abrir  |  L2: Hoja/Portal  |  R2: Color"

    def handle_input(self, frame: InputFrame) -> None:
        if frame.dy != 0:
            self.sel = (self.sel + frame.dy) % len(self.MENU_OPCIONES)
            self.app.audio.play("click")
        if frame.a:
            key = self.MENU_OPCIONES[self.sel][0]
            if key == "mult_dec":
                self.app.ir_a_pagina_id("multiplicacion_decimal")
            elif key == "dibujo":
                self.app.abrir_estudio_dibujo("objetos")
            elif key == "galeria":
                self.app.abrir_estudio_dibujo("galeria")
            elif key == "indice":
                self.app.ir_a_pagina(1, direccion=1)
            elif key == "transicion":
                self.app.alternar_transicion()

    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        ui = self.app.ui
        surf.fill(theme["desk_bg"])

        # Pasta dura turquesa / temática del cuaderno
        cover = pygame.Rect(SPIRAL_W - 6, 10, SCREEN_W - SPIRAL_W - 6, SCREEN_H - 20)
        pygame.draw.rect(surf, (18, 32, 42), cover.move(5, 6), border_radius=18)
        pygame.draw.rect(surf, theme["cover_bg"], cover, border_radius=18)
        pygame.draw.rect(surf, (255, 255, 255), cover, 3, border_radius=18)

        # Franjas arcoíris onduladas en el borde derecho (como su portada de Saberes!)
        for idx, col in enumerate(RAINBOW_STRIPES):
            x_base = cover.right - 14 - idx * 8
            pts = []
            for y in range(cover.top + 16, cover.bottom - 16, 18):
                wave = int(math.sin(y * 0.03 + self.tiempo * 1.4 + idx * 0.4) * 5)
                pts.append((x_base + wave, y))
            if len(pts) > 1:
                pygame.draw.lines(surf, col, False, pts, 6)

        # Espiral rosa a la izquierda
        for ry in range(30, SCREEN_H - 20, 28):
            pygame.draw.circle(surf, theme["spiral_hole"], (SPIRAL_W + 6, ry), 5)
            pygame.draw.arc(
                surf,
                theme["spiral_ring"],
                pygame.Rect(4, ry - 9, SPIRAL_W + 4, 18),
                math.radians(-40),
                math.radians(220),
                4,
            )

        # Etiqueta escolar blanca arriba derecha (igual a su cuaderno real)
        label_rect = pygame.Rect(cover.x + 26, 26, 560, 102)
        ui.draw_card(surf, label_rect, (255, 253, 248), theme["cover_accent"], 3, 16)
        t_top = ui.font(14, bold=True).render(f"ESCUELA: {SCHOOL_NAME.upper()}", True, theme["accent2"])
        t_name = ui.font(25, bold=True).render("LA LIBRETA MÁGICA DE ITZEL", True, theme["cover_accent"])
        t_sub = ui.font(13, bold=True).render(
            f"{STUDENT_NAME} · {STUDENT_GRADE} · {SUBJECT_NAME}",
            True,
            theme["ink"],
        )
        surf.blit(t_top, (label_rect.centerx - t_top.get_width() // 2, label_rect.y + 10))
        surf.blit(t_name, (label_rect.centerx - t_name.get_width() // 2, label_rect.y + 34))
        surf.blit(t_sub, (label_rect.centerx - t_sub.get_width() // 2, label_rect.y + 72))

        # Escena central: Portal mágico giratorio detrás + Avatar de Itzel + Perrito + Mariposas
        center_x = cover.x + 300
        center_y = 248
        # Anillos del portal detrás del avatar
        for r_i, rad in enumerate((96, 82, 68)):
            c = theme["portal_a"] if r_i % 2 == 0 else theme["portal_b"]
            pygame.draw.circle(surf, c, (center_x, center_y), rad, 4)
        pygame.draw.circle(surf, (255, 252, 244), (center_x, center_y), 63)

        # Estrellas orbitando el portal
        for k in range(6):
            ang = self.tiempo * 1.1 + k * (2.0 * math.pi / 6.0)
            sx = int(center_x + math.cos(ang) * 98)
            sy = int(center_y + math.sin(ang) * 98)
            ui.draw_star(surf, sx, sy, 8, (255, 224, 92))

        # Avatar de Itzel (con sus lentes magenta y moño)
        ui.draw_itzel_avatar(surf, center_x, center_y, scale=1.22, phase=self.tiempo)

        # Perrito blanco tierno a la izquierda + Mariposas a los lados
        ui.draw_puppy_buddy(surf, cover.x + 115, 275, scale=1.15)
        ui.draw_butterfly(surf, cover.x + 110, 185, (242, 114, 178), 18, self.tiempo)
        ui.draw_butterfly(surf, cover.x + 485, 195, (152, 92, 214), 19, self.tiempo + 1.2)
        ui.draw_butterfly(surf, cover.x + 495, 285, (74, 198, 224), 15, self.tiempo + 2.4)

        # Resumen de progreso (sellos y estrellas)
        sellos = len(self.app.progreso.perfil.sellos_obtenidos)
        estrellas = self.app.progreso.perfil.estrellas_totales
        stats_rect = pygame.Rect(cover.x + 74, 356, 456, 36)
        ui.draw_card(surf, stats_rect, (255, 252, 240), theme["cover_trim"], 2, 12)
        st = ui.font(16, bold=True).render(
            f"★ Estrellas: {estrellas}   |   Sellos '¡Buen Trabajo!': {sellos}",
            True,
            theme["ink"],
        )
        surf.blit(st, (stats_rect.centerx - st.get_width() // 2, stats_rect.centery - st.get_height() // 2))

        # Menú principal sobre la portada
        menu_y = 404
        for idx, (key, base_label) in enumerate(self.MENU_OPCIONES):
            rect = pygame.Rect(cover.x + 68, menu_y + idx * 50, 470, 42)
            label = base_label
            if key == "transicion":
                modo = self.app.transiciones.modo
                label += "Portal Mágico ★" if modo == "portal" else "Vuelta de Hoja ▸"
            elif key == "tema":
                label += str(THEMES[self.app.progreso.perfil.tema_idx]["name"])

            is_sel = idx == self.sel
            bg = theme["cover_accent"] if is_sel else (255, 253, 246)
            fg = (255, 255, 255) if is_sel else theme["ink"]
            border = (255, 232, 102) if is_sel else theme["card_border"]
            ui.draw_card(surf, rect, bg, border, 3 if is_sel else 2, 12)

            prefix = "▶ " if is_sel else "   "
            txt = ui.font(18, bold=True).render(prefix + label, True, fg)
            surf.blit(txt, (rect.x + 16, rect.centery - txt.get_height() // 2))

        # Pie de portada
        ui.draw_footer(surf, theme, self.footer_hints())
