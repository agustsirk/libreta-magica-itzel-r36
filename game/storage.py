# -*- coding: utf-8 -*-
"""
Persistencia en JSON del progreso y los dibujos de Itzel.

Concepto POO / Ciencia de Datos:
La serialización (convertir objetos en memoria a JSON y reconstruirlos al arrancar)
es idéntica a guardar checkpoints de entrenamiento o estados de un pipeline.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict

from game.models import PerfilEstudiante


class GestorProgreso:
    """Guarda y carga el perfil de Itzel, sus sellos y los dibujos de cada hoja."""

    def __init__(self, save_path: str) -> None:
        self.save_path = save_path
        self.perfil = PerfilEstudiante()
        self.estados_paginas: Dict[str, Dict[str, Any]] = {}
        self.cargar()

    def cargar(self) -> None:
        if not os.path.exists(self.save_path):
            return
        try:
            with open(self.save_path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            p = data.get("perfil", {})
            self.perfil = PerfilEstudiante(
                nombre=str(p.get("nombre", "Itzel")),
                grado=str(p.get("grado", "5° B")),
                escuela=str(p.get("escuela", "Niños Héroes de Chapultepec")),
                modo_transicion=str(p.get("modo_transicion", "portal")),
                tema_idx=int(p.get("tema_idx", 0)),
                sonido_activo=bool(p.get("sonido_activo", True)),
                estrellas_totales=int(p.get("estrellas_totales", 0)),
                sellos_obtenidos=list(p.get("sellos_obtenidos", [])),
            )
            raw_pages = data.get("paginas", {})
            if isinstance(raw_pages, dict):
                self.estados_paginas = raw_pages
        except Exception:
            # Si el archivo estuviera corrupto, arrancamos limpio sin crashear
            self.perfil = PerfilEstudiante()
            self.estados_paginas = {}

    def guardar(self) -> None:
        payload = {
            "version": 1,
            "perfil": {
                "nombre": self.perfil.nombre,
                "grado": self.perfil.grado,
                "escuela": self.perfil.escuela,
                "modo_transicion": self.perfil.modo_transicion,
                "tema_idx": self.perfil.tema_idx,
                "sonido_activo": self.perfil.sonido_activo,
                "estrellas_totales": self.perfil.estrellas_totales,
                "sellos_obtenidos": sorted(set(self.perfil.sellos_obtenidos)),
            },
            "paginas": self.estados_paginas,
        }
        tmp_path = self.save_path + ".tmp"
        try:
            os.makedirs(os.path.dirname(os.path.abspath(self.save_path)), exist_ok=True)
            with open(tmp_path, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, ensure_ascii=False, indent=2)
            os.replace(tmp_path, self.save_path)
        except Exception:
            pass

    def registrar_sello(self, page_id: str, estrellas_bonus: int = 3) -> bool:
        """Otorga el sello '¡BUEN TRABAJO, ITZEL!' la primera vez que completa una hoja."""
        if page_id not in self.perfil.sellos_obtenidos:
            self.perfil.sellos_obtenidos.append(page_id)
            self.perfil.estrellas_totales += estrellas_bonus
            self.guardar()
            return True
        return False

    def tiene_sello(self, page_id: str) -> bool:
        return page_id in self.perfil.sellos_obtenidos

    def obtener_estado_pagina(self, page_id: str) -> Dict[str, Any]:
        return dict(self.estados_paginas.get(page_id, {}))

    def actualizar_estado_pagina(self, page_id: str, estado: Dict[str, Any]) -> None:
        self.estados_paginas[page_id] = estado
        self.guardar()
