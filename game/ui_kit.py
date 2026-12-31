# -*- coding: utf-8 -*-
"""
Kit visual de la libreta escolar de Itzel (720x720).

Incluye:
- Papel cuadriculado auténtico con espiral rosa y margen escolar
- Avatar caricaturesco de Itzel (cabello castaño, moño y lentes rosas con brillos)
- Perrito compañerito estilo portada de cuaderno y mariposas decorativas
- Sello animado azul '¡BUEN TRABAJO, ITZEL!' con confeti de estrellas
- Utilidades de texto multilínea y tarjetas redondeadas de alto contraste
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Sequence, Tuple
import pygame

from config import (
    FOOTER_H,
    HEADER_H,
    PAGE_BOTTOM,
    PAGE_H,
    PAGE_LEFT,
    PAGE_RIGHT,
    PAGE_TOP,
    PAGE_W,
    RAINBOW_STRIPES,
    SCREEN_H,
    SCREEN_W,
    SPIRAL_W,
)


class ParticulaConfeti:
    """Pequeña estrella/papelito de celebración cuando Itzel resuelve una hoja."""

    def __init__(self, x: float, y: float, rng: random.Random) -> None:
        ang = rng.uniform(0.0, 2.0 * math.pi)
        spd = rng.uniform(70.0, 260.0)
        self.x = x
        self.y = y
        self.vx = math.cos(ang) * spd
        self.vy = math.sin(ang) * spd - 90.0
        self.color = rng.choice(RAINBOW_STRIPES)
        self.life = rng.uniform(0.75, 1.45)
        self.max_life = self.life
        self.size = rng.randint(4, 8)

    def update(self, dt: float) -> bool:
        self.life -= dt
        self.vy += 320.0 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        return self.life > 0.0

    def draw(self, surf: pygame.Surface) -> None:
        if self.life <= 0:
            return
        pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), self.size)


class DibujadorLibreta:
    """Servicios gráficos reutilizados por todas las páginas de la libreta."""

    def __init__(self) -> None:
        self._fonts: Dict[Tuple[int, bool], pygame.font.Font] = {}
        self.particulas: List[ParticulaConfeti] = []
        self._rng = random.Random(2026)
        self.sello_timer: float = 0.0
        self.sello_texto: str = "¡BUEN TRABAJO, ITZEL!"
        self.toast_timer: float = 0.0
        self.toast_texto: str = ""
        self.toast_color: Tuple[int, int, int] = (42, 168, 98)

    def font(self, size: int, bold: bool = False) -> pygame.font.Font:
        key = (size, bold)
        if key not in self._fonts:
            for family in ("DejaVu Sans", "Liberation Sans", "Ubuntu", "Arial", None):
                try:
                    f = pygame.font.SysFont(family, size, bold=bold)
                    if f is not None:
                        self._fonts[key] = f
                        break
                except Exception:
                    continue
            if key not in self._fonts:
                self._fonts[key] = pygame.font.Font(None, size)
        return self._fonts[key]

    def lanzar_celebracion(self, texto: str = "¡BUEN TRABAJO, ITZEL!") -> None:
        self.sello_texto = texto
        self.sello_timer = 2.4
        for _ in range(42):
            self.particulas.append(ParticulaConfeti(SCREEN_W * 0.54, SCREEN_H * 0.45, self._rng))

    def mostrar_aviso(self, texto: str, color: Tuple[int, int, int] = (42, 168, 98), dur: float = 1.6) -> None:
        self.toast_texto = texto
        self.toast_color = color
        self.toast_timer = dur

    def update(self, dt: float) -> None:
        if self.sello_timer > 0:
            self.sello_timer = max(0.0, self.sello_timer - dt)
        if self.toast_timer > 0:
            self.toast_timer = max(0.0, self.toast_timer - dt)
        if self.particulas:
            self.particulas = [p for p in self.particulas if p.update(dt)]

    def draw_notebook_shell(
        self,
        surf: pygame.Surface,
        theme: Dict[str, object],
        page_num: int,
        total_pages: int,
        titulo: str,
        categoria: str,
        estrellas: int,
        tiene_sello: bool,
        modo_transicion: str,
        con_cuadricula: bool = True,
    ) -> None:
        """Dibuja la hoja cuadriculada con espiral rosa, encabezado y pie de controles."""
        # Fondo del escritorio detrás del cuaderno
        surf.fill(theme["desk_bg"])

        # Sombra y hoja de papel
        sheet_rect = pygame.Rect(SPIRAL_W - 6, 6, SCREEN_W - SPIRAL_W, SCREEN_H - 12)
        pygame.draw.rect(surf, (25, 38, 48), sheet_rect.move(3, 4), border_radius=12)
        pygame.draw.rect(surf, theme["paper_bg"], sheet_rect, border_radius=12)

        # Cuadrícula escolar 24x24px
        if con_cuadricula:
            grid_col = theme["grid_line"]
            for gx in range(PAGE_LEFT, PAGE_RIGHT, 24):
                pygame.draw.line(surf, grid_col, (gx, 14), (gx, SCREEN_H - 14), 1)
            for gy in range(HEADER_H, SCREEN_H - 14, 24):
                pygame.draw.line(surf, grid_col, (PAGE_LEFT, gy), (PAGE_RIGHT, gy), 1)

        # Línea vertical rosa de margen izquierdo
        pygame.draw.line(surf, theme["margin_line"], (PAGE_LEFT + 14, 12), (PAGE_LEFT + 14, SCREEN_H - 12), 2)

        # Espiral de anillos rosas (como su libreta turquesa real!)
        ring_col = theme["spiral_ring"]
        hole_col = theme["spiral_hole"]
        for ry in range(28, SCREEN_H - 18, 28):
            pygame.draw.circle(surf, hole_col, (SPIRAL_W + 6, ry), 5)
            pygame.draw.arc(
                surf,
                ring_col,
                pygame.Rect(4, ry - 9, SPIRAL_W + 4, 18),
                math.radians(-40),
                math.radians(220),
                4,
            )
            pygame.draw.line(surf, (255, 210, 232), (10, ry - 7), (26, ry - 7), 1)

        # Franja superior escolar (título, categoría, estrellas, modo transición)
        hdr_rect = pygame.Rect(PAGE_LEFT + 4, 10, PAGE_W - 8, HEADER_H - 10)
        pygame.draw.rect(surf, theme["card_bg"], hdr_rect, border_radius=10)
        pygame.draw.rect(surf, theme["card_border"], hdr_rect, 2, border_radius=10)

        # Etiqueta de categoría
        cat_bg = theme["accent"] if categoria == "ARTE" else theme["accent2"]
        cat_surf = self.font(13, bold=True).render(categoria, True, (255, 255, 255))
        cat_rect = pygame.Rect(hdr_rect.x + 8, hdr_rect.y + 11, cat_surf.get_width() + 14, 24)
        pygame.draw.rect(surf, cat_bg, cat_rect, border_radius=7)
        surf.blit(cat_surf, (cat_rect.x + 7, cat_rect.y + 4))

        # Título de hoja
        title_surf = self.font(19, bold=True).render(titulo, True, theme["ink"])
        surf.blit(title_surf, (cat_rect.right + 10, hdr_rect.y + 11))

        # Indicadores a la derecha: Hoja # / Estrellas / Sello
        right_x = hdr_rect.right - 10
        pag_txt = f"Hoja {page_num}/{total_pages}"
        pag_surf = self.font(14, bold=True).render(pag_txt, True, theme["muted"])
        surf.blit(pag_surf, (right_x - pag_surf.get_width(), hdr_rect.y + 6))

        meta_txt = f"★{estrellas}  L2:{modo_transicion.upper()}"
        meta_surf = self.font(13, bold=True).render(meta_txt, True, theme["accent"])
        surf.blit(meta_surf, (right_x - meta_surf.get_width(), hdr_rect.y + 26))

        # Pequeño sello azul en esquina si ya la completó
        if tiene_sello:
            badge_x = right_x - max(pag_surf.get_width(), meta_surf.get_width()) - 28
            badge_y = hdr_rect.y + 23
            pygame.draw.circle(surf, (44, 118, 214), (badge_x, badge_y), 15, 2)
            chk = self.font(15, bold=True).render("✓", True, (44, 118, 214))
            surf.blit(chk, (badge_x - chk.get_width() // 2, badge_y - chk.get_height() // 2))

    def draw_footer(self, surf: pygame.Surface, theme: Dict[str, object], hints: str) -> None:
        """Barra inferior con controles claros para R36 Ultra."""
        bar = pygame.Rect(PAGE_LEFT + 4, SCREEN_H - FOOTER_H - 6, PAGE_W - 8, FOOTER_H - 2)
        pygame.draw.rect(surf, theme["card_bg"], bar, border_radius=9)
        pygame.draw.rect(surf, theme["card_border"], bar, 2, border_radius=9)
        fsize = 14
        txt = self.font(fsize, bold=True).render(hints, True, theme["ink"])
        while txt.get_width() > bar.width - 18 and fsize > 11:
            fsize -= 1
            txt = self.font(fsize, bold=True).render(hints, True, theme["ink"])
        surf.blit(txt, (bar.centerx - txt.get_width() // 2, bar.centery - txt.get_height() // 2))

    def draw_overlays(self, surf: pygame.Surface) -> None:
        """Dibuja confeti, avisos temporales y el sello animado '¡BUEN TRABAJO, ITZEL!'."""
        for p in self.particulas:
            p.draw(surf)

        if self.toast_timer > 0 and self.toast_texto:
            f = self.font(18, bold=True)
            ts = f.render(self.toast_texto, True, (255, 255, 255))
            box = pygame.Rect(0, 0, ts.get_width() + 28, 38)
            box.center = (SCREEN_W // 2 + 16, PAGE_TOP + 26)
            pygame.draw.rect(surf, self.toast_color, box, border_radius=12)
            pygame.draw.rect(surf, (255, 255, 255), box, 2, border_radius=12)
            surf.blit(ts, (box.centerx - ts.get_width() // 2, box.centery - ts.get_height() // 2))

        if self.sello_timer > 0:
            # Efecto de sello escolar azul que rebota al caer sobre el cuaderno
            pop = min(1.0, (2.4 - self.sello_timer) / 0.18)
            scale = 1.45 - 0.45 * pop
            stamp = pygame.Surface((290, 128), pygame.SRCALPHA)
            blue = (34, 102, 206, 232)
            fill = (232, 244, 255, 224)
            pygame.draw.ellipse(stamp, fill, (6, 6, 278, 116))
            pygame.draw.ellipse(stamp, blue, (6, 6, 278, 116), 5)
            pygame.draw.ellipse(stamp, blue, (14, 14, 262, 100), 2)

            # Muñequito simpático del sello sosteniendo cuaderno
            pygame.draw.circle(stamp, blue, (58, 56), 16, 3)
            pygame.draw.circle(stamp, blue, (53, 53), 2)
            pygame.draw.circle(stamp, blue, (63, 53), 2)
            pygame.draw.arc(stamp, blue, (50, 56, 16, 10), math.pi, 2 * math.pi, 2)
            pygame.draw.line(stamp, blue, (58, 72), (58, 92), 3)
            pygame.draw.line(stamp, blue, (44, 78), (76, 74), 3)
            pygame.draw.rect(stamp, blue, (72, 62, 18, 14), 2)

            t1 = self.font(18, bold=True).render("¡BUEN TRABAJO,", True, (34, 102, 206))
            t2 = self.font(24, bold=True).render("ITZEL! ★", True, (34, 102, 206))
            stamp.blit(t1, (104, 34))
            stamp.blit(t2, (118, 60))

            rot = pygame.transform.rotozoom(stamp, 9.0, scale)
            rect = rot.get_rect(center=(SCREEN_W // 2 + 20, SCREEN_H // 2 - 20))
            surf.blit(rot, rect)

    # --- Ilustraciones personalizadas de Itzel (100% vectoriales en Pygame) ---

    def draw_itzel_avatar(self, surf: pygame.Surface, cx: int, cy: int, scale: float = 1.0, phase: float = 0.0) -> None:
        """Dibuja el avatar tierno de Itzel: cabello castaño, moño rosa-azul y lentes magenta."""
        s = scale
        bob = int(math.sin(phase * 2.5) * 3 * s)
        y = cy + bob

        # Cabello trasero y coleta lateral
        pygame.draw.ellipse(surf, (92, 58, 44), (int(cx - 46 * s), int(y - 44 * s), int(92 * s), int(84 * s)))
        pygame.draw.ellipse(surf, (78, 48, 36), (int(cx - 60 * s), int(y + 2 * s), int(28 * s), int(46 * s)))

        # Moño rosa-azul en la coleta (como su manualidad)
        bow_x, bow_y = int(cx - 42 * s), int(y + 12 * s)
        pygame.draw.polygon(surf, (232, 62, 146), [(bow_x, bow_y), (bow_x - int(14 * s), bow_y - int(9 * s)), (bow_x - int(14 * s), bow_y + int(9 * s))])
        pygame.draw.polygon(surf, (62, 134, 232), [(bow_x, bow_y), (bow_x + int(14 * s), bow_y - int(9 * s)), (bow_x + int(14 * s), bow_y + int(9 * s))])
        pygame.draw.circle(surf, (255, 224, 102), (bow_x, bow_y), max(3, int(5 * s)))

        # Carita cálida
        pygame.draw.circle(surf, (242, 198, 158), (cx, int(y + 4 * s)), int(36 * s))
        # Fleco lateral
        pygame.draw.polygon(
            surf,
            (92, 58, 44),
            [
                (int(cx - 38 * s), int(y - 10 * s)),
                (int(cx - 26 * s), int(y - 38 * s)),
                (int(cx + 26 * s), int(y - 36 * s)),
                (int(cx + 38 * s), int(y - 6 * s)),
                (int(cx + 8 * s), int(y - 18 * s)),
            ],
        )

        # Lentes de armazón magenta con brillos (¡su rasgo característico!)
        frame_col = (214, 34, 128)
        glass_fill = (255, 240, 248)
        left_g = pygame.Rect(int(cx - 31 * s), int(y - 6 * s), int(26 * s), int(20 * s))
        right_g = pygame.Rect(int(cx + 5 * s), int(y - 6 * s), int(26 * s), int(20 * s))
        pygame.draw.rect(surf, glass_fill, left_g, border_radius=max(4, int(8 * s)))
        pygame.draw.rect(surf, glass_fill, right_g, border_radius=max(4, int(8 * s)))
        pygame.draw.rect(surf, frame_col, left_g, max(2, int(4 * s)), border_radius=max(4, int(8 * s)))
        pygame.draw.rect(surf, frame_col, right_g, max(2, int(4 * s)), border_radius=max(4, int(8 * s)))
        pygame.draw.line(surf, frame_col, (left_g.right, y + int(3 * s)), (right_g.left, y + int(3 * s)), max(2, int(3 * s)))
        # Brillos en los lentes
        pygame.draw.circle(surf, (255, 232, 248), (left_g.x + int(6 * s), left_g.y + int(5 * s)), max(1, int(2 * s)))
        pygame.draw.circle(surf, (255, 232, 248), (right_g.x + int(6 * s), right_g.y + int(5 * s)), max(1, int(2 * s)))

        # Ojitos felices cerrados en arco (como en su cartel)
        pygame.draw.arc(surf, (48, 32, 42), (left_g.x + int(5 * s), left_g.y + int(6 * s), int(16 * s), int(10 * s)), 0.2, math.pi - 0.2, max(2, int(2.5 * s)))
        pygame.draw.arc(surf, (48, 32, 42), (right_g.x + int(5 * s), right_g.y + int(6 * s), int(16 * s), int(10 * s)), 0.2, math.pi - 0.2, max(2, int(2.5 * s)))

        # Chapitas y sonrisa
        pygame.draw.circle(surf, (246, 152, 168), (int(cx - 22 * s), int(y + 18 * s)), max(2, int(5 * s)))
        pygame.draw.circle(surf, (246, 152, 168), (int(cx + 22 * s), int(y + 18 * s)), max(2, int(5 * s)))
        pygame.draw.arc(surf, (84, 42, 48), (int(cx - 10 * s), int(y + 14 * s), int(20 * s), int(14 * s)), math.pi + 0.3, 2 * math.pi - 0.3, max(2, int(2.5 * s)))

    def draw_butterfly(self, surf: pygame.Surface, cx: int, cy: int, color: Tuple[int, int, int], size: int = 16, phase: float = 0.0) -> None:
        """Dibuja una mariposa animada (uno de los adornos favoritos de Itzel)."""
        flap = 0.65 + 0.35 * abs(math.sin(phase * 4.0))
        w = max(4, int(size * flap))
        h = max(4, int(size * 0.72))
        light = tuple(min(255, c + 55) for c in color)
        pygame.draw.ellipse(surf, color, (cx - w - 2, cy - h, w, h + 2))
        pygame.draw.ellipse(surf, color, (cx + 2, cy - h, w, h + 2))
        pygame.draw.ellipse(surf, light, (cx - int(w * 0.8) - 2, cy, int(w * 0.8), int(h * 0.85)))
        pygame.draw.ellipse(surf, light, (cx + 2, cy, int(w * 0.8), int(h * 0.85)))
        pygame.draw.line(surf, (58, 44, 62), (cx, cy - h // 2), (cx, cy + h // 2), 2)

    def draw_puppy_buddy(self, surf: pygame.Surface, cx: int, cy: int, scale: float = 1.0) -> None:
        """Perrito blanco con oreja negra inspirado en los dibujos tiernos del cuaderno."""
        s = scale
        # Cuerpo y cabecita blanca con contorno de lápiz
        pygame.draw.ellipse(surf, (252, 250, 246), (int(cx - 24 * s), int(cy - 18 * s), int(48 * s), int(32 * s)))
        pygame.draw.ellipse(surf, (42, 46, 58), (int(cx - 24 * s), int(cy - 18 * s), int(48 * s), int(32 * s)), 2)
        # Oreja oscura colgante
        pygame.draw.ellipse(surf, (40, 44, 54), (int(cx - 20 * s), int(cy - 6 * s), int(14 * s), int(24 * s)))
        # Naricita y ojo feliz
        pygame.draw.circle(surf, (38, 42, 52), (int(cx + 22 * s), int(cy - 6 * s)), max(3, int(4 * s)))
        pygame.draw.circle(surf, (38, 42, 52), (int(cx + 4 * s), int(cy - 6 * s)), max(2, int(3 * s)))
        pygame.draw.arc(surf, (38, 42, 52), (int(cx + 2 * s), int(cy - 2 * s), int(14 * s), int(10 * s)), math.pi + 0.2, 2 * math.pi - 0.2, 2)

    def draw_star(self, surf: pygame.Surface, cx: int, cy: int, r: int, color: Tuple[int, int, int], outline: Tuple[int, int, int] = (92, 74, 34)) -> None:
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rad = r if i % 2 == 0 else r * 0.46
            pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
        pygame.draw.polygon(surf, color, pts)
        pygame.draw.polygon(surf, outline, pts, 2)

    def draw_wrapped_text(
        self,
        surf: pygame.Surface,
        text: str,
        rect: pygame.Rect,
        size: int,
        color: Tuple[int, int, int],
        bold: bool = False,
        line_spacing: int = 4,
        center_x: bool = False,
    ) -> int:
        """Envuelve texto limpiamente dentro de un rectángulo y devuelve la Y final."""
        font = self.font(size, bold=bold)
        words = text.split(" ")
        lines: List[str] = []
        cur = ""
        for w in words:
            test = (cur + " " + w).strip()
            if font.size(test)[0] <= rect.width or not cur:
                cur = test
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)

        y = rect.y
        for line in lines:
            ls = font.render(line, True, color)
            x = rect.centerx - ls.get_width() // 2 if center_x else rect.x
            if y + ls.get_height() <= rect.bottom + 8:
                surf.blit(ls, (x, y))
            y += ls.get_height() + line_spacing
        return y

    def draw_card(
        self,
        surf: pygame.Surface,
        rect: pygame.Rect,
        bg: Tuple[int, int, int],
        border: Tuple[int, int, int],
        border_w: int = 2,
        radius: int = 12,
    ) -> None:
        pygame.draw.rect(surf, bg, rect, border_radius=radius)
        pygame.draw.rect(surf, border, rect, border_w, border_radius=radius)
