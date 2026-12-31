# -*- coding: utf-8 -*-
"""
Clase abstracta base `PaginaBase(ABC)` y widget reutilizable `TecladoNumerico`.

Concepto POO / Ciencia de Datos:
- `PaginaBase` define la interfaz polimórfica que TODA hoja debe cumplir
  (`handle_input`, `update`, `draw`, `to_dict`, `from_dict`), igual que
  `BaseEstimator` en scikit-learn o `nn.Module` en PyTorch.
- `TecladoNumerico` demuestra **composición**: cualquier hoja que pida escribir
  números enteros o decimales lo reutiliza sin repetir código.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Callable, Dict, List, Optional, Tuple
import pygame

from game.input_mgr import InputFrame


class TecladoNumerico:
    """Teclado numérico amigable para R36 Ultra (D-Pad + A para escribir, B para borrar)."""

    TECLAS_ENTERO: Tuple[Tuple[str, ...], ...] = (
        ("1", "2", "3"),
        ("4", "5", "6"),
        ("7", "8", "9"),
        ("⌫", "0", "OK"),
    )
    TECLAS_DECIMAL: Tuple[Tuple[str, ...], ...] = (
        ("1", "2", "3", "⌫"),
        ("4", "5", "6", "."),
        ("7", "8", "9", "-"),
        ("C", "0", "OK", "OK"),
    )

    def __init__(self, permitir_decimal: bool = False, max_len: int = 8) -> None:
        self.permitir_decimal = permitir_decimal
        self.max_len = max_len
        self.valor: str = ""
        self.row: int = 0
        self.col: int = 0

    @property
    def layout(self) -> Tuple[Tuple[str, ...], ...]:
        return self.TECLAS_DECIMAL if self.permitir_decimal else self.TECLAS_ENTERO

    def limpiar(self) -> None:
        self.valor = ""

    def handle_input(self, frame: InputFrame) -> Optional[str]:
        """Procesa movimiento/tecla. Devuelve el valor confirmado si se pulsó OK, si no None."""
        grid = self.layout
        rows = len(grid)
        cols = len(grid[0])

        if frame.dx != 0:
            self.col = (self.col + frame.dx) % cols
        if frame.dy != 0:
            self.row = (self.row + frame.dy) % rows

        if frame.b:
            self.valor = self.valor[:-1]
            return None

        if frame.a:
            key = grid[self.row][self.col]
            if key == "OK":
                return self.valor
            if key == "⌫":
                self.valor = self.valor[:-1]
            elif key == "C":
                self.valor = ""
            elif key == ".":
                if "." not in self.valor and len(self.valor) < self.max_len:
                    self.valor = ("0." if not self.valor else self.valor + ".")
            elif key == "-":
                if not self.valor:
                    self.valor = "-"
            else:
                if len(self.valor) < self.max_len:
                    self.valor += key
        return None

    def draw(
        self,
        surf: pygame.Surface,
        rect: pygame.Rect,
        ui,
        theme: Dict[str, object],
        activo: bool = True,
    ) -> None:
        grid = self.layout
        rows = len(grid)
        cols = len(grid[0])
        pad = 6
        cell_w = (rect.width - pad * (cols + 1)) // cols
        cell_h = (rect.height - pad * (rows + 1)) // rows

        ui.draw_card(surf, rect, theme["card_bg"], theme["card_border"], 2, 12)
        for r in range(rows):
            for c in range(cols):
                label = grid[r][c]
                if label == "OK" and c == cols - 1 and c > 0 and grid[r][c - 1] == "OK":
                    continue
                span = 2 if (label == "OK" and c + 1 < cols and grid[r][c + 1] == "OK") else 1
                bx = rect.x + pad + c * (cell_w + pad)
                by = rect.y + pad + r * (cell_h + pad)
                bw = cell_w * span + pad * (span - 1)
                bh = cell_h
                btn_rect = pygame.Rect(bx, by, bw, bh)

                is_sel = activo and self.row == r and (
                    self.col == c or (span == 2 and self.col == c + 1)
                )
                if label == "OK":
                    bg = theme["success"] if is_sel else (76, 186, 122)
                    fg = (255, 255, 255)
                elif label in ("⌫", "C"):
                    bg = theme["danger"] if is_sel else (238, 126, 138)
                    fg = (255, 255, 255)
                else:
                    bg = theme["accent"] if is_sel else (255, 255, 255)
                    fg = (255, 255, 255) if is_sel else theme["ink"]

                pygame.draw.rect(surf, bg, btn_rect, border_radius=8)
                border_col = (255, 224, 92) if is_sel else theme["card_border"]
                pygame.draw.rect(surf, border_col, btn_rect, 3 if is_sel else 1, border_radius=8)
                txt = ui.font(18, bold=True).render(label, True, fg)
                surf.blit(txt, (btn_rect.centerx - txt.get_width() // 2, btn_rect.centery - txt.get_height() // 2))


def comparar_numero_str(entrada: str, esperado: str) -> bool:
    """Compara dos respuestas numéricas tolerando ceros finales decimales (ej. 143.10 == 143.1)."""
    a = entrada.strip().replace(",", "").replace("$", "")
    b = esperado.strip().replace(",", "").replace("$", "")
    if not a:
        return False
    if a == b:
        return True
    try:
        return abs(float(a) - float(b)) < 1e-4
    except ValueError:
        return False


class PaginaBase(ABC):
    """Contrato abstracto para cada hoja de La Libreta Mágica de Itzel."""

    page_id: str = "base"
    titulo: str = "Hoja"
    categoria: str = "MATE"  # PORTADA, INDICE, ARTE, MATE, DATOS, CIENCIA
    descripcion_indice: str = ""
    es_portada: bool = False
    con_cuadricula: bool = True

    def __init__(self, app: Any) -> None:
        self.app = app
        self.tiempo: float = 0.0

    def on_enter(self) -> None:
        """Hook opcional cuando Itzel llega a esta hoja."""

    def on_leave(self) -> None:
        """Hook opcional al salir de esta hoja (útil para auto-guardar dibujos)."""

    def marcar_completada(self, mensaje: str = "¡BUEN TRABAJO, ITZEL!") -> None:
        nuevo = self.app.progreso.registrar_sello(self.page_id, estrellas_bonus=3)
        self.app.audio.play("stamp")
        self.app.ui.lanzar_celebracion(mensaje)
        if not nuevo:
            self.app.ui.mostrar_aviso("¡Excelente repaso, Itzel! ★", (42, 168, 98), 1.8)

    def footer_hints(self) -> str:
        return "D-Pad: Mover  |  A: Elegir  |  L1/R1: Hoja  |  L2: Hoja/Portal  |  START: Menú"

    @abstractmethod
    def handle_input(self, frame: InputFrame) -> None:
        """Atiende entradas del control R36 Ultra en esta hoja."""

    def update(self, dt: float) -> None:
        self.tiempo += dt

    @abstractmethod
    def draw(self, surf: pygame.Surface, theme: Dict[str, object]) -> None:
        """Dibuja el contenido de esta hoja dentro del cuaderno."""

    def to_dict(self) -> Dict[str, Any]:
        """Serializa el estado propio de la hoja para guardarlo en JSON."""
        return {}

    def from_dict(self, data: Dict[str, Any]) -> None:
        """Restaura el estado guardado de la hoja desde JSON."""
