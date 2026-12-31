# -*- coding: utf-8 -*-
"""
Gestor de controles físicos de la R36 Ultra (ArkOS / Pygame) + teclado de pruebas.

Reutiliza el mapeo comprobado de tu R36 Ultra:
  A=0, B=1, X=2, Y=3, L1=4, R1=5, L2=6, R2=7, SELECT=8, START=9
  D-Pad (hat 0) + Stick izquierdo (ejes 0 y 1)
  SELECT + START -> Salida segura a EmulationStation
"""

from __future__ import annotations

from dataclasses import dataclass, field
import time
from typing import Any, Dict, List, Optional, Tuple
import pygame


@dataclass
class InputFrame:
    """Snapshot de entradas del fotograma actual (eventos discretos y continuos)."""

    # Movimiento discreto con auto-repetición (menús, cuadrículas, teclado numérico)
    dx: int = 0
    dy: int = 0
    # Vector continuo normalizado [-1..1] (ideal para pincel fluido en dibujo libre)
    raw_dx: float = 0.0
    raw_dy: float = 0.0

    # Flancos de subida (just pressed)
    a: bool = False
    b: bool = False
    x: bool = False
    y: bool = False
    l1: bool = False
    r1: bool = False
    l2: bool = False
    r2: bool = False
    select_btn: bool = False
    start_btn: bool = False

    # Estado mantenido (útil para pintar deslizando con A mantenido)
    a_held: bool = False
    b_held: bool = False
    x_held: bool = False

    exit_combo: bool = False
    quit_requested: bool = False
    events: List[Any] = field(default_factory=list)


class InputManager:
    """Encapsula lectura de gamepad R36 Ultra y teclado estándar."""

    DEADZONE = 0.35
    REPEAT_DELAY = 0.22
    REPEAT_RATE = 0.085

    def __init__(self) -> None:
        pygame.joystick.init()
        self.joysticks: Dict[int, Any] = {}
        self.refresh_joysticks()
        self._held_dir: Tuple[int, int] = (0, 0)
        self._dir_next_time: float = 0.0
        self._prev_btns: Dict[str, bool] = {}

    def refresh_joysticks(self) -> None:
        self.joysticks.clear()
        for idx in range(pygame.joystick.get_count()):
            try:
                joy = pygame.joystick.Joystick(idx)
                joy.init()
                jid = joy.get_instance_id() if hasattr(joy, "get_instance_id") else idx
                self.joysticks[jid] = joy
            except Exception:
                pass

    def _primary_joy(self) -> Optional[Any]:
        return next(iter(self.joysticks.values()), None)

    @staticmethod
    def _joy_btn(joy: Optional[Any], idx: int) -> bool:
        if joy is None:
            return False
        try:
            return 0 <= idx < joy.get_numbuttons() and bool(joy.get_button(idx))
        except Exception:
            return False

    def _read_dirs(self, keys, joy: Optional[Any]) -> Tuple[Tuple[int, int], Tuple[float, float]]:
        dx, dy = 0, 0
        fx, fy = 0.0, 0.0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= 1
            fx -= 1.0
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += 1
            fx += 1.0
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= 1
            fy -= 1.0
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += 1
            fy += 1.0

        if joy is not None:
            try:
                if joy.get_numhats() > 0:
                    hx, hy = joy.get_hat(0)
                    if hx != 0:
                        dx = int(hx)
                        fx = float(hx)
                    if hy != 0:
                        dy = int(-hy)
                        fy = float(-hy)
                if joy.get_numaxes() >= 2:
                    ax, ay = float(joy.get_axis(0)), float(joy.get_axis(1))
                    if abs(ax) > self.DEADZONE:
                        dx = 1 if ax > 0 else -1
                        fx = max(-1.0, min(1.0, ax))
                    if abs(ay) > self.DEADZONE:
                        dy = 1 if ay > 0 else -1
                        fy = max(-1.0, min(1.0, ay))
            except Exception:
                pass

        return (dx, dy), (fx, fy)

    def poll(self) -> InputFrame:
        frame = InputFrame()
        events = pygame.event.get()
        frame.events = events

        joy_add = getattr(pygame, "JOYDEVICEADDED", -1)
        joy_rem = getattr(pygame, "JOYDEVICEREMOVED", -1)
        for ev in events:
            if ev.type == pygame.QUIT:
                frame.quit_requested = True
            elif ev.type in (joy_add, joy_rem):
                self.refresh_joysticks()

        keys = pygame.key.get_pressed()
        joy = self._primary_joy()

        raw_dir, (fx, fy) = self._read_dirs(keys, joy)
        frame.raw_dx = fx
        frame.raw_dy = fy

        now = time.monotonic()
        if raw_dir == (0, 0):
            self._held_dir = (0, 0)
            self._dir_next_time = 0.0
        elif raw_dir != self._held_dir:
            self._held_dir = raw_dir
            self._dir_next_time = now + self.REPEAT_DELAY
            frame.dx, frame.dy = raw_dir
        elif now >= self._dir_next_time:
            self._dir_next_time = now + self.REPEAT_RATE
            frame.dx, frame.dy = raw_dir

        cur = {
            "a": bool(keys[pygame.K_RETURN] or keys[pygame.K_SPACE] or keys[pygame.K_z] or self._joy_btn(joy, 0)),
            "b": bool(keys[pygame.K_BACKSPACE] or keys[pygame.K_x] or self._joy_btn(joy, 1)),
            "x": bool(keys[pygame.K_h] or keys[pygame.K_c] or self._joy_btn(joy, 2)),
            "y": bool(keys[pygame.K_y] or keys[pygame.K_v] or self._joy_btn(joy, 3)),
            "l1": bool(keys[pygame.K_q] or keys[pygame.K_PAGEUP] or self._joy_btn(joy, 4)),
            "r1": bool(keys[pygame.K_e] or keys[pygame.K_PAGEDOWN] or self._joy_btn(joy, 5)),
            "l2": bool(keys[pygame.K_1] or keys[pygame.K_t] or self._joy_btn(joy, 6)),
            "r2": bool(keys[pygame.K_2] or keys[pygame.K_m] or self._joy_btn(joy, 7)),
            "select": bool(keys[pygame.K_TAB] or self._joy_btn(joy, 8)),
            "start": bool(keys[pygame.K_ESCAPE] or keys[pygame.K_p] or self._joy_btn(joy, 9)),
        }

        def rising(name: str) -> bool:
            return cur[name] and not self._prev_btns.get(name, False)

        frame.a = rising("a")
        frame.b = rising("b")
        frame.x = rising("x")
        frame.y = rising("y")
        frame.l1 = rising("l1")
        frame.r1 = rising("r1")
        frame.l2 = rising("l2")
        frame.r2 = rising("r2")
        frame.select_btn = rising("select")
        frame.start_btn = rising("start")

        frame.a_held = cur["a"]
        frame.b_held = cur["b"]
        frame.x_held = cur["x"]

        frame.exit_combo = bool(self._joy_btn(joy, 8) and self._joy_btn(joy, 9))
        self._prev_btns = cur
        return frame
