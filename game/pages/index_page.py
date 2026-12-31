# -*- coding: utf-8 -*-
"""
Hoja de Índice Visual de La Libreta Mágica de Itzel.

Permite ver de un vistazo todas las actividades (Arte, Mate, Datos, Ciencias),
cuáles ya tienen sello azul de '¡BUEN TRABAJO!' y saltar instantáneamente a cualquiera
usando la transición elegida (Hoja o Portal Mágico).
"""

from __future__ import annotations

from typing import Dict
import pygame

from config import PAGE_LEFT, PAGE_TOP, PAGE_W
from game.input_mgr import InputFrame
from game.pages.base import PaginaBase


class PaginaIndice(PaginaBase):
    """Índice navegable de 2 columnas con badges de categoría y sellos."""

    page_id = "indice"
    titulo = "Índice de mi Libreta"
    categoria = "ÍNDICE"
    descripcion_indice = "Mapa de todas las hojas"

    def __init__(self, app) -> None:
        super().__init__(app)
        self.sel: int = 0

    def _destinos(self):
        # Todas las hojas interactivas excluyendo portada e índice
        return [(i, p) for i, p in enumerate(self.app.paginas) if i >= 2]

    def footer_hints(self) -> str:
        return "D-Pad: Elegir hoja  |  A: Abrir hoja  |  B: Portada  |  L2: Hoja/Portal"

    def handle_input(self, frame: InputFrame) -> None:
        destinos = self._destinos()
        n = len(destinos)
        if n == 0:
            return
        cols = 2
        if frame.dx != 0:
            self.sel = (self.sel + frame.dx) % n
            self.app.audio.play("click")
        if frame.dy != 0:
            self.sel = (self.sel + frame.dy * cols) % n
            self.app.audio.play("click")
        if frame.a:
            target_idx = destinos[self.sel][0]
            self.app.ir_a_pagina(target_idx, direccion=1)
        elif frame.b:
            self.app.ir_a_pagina(0, direccion=-1)

    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        ui = self.app.ui
        destinos = self._destinos()

        intro = ui.font(16, bold=True).render(
            "Elige cualquier hoja de tu cuaderno o pasa páginas con L1 y R1:",
            True,
            theme["ink"],
        )
        surf.blit(intro, (PAGE_LEFT + 22, PAGE_TOP + 8))

        cols = 2
        card_w = (PAGE_W - 44) // 2
        card_h = 68
        start_x = PAGE_LEFT + 20
        start_y = PAGE_TOP + 36
        gap_x = 12
        gap_y = 10

        cat_colors = {
            "ARTE": (232, 82, 152),
            "MATE": (52, 146, 224),
            "DATOS": (46, 178, 138),
            "CIENCIA": (152, 92, 214),
        }

        for i, (page_idx, page) in enumerate(destinos):
            r = i // cols
            c = i % cols
            rect = pygame.Rect(
                start_x + c * (card_w + gap_x),
                start_y + r * (card_h + gap_y),
                card_w,
                card_h,
            )
            is_sel = i == self.sel
            done = self.app.progreso.tiene_sello(page.page_id)
            bg = theme["accent"] if is_sel else (255, 254, 249)
            border = (255, 224, 92) if is_sel else theme["card_border"]
            ui.draw_card(surf, rect, bg, border, 3 if is_sel else 2, 11)

            # Badge de categoría
            bcol = (255, 255, 255) if is_sel else cat_colors.get(page.categoria, theme["accent2"])
            btfg = theme["accent"] if is_sel else (255, 255, 255)
            badge = ui.font(11, bold=True).render(page.categoria, True, btfg)
            brect = pygame.Rect(rect.x + 8, rect.y + 8, badge.get_width() + 10, 18)
            pygame.draw.rect(surf, bcol, brect, border_radius=6)
            surf.blit(badge, (brect.x + 5, brect.y + 2))

            # Número de hoja y sello completado
            fg_main = (255, 255, 255) if is_sel else theme["ink"]
            fg_sub = (255, 236, 246) if is_sel else theme["muted"]
            num_s = ui.font(13, bold=True).render(f"#{page_idx - 1}", True, fg_sub)
            surf.blit(num_s, (rect.right - num_s.get_width() - (32 if done else 10), rect.y + 8))

            if done:
                pygame.draw.circle(surf, (44, 118, 214) if not is_sel else (255, 232, 102), (rect.right - 16, rect.y + 18), 10, 2)
                chk = ui.font(12, bold=True).render("✓", True, (44, 118, 214) if not is_sel else (255, 232, 102))
                surf.blit(chk, (rect.right - 16 - chk.get_width() // 2, rect.y + 18 - chk.get_height() // 2))

            t_surf = ui.font(14, bold=True).render(page.titulo, True, fg_main)
            d_surf = ui.font(11).render(page.descripcion_indice, True, fg_sub)
            surf.blit(t_surf, (rect.x + 10, rect.y + 30))
            surf.blit(d_surf, (rect.x + 10, rect.y + 49))
