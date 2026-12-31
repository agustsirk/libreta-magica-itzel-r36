# -*- coding: utf-8 -*-
"""
Coordinador principal orientado a objetos: `LibretaApp`.

Concepto POO / Ciencia de Datos (Composición + Polimorfismo):
`LibretaApp` NO sabe cómo se dibuja un cuadrado mágico ni un lienzo de dibujo;
solo mantiene una lista `self.paginas: List[PaginaBase]` y delega en
`self.pagina_actual.handle_input()`, `update()` y `draw()`.
También compone:
  - `InputManager` (hardware R36 Ultra)
  - `SintetizadorAudio` (efectos procedurales)
  - `GestorProgreso` (persistencia JSON)
  - `GestorTransiciones` (Patrón Strategy: Hoja vs. Portal)
  - `DibujadorLibreta` (kit visual compartido)
"""

from __future__ import annotations

import os
from typing import Dict, List, Optional
import pygame

from config import APP_TITLE, FPS, SCREEN_H, SCREEN_W, THEMES
from game.audio import SintetizadorAudio
from game.input_mgr import InputFrame, InputManager
from game.pages.art_pages import (
    PaginaColoreaPorResultado,
    PaginaCuadriculaPixel,
    PaginaDibujoLibre,
)
from game.pages.base import PaginaBase
from game.pages.cover_page import PaginaPortada
from game.pages.data_science_pages import (
    PaginaCiencias,
    PaginaGraficasBarras,
    PaginaTablas,
)
from game.pages.decimal_mult_page import PaginaMultiplicacionDecimal
from game.pages.index_page import PaginaIndice
from game.pages.math_pages import (
    PaginaCuadradoMagico,
    PaginaDecimales,
    PaginaFracciones,
    PaginaLaberinto,
    PaginaOperaciones,
    PaginaRectaNumerica,
)
from game.printer import ExportadorImpresion
from game.storage import GestorProgreso
from game.transitions import GestorTransiciones
from game.ui_kit import DibujadorLibreta


