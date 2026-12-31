# -*- coding: utf-8 -*-
"""
Páginas de CIENCIA DE DATOS, CIENCIAS NATURALES y TABLAS DE MULTIPLICAR:
1. `PaginaGraficasBarras`: ¡Construye y colorea gráficas de barras y barras dobles!
   (Encuesta cuidar la escuela + Cuadernos vs. Lápices de lunes a viernes, fotos 69-70).
2. `PaginaCiencias`: Laboratorio de Saberes Científicos (Calor: conducción/convección/radiación,
   Energía, Cambios Físicos vs. Químicos, y Sistemas de Numeración Maya/Binario/Babilonia).
3. `PaginaTablas`: Hoja final interactiva de Tablas de Multiplicar (1 al 10) + Reto Relámpago.
"""

from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Set, Tuple
import pygame

from config import COLOR_BY_ID, COLOR_PALETTE, PAGE_LEFT, PAGE_RIGHT, PAGE_TOP, PAGE_W
from game.curriculum import RepositorioTemario
from game.input_mgr import InputFrame
from game.pages.base import PaginaBase


# ==============================================================================
# 1. GRÁFICAS DE BARRAS Y BARRAS DOBLES (¡CIENCIA DE DATOS EN 5° B!)
# ==============================================================================
class PaginaGraficasBarras(PaginaBase):
    """Construye barras simples y dobles desde la tabla de datos y responde el análisis."""

    page_id = "graficas_barras"
    titulo = "Gráficas de Barras (Datos)"
    categoria = "DATOS"
    descripcion_indice = "Sube barras, colorea y analiza datos"

    def __init__(self, app) -> None:
        super().__init__(app)
        self.retos = RepositorioTemario.graficas_barras()
        self.idx: int = 0
        self.fase: str = "construir"  # "construir" -> "analizar"
        self.barras_usuario: List[int] = []
        self.bar_colors: List[int] = []
        self.sel_bar: int = 0
        self.sel_opt: int = 0
        self.resueltos: Set[int] = set()
        self._cargar(0)

    def footer_hints(self) -> str:
        if self.fase == "construir":
            return "←/→: Barra | ↑/↓: Altura | X: Color | A: Comprobar gráfica | Y: Otra tabla"
        return "↑/↓: Elegir respuesta | A: Confirmar análisis | Y: Otra gráfica"

    def _cargar(self, idx: int) -> None:
        self.idx = idx % len(self.retos)
        reto = self.retos[self.idx]
        n_bars = len(reto.categorias) * len(reto.series)
        self.barras_usuario = [0 for _ in range(n_bars)]
        self.bar_colors = [(2 + i * 2) % len(COLOR_PALETTE) for i in range(n_bars)]
        self.sel_bar = 0
        self.sel_opt = 0
        self.fase = "construir"

    def _valores_esperados(self) -> List[int]:
        reto = self.retos[self.idx]
        out: List[int] = []
        for c_i in range(len(reto.categorias)):
            for ser in reto.series:
                out.append(ser.valores[c_i])
        return out

    def handle_input(self, frame: InputFrame) -> None:
        reto = self.retos[self.idx]
        if frame.y:
            self._cargar(self.idx + 1)
            self.app.audio.play("click")
            return

        if self.fase == "construir":
            n_bars = len(self.barras_usuario)
            if frame.dx != 0:
                self.sel_bar = (self.sel_bar + frame.dx) % n_bars
                self.app.audio.play("click")
            if frame.dy != 0:
                # Paso de 1 para que pueda llegar a 18, 22, 15, 25 con exactitud
                step = -frame.dy
                self.barras_usuario[self.sel_bar] = max(
                    0,
                    min(reto.valor_max, self.barras_usuario[self.sel_bar] + step),
                )
                self.app.audio.play("click")
            if frame.x:
                self.bar_colors[self.sel_bar] = (self.bar_colors[self.sel_bar] + 1) % len(COLOR_PALETTE)
                self.app.audio.play("paint")
            if frame.a:
                esperados = self._valores_esperados()
                if self.barras_usuario == esperados:
                    self.fase = "analizar"
                    self.sel_opt = 0
                    self.app.audio.play("ok")
                    self.app.ui.mostrar_aviso("¡Gráfica exacta! Ahora responde la pregunta de datos", (42, 168, 98), 1.6)
                else:
                    # Mostrar cuál barra falta ajustar
                    for i, (u, e) in enumerate(zip(self.barras_usuario, esperados)):
                        if u != e:
                            self.sel_bar = i
                            break
                    self.app.audio.play("retry")
                    self.app.ui.mostrar_aviso("Revisa la altura de la barra marcada contra la tabla", (220, 74, 92), 1.4)
        else:
            if frame.dy != 0:
                self.sel_opt = (self.sel_opt + frame.dy) % len(reto.opciones_analisis)
                self.app.audio.play("click")
            if frame.a:
                if self.sel_opt == reto.indice_correcto:
                    self.resueltos.add(self.idx)
                    self.app.progreso.actualizar_estado_pagina(self.page_id, self.to_dict())
                    self.marcar_completada("¡CIENTÍFICA DE DATOS ITZEL!")
                    self._cargar(self.idx + 1)
                else:
                    self.app.audio.play("retry")
                    self.app.ui.mostrar_aviso("Observa las barras más altas o iguales y vuelve a probar", (220, 74, 92), 1.3)

    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        ui = self.app.ui
        reto = self.retos[self.idx]

        # 1. Tabla de datos arriba (como en su cuaderno del 10/Dic!)
        tbl = pygame.Rect(PAGE_LEFT + 20, PAGE_TOP + 8, PAGE_W - 40, 128)
        ui.draw_card(surf, tbl, theme["card_bg"], theme["card_border"], 2, 12)
        t1 = ui.font(17, bold=True).render(f"{reto.titulo}  ({self.idx + 1}/{len(self.retos)})", True, theme["accent"])
        surf.blit(t1, (tbl.x + 12, tbl.y + 6))

        n_cats = len(reto.categorias)
        col_w = (tbl.width - 130) // n_cats
        # Encabezados de columnas
        for c_i, cat in enumerate(reto.categorias):
            cx = tbl.x + 118 + c_i * col_w
            cs = ui.font(14, bold=True).render(cat, True, theme["ink"])
            surf.blit(cs, (cx + (col_w - cs.get_width()) // 2, tbl.y + 34))

        for s_i, ser in enumerate(reto.series):
            ry = tbl.y + 58 + s_i * 30
            col_s = COLOR_BY_ID[ser.color_id]
            pygame.draw.rect(surf, col_s, (tbl.x + 12, ry + 4, 14, 14), border_radius=3)
            ls = ui.font(14, bold=True).render(ser.etiqueta, True, theme["ink"])
            surf.blit(ls, (tbl.x + 32, ry + 2))
            for c_i, val in enumerate(ser.valores):
                cx = tbl.x + 118 + c_i * col_w
                pill = pygame.Rect(cx + 8, ry, col_w - 16, 24)
                pygame.draw.rect(surf, (255, 255, 255), pill, border_radius=6)
                pygame.draw.rect(surf, theme["card_border"], pill, 1, border_radius=6)
                vs = ui.font(14, bold=True).render(str(val), True, theme["ink"])
                surf.blit(vs, (pill.centerx - vs.get_width() // 2, pill.centery - vs.get_height() // 2))

        # 2. Área del gráfico de barras interactivo
        chart = pygame.Rect(PAGE_LEFT + 20, tbl.bottom + 12, PAGE_W - 40, 276)
        ui.draw_card(surf, chart, (255, 254, 250), theme["accent2"], 2, 12)

        ox = chart.x + 48
        oy_top = chart.y + 22
        oy_bot = chart.bottom - 38
        ch_h = oy_bot - oy_top
        ch_w = chart.width - 72

        # Eje Y con marcas cada paso_eje
        pygame.draw.line(surf, theme["ink"], (ox, oy_top), (ox, oy_bot), 3)
        pygame.draw.line(surf, theme["ink"], (ox, oy_bot), (ox + ch_w, oy_bot), 3)
        for v in range(0, reto.valor_max + 1, reto.paso_eje):
            gy = int(oy_bot - v * ch_h / reto.valor_max)
            pygame.draw.line(surf, (226, 232, 242), (ox + 2, gy), (ox + ch_w, gy), 1)
            vs = ui.font(12, bold=True).render(str(v), True, theme["muted"])
            surf.blit(vs, (ox - vs.get_width() - 8, gy - vs.get_height() // 2))

        # Barras
        n_ser = len(reto.series)
        group_w = ch_w // n_cats
        bar_w = min(56, (group_w - 20) // n_ser)
        esperados = self._valores_esperados()

        bar_idx = 0
        for c_i, cat in enumerate(reto.categorias):
            gx = ox + c_i * group_w + (group_w - bar_w * n_ser - (n_ser - 1) * 6) // 2
            for s_i, ser in enumerate(reto.series):
                bx = gx + s_i * (bar_w + 6)
                val = self.barras_usuario[bar_idx]
                bh = int(val * ch_h / reto.valor_max)
                vis_h = max(8, bh)
                brect = pygame.Rect(bx, oy_bot - vis_h, bar_w, vis_h)

                # Color por serie (en barras dobles) o personalizable con X en barras simples
                if n_ser == 1:
                    col = COLOR_PALETTE[self.bar_colors[bar_idx]]["rgb"]
                else:
                    col = COLOR_BY_ID[ser.color_id]

                is_sel = (self.fase == "construir" and bar_idx == self.sel_bar)
                pygame.draw.rect(surf, col, brect, border_radius=5)
                b_border = (255, 198, 36) if is_sel else (46, 56, 76)
                pygame.draw.rect(surf, b_border, brect, 3 if is_sel else 2, border_radius=5)

                # Etiqueta numérica arriba de la barra
                ok_bar = val == esperados[bar_idx]
                vcol = theme["success"] if ok_bar else theme["ink"]
                vs = ui.font(14, bold=True).render(str(val), True, vcol)
                surf.blit(vs, (brect.centerx - vs.get_width() // 2, brect.top - 20))
                bar_idx += 1

            # Nombre de categoría debajo del eje X
            cs = ui.font(14, bold=True).render(cat, True, theme["ink"])
            surf.blit(cs, (ox + c_i * group_w + (group_w - cs.get_width()) // 2, oy_bot + 10))

        # 3. Panel inferior: instrucciones o pregunta de análisis de datos
        bot = pygame.Rect(PAGE_LEFT + 20, chart.bottom + 12, PAGE_W - 40, 146)
        ui.draw_card(surf, bot, theme["card_bg"], theme["card_border"], 2, 12)
        if self.fase == "construir":
            ui.draw_wrapped_text(
                surf,
                "¡Modo Científico de Datos! Mueve con ←/→ para elegir barra, sube o baja su altura con ↑/↓ hasta igualar la tabla y pulsa A para comprobar.",
                bot.inflate(-28, -24),
                17,
                theme["ink"],
                bold=True,
            )
            tip = ui.font(14, bold=True).render("Tip: En gráficas simples puedes cambiar el color de cada barra con X ★", True, theme["accent"])
            surf.blit(tip, (bot.x + 16, bot.bottom - 32))
        else:
            q = ui.font(15, bold=True).render(reto.pregunta_analisis, True, theme["accent"])
            surf.blit(q, (bot.x + 14, bot.y + 8))
            for i, opt in enumerate(reto.opciones_analisis):
                orect = pygame.Rect(bot.x + 16, bot.y + 34 + i * 34, bot.width - 32, 30)
                is_sel = i == self.sel_opt
                bg = theme["accent"] if is_sel else (255, 255, 255)
                fg = (255, 255, 255) if is_sel else theme["ink"]
                ui.draw_card(surf, orect, bg, (255, 224, 92) if is_sel else theme["card_border"], 2, 8)
                ts = ui.font(15, bold=True).render(("▶ " if is_sel else "   ") + opt, True, fg)
                surf.blit(ts, (orect.x + 10, orect.centery - ts.get_height() // 2))

    def to_dict(self) -> Dict[str, Any]:
        return {"resueltos": sorted(self.resueltos)}

    def from_dict(self, data: Dict[str, Any]) -> None:
        raw = data.get("resueltos", [])
        if isinstance(raw, list):
            self.resueltos = {int(x) for x in raw if 0 <= int(x) < len(self.retos)}


# ==============================================================================
# 2. LABORATORIO DE SABERES CIENTÍFICOS Y SISTEMAS DE NUMERACIÓN
# ==============================================================================
class PaginaCiencias(PaginaBase):
    """Preguntas ilustradas de Calor, Energía, Cambios Físicos/Químicos y Numeración Maya/Binaria."""

    page_id = "ciencias"
    titulo = "Saberes Científicos y Numeración"
    categoria = "CIENCIA"
    descripcion_indice = "Calor, energía, cambios y sistema Maya"

    def __init__(self, app) -> None:
        super().__init__(app)
        self.preguntas = RepositorioTemario.ciencias()
        self.idx: int = 0
        self.sel: int = 0
        self.resueltas: Set[int] = set()
        self.mostrar_dato: bool = False

    def footer_hints(self) -> str:
        return "↑/↓: Elegir respuesta | A: Comprobar | ←/→: Cambiar pregunta"

    def handle_input(self, frame: InputFrame) -> None:
        p = self.preguntas[self.idx]
        if frame.dx != 0:
            self.idx = (self.idx + frame.dx) % len(self.preguntas)
            self.sel = 0
            self.mostrar_dato = self.idx in self.resueltas
            self.app.audio.play("click")
        if frame.dy != 0:
            self.sel = (self.sel + frame.dy) % len(p.opciones)
            self.app.audio.play("click")
        if frame.a:
            if self.sel == p.correcta:
                self.resueltas.add(self.idx)
                self.mostrar_dato = True
                self.app.audio.play("ok")
                self.app.progreso.actualizar_estado_pagina(self.page_id, self.to_dict())
                self.app.ui.mostrar_aviso("¡Excelente respuesta científica! ★", (42, 168, 98), 1.4)
                if len(self.resueltas) >= len(self.preguntas):
                    self.marcar_completada("¡CIENTÍFICA ITZEL! ◆")
            else:
                self.app.audio.play("retry")
                self.app.ui.mostrar_aviso("¡Piensa en tus apuntes del cuaderno y prueba otra!", (220, 74, 92), 1.3)

    def _draw_ilustracion(self, surf: pygame.Surface, rect: pygame.Rect, icono: str, ui) -> None:
        cx, cy = rect.centerx, rect.centery
        pygame.draw.rect(surf, (246, 250, 255), rect, border_radius=12)
        pygame.draw.rect(surf, (150, 178, 212), rect, 2, border_radius=12)

        if icono in ("conduccion", "conveccion"):
            # Olla con agua y flechas de calor
            pygame.draw.rect(surf, (112, 134, 162), (cx - 56, cy - 10, 112, 54), border_radius=8)
            pygame.draw.rect(surf, (86, 174, 246), (cx - 48, cy - 2, 96, 38), border_radius=5)
            # Flama abajo
            for fx in (cx - 24, cx, cx + 24):
                pygame.draw.polygon(surf, (246, 144, 58), [(fx - 8, cy + 56), (fx, cy + 40), (fx + 8, cy + 56)])
            if icono == "conduccion":
                # Cuchara tocando el caldo
                pygame.draw.line(surf, (214, 72, 86), (cx + 10, cy + 16), (cx + 58, cy - 38), 6)
            else:
                # Corrientes circulares
                pygame.draw.arc(surf, (242, 92, 92), (cx - 34, cy - 26, 68, 44), 0.2, math.pi - 0.2, 3)
        elif icono == "radiacion":
            # Sol irradiando rayos hacia la Tierra
            pygame.draw.circle(surf, (248, 212, 68), (cx - 52, cy - 8), 26)
            for k in range(-2, 3):
                pygame.draw.line(surf, (246, 144, 58), (cx - 20, cy - 8 + k * 8), (cx + 24, cy - 8 + k * 8), 3)
            pygame.draw.circle(surf, (74, 172, 232), (cx + 54, cy - 8), 24)
            pygame.draw.circle(surf, (88, 196, 108), (cx + 48, cy - 14), 10)
        elif icono == "friccion":
            # Dos superficies frotándose con chispas
            pygame.draw.rect(surf, (236, 144, 72), (cx - 62, cy - 26, 124, 22), border_radius=6)
            pygame.draw.rect(surf, (86, 166, 232), (cx - 62, cy + 6, 124, 22), border_radius=6)
            for sx in (cx - 28, cx, cx + 28):
                ui.draw_star(surf, sx, cy + 1, 7, (255, 224, 72))
        elif icono == "fusion":
            # Hielo derritiéndose en charco de agua
            pygame.draw.ellipse(surf, (108, 192, 248), (cx - 66, cy + 20, 132, 26))
            pygame.draw.rect(surf, (192, 232, 255), (cx - 28, cy - 24, 56, 52), border_radius=8)
            pygame.draw.rect(surf, (86, 162, 218), (cx - 28, cy - 24, 56, 52), 2, border_radius=8)
        elif icono == "oxidacion":
            # Manzana partida cambiando a café
            pygame.draw.circle(surf, (232, 68, 86), (cx - 24, cy + 4), 28)
            pygame.draw.circle(surf, (166, 118, 72), (cx + 24, cy + 4), 28)
            pygame.draw.line(surf, (78, 168, 86), (cx - 24, cy - 24), (cx - 18, cy - 38), 4)
        elif icono == "maya":
            # Símbolos mayas: punto (1), raya (5) y caracol (0)
            pygame.draw.circle(surf, (44, 52, 72), (cx, cy - 34), 7)
            pygame.draw.rect(surf, (44, 52, 72), (cx - 40, cy - 16, 80, 10), border_radius=4)
            pygame.draw.ellipse(surf, (242, 212, 164), (cx - 38, cy + 8, 76, 34))
            pygame.draw.ellipse(surf, (44, 52, 72), (cx - 38, cy + 8, 76, 34), 3)
            for bx in (cx - 16, cx, cx + 16):
                pygame.draw.line(surf, (44, 52, 72), (bx, cy + 12), (bx, cy + 38), 2)
        else:
            # Binario (0 y 1 en pantalla de computadora)
            pygame.draw.rect(surf, (34, 44, 68), (cx - 64, cy - 34, 128, 68), border_radius=10)
            bs = ui.font(24, bold=True).render("0101101", True, (86, 238, 152))
            surf.blit(bs, (cx - bs.get_width() // 2, cy - bs.get_height() // 2))

    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        ui = self.app.ui
        p = self.preguntas[self.idx]

        # Parte superior: ilustración izquierda + pregunta derecha
        ilu_rect = pygame.Rect(PAGE_LEFT + 20, PAGE_TOP + 12, 184, 154)
        self._draw_ilustracion(surf, ilu_rect, p.icono, ui)

        q_rect = pygame.Rect(ilu_rect.right + 14, PAGE_TOP + 12, PAGE_RIGHT - ilu_rect.right - 34, 154)
        ui.draw_card(surf, q_rect, theme["card_bg"], theme["card_border"], 2, 12)
        hdr = ui.font(15, bold=True).render(
            f"Tema: {p.tema}  ({self.idx + 1}/{len(self.preguntas)})  ·  Listas: {len(self.resueltas)}/{len(self.preguntas)}",
            True,
            theme["accent"],
        )
        surf.blit(hdr, (q_rect.x + 12, q_rect.y + 10))
        ui.draw_wrapped_text(surf, p.enunciado, pygame.Rect(q_rect.x + 12, q_rect.y + 38, q_rect.width - 24, 108), 18, theme["ink"], bold=True)

        # 3 opciones grandes
        oy = ilu_rect.bottom + 20
        for i, opt in enumerate(p.opciones):
            orect = pygame.Rect(PAGE_LEFT + 20, oy + i * 74, PAGE_W - 40, 62)
            is_sel = i == self.sel
            ok = (self.idx in self.resueltas and i == p.correcta)
            bg = theme["success"] if ok else (theme["accent"] if is_sel else (255, 255, 255))
            fg = (255, 255, 255) if (is_sel or ok) else theme["ink"]
            ui.draw_card(surf, orect, bg, (255, 224, 92) if is_sel else theme["card_border"], 3 if is_sel else 2, 12)
            mark = "✓ " if ok else ("▶ " if is_sel else "   ")
            ts = ui.font(20, bold=True).render(mark + opt, True, fg)
            surf.blit(ts, (orect.x + 18, orect.centery - ts.get_height() // 2))

        # Dato curioso del cuaderno abajo
        dato_box = pygame.Rect(PAGE_LEFT + 20, oy + 236, PAGE_W - 40, 148)
        ui.draw_card(surf, dato_box, (255, 250, 232), (236, 186, 86), 2, 12)
        if self.mostrar_dato:
            ui.draw_wrapped_text(surf, "◆ ¿Sabías qué?\n" + p.dato_curioso, dato_box.inflate(-28, -22), 18, theme["ink"], bold=True)
        else:
            ui.draw_wrapped_text(
                surf,
                "Responde bien para desbloquear el dato curioso científico de esta hoja ★",
                dato_box.inflate(-28, -26),
                17,
                theme["muted"],
                bold=True,
                center_x=True,
            )

    def to_dict(self) -> Dict[str, Any]:
        return {"resueltas": sorted(self.resueltas)}

    def from_dict(self, data: Dict[str, Any]) -> None:
        raw = data.get("resueltas", [])
        if isinstance(raw, list):
            self.resueltas = {int(x) for x in raw if 0 <= int(x) < len(self.preguntas)}


# ==============================================================================
# 3. HOJA FINAL: TABLAS DE MULTIPLICAR (1–10) + REPASO RELÁMPAGO
# ==============================================================================
class PaginaTablas(PaginaBase):
    """Última hoja de la libreta (igual a su foto 83): tablas 1-10 y reto rápido."""

    page_id = "tablas_multiplicar"
    titulo = "Mis Tablas de Multiplicar"
    categoria = "MATE"
    descripcion_indice = "Consulta 1–10 y repaso relámpago"

    def __init__(self, app) -> None:
        super().__init__(app)
        self.tabla: int = 7
        self.modo_quiz: bool = False
        self.rng = random.Random(510)
        self.q_a: int = 7
        self.q_b: int = 8
        self.opciones: List[int] = [54, 56, 63]
        self.sel_opt: int = 0
        self.racha: int = 0

    def footer_hints(self) -> str:
        if not self.modo_quiz:
            return "←/→: Cambiar tabla (1-10) | A / X: ¡Modo Repaso Relámpago! | L1/R1: Hoja"
        return "←/→: Elegir resultado | A: Responder | B: Volver a ver tablas"

    def _nueva_pregunta(self) -> None:
        self.q_a = self.rng.randint(2, 10)
        self.q_b = self.rng.randint(2, 10)
        ok = self.q_a * self.q_b
        opts = {ok}
        while len(opts) < 3:
            cand = ok + self.rng.choice([-10, -self.q_a, -2, -1, 1, 2, self.q_a, 10])
            if cand > 0:
                opts.add(cand)
        self.opciones = sorted(opts)
        self.sel_opt = 0

    def handle_input(self, frame: InputFrame) -> None:
        if not self.modo_quiz:
            if frame.dx != 0:
                self.tabla = ((self.tabla - 1 + frame.dx) % 10) + 1
                self.app.audio.play("click")
            if frame.a or frame.x:
                self.modo_quiz = True
                self.racha = 0
                self._nueva_pregunta()
                self.app.audio.play("click")
        else:
            if frame.b:
                self.modo_quiz = False
                self.app.audio.play("click")
                return
            if frame.dx != 0:
                self.sel_opt = (self.sel_opt + frame.dx) % len(self.opciones)
                self.app.audio.play("click")
            if frame.a:
                if self.opciones[self.sel_opt] == self.q_a * self.q_b:
                    self.racha += 1
                    self.app.audio.play("ok")
                    if self.racha >= 5:
                        self.marcar_completada("¡RELÁMPAGO EN TABLAS! ★")
                        self.racha = 0
                    else:
                        self.app.ui.mostrar_aviso(f"¡Bien! Racha: {self.racha}/5 ★", (42, 168, 98), 1.0)
                    self._nueva_pregunta()
                else:
                    self.racha = 0
                    self.app.audio.play("retry")
                    self.app.ui.mostrar_aviso(f"Era {self.q_a * self.q_b}. ¡Tú puedes!", (220, 74, 92), 1.2)
                    self._nueva_pregunta()

    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        ui = self.app.ui

        if not self.modo_quiz:
            # Selector de tabla del 1 al 10 arriba
            bar = pygame.Rect(PAGE_LEFT + 20, PAGE_TOP + 10, PAGE_W - 40, 56)
            ui.draw_card(surf, bar, theme["card_bg"], theme["card_border"], 2, 12)
            bw = (bar.width - 24) // 10
            for n in range(1, 11):
                r = pygame.Rect(bar.x + 12 + (n - 1) * bw + 2, bar.y + 8, bw - 4, 40)
                is_sel = n == self.tabla
                bg = theme["accent"] if is_sel else (255, 255, 255)
                fg = (255, 255, 255) if is_sel else theme["ink"]
                ui.draw_card(surf, r, bg, (255, 224, 92) if is_sel else theme["card_border"], 2, 8)
                ts = ui.font(18, bold=True).render(str(n), True, fg)
                surf.blit(ts, (r.centerx - ts.get_width() // 2, r.centery - ts.get_height() // 2))

            # Tarjeta grande con la tabla seleccionada (0 al 10 en 2 columnas limpias)
            card = pygame.Rect(PAGE_LEFT + 20, bar.bottom + 14, PAGE_W - 40, 412)
            ui.draw_card(surf, card, (255, 254, 249), theme["accent2"], 2, 14)
            hdr = ui.font(24, bold=True).render(f"Tabla del {self.tabla}", True, theme["accent"])
            surf.blit(hdr, (card.centerx - hdr.get_width() // 2, card.y + 14))

            for m in range(1, 11):
                col = 0 if m <= 5 else 1
                row = (m - 1) % 5
                rx = card.x + 34 + col * 300
                ry = card.y + 62 + row * 64
                pill = pygame.Rect(rx, ry, 264, 50)
                ui.draw_card(surf, pill, theme["card_bg"], theme["card_border"], 2, 10)
                line = f"{self.tabla}  ×  {m}  =  {self.tabla * m}"
                ls = ui.font(24, bold=True).render(line, True, theme["ink"])
                surf.blit(ls, (pill.centerx - ls.get_width() // 2, pill.centery - ls.get_height() // 2))

            cta = pygame.Rect(PAGE_LEFT + 110, card.bottom + 14, PAGE_W - 220, 56)
            ui.draw_card(surf, cta, theme["accent"], (255, 224, 92), 3, 14)
            cs = ui.font(19, bold=True).render("▶ Pulsa A para Repaso Relámpago ★", True, (255, 255, 255))
            surf.blit(cs, (cta.centerx - cs.get_width() // 2, cta.centery - cs.get_height() // 2))
        else:
            # Modo Repaso Relámpago
            box = pygame.Rect(PAGE_LEFT + 24, PAGE_TOP + 28, PAGE_W - 48, 250)
            ui.draw_card(surf, box, (255, 254, 249), theme["accent"], 3, 16)
            r_s = ui.font(18, bold=True).render(f"★ REPASO RELÁMPAGO   ·   Racha: {self.racha}/5 ★", True, theme["accent2"])
            surf.blit(r_s, (box.centerx - r_s.get_width() // 2, box.y + 22))
            q_s = ui.font(60, bold=True).render(f"{self.q_a} × {self.q_b} = ?", True, theme["ink"])
            surf.blit(q_s, (box.centerx - q_s.get_width() // 2, box.centery - 18))

            ow = (PAGE_W - 84) // 3
            for i, val in enumerate(self.opciones):
                orect = pygame.Rect(PAGE_LEFT + 24 + i * (ow + 18), box.bottom + 34, ow, 96)
                is_sel = i == self.sel_opt
                bg = theme["accent"] if is_sel else (255, 255, 255)
                fg = (255, 255, 255) if is_sel else theme["ink"]
                ui.draw_card(surf, orect, bg, (255, 224, 92) if is_sel else theme["card_border"], 3 if is_sel else 2, 16)
                vs = ui.font(38, bold=True).render(str(val), True, fg)
                surf.blit(vs, (orect.centerx - vs.get_width() // 2, orect.centery - vs.get_height() // 2))

            ui.draw_itzel_avatar(surf, PAGE_LEFT + PAGE_W // 2, box.bottom + 215, scale=0.95, phase=self.tiempo)
