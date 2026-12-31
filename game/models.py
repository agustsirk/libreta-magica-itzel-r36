# -*- coding: utf-8 -*-
"""
Modelos de datos (@dataclass) para La Libreta Mágica de Itzel.

Concepto POO / Ciencia de Datos:
Separamos los *esquemas de datos* (qué contiene cada ejercicio o registro de progreso)
de la *lógica visual* (cómo se dibuja en Pygame). Esto funciona igual que los
esquemas tipados en Pydantic o registros estructurados de un dataset.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class PerfilEstudiante:
    """Estado persistente de Itzel dentro de su libreta interactiva."""

    nombre: str = "Itzel"
    grado: str = "5° B"
    escuela: str = "Niños Héroes de Chapultepec"
    modo_transicion: str = "portal"  # "hoja" o "portal"
    tema_idx: int = 0
    sonido_activo: bool = True
    estrellas_totales: int = 0
    sellos_obtenidos: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class EjercicioDecimal:
    """Ejercicio de valor posicional y lectura de números con punto decimal."""

    numero: str
    lectura: str
    pregunta_posicional: str
    respuesta_posicional: str
    opciones_texto: Tuple[str, ...]
    patron_playera: str = "rayas"  # rayas, puntos, cuadros, diagonal


@dataclass(frozen=True)
class EjercicioFraccion:
    """Ejercicio de comparación de fracciones (<, >, =) o conversión decimal."""

    tipo: str  # "comparar" o "decimal"
    enunciado: str
    izq_num: int
    izq_den: int
    der_num: int = 0
    der_den: int = 1
    respuesta: str = ""
    opciones: Tuple[str, ...] = ()
    pista: str = ""


@dataclass(frozen=True)
class EjercicioRecta:
    """Ejercicio interactivo sobre la recta numérica (saltos, orden o lectura)."""

    modo: str  # "salto", "signo", "escala"
    enunciado: str
    min_val: int
    max_val: int
    paso: int
    inicio: int
    objetivo: int
    pista: str


@dataclass(frozen=True)
class CuadradoMagico:
    """Cuadrado mágico 3x3 donde todas las filas, columnas y diagonales suman igual."""

    titulo: str
    suma_objetivo: int
    solucion: Tuple[Tuple[int, int, int], Tuple[int, int, int], Tuple[int, int, int]]
    fijas: Tuple[Tuple[bool, bool, bool], Tuple[bool, bool, bool], Tuple[bool, bool, bool]]


@dataclass(frozen=True)
class PasoCadena:
    """Un paso dentro de una cadena o laberinto matemático con flechas."""

    operador: str  # "+1800", "-900", "×5", "÷3", "+6.8", etc.
    resultado: str


@dataclass(frozen=True)
class CadenaMatematica:
    """Ruta secuencial de operaciones encadenadas (Laberinto o Cadena decimal)."""

    titulo: str
    valor_inicial: str
    pasos: Tuple[PasoCadena, ...]
    usa_decimal: bool = False


@dataclass(frozen=True)
class ArticuloPapeleria:
    """Producto de la papelería escolar o materiales de ciencia de Itzel."""

    nombre: str
    precio: float
    icono: str  # libreta, colores, lapiz, sacapuntas, regla, borrador


@dataclass(frozen=True)
class ProblemaOperacion:
    """Problema de operaciones combinadas, multiplicación decimal o papelería."""

    categoria: str  # "combinada", "decimal", "papeleria"
    titulo: str
    enunciado: str
    datos: Tuple[str, ...]
    respuesta: str
    pista: str
    usa_decimal: bool = False


@dataclass(frozen=True)
class SerieGrafica:
    """Una serie de valores para gráfica de barras simple o doble."""

    etiqueta: str
    color_id: str
    valores: Tuple[int, ...]


@dataclass(frozen=True)
class RetoGrafica:
    """Reto de Ciencia de Datos: construir gráfica de barras desde tabla real."""

    titulo: str
    descripcion: str
    categorias: Tuple[str, ...]
    valor_max: int
    paso_eje: int
    series: Tuple[SerieGrafica, ...]
    pregunta_analisis: str
    opciones_analisis: Tuple[str, ...]
    indice_correcto: int


@dataclass(frozen=True)
class PreguntaCiencia:
    """Pregunta ilustrada de Saberes Científicos o Sistemas de Numeración."""

    tema: str  # "Calor", "Energía", "Cambios", "Numeración"
    icono: str  # conduccion, conveccion, radiacion, friccion, sol, electricidad, fusion, oxidacion, maya, binario, babilonia
    enunciado: str
    opciones: Tuple[str, ...]
    correcta: int
    dato_curioso: str


@dataclass(frozen=True)
class ZonaMosaico:
    """Una zona coloreable dentro de una ilustración matemática o geométrica."""

    zona_id: str
    etiqueta_clave: str  # Ej. "55,594" o "Triángulo"
    operacion_o_pista: str  # Ej. "34,056 + 21,538" o "3 lados"
    color_id: str  # Color correcto en COLOR_BY_ID
    respuesta_correcta: str  # Texto de la opción correcta
    opciones: Tuple[str, ...]  # Opciones múltiples amigables


@dataclass(frozen=True)
class PatronCuadricula:
    """Diseño pixel-art 7x7 (A-G / 1-7) para copiar y colorear como en su cuaderno."""

    id: str
    titulo: str
    subtitulo: str
    # Mapa de caracter -> color_id ('.' es blanco/vacío)
    leyenda: Dict[str, str]
    filas: Tuple[str, ...]  # 7 filas de 7 caracteres


@dataclass(frozen=True)
class EjercicioMultiplicacionDecimal:
    """Ejercicio progresivo de multiplicación con punto decimal (Niveles 1 a 5)."""

    nivel: int  # 1..5
    nombre_nivel: str
    factor_a: str
    factor_b: str
    producto_entero: str  # Producto ignorando el punto (ej. "3922")
    cifras_decimales: int  # Total de cifras decimales (ej. 2)
    respuesta: str  # Respuesta exacta con punto (ej. "39.22")
    pista: str


@dataclass
class DibujoGuardado:
    """Registro persistente de un dibujo creado por Itzel en su Galería."""

    dibujo_id: str
    titulo: str
    plantilla: str
    fecha: str
    cols: int
    rows: int
    grid: List[List[str]]

