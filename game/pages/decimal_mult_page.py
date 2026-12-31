# -*- coding: utf-8 -*-
"""
Entrenador progresivo de Multiplicación con Punto Decimal (5 Niveles · 25 Ejercicios).

Creado especialmente para reforzar paso a paso el tema más retador de 5° B:
  - Nivel 1: 1 cifra decimal × 1 entero (ej. 2.4 × 3)
  - Nivel 2: Centésimos × 1 entero (ej. 3.15 × 3)
  - Nivel 3: Decimal × Decimal (ej. 5.3 × 7.4)
  - Nivel 4: 3 cifras × 2 cifras con decimales (ej. 7.42 × 4.6)
  - Nivel 5: Experta 5° B — Centésimos × Centésimos (ej. 15.26 × 4.06)

Incluye visualización vertical escolar con resaltado de cifras decimales,
pistas graduales en 2 pasos (X) y teclado numérico decimal integrado.
"""

from __future__ import annotations

from typing import Any, Dict, List, Set
import pygame

from config import PAGE_LEFT, PAGE_RIGHT, PAGE_TOP, PAGE_W
from game.curriculum import RepositorioTemario
from game.input_mgr import InputFrame
from game.models import EjercicioMultiplicacionDecimal
from game.pages.base import PaginaBase, TecladoNumerico, comparar_numero_str