class LibretaApp:
    """Aplicación principal de La Libreta Mágica de Itzel (720x720, 60 FPS)."""

    PAUSE_ITEMS = (
        ("continuar", "Seguir en esta hoja"),
        ("mult_dec", "Multiplicación con Decimales (5 Niveles)"),
        ("galeria", "Mis Dibujos Guardados (Galería / Imprimir)"),
        ("indice", "Ir al Índice de Hojas"),
        ("transicion", "Cambio de Hoja: "),
        ("tema", "Color de Libreta: "),
        ("sonido", "Sonido: "),
        ("salir", "Guardar y Salir"),
    )

    def __init__(self, base_dir: str, headless: bool = False) -> None:
        self.base_dir = base_dir
        self.headless = headless

        if not pygame.get_init():
            pygame.init()
        if not pygame.font.get_init():
            pygame.font.init()

        if headless:
            self.screen = pygame.Surface((SCREEN_W, SCREEN_H))
        else:
            pygame.display.set_caption(APP_TITLE)
            self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
            pygame.mouse.set_visible(False)

        self.clock = pygame.time.Clock()
        self.running = True

        # Composición de subsistemas especializados
        save_file = os.path.join(base_dir, "save_itzel.json")
        self.progreso = GestorProgreso(save_file)
        self.impresora = ExportadorImpresion(base_dir)
        self.audio = SintetizadorAudio(enabled=self.progreso.perfil.sonido_activo)
        self.input_mgr = InputManager()
        self.ui = DibujadorLibreta()
        self.transiciones = GestorTransiciones(modo_inicial=self.progreso.perfil.modo_transicion)

        # Registro ordenado de todas las hojas polimórficas de la libreta
        self.paginas: List[PaginaBase] = [
            PaginaPortada(self),
            PaginaIndice(self),
            PaginaMultiplicacionDecimal(self),
            PaginaDibujoLibre(self),
            PaginaCuadriculaPixel(self),
            PaginaColoreaPorResultado(self, escena="planeta"),
            PaginaColoreaPorResultado(self, escena="frida"),
            PaginaColoreaPorResultado(self, escena="artista"),
            PaginaDecimales(self),
            PaginaFracciones(self),
            PaginaRectaNumerica(self),
            PaginaCuadradoMagico(self),
            PaginaLaberinto(self),
            PaginaOperaciones(self),
            PaginaGraficasBarras(self),
            PaginaCiencias(self),
            PaginaTablas(self),
        ]

        # Restaurar estado guardado en JSON de cada hoja
        for pag in self.paginas:
            est = self.progreso.obtener_estado_pagina(pag.page_id)
            if est:
                pag.from_dict(est)

        self.pagina_idx: int = 0
        self.pausa_abierta: bool = False
        self.pausa_sel: int = 0
        self._buf_origen = pygame.Surface((SCREEN_W, SCREEN_H))
        self._buf_destino = pygame.Surface((SCREEN_W, SCREEN_H))

    @property
    def theme(self) -> Dict[str, object]:
        idx = self.progreso.perfil.tema_idx % len(THEMES)
        return THEMES[idx]

    @property
    def pagina_actual(self) -> PaginaBase:
        return self.paginas[self.pagina_idx]

    def alternar_transicion(self) -> None:
        nuevo = self.transiciones.alternar()
        self.progreso.perfil.modo_transicion = nuevo
        self.progreso.guardar()
        self.audio.play("portal" if nuevo == "portal" else "page_flip")
        etiqueta = "Portal Mágico ★" if nuevo == "portal" else "Vuelta de Hoja ▸"
        self.ui.mostrar_aviso(f"Cambio de hoja: {etiqueta}", (142, 82, 224), 1.4)

    def siguiente_tema(self) -> None:
        self.progreso.perfil.tema_idx = (self.progreso.perfil.tema_idx + 1) % len(THEMES)
        self.progreso.guardar()
        self.audio.play("click")
        self.ui.mostrar_aviso(f"Tema: {self.theme['name']}", self.theme["accent"], 1.3)

    def ir_a_pagina_id(self, page_id: str) -> None:
        for i, pag in enumerate(self.paginas):
            if pag.page_id == page_id:
                direction = 1 if i >= self.pagina_idx else -1
                self.ir_a_pagina(i, direccion=direction)
                return

    def ir_a_pagina(self, nuevo_idx: int, direccion: int = 1) -> None:
        nuevo_idx = max(0, min(len(self.paginas) - 1, nuevo_idx))
        if nuevo_idx == self.pagina_idx:
            return
        # Captura fotograma de origen antes de cambiar
        self.render_pagina_a_superficie(self.pagina_idx, self._buf_origen)
        self.pagina_actual.on_leave()
        self.pagina_idx = nuevo_idx
        self.pagina_actual.on_enter()
        self.render_pagina_a_superficie(self.pagina_idx, self._buf_destino)
        snd = self.transiciones.iniciar(self._buf_origen, self._buf_destino, direccion=direccion)
        self.audio.play(snd)

    def render_pagina_a_superficie(self, idx: int, target: pygame.Surface) -> None:
        """Renderiza completamente cualquier hoja (útil para transiciones y pruebas)."""
        pag = self.paginas[idx]
        theme = self.theme
        if pag.es_portada:
            pag.draw(target, theme)
        else:
            self.ui.draw_notebook_shell(
                target,
                theme=theme,
                page_num=idx,
                total_pages=len(self.paginas) - 1,
                titulo=pag.titulo,
                categoria=pag.categoria,
                estrellas=self.progreso.perfil.estrellas_totales,
                tiene_sello=self.progreso.tiene_sello(pag.page_id),
                modo_transicion=self.transiciones.modo,
                con_cuadricula=pag.con_cuadricula,
            )
            pag.draw(target, theme)
            self.ui.draw_footer(target, theme, pag.footer_hints())

    def abrir_estudio_dibujo(self, vista: str = "lienzo") -> None:
        """Salta al Estudio de Dibujo abriendo directamente el lienzo, objetos o galería."""
        for i, pag in enumerate(self.paginas):
            if pag.page_id == "dibujo_libre":
                if isinstance(pag, PaginaDibujoLibre):
                    pag.abrir_vista(vista)
                direction = 1 if i >= self.pagina_idx else -1
                if i == self.pagina_idx:
                    return
                self.ir_a_pagina(i, direccion=direction)
                return

    def _handle_pause_input(self, frame: InputFrame) -> None:
        if frame.b or frame.start_btn:
            self.pausa_abierta = False
            self.audio.play("click")
            return
        if frame.dy != 0:
            self.pausa_sel = (self.pausa_sel + frame.dy) % len(self.PAUSE_ITEMS)
            self.audio.play("click")
        if frame.a:
            key = self.PAUSE_ITEMS[self.pausa_sel][0]
            if key == "continuar":
                self.pausa_abierta = False
            elif key == "mult_dec":
                self.pausa_abierta = False
                self.ir_a_pagina_id("multiplicacion_decimal")
            elif key == "galeria":
                self.pausa_abierta = False
                self.abrir_estudio_dibujo("galeria")
            elif key == "indice":
                self.pausa_abierta = False
                self.ir_a_pagina(1, direccion=-1)
            elif key == "transicion":
                self.alternar_transicion()
            elif key == "tema":
                self.siguiente_tema()
            elif key == "sonido":
                est = self.audio.toggle()
                self.progreso.perfil.sonido_activo = est
                self.progreso.guardar()
            elif key == "salir":
                self.pagina_actual.on_leave()
                self.progreso.guardar()
                self.running = False

    def _draw_pause_overlay(self, surf: pygame.Surface) -> None:
        dim = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        dim.fill((18, 24, 42, 168))
        surf.blit(dim, (0, 0))

        box = pygame.Rect(100, 96, 520, 520)
        self.ui.draw_card(surf, box, (255, 253, 246), self.theme["accent"], 4, 18)
        t = self.ui.font(24, bold=True).render("MENÚ DE LA LIBRETA DE ITZEL", True, self.theme["accent"])
        surf.blit(t, (box.centerx - t.get_width() // 2, box.y + 18))

        for i, (key, base_txt) in enumerate(self.PAUSE_ITEMS):
            r = pygame.Rect(box.x + 24, box.y + 66 + i * 52, box.width - 48, 44)
            txt = base_txt
            if key == "transicion":
                txt += "Portal Mágico ★" if self.transiciones.modo == "portal" else "Vuelta de Hoja ▸"
            elif key == "tema":
                txt += str(self.theme["name"])
            elif key == "sonido":
                txt += "ENCENDIDO" if self.audio.enabled else "SILENCIO"

            is_sel = i == self.pausa_sel
            bg = self.theme["accent"] if is_sel else (246, 248, 252)
            fg = (255, 255, 255) if is_sel else self.theme["ink"]
            self.ui.draw_card(surf, r, bg, (82, 218, 255) if is_sel else self.theme["card_border"], 2, 10)
            s = self.ui.font(17, bold=True).render(("▶ " if is_sel else "   ") + txt, True, fg)
            surf.blit(s, (r.x + 14, r.centery - s.get_height() // 2))

        foot = self.ui.font(13, bold=True).render("SELECT + START: Salida rápida a consola", True, self.theme["muted"])
        surf.blit(foot, (box.centerx - foot.get_width() // 2, box.bottom - 26))

    def step(self, dt: float, frame: Optional[InputFrame] = None) -> None:
        """Ejecuta un fotograma lógico y de render (fácil de invocar en pruebas unitarias)."""
        if frame is None:
            frame = self.input_mgr.poll()

        if frame.quit_requested or frame.exit_combo:
            self.pagina_actual.on_leave()
            self.progreso.guardar()
            self.running = False
            return

        self.ui.update(dt)

        if self.transiciones.activa:
            self.transiciones.update(dt)
            self.transiciones.draw(self.screen, self.theme)
            self.ui.draw_overlays(self.screen)
            return

        if self.pausa_abierta:
            self._handle_pause_input(frame)
        else:
            if frame.start_btn:
                self.pausa_abierta = True
                self.pausa_sel = 0
                self.audio.play("click")
            elif frame.l2:
                self.alternar_transicion()
            elif frame.r2:
                self.siguiente_tema()
            elif frame.l1:
                if self.pagina_idx > 0:
                    self.ir_a_pagina(self.pagina_idx - 1, direccion=-1)
            elif frame.r1:
                if self.pagina_idx < len(self.paginas) - 1:
                    self.ir_a_pagina(self.pagina_idx + 1, direccion=1)
            else:
                self.pagina_actual.handle_input(frame)

        self.pagina_actual.update(dt)
        self.render_pagina_a_superficie(self.pagina_idx, self.screen)
        self.ui.draw_overlays(self.screen)
        if self.pausa_abierta:
            self._draw_pause_overlay(self.screen)

    def run(self) -> None:
        while self.running:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)
            self.step(dt)
            if not self.headless:
                pygame.display.flip()
        self.pagina_actual.on_leave()
        self.progreso.guardar()
        self.impresora.detener_servidor()
        pygame.quit()
