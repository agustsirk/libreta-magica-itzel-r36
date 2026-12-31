# -*- coding: utf-8 -*-
"""
Páginas de MATEMÁTICAS de La Libreta Mágica de Itzel (5° B):
- `PaginaDecimales`: Tabla posicional C·D·U . d·c·m + playeritas estampadas + lectura de decimales
- `PaginaFracciones`: Comparación de fracciones (<, =, >) con multiplicación cruzada y decimales
- `PaginaRectaNumerica`: Saltos animados sobre la recta numérica con nubes de colores
- `PaginaCuadradoMagico`: Cuadrados mágicos 3×3 con sumas en vivo por fila y columna
- `PaginaLaberinto`: Laberinto matemático y cadenas numéricas (enteros y decimales)
- `PaginaOperaciones`: La Papelería de Itzel, jerarquía de operaciones y multiplicación decimal
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Set, Tuple
import pygame

from config import COLOR_BY_ID, PAGE_LEFT, PAGE_RIGHT, PAGE_TOP, PAGE_W
from game.curriculum import RepositorioTemario
from game.input_mgr import InputFrame
from game.pages.base import PaginaBase, TecladoNumerico, comparar_numero_str


# ==============================================================================
# 1. CANTIDADES CON PUNTO DECIMAL (C·D·U . d·c·m + PLAYERITAS)
# ==============================================================================
class PaginaDecimales(PaginaBase):
    """Valor posicional decimal y correspondencia número ↔ texto con playeritas ilustradas."""

    page_id = "decimales"
    titulo = "Cantidades con Punto Decimal"
    categoria = "MATE"
    descripcion_indice = "Valor posicional C·D·U.d·c·m y lectura"

    COLUMNAS = (
        ("C", "Centena", (246, 206, 72)),
        ("D", "Decena", (240, 128, 128)),
        ("U", "Unidad", (94, 174, 240)),
        (".", "Punto", (226, 232, 240)),
        ("d", "Décimos", (242, 162, 204)),
        ("c", "Centés.", (246, 224, 134)),
        ("m", "Milés.", (136, 212, 132)),
    )

    def __init__(self, app) -> None:
        super().__init__(app)
        self.ejercicios = RepositorioTemario.decimales()
        self.idx: int = 0
        self.sel: int = 0
        self.resueltos: Set[int] = set()
        self.mostrar_pista: bool = False

    def footer_hints(self) -> str:
        return "↑/↓: Elegir lectura | A: Comprobar | X: Ver pista | ←/→: Cambiar número"

    def _split_cdu_dcm(self, numero: str) -> List[str]:
        partes = numero.split(".")
        ent = partes[0].rjust(3, " ")
        dec = (partes[1] if len(partes) > 1 else "").ljust(3, " ")
        return [ent[0], ent[1], ent[2], ".", dec[0], dec[1], dec[2]]

    def _draw_playera(self, surf: pygame.Surface, rect: pygame.Rect, numero: str, patron: str, ui, theme) -> None:
        # Silueta de playera escolar dibujada
        cx, cy = rect.centerx, rect.centery
        pts = [
            (rect.x + 28, rect.y + 8),
            (rect.right - 28, rect.y + 8),
            (rect.right - 4, rect.y + 34),
            (rect.right - 20, rect.y + 58),
            (rect.right - 30, rect.y + 46),
            (rect.right - 30, rect.bottom - 8),
            (rect.x + 30, rect.bottom - 8),
            (rect.x + 30, rect.y + 46),
            (rect.x + 20, rect.y + 58),
            (rect.x + 4, rect.y + 34),
        ]
        pygame.draw.polygon(surf, (255, 253, 248), pts)
        # Patrón dibujado por Itzel (rayas, puntos, cuadros, diagonal)
        pat_col = (232, 214, 238)
        if patron == "rayas":
            for y in range(rect.y + 24, rect.bottom - 12, 16):
                pygame.draw.line(surf, pat_col, (rect.x + 34, y), (rect.right - 34, y), 4)
        elif patron == "puntos":
            for y in range(rect.y + 26, rect.bottom - 14, 20):
                for x in range(rect.x + 42, rect.right - 40, 24):
                    pygame.draw.circle(surf, pat_col, (x, y), 5)
        elif patron == "cuadros":
            for y in range(rect.y + 24, rect.bottom - 12, 18):
                pygame.draw.line(surf, pat_col, (rect.x + 34, y), (rect.right - 34, y), 2)
            for x in range(rect.x + 44, rect.right - 38, 22):
                pygame.draw.line(surf, pat_col, (x, rect.y + 18), (x, rect.bottom - 10), 2)
        else:
            for d in range(-40, 120, 22):
                pygame.draw.line(surf, pat_col, (rect.x + 32, rect.y + 40 + d // 2), (rect.right - 32, rect.y + 16 + d // 2), 4)

        pygame.draw.polygon(surf, theme["accent"], pts, 3)
        # Cuello en V
        pygame.draw.polygon(surf, theme["paper_bg"], [(cx - 18, rect.y + 8), (cx + 18, rect.y + 8), (cx, rect.y + 24)])
        pygame.draw.lines(surf, theme["accent"], False, [(cx - 18, rect.y + 8), (cx, rect.y + 24), (cx + 18, rect.y + 8)], 2)

        num_s = ui.font(26, bold=True).render(numero, True, theme["ink"])
        box = pygame.Rect(cx - num_s.get_width() // 2 - 10, cy - 8, num_s.get_width() + 20, 36)
        pygame.draw.rect(surf, (255, 255, 255), box, border_radius=8)
        pygame.draw.rect(surf, theme["card_border"], box, 2, border_radius=8)
        surf.blit(num_s, (box.centerx - num_s.get_width() // 2, box.centery - num_s.get_height() // 2))

    def handle_input(self, frame: InputFrame) -> None:
        ej = self.ejercicios[self.idx]
        if frame.dx != 0:
            self.idx = (self.idx + frame.dx) % len(self.ejercicios)
            self.sel = 0
            self.mostrar_pista = False
            self.app.audio.play("click")
        if frame.dy != 0:
            self.sel = (self.sel + frame.dy) % len(ej.opciones_texto)
            self.app.audio.play("click")
        if frame.x:
            self.mostrar_pista = not self.mostrar_pista
            self.app.audio.play("click")
        if frame.a:
            elegida = ej.opciones_texto[self.sel]
            if elegida == ej.lectura:
                self.resueltos.add(self.idx)
                self.app.audio.play("ok")
                self.app.progreso.actualizar_estado_pagina(self.page_id, self.to_dict())
                self.app.ui.mostrar_aviso("¡Exacto! Muy buena lectura decimal ★", (42, 168, 98), 1.3)
                if len(self.resueltos) >= len(self.ejercicios):
                    self.marcar_completada("¡EXPERTA EN DECIMALES!")
                else:
                    self.idx = (self.idx + 1) % len(self.ejercicios)
                    self.sel = 0
                    self.mostrar_pista = False
            else:
                self.app.audio.play("retry")
                self.app.ui.mostrar_aviso("Fíjate cuántas cifras hay después del punto", (220, 74, 92), 1.4)

    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        ui = self.app.ui
        ej = self.ejercicios[self.idx]

        # Tabla de valor posicional C D U . d c m (como el robot del Anexo 10!)
        tbl_x = PAGE_LEFT + 22
        tbl_y = PAGE_TOP + 10
        col_w = (PAGE_W - 44) // 7
        digs = self._split_cdu_dcm(ej.numero)

        for i, (letra, nombre, bg) in enumerate(self.COLUMNAS):
            cx = tbl_x + i * col_w
            hdr = pygame.Rect(cx, tbl_y, col_w - 4, 46)
            val = pygame.Rect(cx, tbl_y + 48, col_w - 4, 46)
            pygame.draw.rect(surf, bg, hdr, border_radius=8)
            pygame.draw.rect(surf, (60, 70, 90), hdr, 2, border_radius=8)
            l_s = ui.font(20, bold=True).render(letra, True, (30, 38, 56))
            n_s = ui.font(11, bold=True).render(nombre, True, (36, 44, 62))
            surf.blit(l_s, (hdr.centerx - l_s.get_width() // 2, hdr.y + 3))
            surf.blit(n_s, (hdr.centerx - n_s.get_width() // 2, hdr.y + 27))

            pygame.draw.rect(surf, (255, 255, 255), val, border_radius=8)
            pygame.draw.rect(surf, theme["card_border"], val, 2, border_radius=8)
            d_s = ui.font(24, bold=True).render(digs[i].strip(), True, theme["ink"])
            surf.blit(d_s, (val.centerx - d_s.get_width() // 2, val.centery - d_s.get_height() // 2))

        # Playera ilustrada + tarjeta de progreso y pista posicional
        playera_rect = pygame.Rect(PAGE_LEFT + 24, tbl_y + 108, 194, 152)
        self._draw_playera(surf, playera_rect, ej.numero, ej.patron_playera, ui, theme)

        info_rect = pygame.Rect(playera_rect.right + 16, tbl_y + 108, PAGE_RIGHT - playera_rect.right - 32, 152)
        ui.draw_card(surf, info_rect, theme["card_bg"], theme["card_border"], 2, 12)
        p1 = ui.font(17, bold=True).render(
            f"Reto {self.idx + 1}/{len(self.ejercicios)}   (Resueltos: {len(self.resueltos)}/{len(self.ejercicios)})",
            True,
            theme["accent"],
        )
        surf.blit(p1, (info_rect.x + 14, info_rect.y + 12))
        ui.draw_wrapped_text(
            surf,
            "¿Cómo se lee correctamente la cantidad de esta playera?",
            pygame.Rect(info_rect.x + 14, info_rect.y + 42, info_rect.width - 28, 52),
            16,
            theme["ink"],
            bold=True,
        )
        if self.mostrar_pista:
            ui.draw_wrapped_text(
                surf,
                f"Pista: {ej.pregunta_posicional} → {ej.respuesta_posicional}",
                pygame.Rect(info_rect.x + 14, info_rect.y + 98, info_rect.width - 28, 46),
                14,
                theme["accent2"],
                bold=True,
            )
        else:
            tip = ui.font(13).render("1 cifra=décimos · 2=centésimos · 3=milésimos (X: pista)", True, theme["muted"])
            surf.blit(tip, (info_rect.x + 14, info_rect.bottom - 28))

        # 3 tarjetas de opciones de lectura
        opt_y = playera_rect.bottom + 18
        for i, texto in enumerate(ej.opciones_texto):
            orect = pygame.Rect(PAGE_LEFT + 22, opt_y + i * 94, PAGE_W - 44, 80)
            is_sel = i == self.sel
            done = self.idx in self.resueltos and texto == ej.lectura
            bg = theme["success"] if done else (theme["accent"] if is_sel else (255, 255, 255))
            fg = (255, 255, 255) if (is_sel or done) else theme["ink"]
            ui.draw_card(surf, orect, bg, (255, 224, 92) if is_sel else theme["card_border"], 3 if is_sel else 2, 12)
            prefix = "✓ " if done else ("▶ " if is_sel else "   ")
            ui.draw_wrapped_text(surf, prefix + texto, orect.inflate(-24, -16), 18, fg, bold=True)

    def to_dict(self) -> Dict[str, Any]:
        return {"resueltos": sorted(self.resueltos)}

    def from_dict(self, data: Dict[str, Any]) -> None:
        raw = data.get("resueltos", [])
        if isinstance(raw, list):
            self.resueltos = {int(x) for x in raw if 0 <= int(x) < len(self.ejercicios)}


# ==============================================================================
# 2. FRACCIONES (<, =, >) Y CONVERSIÓN DECIMAL
# ==============================================================================
class PaginaFracciones(PaginaBase):
    """Compara fracciones con multiplicación cruzada y convierte fracciones decimales."""

    page_id = "fracciones"
    titulo = "Fracciones y Decimales"
    categoria = "MATE"
    descripcion_indice = "Compara (<, =, >) y convierte /10, /100"

    def __init__(self, app) -> None:
        super().__init__(app)
        self.ejercicios = RepositorioTemario.fracciones()
        self.idx: int = 0
        self.sel: int = 0
        self.resueltos: Set[int] = set()
        self.ver_pista: bool = False

    def footer_hints(self) -> str:
        return "←/→: Elegir opción | A: Comprobar | X: Pista cruzada | ↑/↓: Cambiar reto"

    def handle_input(self, frame: InputFrame) -> None:
        ej = self.ejercicios[self.idx]
        if frame.dx != 0:
            self.sel = (self.sel + frame.dx) % len(ej.opciones)
            self.app.audio.play("click")
        if frame.dy != 0:
            self.idx = (self.idx + frame.dy) % len(self.ejercicios)
            self.sel = 0
            self.ver_pista = False
            self.app.audio.play("click")
        if frame.x:
            self.ver_pista = not self.ver_pista
            self.app.audio.play("click")
        if frame.a:
            if ej.opciones[self.sel] == ej.respuesta:
                self.resueltos.add(self.idx)
                self.app.audio.play("ok")
                self.app.progreso.actualizar_estado_pagina(self.page_id, self.to_dict())
                self.app.ui.mostrar_aviso("¡Correcto! ¡Muy bien hecho, Itzel! ★", (42, 168, 98), 1.3)
                if len(self.resueltos) >= len(self.ejercicios):
                    self.marcar_completada("¡MAESTRA DE FRACCIONES!")
                else:
                    self.idx = (self.idx + 1) % len(self.ejercicios)
                    self.sel = 0
                    self.ver_pista = False
            else:
                self.app.audio.play("retry")
                self.ver_pista = True
                self.app.ui.mostrar_aviso("Mira la pista abajo e intenta otra vez", (220, 74, 92), 1.4)

    def _draw_frac(self, surf: pygame.Surface, cx: int, cy: int, num: int, den: int, ui, theme) -> None:
        n_s = ui.font(38, bold=True).render(str(num), True, theme["ink"])
        d_s = ui.font(38, bold=True).render(str(den), True, theme["ink"])
        w = max(n_s.get_width(), d_s.get_width(), 56)
        surf.blit(n_s, (cx - n_s.get_width() // 2, cy - 48))
        pygame.draw.line(surf, theme["accent"], (cx - w // 2 - 6, cy), (cx + w // 2 + 6, cy), 4)
        surf.blit(d_s, (cx - d_s.get_width() // 2, cy + 8))

    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        ui = self.app.ui
        ej = self.ejercicios[self.idx]

        # Encabezado de reto
        hdr = pygame.Rect(PAGE_LEFT + 22, PAGE_TOP + 10, PAGE_W - 44, 68)
        ui.draw_card(surf, hdr, theme["card_bg"], theme["card_border"], 2, 12)
        t1 = ui.font(16, bold=True).render(
            f"Reto {self.idx + 1}/{len(self.ejercicios)}   |   Completados: {len(self.resueltos)}/{len(self.ejercicios)}",
            True,
            theme["accent"],
        )
        surf.blit(t1, (hdr.x + 14, hdr.y + 8))
        t2 = ui.font(17, bold=True).render(ej.enunciado, True, theme["ink"])
        surf.blit(t2, (hdr.x + 14, hdr.y + 34))

        # Área visual principal de la fracción
        stage = pygame.Rect(PAGE_LEFT + 22, hdr.bottom + 14, PAGE_W - 44, 210)
        ui.draw_card(surf, stage, (255, 254, 249), theme["accent2"], 2, 14)

        if ej.tipo == "comparar":
            self._draw_frac(surf, stage.x + 150, stage.centery, ej.izq_num, ej.izq_den, ui, theme)
            # Círculo central para el signo < = >
            pygame.draw.circle(surf, theme["card_bg"], (stage.centerx, stage.centery), 36)
            pygame.draw.circle(surf, theme["accent"], (stage.centerx, stage.centery), 36, 3)
            shown = ej.respuesta if self.idx in self.resueltos else ej.opciones[self.sel]
            s_s = ui.font(38, bold=True).render(shown, True, theme["accent"])
            surf.blit(s_s, (stage.centerx - s_s.get_width() // 2, stage.centery - s_s.get_height() // 2))
            self._draw_frac(surf, stage.right - 150, stage.centery, ej.der_num, ej.der_den, ui, theme)

            # Líneas de multiplicación cruzada cuando se activa la pista
            if self.ver_pista:
                pygame.draw.line(surf, (236, 128, 72), (stage.x + 175, stage.centery - 26), (stage.right - 175, stage.centery + 26), 2)
                pygame.draw.line(surf, (62, 174, 212), (stage.x + 175, stage.centery + 26), (stage.right - 175, stage.centery - 26), 2)
                c1 = ui.font(18, bold=True).render(f"{ej.izq_num * ej.der_den}", True, (236, 128, 72))
                c2 = ui.font(18, bold=True).render(f"{ej.der_num * ej.izq_den}", True, (62, 174, 212))
                surf.blit(c1, (stage.x + 92, stage.y + 20))
                surf.blit(c2, (stage.right - 118, stage.y + 20))
        else:
            self._draw_frac(surf, stage.centerx - 110, stage.centery, ej.izq_num, ej.izq_den, ui, theme)
            eq = ui.font(40, bold=True).render("=", True, theme["accent"])
            surf.blit(eq, (stage.centerx - 20, stage.centery - 24))
            ans_box = pygame.Rect(stage.centerx + 36, stage.centery - 34, 150, 68)
            ui.draw_card(surf, ans_box, theme["card_bg"], theme["accent"], 3, 12)
            shown = ej.respuesta if self.idx in self.resueltos else "?"
            a_s = ui.font(34, bold=True).render(shown, True, theme["accent"])
            surf.blit(a_s, (ans_box.centerx - a_s.get_width() // 2, ans_box.centery - a_s.get_height() // 2))

        # Botones de opciones horizontales grandes
        opt_y = stage.bottom + 20
        n_opt = len(ej.opciones)
        ow = (PAGE_W - 44 - (n_opt - 1) * 14) // n_opt
        for i, opt in enumerate(ej.opciones):
            orect = pygame.Rect(PAGE_LEFT + 22 + i * (ow + 14), opt_y, ow, 76)
            is_sel = i == self.sel
            bg = theme["accent"] if is_sel else (255, 255, 255)
            fg = (255, 255, 255) if is_sel else theme["ink"]
            ui.draw_card(surf, orect, bg, (255, 224, 92) if is_sel else theme["card_border"], 3 if is_sel else 2, 14)
            osurf = ui.font(30, bold=True).render(opt, True, fg)
            surf.blit(osurf, (orect.centerx - osurf.get_width() // 2, orect.centery - osurf.get_height() // 2))

        # Caja de regla / pista de su libreta
        pista_rect = pygame.Rect(PAGE_LEFT + 22, opt_y + 94, PAGE_W - 44, 140)
        ui.draw_card(surf, pista_rect, (255, 250, 232), (236, 186, 86), 2, 12)
        if self.ver_pista:
            ui.draw_wrapped_text(surf, "★ Pista: " + ej.pista, pista_rect.inflate(-24, -18), 18, theme["ink"], bold=True)
        else:
            regla = (
                "Regla de tu cuaderno:\n"
                "• En '<', el pico señala la cantidad menor y la abertura la mayor.\n"
                "• Denominador 10 = 1 cifra decimal, 100 = 2 cifras, 1000 = 3 cifras.\n"
                "• Pulsa X si quieres ver la pista paso a paso."
            )
            y = pista_rect.y + 14
            for line in regla.split("\n"):
                ls = ui.font(15, bold=line.startswith("Regla")).render(line, True, theme["ink"])
                surf.blit(ls, (pista_rect.x + 16, y))
                y += 28

    def to_dict(self) -> Dict[str, Any]:
        return {"resueltos": sorted(self.resueltos)}

    def from_dict(self, data: Dict[str, Any]) -> None:
        raw = data.get("resueltos", [])
        if isinstance(raw, list):
            self.resueltos = {int(x) for x in raw if 0 <= int(x) < len(self.ejercicios)}


# ==============================================================================
# 3. SALTOS EN LA RECTA NUMÉRICA (CON NUBES DE COLORES Y POSITIVOS/NEGATIVOS)
# ==============================================================================
class PaginaRectaNumerica(PaginaBase):
    """Itzel salta sobre la recta numérica (negativos=rojo, cero=azul, positivos=verde)."""

    page_id = "recta_numerica"
    titulo = "Saltos en la Recta Numérica"
    categoria = "MATE"
    descripcion_indice = "Positivos, negativos y escalas"

    def __init__(self, app) -> None:
        super().__init__(app)
        self.ejercicios = RepositorioTemario.recta_numerica()
        self.idx: int = 0
        self.pos: int = self.ejercicios[0].inicio
        self.saltos: List[int] = [self.pos]
        self.resueltos: Set[int] = set()
        self.ver_pista: bool = False

    def footer_hints(self) -> str:
        return "←/→: Saltar en la recta | A: Comprobar destino | X: Pista | ↑/↓: Otro reto"

    def _cargar_reto(self, nuevo_idx: int) -> None:
        self.idx = nuevo_idx % len(self.ejercicios)
        ej = self.ejercicios[self.idx]
        self.pos = ej.inicio
        self.saltos = [self.pos]
        self.ver_pista = False

    def handle_input(self, frame: InputFrame) -> None:
        ej = self.ejercicios[self.idx]
        if frame.dx != 0:
            nueva = max(ej.min_val, min(ej.max_val, self.pos + frame.dx * ej.paso))
            if nueva != self.pos:
                self.pos = nueva
                self.saltos.append(self.pos)
                if len(self.saltos) > 22:
                    self.saltos.pop(0)
                self.app.audio.play("click")
        if frame.dy != 0:
            self._cargar_reto(self.idx + frame.dy)
            self.app.audio.play("click")
        if frame.x:
            self.ver_pista = not self.ver_pista
            self.app.audio.play("click")
        if frame.b:
            self.pos = ej.inicio
            self.saltos = [self.pos]
            self.app.audio.play("click")
        if frame.a:
            if self.pos == ej.objetivo:
                self.resueltos.add(self.idx)
                self.app.audio.play("ok")
                self.app.progreso.actualizar_estado_pagina(self.page_id, self.to_dict())
                self.app.ui.mostrar_aviso(f"¡Exacto! Llegaste al {ej.objetivo} ★", (42, 168, 98), 1.3)
                if len(self.resueltos) >= len(self.ejercicios):
                    self.marcar_completada("¡CAMPEONA DE LA RECTA!")
                else:
                    self._cargar_reto(self.idx + 1)
            else:
                self.app.audio.play("retry")
                self.ver_pista = True
                self.app.ui.mostrar_aviso(f"Estás en {self.pos}. ¡Cuenta los saltitos y vuelve a probar!", (220, 74, 92), 1.4)

    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        ui = self.app.ui
        ej = self.ejercicios[self.idx]

        # Enunciado dentro de tarjeta
        top = pygame.Rect(PAGE_LEFT + 20, PAGE_TOP + 10, PAGE_W - 40, 92)
        ui.draw_card(surf, top, theme["card_bg"], theme["card_border"], 2, 12)
        h1 = ui.font(16, bold=True).render(
            f"Reto {self.idx + 1}/{len(self.ejercicios)}   |   Resueltos: {len(self.resueltos)}/{len(self.ejercicios)}",
            True,
            theme["accent"],
        )
        surf.blit(h1, (top.x + 14, top.y + 8))
        ui.draw_wrapped_text(surf, ej.enunciado, pygame.Rect(top.x + 14, top.y + 34, top.width - 28, 52), 18, theme["ink"], bold=True)

        # Nube decorativa pastel alrededor de la recta (igual que su dibujo de 07/Oct!)
        stage = pygame.Rect(PAGE_LEFT + 20, top.bottom + 14, PAGE_W - 40, 260)
        ui.draw_card(surf, stage, (255, 254, 250), (176, 134, 224), 3, 22)

        # Flechas guía arriba: Disminuyen (azul izq) / Crecen (rojo der)
        arr_l = ui.font(14, bold=True).render("◀ Disminuyen (Restar)", True, (62, 132, 214))
        arr_r = ui.font(14, bold=True).render("Crecen (Sumar) ▶", True, (226, 76, 94))
        surf.blit(arr_l, (stage.x + 20, stage.y + 14))
        surf.blit(arr_r, (stage.right - arr_r.get_width() - 20, stage.y + 14))

        # Línea principal de la recta
        line_y = stage.y + 162
        lx1 = stage.x + 34
        lx2 = stage.right - 34
        pygame.draw.line(surf, (46, 56, 76), (lx1, line_y), (lx2, line_y), 4)
        # Puntas de flecha
        pygame.draw.polygon(surf, (62, 132, 214), [(lx1 - 12, line_y), (lx1 + 2, line_y - 8), (lx1 + 2, line_y + 8)])
        pygame.draw.polygon(surf, (226, 76, 94), [(lx2 + 12, line_y), (lx2 - 2, line_y - 8), (lx2 - 2, line_y + 8)])

        span = max(1, ej.max_val - ej.min_val)

        def val_to_x(v: int) -> int:
            return int(lx1 + (v - ej.min_val) * (lx2 - lx1) / span)

        # Arcos de saltitos recientes
        for i in range(1, len(self.saltos)):
            x_a = val_to_x(self.saltos[i - 1])
            x_b = val_to_x(self.saltos[i])
            if x_a != x_b:
                rx = min(x_a, x_b)
                rw = max(8, abs(x_b - x_a))
                col = (232, 92, 128) if x_b > x_a else (74, 152, 226)
                pygame.draw.arc(surf, col, (rx, line_y - 38, rw, 44), 0, math.pi, 3)

        # Marcas numéricas coloreadas por signo (negativos rojo, cero azul, positivos verde!)
        for v in range(ej.min_val, ej.max_val + 1, ej.paso):
            tx = val_to_x(v)
            es_principal = (span <= 14) or (v % 5 == 0) or (v == self.pos) or (v == ej.inicio)
            tick_h = 12 if es_principal else 7
            pygame.draw.line(surf, (46, 56, 76), (tx, line_y - tick_h), (tx, line_y + tick_h), 2)

            if es_principal:
                if v < 0:
                    c_bg = (244, 114, 128)
                elif v == 0:
                    c_bg = (96, 174, 242)
                else:
                    c_bg = (118, 206, 134)
                if span <= 14:
                    pygame.draw.circle(surf, c_bg, (tx, line_y + 34), 16)
                    pygame.draw.circle(surf, (48, 56, 74), (tx, line_y + 34), 16, 1)
                    ns = ui.font(13, bold=True).render(str(v), True, (255, 255, 255))
                    surf.blit(ns, (tx - ns.get_width() // 2, line_y + 34 - ns.get_height() // 2))
                else:
                    ns = ui.font(13, bold=True).render(str(v), True, theme["ink"])
                    surf.blit(ns, (tx - ns.get_width() // 2, line_y + 20))

        # Bandera de inicio
        ix = val_to_x(ej.inicio)
        pygame.draw.line(surf, (140, 96, 212), (ix, line_y - 12), (ix, line_y - 52), 3)
        pygame.draw.polygon(surf, (140, 96, 212), [(ix, line_y - 52), (ix + 24, line_y - 44), (ix, line_y - 36)])

        # Avatar saltador de Itzel en la posición actual
        px = val_to_x(self.pos)
        ui.draw_itzel_avatar(surf, px, line_y - 78, scale=0.62, phase=self.tiempo * 1.4)
        pos_pill = pygame.Rect(px - 34, line_y - 36, 68, 24)
        pygame.draw.rect(surf, theme["accent"], pos_pill, border_radius=8)
        ps = ui.font(15, bold=True).render(str(self.pos), True, (255, 255, 255))
        surf.blit(ps, (pos_pill.centerx - ps.get_width() // 2, pos_pill.centery - ps.get_height() // 2))

        # Leyenda de colores de signos + pista
        bot = pygame.Rect(PAGE_LEFT + 20, stage.bottom + 14, PAGE_W - 40, 174)
        ui.draw_card(surf, bot, theme["card_bg"], theme["card_border"], 2, 12)
        legend = [
            ("Negativos = Rojo", (232, 86, 102)),
            ("El Cero = Azul", (78, 158, 236)),
            ("Positivos = Verde", (78, 192, 108)),
        ]
        for i, (txt, col) in enumerate(legend):
            lx = bot.x + 18 + i * 206
            pygame.draw.circle(surf, col, (lx + 10, bot.y + 24), 9)
            ls = ui.font(15, bold=True).render(txt, True, theme["ink"])
            surf.blit(ls, (lx + 26, bot.y + 15))

        info = f"Inicio: {ej.inicio}   |   Posición actual: {self.pos}   |   B: Volver al inicio"
        isurf = ui.font(16, bold=True).render(info, True, theme["accent2"])
        surf.blit(isurf, (bot.x + 18, bot.y + 54))

        if self.ver_pista:
            ui.draw_wrapped_text(surf, "★ Pista: " + ej.pista, pygame.Rect(bot.x + 18, bot.y + 92, bot.width - 36, 70), 17, theme["ink"], bold=True)
        else:
            ui.draw_wrapped_text(
                surf,
                "Recuerda: en la recta numérica, cuanto más a la derecha está un número, ¡mayor es su valor! (Ej: 3 > -5).",
                pygame.Rect(bot.x + 18, bot.y + 92, bot.width - 36, 70),
                16,
                theme["muted"],
            )

    def to_dict(self) -> Dict[str, Any]:
        return {"resueltos": sorted(self.resueltos)}

    def from_dict(self, data: Dict[str, Any]) -> None:
        raw = data.get("resueltos", [])
        if isinstance(raw, list):
            self.resueltos = {int(x) for x in raw if 0 <= int(x) < len(self.ejercicios)}


# ==============================================================================
# 4. CUADRADOS MÁGICOS 3×3
# ==============================================================================
class PaginaCuadradoMagico(PaginaBase):
    """Completa cuadrados mágicos 3x3 viendo en tiempo real cuánto suma cada fila y columna."""

    page_id = "cuadrado_magico"
    titulo = "Cuadrados Mágicos 3×3"
    categoria = "MATE"
    descripcion_indice = "Filas y columnas suman lo mismo"

    def __init__(self, app) -> None:
        super().__init__(app)
        self.retos = RepositorioTemario.cuadrados_magicos()
        self.idx: int = 0
        self.valores: List[List[int]] = []
        self.r: int = 0
        self.c: int = 1
        self.resueltos: Set[int] = set()
        self._cargar(0)

    def footer_hints(self) -> str:
        return "D-Pad: Celda | A: +1 | B: -1 | X: +5 | Y: Siguiente cuadrado"

    def _cargar(self, idx: int) -> None:
        self.idx = idx % len(self.retos)
        cm = self.retos[self.idx]
        self.valores = [
            [cm.solucion[r][c] if cm.fijas[r][c] else 0 for c in range(3)]
            for r in range(3)
        ]
        # Posicionar cursor en la primera celda editable
        for r in range(3):
            for c in range(3):
                if not cm.fijas[r][c]:
                    self.r, self.c = r, c
                    return

    def _esta_completo(self) -> bool:
        cm = self.retos[self.idx]
        t = cm.suma_objetivo
        for i in range(3):
            if sum(self.valores[i]) != t:
                return False
            if sum(self.valores[r][i] for r in range(3)) != t:
                return False
        d1 = self.valores[0][0] + self.valores[1][1] + self.valores[2][2]
        d2 = self.valores[0][2] + self.valores[1][1] + self.valores[2][0]
        return d1 == t and d2 == t and all(self.valores[r][c] > 0 for r in range(3) for c in range(3))

    def handle_input(self, frame: InputFrame) -> None:
        cm = self.retos[self.idx]
        if frame.dx != 0:
            self.c = (self.c + frame.dx) % 3
            self.app.audio.play("click")
        if frame.dy != 0:
            self.r = (self.r + frame.dy) % 3
            self.app.audio.play("click")
        if frame.y:
            self._cargar(self.idx + 1)
            self.app.audio.play("click")
            return

        if not cm.fijas[self.r][self.c]:
            delta = 0
            if frame.a:
                delta = 1
            elif frame.b:
                delta = -1
            elif frame.x:
                delta = 5
            if delta != 0:
                self.valores[self.r][self.c] = max(0, min(99, self.valores[self.r][self.c] + delta))
                self.app.audio.play("click")
                if self._esta_completo():
                    self.resueltos.add(self.idx)
                    self.app.progreso.actualizar_estado_pagina(self.page_id, self.to_dict())
                    self.app.audio.play("ok")
                    self.app.ui.mostrar_aviso(f"¡Cuadrado mágico = {cm.suma_objetivo} perfecto! ★", (42, 168, 98), 1.5)
                    if len(self.resueltos) >= 2:
                        self.marcar_completada("¡GENIA DE LOS CUADRADOS!")
        elif frame.a or frame.b or frame.x:
            self.app.audio.play("retry")
            self.app.ui.mostrar_aviso("Ese número es fijo. Muévete a una casilla blanca", (220, 118, 62), 1.0)

    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        ui = self.app.ui
        cm = self.retos[self.idx]

        top = pygame.Rect(PAGE_LEFT + 20, PAGE_TOP + 10, PAGE_W - 40, 74)
        ui.draw_card(surf, top, theme["card_bg"], theme["card_border"], 2, 12)
        t1 = ui.font(21, bold=True).render(f"{cm.titulo}   (Reto {self.idx + 1}/{len(self.retos)})", True, theme["accent"])
        t2 = ui.font(15).render(f"Todas las filas, columnas y diagonales deben sumar exactamente {cm.suma_objetivo}.", True, theme["ink"])
        surf.blit(t1, (top.x + 14, top.y + 10))
        surf.blit(t2, (top.x + 14, top.y + 42))

        # Cuadrícula 3x3 grande con sumas laterales e inferiores en vivo
        cell = 104
        gx = PAGE_LEFT + 124
        gy = top.bottom + 24

        for r in range(3):
            for c in range(3):
                rect = pygame.Rect(gx + c * (cell + 8), gy + r * (cell + 8), cell, cell)
                es_fija = cm.fijas[r][c]
                es_sel = (r == self.r and c == self.c)
                bg = (232, 240, 250) if es_fija else (255, 255, 255)
                if es_sel:
                    bg = (255, 244, 198) if not es_fija else (222, 232, 248)
                border = theme["accent"] if es_sel else theme["card_border"]
                ui.draw_card(surf, rect, bg, border, 4 if es_sel else 2, 14)

                val = self.valores[r][c]
                txt = str(val) if (es_fija or val > 0) else "?"
                col = theme["ink"] if es_fija else theme["accent"]
                vs = ui.font(38, bold=True).render(txt, True, col)
                surf.blit(vs, (rect.centerx - vs.get_width() // 2, rect.centery - vs.get_height() // 2))

            # Suma de esta fila a la derecha
            s_row = sum(self.valores[r])
            ok_row = s_row == cm.suma_objetivo
            rpill = pygame.Rect(gx + 3 * (cell + 8) + 12, gy + r * (cell + 8) + 32, 86, 40)
            ui.draw_card(surf, rpill, theme["success"] if ok_row else theme["card_bg"], theme["card_border"], 2, 10)
            rs = ui.font(18, bold=True).render(f"={s_row}", True, (255, 255, 255) if ok_row else theme["ink"])
            surf.blit(rs, (rpill.centerx - rs.get_width() // 2, rpill.centery - rs.get_height() // 2))

        # Sumas de cada columna abajo
        for c in range(3):
            s_col = sum(self.valores[r][c] for r in range(3))
            ok_col = s_col == cm.suma_objetivo
            cpill = pygame.Rect(gx + c * (cell + 8) + 10, gy + 3 * (cell + 8) + 10, 84, 38)
            ui.draw_card(surf, cpill, theme["success"] if ok_col else theme["card_bg"], theme["card_border"], 2, 10)
            cs = ui.font(18, bold=True).render(f"={s_col}", True, (255, 255, 255) if ok_col else theme["ink"])
            surf.blit(cs, (cpill.centerx - cs.get_width() // 2, cpill.centery - cs.get_height() // 2))

        # Diagonales
        d1 = self.valores[0][0] + self.valores[1][1] + self.valores[2][2]
        d2 = self.valores[0][2] + self.valores[1][1] + self.valores[2][0]
        d_box = pygame.Rect(PAGE_LEFT + 20, gy + 3 * (cell + 8) + 64, PAGE_W - 40, 52)
        ui.draw_card(surf, d_box, (255, 250, 232), (236, 186, 86), 2, 10)
        dt = ui.font(17, bold=True).render(
            f"Diagonal ↘ = {d1}   |   Diagonal ↙ = {d2}   |   Meta: {cm.suma_objetivo}",
            True,
            theme["ink"],
        )
        surf.blit(dt, (d_box.centerx - dt.get_width() // 2, d_box.centery - dt.get_height() // 2))

    def to_dict(self) -> Dict[str, Any]:
        return {"resueltos": sorted(self.resueltos)}

    def from_dict(self, data: Dict[str, Any]) -> None:
        raw = data.get("resueltos", [])
        if isinstance(raw, list):
            self.resueltos = {int(x) for x in raw if 0 <= int(x) < len(self.retos)}


# ==============================================================================
# 5. LABERINTO MATEMÁTICO Y CADENAS CON FLECHAS
# ==============================================================================
class PaginaLaberinto(PaginaBase):
    """Sigue las flechas resolviendo cada operación encadenada (enteros y decimales)."""

    page_id = "laberinto"
    titulo = "Laberinto y Cadenas Numéricas"
    categoria = "MATE"
    descripcion_indice = "Sigue flechas ×, ÷, + y decimales"

    def __init__(self, app) -> None:
        super().__init__(app)
        self.cadenas = RepositorioTemario.cadenas_laberinto()
        self.idx: int = 0
        self.paso_idx: int = 0
        self.resueltas: Set[int] = set()
        self.teclado = TecladoNumerico(permitir_decimal=True, max_len=8)
        self._sincronizar_teclado()

    def footer_hints(self) -> str:
        return "D-Pad: Teclado numérico | A: Escribir / OK | B: Borrar | Y: Otra cadena"

    def _sincronizar_teclado(self) -> None:
        cad = self.cadenas[self.idx]
        self.teclado = TecladoNumerico(permitir_decimal=cad.usa_decimal, max_len=8)
        self.paso_idx = 0

    def handle_input(self, frame: InputFrame) -> None:
        if frame.y:
            self.idx = (self.idx + 1) % len(self.cadenas)
            self._sincronizar_teclado()
            self.app.audio.play("click")
            return

        cad = self.cadenas[self.idx]
        confirmado = self.teclado.handle_input(frame)
        if frame.dx != 0 or frame.dy != 0:
            self.app.audio.play("click")

        if confirmado is not None:
            if self.paso_idx >= len(cad.pasos):
                return
            esperado = cad.pasos[self.paso_idx].resultado
            if comparar_numero_str(confirmado, esperado):
                self.app.audio.play("ok")
                self.paso_idx += 1
                self.teclado.limpiar()
                if self.paso_idx >= len(cad.pasos):
                    self.resueltas.add(self.idx)
                    self.app.progreso.actualizar_estado_pagina(self.page_id, self.to_dict())
                    self.app.ui.mostrar_aviso("¡Cadena completada! ★", (42, 168, 98), 1.4)
                    if len(self.resueltas) >= 3:
                        self.marcar_completada("¡EXPLORADORA DEL LABERINTO!")
            else:
                self.app.audio.play("retry")
                self.app.ui.mostrar_aviso("Revisa esa operación y vuelve a intentar", (220, 74, 92), 1.3)

    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        ui = self.app.ui
        cad = self.cadenas[self.idx]

        # Título de cadena
        top = pygame.Rect(PAGE_LEFT + 20, PAGE_TOP + 10, PAGE_W - 40, 56)
        ui.draw_card(surf, top, theme["card_bg"], theme["card_border"], 2, 12)
        t1 = ui.font(19, bold=True).render(
            f"{cad.titulo}  ({self.idx + 1}/{len(self.cadenas)})   ·   Listas: {len(self.resueltas)}/{len(self.cadenas)}",
            True,
            theme["accent"],
        )
        surf.blit(t1, (top.x + 14, top.centery - t1.get_height() // 2))

        # Mapa visual de nodos y flechas de la cadena
        map_rect = pygame.Rect(PAGE_LEFT + 20, top.bottom + 12, PAGE_W - 40, 212)
        ui.draw_card(surf, map_rect, (255, 254, 249), theme["accent2"], 2, 14)

        n_nodos = 1 + len(cad.pasos)
        # Disponer nodos en 1 fila (4 nodos) o 2 filas (5 nodos)
        coords: List[Tuple[int, int]] = []
        if n_nodos <= 4:
            gap = (map_rect.width - 72) // max(1, n_nodos - 1)
            for i in range(n_nodos):
                coords.append((map_rect.x + 36 + i * gap, map_rect.centery))
        else:
            # 3 arriba, 2 abajo en zigzag tipo laberinto
            coords = [
                (map_rect.x + 95, map_rect.y + 62),
                (map_rect.centerx, map_rect.y + 62),
                (map_rect.right - 95, map_rect.y + 62),
                (map_rect.right - 165, map_rect.y + 156),
                (map_rect.x + 165, map_rect.y + 156),
            ]

        # Dibujar flechas con el operador entre nodos
        for i, paso in enumerate(cad.pasos):
            x1, y1 = coords[i]
            x2, y2 = coords[i + 1]
            col_line = theme["success"] if i < self.paso_idx else (theme["accent"] if i == self.paso_idx else theme["card_border"])
            pygame.draw.line(surf, col_line, (x1, y1), (x2, y2), 4)
            mx, my = (x1 + x2) // 2, (y1 + y2) // 2
            op_s = ui.font(15, bold=True).render(paso.operador, True, (255, 255, 255))
            pill = pygame.Rect(mx - op_s.get_width() // 2 - 8, my - 13, op_s.get_width() + 16, 26)
            pygame.draw.rect(surf, col_line, pill, border_radius=8)
            surf.blit(op_s, (pill.centerx - op_s.get_width() // 2, pill.centery - op_s.get_height() // 2))

        # Dibujar cajas de nodos
        for i, (nx, ny) in enumerate(coords):
            box = pygame.Rect(nx - 52, ny - 24, 104, 48)
            if i == 0:
                bg, fg, txt = (82, 168, 232), (255, 255, 255), cad.valor_inicial
            elif i - 1 < self.paso_idx:
                bg, fg, txt = theme["success"], (255, 255, 255), cad.pasos[i - 1].resultado
            elif i - 1 == self.paso_idx:
                bg, fg, txt = (255, 244, 198), theme["accent"], (self.teclado.valor or "?")
            else:
                bg, fg, txt = (242, 245, 250), theme["muted"], "?"

            border = (255, 196, 36) if i - 1 == self.paso_idx else theme["card_border"]
            ui.draw_card(surf, box, bg, border, 3 if i - 1 == self.paso_idx else 2, 10)
            ts = ui.font(19, bold=True).render(txt, True, fg)
            surf.blit(ts, (box.centerx - ts.get_width() // 2, box.centery - ts.get_height() // 2))

        # Zona inferior: operación activa a la izquierda + TecladoNumérico a la derecha
        panel_y = map_rect.bottom + 14
        left_box = pygame.Rect(PAGE_LEFT + 20, panel_y, 286, 276)
        ui.draw_card(surf, left_box, theme["card_bg"], theme["card_border"], 2, 12)

        if self.paso_idx < len(cad.pasos):
            prev_val = cad.valor_inicial if self.paso_idx == 0 else cad.pasos[self.paso_idx - 1].resultado
            op = cad.pasos[self.paso_idx].operador
            lbl = ui.font(16, bold=True).render("Calcula este paso:", True, theme["muted"])
            surf.blit(lbl, (left_box.x + 16, left_box.y + 18))
            eq = ui.font(28, bold=True).render(f"{prev_val}  {op}", True, theme["ink"])
            surf.blit(eq, (left_box.centerx - eq.get_width() // 2, left_box.y + 56))
            ans_rect = pygame.Rect(left_box.x + 22, left_box.y + 112, left_box.width - 44, 58)
            ui.draw_card(surf, ans_rect, (255, 255, 255), theme["accent"], 3, 10)
            ans_s = ui.font(30, bold=True).render(self.teclado.valor or "_", True, theme["accent"])
            surf.blit(ans_s, (ans_rect.centerx - ans_s.get_width() // 2, ans_rect.centery - ans_s.get_height() // 2))
            tip = ui.font(14).render("Usa el teclado y pulsa OK", True, theme["muted"])
            surf.blit(tip, (left_box.centerx - tip.get_width() // 2, left_box.y + 190))
        else:
            ok1 = ui.font(22, bold=True).render("¡Cadena terminada!", True, theme["success"])
            ok2 = ui.font(15, bold=True).render("Pulsa Y para la siguiente cadena", True, theme["ink"])
            surf.blit(ok1, (left_box.centerx - ok1.get_width() // 2, left_box.y + 84))
            surf.blit(ok2, (left_box.centerx - ok2.get_width() // 2, left_box.y + 126))

        kb_rect = pygame.Rect(left_box.right + 14, panel_y, PAGE_RIGHT - left_box.right - 34, 276)
        self.teclado.draw(surf, kb_rect, ui, theme)

    def to_dict(self) -> Dict[str, Any]:
        return {"resueltas": sorted(self.resueltas)}

    def from_dict(self, data: Dict[str, Any]) -> None:
        raw = data.get("resueltas", [])
        if isinstance(raw, list):
            self.resueltas = {int(x) for x in raw if 0 <= int(x) < len(self.cadenas)}


# ==============================================================================
# 6. LA PAPELERÍA DE ITZEL, JERARQUÍA Y MULTIPLICACIÓN DECIMAL
# ==============================================================================
class PaginaOperaciones(PaginaBase):
    """Problemas de la papelería escolar (precios reales), jerarquía y multiplicación decimal."""

    page_id = "operaciones_papeleria"
    titulo = "Papelería y Operaciones"
    categoria = "MATE"
    descripcion_indice = "Precios decimales, cambio y jerarquía"

    def __init__(self, app) -> None:
        super().__init__(app)
        self.articulos = RepositorioTemario.articulos_papeleria()
        self.problemas = RepositorioTemario.operaciones_y_papeleria()
        self.idx: int = 0
        self.resueltos: Set[int] = set()
        self.ver_pista: bool = False
        self.teclado = TecladoNumerico(permitir_decimal=True, max_len=8)

    def footer_hints(self) -> str:
        return "D-Pad: Teclado | A: Escribir / OK | B: Borrar | X: Pista | Y: Otro problema"

    def handle_input(self, frame: InputFrame) -> None:
        if frame.y:
            self.idx = (self.idx + 1) % len(self.problemas)
            self.teclado.limpiar()
            self.ver_pista = False
            self.app.audio.play("click")
            return
        if frame.x:
            self.ver_pista = not self.ver_pista
            self.app.audio.play("click")
            return

        prob = self.problemas[self.idx]
        confirmado = self.teclado.handle_input(frame)
        if frame.dx != 0 or frame.dy != 0:
            self.app.audio.play("click")

        if confirmado is not None:
            if comparar_numero_str(confirmado, prob.respuesta):
                self.resueltos.add(self.idx)
                self.app.audio.play("ok")
                self.app.progreso.actualizar_estado_pagina(self.page_id, self.to_dict())
                self.app.ui.mostrar_aviso("¡Cuenta perfecta, Itzel! ★", (42, 168, 98), 1.4)
                if len(self.resueltos) >= 4:
                    self.marcar_completada("¡CRACK DE LOS CÁLCULOS!")
                self.idx = (self.idx + 1) % len(self.problemas)
                self.teclado.limpiar()
                self.ver_pista = False
            else:
                self.app.audio.play("retry")
                self.ver_pista = True
                self.app.ui.mostrar_aviso("¡Casi! Revisa el punto decimal y los datos", (220, 74, 92), 1.4)

    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        ui = self.app.ui
        prob = self.problemas[self.idx]

        # Estante de precios de La Papelería de Itzel (arriba)
        shelf = pygame.Rect(PAGE_LEFT + 20, PAGE_TOP + 8, PAGE_W - 40, 78)
        ui.draw_card(surf, shelf, (255, 252, 238), (236, 178, 84), 2, 12)
        st = ui.font(14, bold=True).render("PRECIOS DE LA PAPELERÍA DE ITZEL:", True, (176, 102, 28))
        surf.blit(st, (shelf.x + 12, shelf.y + 6))
        cw = (shelf.width - 24) // len(self.articulos)
        for i, art in enumerate(self.articulos):
            ax = shelf.x + 12 + i * cw
            pill = pygame.Rect(ax + 2, shelf.y + 28, cw - 6, 42)
            ui.draw_card(surf, pill, (255, 255, 255), theme["card_border"], 1, 8)
            n1 = ui.font(12, bold=True).render(art.nombre, True, theme["ink"])
            p1 = ui.font(13, bold=True).render(f"${art.precio:.2f}", True, theme["accent"])
            surf.blit(n1, (pill.centerx - n1.get_width() // 2, pill.y + 4))
            surf.blit(p1, (pill.centerx - p1.get_width() // 2, pill.y + 21))

        # Tarjeta del problema (Datos · Operación · Resultado como en su cuaderno)
        qbox = pygame.Rect(PAGE_LEFT + 20, shelf.bottom + 12, PAGE_W - 40, 184)
        ui.draw_card(surf, qbox, (255, 254, 249), theme["accent2"], 2, 12)
        hdr = ui.font(17, bold=True).render(
            f"{prob.titulo}  ({self.idx + 1}/{len(self.problemas)})   ·   Resueltos: {len(self.resueltos)}/{len(self.problemas)}",
            True,
            theme["accent"],
        )
        surf.blit(hdr, (qbox.x + 14, qbox.y + 10))
        ui.draw_wrapped_text(surf, prob.enunciado, pygame.Rect(qbox.x + 14, qbox.y + 38, qbox.width - 28, 66), 17, theme["ink"], bold=True)

        # Datos del problema
        dy = qbox.y + 108
        for dato in prob.datos:
            ds = ui.font(15, bold=True).render("• " + dato, True, theme["accent2"])
            surf.blit(ds, (qbox.x + 18, dy))
            dy += 22

        if self.ver_pista:
            ps = ui.font(14, bold=True).render("★ " + prob.pista, True, (186, 112, 24))
            surf.blit(ps, (qbox.x + 18, qbox.bottom - 24))

        # Respuesta + Teclado numérico
        bot_y = qbox.bottom + 14
        ans_panel = pygame.Rect(PAGE_LEFT + 20, bot_y, 286, 276)
        ui.draw_card(surf, ans_panel, theme["card_bg"], theme["card_border"], 2, 12)
        r_lbl = ui.font(18, bold=True).render("Tu Respuesta (R):", True, theme["ink"])
        surf.blit(r_lbl, (ans_panel.x + 18, ans_panel.y + 24))
        field = pygame.Rect(ans_panel.x + 18, ans_panel.y + 62, ans_panel.width - 36, 62)
        ui.draw_card(surf, field, (255, 255, 255), theme["accent"], 3, 12)
        pref = "$ " if prob.categoria == "papeleria" else ""
        val_s = ui.font(30, bold=True).render(pref + (self.teclado.valor or "_"), True, theme["accent"])
        surf.blit(val_s, (field.centerx - val_s.get_width() // 2, field.centery - val_s.get_height() // 2))

        ui.draw_puppy_buddy(surf, ans_panel.centerx, ans_panel.bottom - 62, scale=1.1)
        note = ui.font(13).render("Pulsa X para pista · Y para otro reto", True, theme["muted"])
        surf.blit(note, (ans_panel.centerx - note.get_width() // 2, ans_panel.bottom - 24))

        kb_rect = pygame.Rect(ans_panel.right + 14, bot_y, PAGE_RIGHT - ans_panel.right - 34, 276)
        self.teclado.draw(surf, kb_rect, ui, theme)

    def to_dict(self) -> Dict[str, Any]:
        return {"resueltos": sorted(self.resueltos)}

    def from_dict(self, data: Dict[str, Any]) -> None:
        raw = data.get("resueltos", [])
        if isinstance(raw, list):
            self.resueltos = {int(x) for x in raw if 0 <= int(x) < len(self.problemas)}
