# -*- coding: utf-8 -*-
"""
Transiciones de página usando el Patrón Strategy (Estrategia).

Concepto POO / Ciencia de Datos:
`TransicionBase(ABC)` define el contrato común (`update`, `draw`).
Luego `TransicionHoja` (doblez físico de cuaderno) y `TransicionPortal` (vórtice mágico)
implementan el mismo contrato de maneras totalmente distintas. `GestorTransiciones`
permite cambiar entre ellas en vivo sin llenar el bucle principal de condicionales.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
import math
from typing import Dict, Optional
import pygame

from config import SCREEN_H, SCREEN_W


class TransicionBase(ABC):
    """Clase abstracta base para cualquier efecto de cambio de página."""

    nombre_corto: str = "Base"
    sonido_id: str = "page_flip"

    def __init__(self, duracion: float = 0.42) -> None:
        self.duracion = max(0.15, duracion)
        self.elapsed = 0.0
        self.activa = False
        self.direccion = 1  # +1 avanzar, -1 retroceder
        self.surf_origen: Optional[pygame.Surface] = None
        self.surf_destino: Optional[pygame.Surface] = None

    def iniciar(
        self,
        surf_origen: pygame.Surface,
        surf_destino: pygame.Surface,
        direccion: int = 1,
    ) -> None:
        self.surf_origen = surf_origen.copy()
        self.surf_destino = surf_destino.copy()
        self.direccion = 1 if direccion >= 0 else -1
        self.elapsed = 0.0
        self.activa = True

    @property
    def progreso(self) -> float:
        return min(1.0, self.elapsed / self.duracion)

    def update(self, dt: float) -> bool:
        """Actualiza la animación. Devuelve True cuando termina."""
        if not self.activa:
            return True
        self.elapsed += dt
        if self.elapsed >= self.duracion:
            self.activa = False
            return True
        return False

    @abstractmethod
    def draw(self, screen: pygame.Surface, theme: Dict[str, object]) -> None:
        """Dibuja el fotograma interpolado de la transición."""


class TransicionHoja(TransicionBase):
    """Simula darle vuelta a una hoja real del cuaderno de espiral."""

    nombre_corto = "HOJA"
    sonido_id = "page_flip"

    def __init__(self) -> None:
        super().__init__(duracion=0.38)

    def draw(self, screen: pygame.Surface, theme: Dict[str, object]) -> None:
        if self.surf_origen is None or self.surf_destino is None:
            return
        t = self.progreso
        # Curva suave (ease in-out cúbica)
        eased = t * t * (3.0 - 2.0 * t)

        if self.direccion > 0:
            # Avanzar: se revela la nueva hoja debajo mientras la actual se pliega hacia el espiral
            screen.blit(self.surf_destino, (0, 0))
            curl_x = int(SCREEN_W * (1.0 - eased))
            if curl_x > 44:
                # Parte visible de la hoja anterior
                clip = pygame.Rect(0, 0, curl_x, SCREEN_H)
                screen.blit(self.surf_origen, (0, 0), area=clip)

                # Sombra del doblez sobre la hoja destino
                shadow_w = max(10, int(44 * math.sin(math.pi * eased)))
                shadow = pygame.Surface((shadow_w, SCREEN_H), pygame.SRCALPHA)
                for sx in range(shadow_w):
                    alpha = int(105 * (1.0 - sx / max(1, shadow_w)))
                    pygame.draw.line(shadow, (25, 35, 55, alpha), (sx, 0), (sx, SCREEN_H))
                screen.blit(shadow, (curl_x, 0))

                # Reverso enrollado de la hoja que gira
                flap_w = max(8, int(68 * math.sin(math.pi * eased)))
                flap_x = max(40, curl_x - flap_w)
                flap_rect = pygame.Rect(flap_x, 0, curl_x - flap_x, SCREEN_H)
                pygame.draw.rect(screen, (242, 238, 226), flap_rect)
                pygame.draw.line(screen, (192, 186, 174), (flap_x, 0), (flap_x, SCREEN_H), 2)
                pygame.draw.line(screen, (255, 255, 255), (curl_x - 2, 0), (curl_x - 2, SCREEN_H), 2)
        else:
            # Retroceder: la hoja anterior regresa desplegándose desde el espiral
            screen.blit(self.surf_origen, (0, 0))
            curl_x = int(40 + (SCREEN_W - 40) * eased)
            clip = pygame.Rect(0, 0, curl_x, SCREEN_H)
            screen.blit(self.surf_destino, (0, 0), area=clip)

            shadow_w = max(10, int(40 * math.sin(math.pi * eased)))
            shadow = pygame.Surface((shadow_w, SCREEN_H), pygame.SRCALPHA)
            for sx in range(shadow_w):
                alpha = int(95 * (1.0 - sx / max(1, shadow_w)))
                pygame.draw.line(shadow, (25, 35, 55, alpha), (sx, 0), (sx, SCREEN_H))
            screen.blit(shadow, (curl_x, 0))
            pygame.draw.line(screen, (220, 214, 202), (curl_x, 0), (curl_x, SCREEN_H), 3)


class TransicionPortal(TransicionBase):
    """Abre un portal mágico de espirales y estrellitas que teletransporta a otra hoja."""

    nombre_corto = "PORTAL"
    sonido_id = "portal"

    def __init__(self) -> None:
        super().__init__(duracion=0.46)

    def draw(self, screen: pygame.Surface, theme: Dict[str, object]) -> None:
        if self.surf_origen is None or self.surf_destino is None:
            return
        t = self.progreso
        cx, cy = SCREEN_W // 2, SCREEN_H // 2
        col_a = theme["portal_a"]
        col_b = theme["portal_b"]

        if t < 0.5:
            # Primera mitad: la hoja actual es absorbida hacia el portal
            p = t * 2.0
            scale = max(0.06, 1.0 - p * 0.94)
            screen.fill((22, 16, 44))
            w = max(8, int(SCREEN_W * scale))
            h = max(8, int(SCREEN_H * scale))
            scaled = pygame.transform.smoothscale(self.surf_origen, (w, h))
            screen.blit(scaled, (cx - w // 2, cy - h // 2))
            ring_r = int(420 * (1.0 - p * 0.72))
        else:
            # Segunda mitad: la nueva hoja emerge brillando desde el portal
            p = (t - 0.5) * 2.0
            scale = max(0.06, 0.06 + p * 0.94)
            screen.fill((22, 16, 44))
            w = max(8, int(SCREEN_W * scale))
            h = max(8, int(SCREEN_H * scale))
            scaled = pygame.transform.smoothscale(self.surf_destino, (w, h))
            screen.blit(scaled, (cx - w // 2, cy - h // 2))
            ring_r = int(115 + 340 * p)

        # Anillos giratorios del portal mágico
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        for i in range(4):
            rr = max(14, ring_r - i * 24)
            c = col_a if i % 2 == 0 else col_b
            alpha = max(40, 210 - i * 42)
            pygame.draw.circle(overlay, (*c, alpha), (cx, cy), rr, 6 - i)

        # Estrellitas / partículas orbitando el portal
        spin = t * math.pi * 4.5 * self.direccion
        for k in range(14):
            ang = spin + k * (2.0 * math.pi / 14.0)
            dist = max(18, ring_r + int(22 * math.sin(t * 9.0 + k)))
            px = int(cx + math.cos(ang) * dist)
            py = int(cy + math.sin(ang) * dist)
            col = (255, 240, 148, 235) if k % 2 == 0 else (*col_b, 220)
            r_dot = 5 if k % 3 == 0 else 3
            pygame.draw.circle(overlay, col, (px, py), r_dot)

        # Destello central en el instante del salto dimensional
        flash = max(0.0, 1.0 - abs(t - 0.5) * 5.0)
        if flash > 0.01:
            pygame.draw.circle(
                overlay,
                (255, 252, 240, int(230 * flash)),
                (cx, cy),
                int(130 * flash + 20),
            )
        screen.blit(overlay, (0, 0))


class GestorTransiciones:
    """Administra las estrategias de transición disponibles y alterna entre ellas."""

    def __init__(self, modo_inicial: str = "portal") -> None:
        self._estrategias: Dict[str, TransicionBase] = {
            "hoja": TransicionHoja(),
            "portal": TransicionPortal(),
        }
        self.modo = modo_inicial if modo_inicial in self._estrategias else "portal"

    @property
    def actual(self) -> TransicionBase:
        return self._estrategias[self.modo]

    @property
    def activa(self) -> bool:
        return self.actual.activa

    def alternar(self) -> str:
        self.modo = "hoja" if self.modo == "portal" else "portal"
        return self.modo

    def iniciar(
        self,
        surf_origen: pygame.Surface,
        surf_destino: pygame.Surface,
        direccion: int = 1,
    ) -> str:
        estrategia = self.actual
        estrategia.iniciar(surf_origen, surf_destino, direccion=direccion)
        return estrategia.sonido_id

    def update(self, dt: float) -> bool:
        return self.actual.update(dt)

    def draw(self, screen: pygame.Surface, theme: Dict[str, object]) -> None:
        self.actual.draw(screen, theme)