class PaginaMultiplicacionDecimal(PaginaBase):
    """Entrenador progresivo de multiplicaciones con punto decimal (Niveles 1 al 5)."""

    page_id = "multiplicacion_decimal"
    titulo = "Multiplicación con Decimales"
    categoria = "MATE"
    descripcion_indice = "5 niveles paso a paso (25 retos)"

    def __init__(self, app) -> None:
        super().__init__(app)
        self.ejercicios: List[EjercicioMultiplicacionDecimal] = RepositorioTemario.multiplicaciones_decimales()
        self.nivel_actual: int = 1  # 1..5
        self.idx_en_nivel: int = 0
        self.resueltos: Set[str] = set()  # Clave "factor_a*factor_b"
        self.nivel_pista: int = 0  # 0=sin pista, 1=contar decimales, 2=producto sin punto
        self.teclado = TecladoNumerico(permitir_decimal=True, max_len=10)

    def footer_hints(self) -> str:
        return "D-Pad: Teclado | A: Escribir/OK | B: Borrar | X: Pista paso a paso | Y: Subir Nivel"

    def _del_nivel(self, nivel: int) -> List[EjercicioMultiplicacionDecimal]:
        return [e for e in self.ejercicios if e.nivel == nivel]

    @property
    def ejercicio(self) -> EjercicioMultiplicacionDecimal:
        lista = self._del_nivel(self.nivel_actual)
        return lista[self.idx_en_nivel % len(lista)]

    @staticmethod
    def _clave(ej: EjercicioMultiplicacionDecimal) -> str:
        return f"{ej.factor_a}*{ej.factor_b}"

    @staticmethod
    def _contar_decimales(s: str) -> int:
        return len(s.split(".")[1]) if "." in s else 0

    def _avanzar_siguiente(self) -> None:
        lista = self._del_nivel(self.nivel_actual)
        # Buscar siguiente sin resolver en este nivel
        for off in range(1, len(lista) + 1):
            cand = (self.idx_en_nivel + off) % len(lista)
            if self._clave(lista[cand]) not in self.resueltos:
                self.idx_en_nivel = cand
                self.nivel_pista = 0
                self.teclado.limpiar()
                return

        # ¡Completó todo el nivel! Subir automáticamente al siguiente nivel
        if self.nivel_actual < 5:
            self.nivel_actual += 1
            self.idx_en_nivel = 0
            self.nivel_pista = 0
            self.teclado.limpiar()
            self.app.ui.mostrar_aviso(
                f"¡Nivel completado! Subes al Nivel {self.nivel_actual} ★",
                (38, 168, 108),
                2.0,
            )
        else:
            self.idx_en_nivel = (self.idx_en_nivel + 1) % len(lista)
            self.nivel_pista = 0
            self.teclado.limpiar()

    def handle_input(self, frame: InputFrame) -> None:
        if frame.y:
            self.nivel_actual = (self.nivel_actual % 5) + 1
            self.idx_en_nivel = 0
            self.nivel_pista = 0
            self.teclado.limpiar()
            self.app.audio.play("click")
            self.app.ui.mostrar_aviso(f"Cambiaste a {self.ejercicio.nombre_nivel}", (36, 118, 242), 1.2)
            return

        if frame.select_btn:
            lista = self._del_nivel(self.nivel_actual)
            self.idx_en_nivel = (self.idx_en_nivel + 1) % len(lista)
            self.nivel_pista = 0
            self.teclado.limpiar()
            self.app.audio.play("click")
            return

        if frame.x:
            self.nivel_pista = (self.nivel_pista + 1) % 3
            self.app.audio.play("click")
            return

        confirmado = self.teclado.handle_input(frame)
        if frame.dx != 0 or frame.dy != 0:
            self.app.audio.play("click")

        if confirmado is not None:
            ej = self.ejercicio
            if comparar_numero_str(confirmado, ej.respuesta):
                self.resueltos.add(self._clave(ej))
                self.app.audio.play("ok")
                self.app.progreso.actualizar_estado_pagina(self.page_id, self.to_dict())
                hechos_nivel = sum(1 for e in self._del_nivel(self.nivel_actual) if self._clave(e) in self.resueltos)
                if hechos_nivel == len(self._del_nivel(self.nivel_actual)):
                    self.marcar_completada(f"¡NIVEL {self.nivel_actual} DOMINADO, ITZEL!")
                else:
                    self.app.ui.mostrar_aviso(f"¡Exacto! {ej.factor_a} × {ej.factor_b} = {ej.respuesta} ★", (38, 168, 108), 1.5)
                self._avanzar_siguiente()
            else:
                self.app.audio.play("retry")
                if self.nivel_pista < 1:
                    self.nivel_pista = 1
                self.app.ui.mostrar_aviso("Revisa la cuenta y cuenta bien las cifras decimales", (220, 68, 86), 1.5)

    def _draw_numero_coloreado(
        self,
        surf: pygame.Surface,
        numero: str,
        right_x: int,
        y: int,
        ui,
        ink_col,
        dec_col,
    ) -> None:
        """Dibuja un número alineado a la derecha resaltando las cifras decimales en azul/cyan."""
        font = ui.font(34, bold=True)
        if "." in numero:
            ent, dec = numero.split(".")
            s_ent = font.render(ent, True, ink_col)
            s_dot = font.render(".", True, (236, 86, 152))
            s_dec = font.render(dec, True, dec_col)
            total_w = s_ent.get_width() + s_dot.get_width() + s_dec.get_width()
            x = right_x - total_w
            surf.blit(s_ent, (x, y))
            surf.blit(s_dot, (x + s_ent.get_width(), y))
            surf.blit(s_dec, (x + s_ent.get_width() + s_dot.get_width(), y))
        else:
            s_ent = font.render(numero, True, ink_col)
            surf.blit(s_ent, (right_x - s_ent.get_width(), y))

    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        ui = self.app.ui
        ej = self.ejercicio

        # 1. Barra superior de 5 Niveles Progresivos
        lvl_bar = pygame.Rect(PAGE_LEFT + 18, PAGE_TOP + 8, PAGE_W - 36, 56)
        ui.draw_card(surf, lvl_bar, theme["card_bg"], theme["card_border"], 2, 12)
        bw = (lvl_bar.width - 24) // 5
        for lvl in range(1, 6):
            lista_l = self._del_nivel(lvl)
            hechos_l = sum(1 for e in lista_l if self._clave(e) in self.resueltos)
            completo = hechos_l == len(lista_l)
            is_cur = lvl == self.nivel_actual
            r = pygame.Rect(lvl_bar.x + 12 + (lvl - 1) * bw + 3, lvl_bar.y + 7, bw - 6, 42)
            bg = theme["success"] if completo else (theme["accent"] if is_cur else (255, 255, 255))
            fg = (255, 255, 255) if (is_cur or completo) else theme["ink"]
            border = (82, 218, 255) if is_cur else theme["card_border"]
            ui.draw_card(surf, r, bg, border, 3 if is_cur else 1, 9)
            t1 = ui.font(14, bold=True).render(f"Nivel {lvl}", True, fg)
            t2 = ui.font(12, bold=True).render(f"{hechos_l}/{len(lista_l)} ★", True, fg)
            surf.blit(t1, (r.centerx - t1.get_width() // 2, r.y + 4))
            surf.blit(t2, (r.centerx - t2.get_width() // 2, r.y + 22))

        # 2. Panel izquierdo: Multiplicación vertical escolar + contador visual de decimales
        left_w = 304
        main_y = lvl_bar.bottom + 12
        calc_box = pygame.Rect(PAGE_LEFT + 18, main_y, left_w, 296)
        ui.draw_card(surf, calc_box, (255, 255, 255), theme["accent2"], 2, 14)

        # Cabecera del reto
        lista_cur = self._del_nivel(self.nivel_actual)
        hdr = ui.font(15, bold=True).render(
            f"{ej.nombre_nivel}  ({self.idx_en_nivel + 1}/{len(lista_cur)})",
            True,
            theme["accent"],
        )
        surf.blit(hdr, (calc_box.x + 14, calc_box.y + 10))

        # Operación vertical grande estilo libreta
        right_align = calc_box.right - 34
        self._draw_numero_coloreado(surf, ej.factor_a, right_align, calc_box.y + 46, ui, theme["ink"], theme["accent"])
        x_sym = ui.font(32, bold=True).render("×", True, theme["accent"])
        surf.blit(x_sym, (calc_box.x + 42, calc_box.y + 92))
        self._draw_numero_coloreado(surf, ej.factor_b, right_align, calc_box.y + 90, ui, theme["ink"], theme["accent"])
        pygame.draw.line(surf, theme["ink"], (calc_box.x + 32, calc_box.y + 138), (calc_box.right - 22, calc_box.y + 138), 4)

        # Casilla de respuesta escrita por Itzel
        ans_rect = pygame.Rect(calc_box.x + 24, calc_box.y + 150, calc_box.width - 48, 56)
        ui.draw_card(surf, ans_rect, theme["card_bg"], theme["accent"], 3, 12)
        val_txt = self.teclado.valor if self.teclado.valor else "?"
        val_s = ui.font(30, bold=True).render(val_txt, True, theme["accent"])
        surf.blit(val_s, (ans_rect.centerx - val_s.get_width() // 2, ans_rect.centery - val_s.get_height() // 2))

        # Regla visual de conteo de cifras decimales
        da = self._contar_decimales(ej.factor_a)
        db = self._contar_decimales(ej.factor_b)
        rule_box = pygame.Rect(calc_box.x + 14, calc_box.y + 218, calc_box.width - 28, 66)
        ui.draw_card(surf, rule_box, (236, 245, 255), theme["card_border"], 1, 10)
        r1 = ui.font(13, bold=True).render(f"Cifras decimales: {da} + {db} = {ej.cifras_decimales}", True, theme["accent"])
        r2 = ui.font(12, bold=True).render("1) Multiplica normal  2) Recorre el punto", True, theme["ink"])
        surf.blit(r1, (rule_box.centerx - r1.get_width() // 2, rule_box.y + 11))
        surf.blit(r2, (rule_box.centerx - r2.get_width() // 2, rule_box.y + 37))

        # 3. Panel derecho: Teclado numérico decimal
        kb_rect = pygame.Rect(calc_box.right + 14, main_y, PAGE_RIGHT - calc_box.right - 32, 296)
        self.teclado.draw(surf, kb_rect, ui, theme)

        # 4. Panel inferior: Pistas paso a paso (2 niveles con X) + Progreso total
        bot_box = pygame.Rect(PAGE_LEFT + 18, calc_box.bottom + 12, PAGE_W - 36, 186)
        ui.draw_card(surf, bot_box, (255, 251, 236), (236, 186, 86), 2, 12)

        total_ok = len(self.resueltos)
        tot_s = ui.font(14, bold=True).render(
            f"Progreso: {total_ok}/{len(self.ejercicios)} resueltas  |  SEL: Saltar reto  |  Y: Cambiar nivel",
            True,
            theme["accent2"],
        )
        surf.blit(tot_s, (bot_box.x + 14, bot_box.y + 12))

        if self.nivel_pista == 0:
            guia = (
                "Truco de oro para Itzel:\n"
                "1. Multiplica los dos números como si NO tuvieran punto decimal.\n"
                "2. Cuenta cuántas cifras azules hay después del punto arriba y abajo.\n"
                "3. En tu resultado, cuenta esos lugares de derecha a izquierda y pon el punto.\n"
                "(Pulsa X una vez para ver pista del punto, o dos veces para ver el producto entero)."
            )
            y = bot_box.y + 42
            for line in guia.split("\n"):
                ls = ui.font(14, bold=line.startswith("Truco")).render(line, True, theme["ink"])
                surf.blit(ls, (bot_box.x + 16, y))
                y += 26
        elif self.nivel_pista == 1:
            p1 = (
                f"Pista 1 (Cuenta los decimales):\n"
                f"• {ej.factor_a} tiene {da} cifra(s) decimal(es).\n"
                f"• {ej.factor_b} tiene {db} cifra(s) decimal(es).\n"
                f"• Tu resultado debe llevar {ej.cifras_decimales} cifra(s) después del punto.\n"
                f"(Pulsa X otra vez si quieres ayuda con la multiplicación sin punto)."
            )
            y = bot_box.y + 42
            for line in p1.split("\n"):
                ls = ui.font(15, bold=line.startswith("Pista")).render(line, True, theme["ink"])
                surf.blit(ls, (bot_box.x + 16, y))
                y += 27
        else:
            p2 = (
                f"Pista 2 (Paso a paso completo):\n"
                f"• Ignorando el punto, la multiplicación da:  {ej.producto_entero}\n"
                f"• Ahora recorre el punto {ej.cifras_decimales} lugar(es) hacia la izquierda.\n"
                f"• ¡Escríbelo en el teclado con el punto '.' y pulsa OK!"
            )
            y = bot_box.y + 44
            for line in p2.split("\n"):
                ls = ui.font(16, bold=True if "da:" in line or line.startswith("Pista") else False).render(line, True, theme["ink"])
                surf.blit(ls, (bot_box.x + 16, y))
                y += 32

    def to_dict(self) -> Dict[str, Any]:
        return {
            "nivel_actual": self.nivel_actual,
            "resueltos": sorted(self.resueltos),
        }

    def from_dict(self, data: Dict[str, Any]) -> None:
        raw_n = data.get("nivel_actual")
        if isinstance(raw_n, int) and 1 <= raw_n <= 5:
            self.nivel_actual = raw_n
        raw_r = data.get("resueltos", [])
        if isinstance(raw_r, list):
            self.resueltos = {str(x) for x in raw_r}
