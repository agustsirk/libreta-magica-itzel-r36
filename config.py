# -*- coding: utf-8 -*-
"""
Configuración central de 'La Libreta Mágica de Itzel' para R36 Ultra (720x720, ArkOS/Pygame).

Aquí concentramos constantes globales, paleta de lápices de colores y temas visuales
de la libreta. Mantener la configuración separada del código del motor es una buena
práctica en POO y en proyectos de Ciencia de Datos (como un archivo config.yaml/config.py).
"""

from __future__ import annotations

from typing import Dict, List, Tuple

SCREEN_W = 720
SCREEN_H = 720
FPS = 60

APP_TITLE = "La Libreta Mágica de Itzel"
STUDENT_NAME = "Guadalupe Itzel Aragón Castillo"
STUDENT_SHORT = "Itzel"
STUDENT_GRADE = "5° B"
SCHOOL_NAME = "Niños Héroes de Chapultepec"
SUBJECT_NAME = "Saberes y Pensamiento Científico"

# Geometría de la hoja de libreta dentro de la pantalla cuadrada 720x720
SPIRAL_W = 40
HEADER_H = 58
FOOTER_H = 44
PAGE_LEFT = SPIRAL_W + 6
PAGE_RIGHT = SCREEN_W - 10
PAGE_TOP = HEADER_H + 4
PAGE_BOTTOM = SCREEN_H - FOOTER_H - 4
PAGE_W = PAGE_RIGHT - PAGE_LEFT
PAGE_H = PAGE_BOTTOM - PAGE_TOP

# Paleta de 12 colores vibrantes con los favoritos de Itzel (Negro y Azul) al frente
COLOR_PALETTE: List[Dict[str, object]] = [
    {"id": "negro", "name": "Negro", "rgb": (28, 32, 42)},
    {"id": "azul_electrico", "name": "Azul Rey", "rgb": (36, 114, 242)},
    {"id": "azul_cielo", "name": "Azul Cielo", "rgb": (78, 186, 252)},
    {"id": "azul_marino", "name": "Azul Marino", "rgb": (34, 58, 138)},
    {"id": "turquesa", "name": "Turquesa", "rgb": (48, 206, 214)},
    {"id": "morado", "name": "Morado", "rgb": (152, 92, 214)},
    {"id": "rosa", "name": "Rosa", "rgb": (242, 114, 178)},
    {"id": "rojo", "name": "Rojo", "rgb": (232, 68, 86)},
    {"id": "naranja", "name": "Naranja", "rgb": (246, 144, 58)},
    {"id": "amarillo", "name": "Amarillo", "rgb": (248, 212, 68)},
    {"id": "verde", "name": "Verde", "rgb": (78, 196, 108)},
    {"id": "cafe", "name": "Café", "rgb": (142, 92, 58)},
]

COLOR_BY_ID: Dict[str, Tuple[int, int, int]] = {
    str(c["id"]): tuple(c["rgb"])  # type: ignore[arg-type]
    for c in COLOR_PALETTE
}
COLOR_BY_ID["blanco"] = (252, 250, 245)
COLOR_BY_ID["beige"] = (242, 196, 158)
COLOR_BY_ID["gris"] = (124, 134, 148)
COLOR_BY_ID["olivo"] = (128, 158, 72)

