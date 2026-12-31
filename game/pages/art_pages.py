# -*- coding: utf-8 -*-
"""
Páginas de ARTE Y DIBUJO personalizadas para Itzel:
1. `PaginaDibujoLibre`: Estudio de dibujo en la hoja de libreta (12 colores, 3 grosores,
   borrador, bote de pintura, 5 sellos dibujables, deshacer y guardado automático en JSON).
2. `PaginaCuadriculaPixel`: Copia y colorea en cuadrícula 7×7 (A-G / 1-7) inspirada en
   su hoja de Día de Muertos (Calaverita, Flor de Cempasúchil, Vela, Mariposa, Portal).
3. `PaginaColoreaPorResultado`: 3 hojas de 'Resuelve y Colorea' de su cuaderno:
   - Planeta Extraño (Aliens, OVNI y Sol)
   - Vitral Geométrico estilo Frida (identifica figuras y colorea)
   - Artista con Lápiz Gigante (multiplica y colorea)
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple
import pygame

from config import COLOR_BY_ID, COLOR_PALETTE, PAGE_BOTTOM, PAGE_LEFT, PAGE_RIGHT, PAGE_TOP, PAGE_W
from game.curriculum import RepositorioTemario
from game.input_mgr import InputFrame
from game.models import PatronCuadricula, ZonaMosaico
from game.pages.base import PaginaBase


# ==============================================================================
# 1. ESTUDIO DE DIBUJO LIBRE DE ITZEL
# ==============================================================================
class PaginaDibujoLibre(PaginaBase):
    """Lienzo de dibujo pixel/pincel fluido con paleta de 12 colores, sellos y auto-guardado."""

    page_id = "dibujo_libre"
    titulo = "Estudio de Dibujo de Itzel"
    categoria = "ARTE"
    descripcion_indice = "Dibuja libre con colores y sellos"

    GRID_COLS = 44
    GRID_ROWS = 32
    CELL = 13  # 44*13 = 572px ancho, 32*13 = 416px alto

    STAMPS = ("Pincel", "Borrador", "Estrella", "Corazón", "Mariposa", "Relleno")

    def __init__(self, app) -> None:
        super().__init__(app)
        self.grid: List[List[str]] = [["." for _ in range(self.GRID_COLS)] for _ in range(self.GRID_ROWS)]
        self.history: List[List[List[str]]] = []
        self.cx: float = self.GRID_COLS / 2.0
        self.cy: float = self.GRID_ROWS / 2.0
        self.color_idx: int = 8  # Rosa por defecto
        self.brush_size: int = 1  # 1, 2 o 3
        self.tool_idx: int = 0  # Índice en STAMPS
        self.mostrar_guia: bool = True
        self._dirty: bool = False
        self._stroke_saved: bool = False
        self._trazos_hechos: int = 0

    def footer_hints(self) -> str:
        return "Stick/D-Pad: Pincel | A: Pintar | X: Color | Y: Herramienta | B: Deshacer | SEL: Grosor"

    def _canvas_origin(self) -> Tuple[int, int]:
        w = self.GRID_COLS * self.CELL
        x = PAGE_LEFT + (PAGE_W - w) // 2 + 4
        y = PAGE_TOP + 68
        return x, y

    def _snapshot(self) -> None:
        if len(self.history) >= 18:
            self.history.pop(0)
        self.history.append([row[:] for row in self.grid])

    def _paint_cell(self, gx: int, gy: int, color_id: str) -> None:
        rad = self.brush_size - 1
        for dy in range(-rad, rad + 1):
            for dx in range(-rad, rad + 1):
                nx, ny = gx + dx, gy + dy
                if 0 <= nx < self.GRID_COLS and 0 <= ny < self.GRID_ROWS:
                    if dx * dx + dy * dy <= rad * rad + 1:
                        self.grid[ny][nx] = color_id
                        self._dirty = True

    def _apply_stamp(self, gx: int, gy: int, stamp_name: str, color_id: str) -> None:
        patterns = {
            "Estrella": [
                "..X..",
                "..X..",
                "XXXXX",
                ".XXX.",
                "X...X",
            ],
            "Corazón": [
                ".X.X.",
                "XXXXX",
                "XXXXX",
                ".XXX.",
                "..X..",
            ],
            "Mariposa": [
                "XX.XX",
                "XXXXX",
                ".XXX.",
                "XXXXX",
                "XX.XX",
            ],
        }
        pat = patterns.get(stamp_name)
        if not pat:
            return
        oy = len(pat) // 2
        ox = len(pat[0]) // 2
        for r, row in enumerate(pat):
            for c, ch in enumerate(row):
                if ch == "X":
                    nx, ny = gx + c - ox, gy + r - oy
                    if 0 <= nx < self.GRID_COLS and 0 <= ny < self.GRID_ROWS:
                        self.grid[ny][nx] = color_id
                        self._dirty = True

    def _flood_fill(self, gx: int, gy: int, new_color: str) -> None:
        if not (0 <= gx < self.GRID_COLS and 0 <= gy < self.GRID_ROWS):
            return
        target = self.grid[gy][gx]
        if target == new_color:
            return
        stack = [(gx, gy)]
        visited = set()
        while stack:
            x, y = stack.pop()
            if (x, y) in visited:
                continue
            visited.add((x, y))
            if self.grid[y][x] != target:
                continue
            self.grid[y][x] = new_color
            self._dirty = True
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < self.GRID_COLS and 0 <= ny < self.GRID_ROWS and (nx, ny) not in visited:
                    stack.append((nx, ny))

    def on_leave(self) -> None:
        if self._dirty:
            self.app.progreso.actualizar_estado_pagina(self.page_id, self.to_dict())
            self._dirty = False

    def handle_input(self, frame: InputFrame) -> None:
        # Cambiar color con X
        if frame.x:
            self.color_idx = (self.color_idx + 1) % len(COLOR_PALETTE)
            self.app.audio.play("click")
            cname = COLOR_PALETTE[self.color_idx]["name"]
            self.app.ui.mostrar_aviso(f"Color: {cname}", COLOR_PALETTE[self.color_idx]["rgb"], 0.9)

        # Cambiar herramienta / sello con Y
        if frame.y:
            self.tool_idx = (self.tool_idx + 1) % len(self.STAMPS)
            self.app.audio.play("click")
            self.app.ui.mostrar_aviso(f"Herramienta: {self.STAMPS[self.tool_idx]}", (128, 86, 214), 1.0)

        # Cambiar grosor con SELECT
        if frame.select_btn:
            self.brush_size = (self.brush_size % 3) + 1
            self.app.audio.play("click")
            self.app.ui.mostrar_aviso(f"Grosor de pincel: {self.brush_size}", (40, 156, 182), 0.9)

        # Deshacer con B
        if frame.b and self.history:
            self.grid = self.history.pop()
            self._dirty = True
            self.app.audio.play("retry")
            self.app.ui.mostrar_aviso("Trazo deshecho", (140, 110, 160), 0.8)

        # Movimiento fluido continuo con stick o D-Pad
        speed = 18.0 / 60.0
        if abs(frame.raw_dx) > 0.05 or abs(frame.raw_dy) > 0.05:
            self.cx = max(0.0, min(self.GRID_COLS - 1.0, self.cx + frame.raw_dx * speed))
            self.cy = max(0.0, min(self.GRID_ROWS - 1.0, self.cy + frame.raw_dy * speed))
        elif frame.dx != 0 or frame.dy != 0:
            self.cx = max(0.0, min(self.GRID_COLS - 1.0, self.cx + frame.dx))
            self.cy = max(0.0, min(self.GRID_ROWS - 1.0, self.cy + frame.dy))

        gx, gy = int(round(self.cx)), int(round(self.cy))
        tool = self.STAMPS[self.tool_idx]
        cur_color = str(COLOR_PALETTE[self.color_idx]["id"])

        if frame.a and not self._stroke_saved:
            self._snapshot()
            self._stroke_saved = True

        if tool in ("Pincel", "Borrador"):
            if frame.a_held:
                self._paint_cell(gx, gy, "." if tool == "Borrador" else cur_color)
                if frame.a:
                    self.app.audio.play("paint")
                    self._trazos_hechos += 1
                    if self._trazos_hechos == 6 and not self.app.progreso.tiene_sello(self.page_id):
                        self.marcar_completada("¡ARTISTA ITZEL! ★")
            else:
                if self._stroke_saved and self._dirty:
                    self.app.progreso.actualizar_estado_pagina(self.page_id, self.to_dict())
                    self._dirty = False
                self._stroke_saved = False
        else:
            if frame.a:
                if tool == "Relleno":
                    self._flood_fill(gx, gy, cur_color)
                else:
                    self._apply_stamp(gx, gy, tool, cur_color)
                self.app.audio.play("paint")
                self.app.progreso.actualizar_estado_pagina(self.page_id, self.to_dict())
                self._dirty = False
                self._trazos_hechos += 1
                if self._trazos_hechos >= 3 and not self.app.progreso.tiene_sello(self.page_id):
                    self.marcar_completada("¡ARTISTA ITZEL! ★")
            if not frame.a_held:
                self._stroke_saved = False

    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        ui = self.app.ui
        ox, oy = self._canvas_origin()

        # Barra superior de paleta de 12 colores + herramienta actual
        pal_rect = pygame.Rect(ox, PAGE_TOP + 8, self.GRID_COLS * self.CELL, 52)
        ui.draw_card(surf, pal_rect, theme["card_bg"], theme["card_border"], 2, 10)

        for idx, c in enumerate(COLOR_PALETTE):
            cx = pal_rect.x + 20 + idx * 32
            cy = pal_rect.y + 26
            is_sel = idx == self.color_idx
            pygame.draw.circle(surf, c["rgb"], (cx, cy), 13 if is_sel else 10)
            if is_sel:
                pygame.draw.circle(surf, (34, 42, 60), (cx, cy), 15, 3)
                pygame.draw.circle(surf, (255, 255, 255), (cx, cy), 13, 1)

        tool_lbl = f"{self.STAMPS[self.tool_idx]} (G{self.brush_size})"
        t_surf = ui.font(15, bold=True).render(tool_lbl, True, theme["accent"])
        surf.blit(t_surf, (pal_rect.right - t_surf.get_width() - 12, pal_rect.centery - t_surf.get_height() // 2))

        # Lienzo blanco de dibujo
        canvas_rect = pygame.Rect(ox, oy, self.GRID_COLS * self.CELL, self.GRID_ROWS * self.CELL)
        pygame.draw.rect(surf, (255, 255, 255), canvas_rect)
        pygame.draw.rect(surf, theme["card_border"], canvas_rect, 2)

        for r in range(self.GRID_ROWS):
            ry = oy + r * self.CELL
            for c in range(self.GRID_COLS):
                cid = self.grid[r][c]
                rx = ox + c * self.CELL
                if cid != ".":
                    col = COLOR_BY_ID.get(cid, (232, 82, 152))
                    pygame.draw.rect(surf, col, (rx, ry, self.CELL, self.CELL))
                elif self.mostrar_guia:
                    pygame.draw.rect(surf, (238, 243, 248), (rx, ry, self.CELL, self.CELL), 1)

        # Cursor del pincel (lápiz con el color activo)
        gx, gy = int(round(self.cx)), int(round(self.cy))
        px = ox + gx * self.CELL + self.CELL // 2
        py = oy + gy * self.CELL + self.CELL // 2
        cur_rgb = COLOR_PALETTE[self.color_idx]["rgb"]
        rad = self.brush_size * (self.CELL // 2) + 2
        pygame.draw.circle(surf, cur_rgb, (px, py), rad, 3)
        pygame.draw.circle(surf, (30, 36, 52), (px, py), rad + 2, 1)

        # Nota motivadora debajo del lienzo
        note = ui.font(14, bold=True).render(
            "Tus dibujos se guardan solitos en tu libreta al pintar o cambiar de hoja ★",
            True,
            theme["muted"],
        )
        surf.blit(note, (canvas_rect.centerx - note.get_width() // 2, canvas_rect.bottom + 10))

    def to_dict(self) -> Dict[str, Any]:
        # Guardamos en formato compacto por filas separadas con coma
        return {"grid": [",".join(row) for row in self.grid]}

    def from_dict(self, data: Dict[str, Any]) -> None:
        rows = data.get("grid")
        if isinstance(rows, list) and len(rows) == self.GRID_ROWS:
            parsed: List[List[str]] = []
            for row_s in rows:
                cells = str(row_s).split(",")
                if len(cells) == self.GRID_COLS:
                    parsed.append(cells)
            if len(parsed) == self.GRID_ROWS:
                self.grid = parsed


# ==============================================================================
# 2. COPIA Y COLOREA EN CUADRÍCULA 7×7 (A–G / 1–7) — DÍA DE MUERTOS Y MARIPOSA
# ==============================================================================
class PaginaCuadriculaPixel(PaginaBase):
    """Reproduce el ejercicio de copiar figuras en cuadrícula 7x7 de la libreta de Itzel."""

    page_id = "cuadricula_pixel"
    titulo = "Copia en Cuadrícula 7×7"
    categoria = "ARTE"
    descripcion_indice = "Calaverita, Flor, Vela y Mariposa"

    def __init__(self, app) -> None:
        super().__init__(app)
        self.patrones: List[PatronCuadricula] = RepositorioTemario.patrones_pixel_7x7()
        self.patron_idx: int = 0
        self.grids_usuario: Dict[str, List[List[str]]] = {
            p.id: [["." for _ in range(7)] for _ in range(7)] for p in self.patrones
        }
        self.cur_r: int = 0
        self.cur_c: int = 0
        self.color_sel_idx: int = 0

    def footer_hints(self) -> str:
        return "D-Pad: Cuadro | A: Pintar | B: Borrar | X: Color | Y: Siguiente Dibujo"

    @property
    def patron(self) -> PatronCuadricula:
        return self.patrones[self.patron_idx]

    @property
    def colores_disponibles(self) -> List[str]:
        return list(self.patron.leyenda.values())

    def _porcentaje_coincidencia(self) -> Tuple[int, int]:
        p = self.patron
        ug = self.grids_usuario[p.id]
        total_pintados = 0
        correctos = 0
        errores = 0
        for r in range(7):
            for c in range(7):
                ch = p.filas[r][c]
                esperado = "." if ch == "." else p.leyenda[ch]
                if esperado != ".":
                    total_pintados += 1
                    if ug[r][c] == esperado:
                        correctos += 1
                elif ug[r][c] != ".":
                    errores += 1
        return max(0, correctos - errores), max(1, total_pintados)

    def handle_input(self, frame: InputFrame) -> None:
        if frame.dx != 0:
            self.cur_c = (self.cur_c + frame.dx) % 7
            self.app.audio.play("click")
        if frame.dy != 0:
            self.cur_r = (self.cur_r + frame.dy) % 7
            self.app.audio.play("click")

        if frame.x:
            self.color_sel_idx = (self.color_sel_idx + 1) % len(self.colores_disponibles)
            self.app.audio.play("click")

        if frame.y:
            self.patron_idx = (self.patron_idx + 1) % len(self.patrones)
            self.color_sel_idx = 0
            self.app.audio.play("click")

        ug = self.grids_usuario[self.patron.id]
        if frame.a:
            cid = self.colores_disponibles[self.color_sel_idx]
            ug[self.cur_r][self.cur_c] = "." if ug[self.cur_r][self.cur_c] == cid else cid
            self.app.audio.play("paint")
            self.app.progreso.actualizar_estado_pagina(self.page_id, self.to_dict())
            ok, tot = self._porcentaje_coincidencia()
            if ok == tot:
                self.marcar_completada("¡COPIA PERFECTA, ITZEL!")
        elif frame.b:
            ug[self.cur_r][self.cur_c] = "."
            self.app.audio.play("click")
            self.app.progreso.actualizar_estado_pagina(self.page_id, self.to_dict())

    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        ui = self.app.ui
        p = self.patron
        ug = self.grids_usuario[p.id]

        # Banner de título del dibujo actual
        top_box = pygame.Rect(PAGE_LEFT + 18, PAGE_TOP + 8, PAGE_W - 36, 56)
        ui.draw_card(surf, top_box, theme["card_bg"], theme["card_border"], 2, 10)
        t1 = ui.font(20, bold=True).render(f"Dibujo {self.patron_idx + 1}/{len(self.patrones)}: {p.titulo}", True, theme["accent"])
        t2 = ui.font(14).render(p.subtitulo, True, theme["muted"])
        surf.blit(t1, (top_box.x + 14, top_box.y + 6))
        surf.blit(t2, (top_box.x + 14, top_box.y + 32))

        ok, tot = self._porcentaje_coincidencia()
        pct = int(100 * ok / tot)
        pr = ui.font(18, bold=True).render(f"{pct}%", True, theme["success"] if pct == 100 else theme["accent2"])
        surf.blit(pr, (top_box.right - pr.get_width() - 16, top_box.centery - pr.get_height() // 2))

        # Dos cuadrículas 7x7 lado a lado: MODELO (izq) y TU DIBUJO (der)
        cell = 38
        grid_px = 7 * cell
        left_x = PAGE_LEFT + 34
        right_x = PAGE_RIGHT - grid_px - 20
        gy = PAGE_TOP + 108

        lbl_l = ui.font(16, bold=True).render("MODELO A COPIAR", True, theme["ink"])
        lbl_r = ui.font(16, bold=True).render("TU CUADRÍCULA", True, theme["accent"])
        surf.blit(lbl_l, (left_x + (grid_px - lbl_l.get_width()) // 2, gy - 34))
        surf.blit(lbl_r, (right_x + (grid_px - lbl_r.get_width()) // 2, gy - 34))

        cols_hdr = "ABCDEFG"
        for gx_base, is_user in ((left_x, False), (right_x, True)):
            # Letras A-G arriba y números 1-7 izquierda
            for c in range(7):
                ch_s = ui.font(13, bold=True).render(cols_hdr[c], True, theme["muted"])
                surf.blit(ch_s, (gx_base + c * cell + cell // 2 - ch_s.get_width() // 2, gy - 17))
            for r in range(7):
                num_s = ui.font(13, bold=True).render(str(r + 1), True, theme["muted"])
                surf.blit(num_s, (gx_base - 16, gy + r * cell + cell // 2 - num_s.get_height() // 2))

            for r in range(7):
                for c in range(7):
                    rect = pygame.Rect(gx_base + c * cell, gy + r * cell, cell, cell)
                    if not is_user:
                        ch = p.filas[r][c]
                        cid = "." if ch == "." else p.leyenda[ch]
                    else:
                        cid = ug[r][c]
                    fill = (255, 255, 255) if cid == "." else COLOR_BY_ID.get(cid, (232, 82, 152))
                    pygame.draw.rect(surf, fill, rect)
                    pygame.draw.rect(surf, (150, 168, 190), rect, 1)

                    if is_user and r == self.cur_r and c == self.cur_c:
                        pygame.draw.rect(surf, (255, 212, 48), rect, 4)
                        pygame.draw.rect(surf, (38, 46, 68), rect.inflate(-6, -6), 2)

        # Paleta de colores del dibujo debajo
        pal_box = pygame.Rect(PAGE_LEFT + 18, gy + grid_px + 20, PAGE_W - 36, 74)
        ui.draw_card(surf, pal_box, theme["card_bg"], theme["card_border"], 2, 12)
        p_lbl = ui.font(15, bold=True).render("Colores de este dibujo (pulsa X para cambiar):", True, theme["ink"])
        surf.blit(p_lbl, (pal_box.x + 14, pal_box.y + 8))

        cols_list = self.colores_disponibles
        for i, cid in enumerate(cols_list):
            bx = pal_box.x + 22 + i * 145
            by = pal_box.y + 34
            is_sel = i == self.color_sel_idx
            brect = pygame.Rect(bx, by, 132, 32)
            bg = theme["accent"] if is_sel else (255, 255, 255)
            fg = (255, 255, 255) if is_sel else theme["ink"]
            ui.draw_card(surf, brect, bg, (255, 224, 92) if is_sel else theme["card_border"], 2, 8)
            pygame.draw.circle(surf, COLOR_BY_ID[cid], (brect.x + 18, brect.centery), 10)
            pygame.draw.circle(surf, (40, 48, 66), (brect.x + 18, brect.centery), 10, 1)
            cname = cid.replace("_", " ").title()
            ns = ui.font(14, bold=True).render(cname, True, fg)
            surf.blit(ns, (brect.x + 36, brect.centery - ns.get_height() // 2))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "grids": {pid: [",".join(row) for row in g] for pid, g in self.grids_usuario.items()},
        }

    def from_dict(self, data: Dict[str, Any]) -> None:
        raw = data.get("grids", {})
        if isinstance(raw, dict):
            for pid, rows in raw.items():
                if pid in self.grids_usuario and isinstance(rows, list) and len(rows) == 7:
                    parsed = [str(r).split(",") for r in rows]
                    if all(len(r) == 7 for r in parsed):
                        self.grids_usuario[pid] = parsed


# ==============================================================================
# 3. RESUELVE Y COLOREA (PLANETA EXTRAÑO, VITRAL FRIDA, ARTISTA CON LÁPIZ)
# ==============================================================================
class PaginaColoreaPorResultado(PaginaBase):
    """Hoja interactiva donde cada respuesta correcta colorea una región de la obra."""

    categoria = "ARTE"

    def __init__(self, app, escena: str) -> None:
        super().__init__(app)
        self.escena = escena  # "planeta", "frida", "artista"
        if escena == "planeta":
            self.page_id = "colorea_planeta"
            self.titulo = "Colorea el Planeta Extraño"
            self.descripcion_indice = "Suma y pinta aliens, OVNI y sol"
            self.zonas: List[ZonaMosaico] = RepositorioTemario.mosaico_planeta()
        elif escena == "frida":
            self.page_id = "colorea_frida"
            self.titulo = "Vitral Geométrico (Frida)"
            self.descripcion_indice = "Identifica figuras y colorea"
            self.zonas = RepositorioTemario.mosaico_frida()
        else:
            self.page_id = "colorea_artista"
            self.titulo = "Multiplica y Colorea (Artista)"
            self.descripcion_indice = "Multiplica y pinta el lápiz gigante"
            self.zonas = RepositorioTemario.mosaico_artista()

        self.pintadas: Dict[str, bool] = {z.zona_id: False for z in self.zonas}
        self.zona_idx: int = 0
        self.opcion_idx: int = 0

    def footer_hints(self) -> str:
        return "←/→: Cambiar zona | ↑/↓: Elegir respuesta | A: ¡Colorear! | L1/R1: Hoja"

    def _color_zona(self, zona_id: str, default: Tuple[int, int, int] = (238, 240, 244)) -> Tuple[int, int, int]:
        if not self.pintadas.get(zona_id, False):
            return default
        for z in self.zonas:
            if z.zona_id == zona_id:
                return COLOR_BY_ID.get(z.color_id, default)
        return default

    def _borde_zona(self, zona_id: str) -> Tuple[Tuple[int, int, int], int]:
        if self.zonas[self.zona_idx].zona_id == zona_id:
            return (255, 198, 32), 4
        return (44, 52, 70), 2

    def handle_input(self, frame: InputFrame) -> None:
        if frame.dx != 0:
            self.zona_idx = (self.zona_idx + frame.dx) % len(self.zonas)
            self.opcion_idx = 0
            self.app.audio.play("click")
        if frame.dy != 0:
            z = self.zonas[self.zona_idx]
            self.opcion_idx = (self.opcion_idx + frame.dy) % len(z.opciones)
            self.app.audio.play("click")

        if frame.a:
            z = self.zonas[self.zona_idx]
            elegida = z.opciones[self.opcion_idx]
            if elegida == z.respuesta_correcta:
                self.pintadas[z.zona_id] = True
                self.app.audio.play("paint")
                self.app.progreso.actualizar_estado_pagina(self.page_id, self.to_dict())
                self.app.ui.mostrar_aviso(f"¡Correcto! Pintaste: {z.etiqueta_clave}", COLOR_BY_ID[z.color_id], 1.3)
                # Avanzar automáticamente a la siguiente zona sin pintar
                if all(self.pintadas.values()):
                    self.marcar_completada("¡OBRA TERMINADA, ITZEL!")
                else:
                    for offset in range(1, len(self.zonas) + 1):
                        cand = (self.zona_idx + offset) % len(self.zonas)
                        if not self.pintadas[self.zonas[cand].zona_id]:
                            self.zona_idx = cand
                            self.opcion_idx = 0
                            break
            else:
                self.app.audio.play("retry")
                self.app.ui.mostrar_aviso("¡Casi! Revisa la cuenta y vuelve a intentar", (220, 82, 96), 1.2)

    def _draw_planeta(self, surf: pygame.Surface, area: pygame.Rect) -> None:
        # Cielo espacial y superficie lunar
        pygame.draw.rect(surf, (246, 249, 255), area, border_radius=12)
        pygame.draw.arc(surf, (130, 146, 172), (area.x - 40, area.bottom - 120, area.width + 80, 180), 0.1, math.pi - 0.1, 3)

        # Sol (arriba derecha)
        sol_c = (area.right - 92, area.y + 68)
        bcol, bw = self._borde_zona("sol")
        pygame.draw.circle(surf, self._color_zona("sol"), sol_c, 36)
        pygame.draw.circle(surf, bcol, sol_c, 36, bw)
        for k in range(8):
            ang = k * math.pi / 4 + self.tiempo * 0.4
            p1 = (sol_c[0] + math.cos(ang) * 42, sol_c[1] + math.sin(ang) * 42)
            p2 = (sol_c[0] + math.cos(ang) * 54, sol_c[1] + math.sin(ang) * 54)
            pygame.draw.line(surf, (238, 184, 48), p1, p2, 3)

        # OVNI (arriba izquierda)
        ovni_x, ovni_y = area.x + 128, area.y + 72
        bcol, bw = self._borde_zona("ovni")
        pygame.draw.ellipse(surf, self._color_zona("ovni"), (ovni_x - 38, ovni_y - 36, 76, 48))
        pygame.draw.ellipse(surf, bcol, (ovni_x - 38, ovni_y - 36, 76, 48), bw)
        pygame.draw.ellipse(surf, (192, 202, 214), (ovni_x - 66, ovni_y - 8, 132, 30))
        pygame.draw.ellipse(surf, (52, 60, 78), (ovni_x - 66, ovni_y - 8, 132, 30), 2)

        # Alien izquierdo (morado + patitas verdes)
        ax1, ay1 = area.x + 115, area.y + 215
        bcol, bw = self._borde_zona("pies_izq")
        pygame.draw.ellipse(surf, self._color_zona("pies_izq"), (ax1 - 44, ay1 + 26, 36, 30))
        pygame.draw.ellipse(surf, self._color_zona("pies_izq"), (ax1 + 8, ay1 + 26, 36, 30))
        pygame.draw.ellipse(surf, bcol, (ax1 - 44, ay1 + 26, 36, 30), bw)
        pygame.draw.ellipse(surf, bcol, (ax1 + 8, ay1 + 26, 36, 30), bw)
        bcol, bw = self._borde_zona("alien_izq")
        pygame.draw.circle(surf, self._color_zona("alien_izq"), (ax1, ay1), 38)
        pygame.draw.circle(surf, bcol, (ax1, ay1), 38, bw)
        pygame.draw.line(surf, (50, 58, 76), (ax1 - 12, ay1 - 34), (ax1 - 24, ay1 - 58), 3)
        pygame.draw.line(surf, (50, 58, 76), (ax1 + 12, ay1 - 34), (ax1 + 24, ay1 - 58), 3)
        pygame.draw.circle(surf, (255, 255, 255), (ax1 - 24, ay1 - 60), 10)
        pygame.draw.circle(surf, (255, 255, 255), (ax1 + 24, ay1 - 60), 10)
        pygame.draw.circle(surf, (38, 44, 60), (ax1 - 24, ay1 - 60), 4)
        pygame.draw.circle(surf, (38, 44, 60), (ax1 + 24, ay1 - 60), 4)

        # Alien central (azul cielo + botas rosas)
        ax2, ay2 = area.centerx, area.y + 195
        bcol, bw = self._borde_zona("botas_cen")
        pygame.draw.ellipse(surf, self._color_zona("botas_cen"), (ax2 - 64, ay2 + 46, 54, 24))
        pygame.draw.ellipse(surf, self._color_zona("botas_cen"), (ax2 + 12, ay2 + 46, 54, 24))
        pygame.draw.ellipse(surf, bcol, (ax2 - 64, ay2 + 46, 54, 24), bw)
        pygame.draw.ellipse(surf, bcol, (ax2 + 12, ay2 + 46, 54, 24), bw)
        bcol, bw = self._borde_zona("alien_cen")
        pygame.draw.circle(surf, self._color_zona("alien_cen"), (ax2, ay2), 52)
        pygame.draw.circle(surf, bcol, (ax2, ay2), 52, bw)
        pygame.draw.circle(surf, (255, 255, 255), (ax2 - 18, ay2 - 10), 10)
        pygame.draw.circle(surf, (255, 255, 255), (ax2 + 18, ay2 - 10), 10)
        pygame.draw.circle(surf, (36, 42, 58), (ax2 - 18, ay2 - 10), 4)
        pygame.draw.circle(surf, (36, 42, 58), (ax2 + 18, ay2 - 10), 4)
        pygame.draw.arc(surf, (36, 42, 58), (ax2 - 22, ay2 + 4, 44, 24), math.pi + 0.2, 2 * math.pi - 0.2, 3)

        # Robot derecho (naranja)
        rx, ry = area.right - 115, area.y + 205
        bcol, bw = self._borde_zona("robot_der")
        rrect = pygame.Rect(rx - 40, ry - 42, 80, 86)
        pygame.draw.rect(surf, self._color_zona("robot_der"), rrect, border_radius=20)
        pygame.draw.rect(surf, bcol, rrect, bw, border_radius=20)
        pygame.draw.circle(surf, (255, 255, 255), (rx - 14, ry - 16), 8)
        pygame.draw.circle(surf, (255, 255, 255), (rx + 14, ry - 16), 8)
        pygame.draw.circle(surf, (40, 46, 62), (rx - 14, ry - 16), 3)
        pygame.draw.circle(surf, (40, 46, 62), (rx + 14, ry - 16), 3)
        pygame.draw.line(surf, (40, 46, 62), (rx - 16, ry + 6), (rx + 16, ry + 6), 3)

    def _draw_frida(self, surf: pygame.Surface, area: pygame.Rect) -> None:
        # Fondo vitral de rectángulos
        bcol, bw = self._borde_zona("fondo")
        pygame.draw.rect(surf, self._color_zona("fondo"), area, border_radius=12)
        pygame.draw.rect(surf, bcol, area, bw, border_radius=12)
        for vx in range(area.x + 80, area.right, 95):
            pygame.draw.line(surf, (120, 146, 174), (vx, area.top), (vx, area.bottom), 1)

        cx, cy = area.centerx, area.centery + 18

        # Hojas triangulares a los lados
        bcol, bw = self._borde_zona("hojas")
        hojas = [
            [(area.x + 28, area.bottom - 20), (area.x + 92, area.y + 80), (area.x + 150, area.bottom - 20)],
            [(area.right - 28, area.bottom - 20), (area.right - 92, area.y + 80), (area.right - 150, area.bottom - 20)],
            [(area.x + 70, area.y + 34), (area.x + 135, area.y + 110), (area.x + 30, area.y + 140)],
            [(area.right - 70, area.y + 34), (area.right - 135, area.y + 110), (area.right - 30, area.y + 140)],
        ]
        for tri in hojas:
            pygame.draw.polygon(surf, self._color_zona("hojas"), tri)
            pygame.draw.polygon(surf, bcol, tri, bw)

        # Corona / Trapecio superior
        bcol, bw = self._borde_zona("corona")
        trap = [(cx - 72, cy - 64), (cx + 72, cy - 64), (cx + 96, cy - 108), (cx - 96, cy - 108)]
        pygame.draw.polygon(surf, self._color_zona("corona"), trap)
        pygame.draw.polygon(surf, bcol, trap, bw)

        # Flores pentagonales en la corona
        bcol, bw = self._borde_zona("petalos")
        for fx in (cx - 54, cx, cx + 54):
            fy = cy - 90
            pts = [(fx + math.cos(i * 2 * math.pi / 5 - math.pi / 2) * 24, fy + math.sin(i * 2 * math.pi / 5 - math.pi / 2) * 24) for i in range(5)]
            pygame.draw.polygon(surf, self._color_zona("petalos"), pts)
            pygame.draw.polygon(surf, bcol, pts, bw)

        # Rombos decorativos en el cabello
        bcol, bw = self._borde_zona("flores_rombo")
        for rx, ry in ((cx - 86, cy - 52), (cx + 86, cy - 52)):
            rom = [(rx, ry - 22), (rx + 18, ry), (rx, ry + 22), (rx - 18, ry)]
            pygame.draw.polygon(surf, self._color_zona("flores_rombo"), rom)
            pygame.draw.polygon(surf, bcol, rom, bw)

        # Rostro geométrico (cuadrado estilizado)
        bcol, bw = self._borde_zona("rostro")
        face = pygame.Rect(cx - 58, cy - 58, 116, 114)
        pygame.draw.rect(surf, self._color_zona("rostro"), face, border_radius=14)
        pygame.draw.rect(surf, bcol, face, bw, border_radius=14)
        # Ceja característica, ojitos y boca
        pygame.draw.line(surf, (44, 34, 38), (cx - 36, cy - 22), (cx, cy - 16), 5)
        pygame.draw.line(surf, (44, 34, 38), (cx, cy - 16), (cx + 36, cy - 22), 5)
        pygame.draw.circle(surf, (44, 34, 38), (cx - 22, cy - 4), 5)
        pygame.draw.circle(surf, (44, 34, 38), (cx + 22, cy - 4), 5)
        pygame.draw.arc(surf, (186, 56, 78), (cx - 16, cy + 16, 32, 16), math.pi + 0.2, 2 * math.pi - 0.2, 3)

        # Collar y aretes circulares
        bcol, bw = self._borde_zona("collar")
        for k in range(-3, 4):
            bx = cx + k * 20
            by = cy + 74 + abs(k) * 3
            pygame.draw.circle(surf, self._color_zona("collar"), (bx, by), 9)
            pygame.draw.circle(surf, bcol, (bx, by), 9, bw)
        for ex in (cx - 72, cx + 72):
            pygame.draw.circle(surf, self._color_zona("collar"), (ex, cy + 14), 11)
            pygame.draw.circle(surf, bcol, (ex, cy + 14), 11, bw)

    def _draw_artista(self, surf: pygame.Surface, area: pygame.Rect) -> None:
        # Cielo de fondo
        bcol, bw = self._borde_zona("cielo")
        pygame.draw.rect(surf, self._color_zona("cielo"), area, border_radius=12)
        pygame.draw.rect(surf, bcol, area, bw, border_radius=12)

        # Escritorio abajo
        mesa = pygame.Rect(area.x + 4, area.bottom - 72, area.width - 8, 68)
        bcol, bw = self._borde_zona("mesa")
        pygame.draw.rect(surf, self._color_zona("mesa"), mesa, border_radius=8)
        pygame.draw.rect(surf, bcol, mesa, bw, border_radius=8)

        cx, cy = area.centerx - 48, area.y + 132
        # Cabello
        bcol, bw = self._borde_zona("cabello")
        pygame.draw.ellipse(surf, self._color_zona("cabello"), (cx - 76, cy - 82, 152, 108))
        pygame.draw.ellipse(surf, bcol, (cx - 76, cy - 82, 152, 108), bw)

        # Playera
        bcol, bw = self._borde_zona("playera")
        pygame.draw.polygon(surf, self._color_zona("playera"), [(cx - 78, area.bottom - 70), (cx - 50, cy + 44), (cx + 50, cy + 44), (cx + 78, area.bottom - 70)])
        pygame.draw.polygon(surf, bcol, [(cx - 78, area.bottom - 70), (cx - 50, cy + 44), (cx + 50, cy + 44), (cx + 78, area.bottom - 70)], bw)

        # Rostro
        bcol, bw = self._borde_zona("cara")
        pygame.draw.circle(surf, self._color_zona("cara"), (cx, cy), 54)
        pygame.draw.circle(surf, bcol, (cx, cy), 54, bw)
        pygame.draw.circle(surf, (40, 44, 58), (cx - 16, cy - 8), 5)
        pygame.draw.circle(surf, (40, 44, 58), (cx + 16, cy - 8), 5)
        pygame.draw.arc(surf, (40, 44, 58), (cx - 24, cy + 4, 48, 28), math.pi + 0.25, 2 * math.pi - 0.25, 3)

        # Lápiz gigante diagonal a la derecha
        lx, ly = area.right - 140, area.y + 130
        bcol, bw = self._borde_zona("lapiz")
        body = [(lx - 45, ly + 85), (lx + 35, ly - 35), (lx + 75, ly - 8), (lx - 5, ly + 112)]
        pygame.draw.polygon(surf, self._color_zona("lapiz"), body)
        pygame.draw.polygon(surf, bcol, body, bw)
        # Punta del lápiz
        pygame.draw.polygon(surf, (238, 206, 168), [(lx - 45, ly + 85), (lx - 5, ly + 112), (lx - 48, ly + 132)])
        pygame.draw.polygon(surf, (42, 46, 58), [(lx - 45, ly + 85), (lx - 5, ly + 112), (lx - 48, ly + 132)], 2)
        pygame.draw.circle(surf, (42, 46, 58), (lx - 44, ly + 128), 6)

        # Borrador rosa arriba del lápiz
        bcol, bw = self._borde_zona("borrador")
        era = [(lx + 35, ly - 35), (lx + 54, ly - 64), (lx + 94, ly - 37), (lx + 75, ly - 8)]
        pygame.draw.polygon(surf, self._color_zona("borrador"), era)
        pygame.draw.polygon(surf, bcol, era, bw)

    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        ui = self.app.ui
        art_area = pygame.Rect(PAGE_LEFT + 18, PAGE_TOP + 8, PAGE_W - 36, 294)

        if self.escena == "planeta":
            self._draw_planeta(surf, art_area)
        elif self.escena == "frida":
            self._draw_frida(surf, art_area)
        else:
            self._draw_artista(surf, art_area)

        # Barra de progreso de zonas pintadas
        pintadas_n = sum(1 for v in self.pintadas.values() if v)
        z = self.zonas[self.zona_idx]
        q_rect = pygame.Rect(PAGE_LEFT + 18, art_area.bottom + 12, PAGE_W - 36, 272)
        ui.draw_card(surf, q_rect, theme["card_bg"], theme["card_border"], 2, 12)

        # Cabecera de zona activa + muestra de color que se desbloquea
        c_rgb = COLOR_BY_ID[z.color_id]
        pygame.draw.circle(surf, c_rgb, (q_rect.x + 26, q_rect.y + 26), 14)
        pygame.draw.circle(surf, (40, 48, 66), (q_rect.x + 26, q_rect.y + 26), 14, 2)

        hdr = ui.font(17, bold=True).render(
            f"Zona {self.zona_idx + 1}/{len(self.zonas)}: {z.etiqueta_clave}   (Pintadas: {pintadas_n}/{len(self.zonas)})",
            True,
            theme["ink"],
        )
        surf.blit(hdr, (q_rect.x + 48, q_rect.y + 15))

        # Operación o pista geométrica
        op_box = pygame.Rect(q_rect.x + 16, q_rect.y + 48, q_rect.width - 32, 46)
        ui.draw_card(surf, op_box, (255, 254, 248), theme["accent2"], 2, 10)
        ui.draw_wrapped_text(surf, z.operacion_o_pista, op_box.inflate(-16, -12), 18, theme["ink"], bold=True, center_x=True)

        # 3 opciones de respuesta
        for i, opt in enumerate(z.opciones):
            orect = pygame.Rect(q_rect.x + 24, op_box.bottom + 12 + i * 50, q_rect.width - 48, 42)
            is_sel = i == self.opcion_idx
            ya_ok = self.pintadas[z.zona_id] and opt == z.respuesta_correcta
            bg = theme["success"] if ya_ok else (theme["accent"] if is_sel else (255, 255, 255))
            fg = (255, 255, 255) if (is_sel or ya_ok) else theme["ink"]
            ui.draw_card(surf, orect, bg, (255, 224, 92) if is_sel else theme["card_border"], 3 if is_sel else 2, 10)
            mark = "✓ " if ya_ok else ("▶ " if is_sel else "   ")
            txt = ui.font(19, bold=True).render(mark + opt, True, fg)
            surf.blit(txt, (orect.x + 18, orect.centery - txt.get_height() // 2))

    def to_dict(self) -> Dict[str, Any]:
        return {"pintadas": dict(self.pintadas)}

    def from_dict(self, data: Dict[str, Any]) -> None:
        raw = data.get("pintadas", {})
        if isinstance(raw, dict):
            for k in self.pintadas:
                if k in raw:
                    self.pintadas[k] = bool(raw[k])
