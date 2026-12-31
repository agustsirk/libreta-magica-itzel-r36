# -*- coding: utf-8 -*-
"""
Sintetizador de efectos de sonido 100% procedural (sin archivos WAV externos).

Usa únicamente la biblioteca estándar de Python (math, struct, io, wave) + pygame.mixer.
Si la consola o entorno de pruebas no tiene dispositivo de audio, degrada en silencio
sin lanzar excepciones.
"""

from __future__ import annotations

import io
import math
import random
import struct
import wave
from typing import Dict, Optional
import pygame


class SintetizadorAudio:
    """Genera y reproduce efectos sonoros suaves para la libreta interactiva."""

    SAMPLE_RATE = 22050

    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled
        self.ready = False
        self._sounds: Dict[str, pygame.mixer.Sound] = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=self.SAMPLE_RATE, size=-16, channels=1, buffer=512)
            self.ready = True
            self._build_bank()
        except Exception:
            self.ready = False

    def _make_wav_sound(self, samples) -> Optional[pygame.mixer.Sound]:
        if not self.ready:
            return None
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(self.SAMPLE_RATE)
            raw = bytearray()
            for s in samples:
                clamped = max(-1.0, min(1.0, float(s)))
                raw.extend(struct.pack("<h", int(clamped * 32767)))
            wf.writeframes(bytes(raw))
        buf.seek(0)
        try:
            return pygame.mixer.Sound(file=buf)
        except Exception:
            return None

    def _tone(self, freq: float, duration: float, vol: float = 0.28, slide_to: Optional[float] = None):
        n = int(self.SAMPLE_RATE * duration)
        out = []
        phase = 0.0
        for i in range(n):
            t = i / max(1, n - 1)
            f = freq if slide_to is None else freq + (slide_to - freq) * t
            phase += 2.0 * math.pi * f / self.SAMPLE_RATE
            env = math.sin(math.pi * min(1.0, t / 0.08)) if t < 0.08 else (1.0 - t) ** 1.3
            out.append(math.sin(phase) * vol * env)
        return out

    def _build_bank(self) -> None:
        # Clic suave de lápiz / cursor
        self._sounds["click"] = self._make_wav_sound(self._tone(680, 0.045, 0.16, 820))
        # Pop de pintura / pincel
        self._sounds["paint"] = self._make_wav_sound(self._tone(420, 0.075, 0.22, 740))
        # Acierto musical alegre (dos notas)
        ok_samples = self._tone(523.25, 0.11, 0.24) + self._tone(783.99, 0.18, 0.26)
        self._sounds["ok"] = self._make_wav_sound(ok_samples)
        # Reintento suave (sin asustar)
        err_samples = self._tone(310, 0.12, 0.20, 240)
        self._sounds["retry"] = self._make_wav_sound(err_samples)
        # Sello "¡BUEN TRABAJO, ITZEL!" (fanfarria pastel)
        stamp_samples = (
            self._tone(523.25, 0.10, 0.25)
            + self._tone(659.25, 0.10, 0.25)
            + self._tone(783.99, 0.11, 0.27)
            + self._tone(1046.5, 0.26, 0.28)
        )
        self._sounds["stamp"] = self._make_wav_sound(stamp_samples)

        # Vuelta de hoja (ruido filtrado suave tipo papel)
        rng = random.Random(42)
        n_page = int(self.SAMPLE_RATE * 0.22)
        page_s = []
        prev = 0.0
        for i in range(n_page):
            t = i / max(1, n_page - 1)
            white = rng.uniform(-1.0, 1.0)
            prev = 0.72 * prev + 0.28 * white
            env = math.sin(math.pi * t) * 0.24
            page_s.append(prev * env)
        self._sounds["page_flip"] = self._make_wav_sound(page_s)

        # Portal mágico (arpegio brillante ascendente con vibrato)
        n_portal = int(self.SAMPLE_RATE * 0.34)
        portal_s = []
        phase = 0.0
        for i in range(n_portal):
            t = i / max(1, n_portal - 1)
            f = 340.0 + 780.0 * (t ** 1.2) + 45.0 * math.sin(2.0 * math.pi * 16.0 * t)
            phase += 2.0 * math.pi * f / self.SAMPLE_RATE
            env = math.sin(math.pi * t) * 0.24
            val = (0.7 * math.sin(phase) + 0.3 * math.sin(phase * 2.0)) * env
            portal_s.append(val)
        self._sounds["portal"] = self._make_wav_sound(portal_s)

    def play(self, name: str) -> None:
        if not self.enabled or not self.ready:
            return
        snd = self._sounds.get(name)
        if snd is not None:
            try:
                snd.play()
            except Exception:
                pass

    def toggle(self) -> bool:
        self.enabled = not self.enabled
        return self.enabled