# 5 temas visuales encabezados por los colores favoritos de Itzel: NEGRO Y AZUL
THEMES: List[Dict[str, object]] = [
    {
        "id": "negro_azul_itzel",
        "name": "Negro y Azul (Itzel)",
        "cover_bg": (20, 26, 40),
        "cover_accent": (46, 148, 255),
        "cover_trim": (82, 218, 255),
        "desk_bg": (10, 14, 24),
        "paper_bg": (246, 250, 255),
        "grid_line": (206, 224, 246),
        "margin_line": (62, 152, 248),
        "spiral_ring": (54, 162, 255),
        "spiral_hole": (24, 34, 54),
        "ink": (22, 32, 52),
        "muted": (82, 102, 134),
        "accent": (36, 118, 242),
        "accent2": (24, 164, 218),
        "card_bg": (234, 243, 255),
        "card_border": (118, 164, 224),
        "success": (38, 168, 108),
        "danger": (220, 68, 86),
        "portal_a": (42, 134, 255),
        "portal_b": (76, 232, 255),
    },
    {
        "id": "turquesa_itzel",
        "name": "Libreta Turquesa",
        "cover_bg": (72, 206, 216),
        "cover_accent": (236, 86, 152),
        "cover_trim": (255, 224, 102),
        "desk_bg": (44, 112, 128),
        "paper_bg": (253, 251, 244),
        "grid_line": (214, 229, 242),
        "margin_line": (244, 166, 188),
        "spiral_ring": (236, 86, 152),
        "spiral_hole": (68, 92, 106),
        "ink": (34, 46, 72),
        "muted": (104, 118, 142),
        "accent": (224, 72, 142),
        "accent2": (40, 156, 182),
        "card_bg": (244, 248, 254),
        "card_border": (146, 182, 212),
        "success": (42, 168, 98),
        "danger": (220, 68, 86),
        "portal_a": (176, 82, 255),
        "portal_b": (54, 224, 238),
    },
    {
        "id": "mariposas_pastel",
        "name": "Mariposas Pastel",
        "cover_bg": (242, 148, 194),
        "cover_accent": (128, 86, 218),
        "cover_trim": (255, 232, 134),
        "desk_bg": (92, 58, 108),
        "paper_bg": (255, 250, 252),
        "grid_line": (236, 218, 232),
        "margin_line": (232, 134, 178),
        "spiral_ring": (152, 92, 218),
        "spiral_hole": (98, 72, 108),
        "ink": (52, 36, 68),
        "muted": (126, 104, 142),
        "accent": (214, 74, 146),
        "accent2": (122, 92, 214),
        "card_bg": (250, 242, 250),
        "card_border": (198, 156, 214),
        "success": (52, 172, 114),
        "danger": (222, 72, 98),
        "portal_a": (255, 106, 196),
        "portal_b": (142, 128, 255),
    },
    {
        "id": "portal_galaxia",
        "name": "Portal Estelar",
        "cover_bg": (46, 36, 98),
        "cover_accent": (72, 224, 244),
        "cover_trim": (255, 198, 92),
        "desk_bg": (22, 18, 46),
        "paper_bg": (246, 245, 255),
        "grid_line": (214, 214, 242),
        "margin_line": (162, 132, 232),
        "spiral_ring": (72, 212, 236),
        "spiral_hole": (54, 48, 94),
        "ink": (34, 32, 74),
        "muted": (102, 102, 146),
        "accent": (118, 74, 224),
        "accent2": (24, 162, 196),
        "card_bg": (238, 238, 254),
        "card_border": (142, 144, 212),
        "success": (42, 174, 126),
        "danger": (224, 74, 108),
        "portal_a": (96, 236, 255),
        "portal_b": (198, 86, 255),
    },
    {
        "id": "arcoiris_dibujo",
        "name": "Arcoíris Estudio",
        "cover_bg": (255, 186, 78),
        "cover_accent": (64, 184, 148),
        "cover_trim": (238, 96, 144),
        "desk_bg": (72, 96, 86),
        "paper_bg": (255, 253, 244),
        "grid_line": (226, 234, 216),
        "margin_line": (246, 152, 118),
        "spiral_ring": (62, 182, 138),
        "spiral_hole": (92, 84, 68),
        "ink": (44, 48, 56),
        "muted": (114, 118, 110),
        "accent": (234, 104, 68),
        "accent2": (44, 166, 136),
        "card_bg": (252, 248, 234),
        "card_border": (204, 186, 136),
        "success": (52, 172, 98),
        "danger": (222, 68, 78),
        "portal_a": (255, 188, 66),
        "portal_b": (66, 216, 172),
    },
]

RAINBOW_STRIPES: List[Tuple[int, int, int]] = [
    (242, 114, 178),
    (248, 164, 72),
    (248, 216, 78),
    (96, 206, 128),
    (74, 198, 224),
    (152, 104, 224),
]
