# -*- coding: utf-8 -*-
"""
Repositorio de temario curado a partir de las 87 fotos reales de la libreta de Itzel
(5° B · Niños Héroes de Chapultepec · Saberes y Pensamiento Científico).

Concepto POO / Ciencia de Datos:
`RepositorioTemario` actúa como un DataLoader / Dataset limpio: entrega colecciones
inmutables de `@dataclass` que cualquier página puede consumir sin duplicar datos.
"""

from __future__ import annotations

from typing import List

from game.models import (
    ArticuloPapeleria,
    CadenaMatematica,
    CuadradoMagico,
    EjercicioDecimal,
    EjercicioFraccion,
    EjercicioMultiplicacionDecimal,
    EjercicioRecta,
    PasoCadena,
    PatronCuadricula,
    PreguntaCiencia,
    ProblemaOperacion,
    RetoGrafica,
    SerieGrafica,
    ZonaMosaico,
)


class RepositorioTemario:
    """Concentra los ejercicios auténticos del cuaderno de Itzel organizados por tema."""

    @staticmethod
    def decimales() -> List[EjercicioDecimal]:
        return [
            EjercicioDecimal(
                numero="83.92",
                lectura="Ochenta y tres enteros, noventa y dos centésimos",
                pregunta_posicional="¿Qué dígito ocupa los DÉCIMOS en 83.92?",
                respuesta_posicional="9",
                opciones_texto=(
                    "Ochenta y tres enteros, noventa y dos centésimos",
                    "Ochenta y tres enteros, noventa y dos décimos",
                    "Ocho enteros, trescientos noventa y dos milésimos",
                ),
                patron_playera="rayas",
            ),
            EjercicioDecimal(
                numero="3.98",
                lectura="Tres enteros, noventa y ocho centésimos",
                pregunta_posicional="¿Qué dígito ocupa los CENTÉSIMOS en 3.98?",
                respuesta_posicional="8",
                opciones_texto=(
                    "Treinta y nueve enteros, ocho décimos",
                    "Tres enteros, noventa y ocho centésimos",
                    "Tres enteros, noventa y ocho milésimos",
                ),
                patron_playera="puntos",
            ),
            EjercicioDecimal(
                numero="839.2",
                lectura="Ochocientos treinta y nueve enteros, dos décimos",
                pregunta_posicional="¿Qué dígito ocupa las CENTENAS en 839.2?",
                respuesta_posicional="8",
                opciones_texto=(
                    "Ochenta y tres enteros, noventa y dos décimos",
                    "Ochocientos treinta y nueve enteros, dos centésimos",
                    "Ochocientos treinta y nueve enteros, dos décimos",
                ),
                patron_playera="cuadros",
            ),
            EjercicioDecimal(
                numero="15.232",
                lectura="Quince enteros, doscientos treinta y dos milésimos",
                pregunta_posicional="¿Qué dígito ocupa los MILÉSIMOS en 15.232?",
                respuesta_posicional="2",
                opciones_texto=(
                    "Quince enteros, doscientos treinta y dos milésimos",
                    "Quince enteros, doscientos treinta y dos centésimos",
                    "Ciento cincuenta y dos enteros, treinta y dos centésimos",
                ),
                patron_playera="diagonal",
            ),
            EjercicioDecimal(
                numero="512.23",
                lectura="Quinientos doce enteros, veintitrés centésimos",
                pregunta_posicional="¿Qué dígito ocupa las DECENAS en 512.23?",
                respuesta_posicional="1",
                opciones_texto=(
                    "Quinientos doce enteros, veintitrés décimos",
                    "Quinientos doce enteros, veintitrés centésimos",
                    "Cincuenta y un enteros, doscientos veintitrés milésimos",
                ),
                patron_playera="puntos",
            ),
            EjercicioDecimal(
                numero="232.009",
                lectura="Doscientos treinta y dos enteros, nueve milésimos",
                pregunta_posicional="¿Qué dígito ocupa los MILÉSIMOS en 232.009?",
                respuesta_posicional="9",
                opciones_texto=(
                    "Doscientos treinta y dos enteros, nueve décimos",
                    "Doscientos treinta y dos enteros, nueve centésimos",
                    "Doscientos treinta y dos enteros, nueve milésimos",
                ),
                patron_playera="diagonal",
            ),
        ]

    @staticmethod
    def fracciones() -> List[EjercicioFraccion]:
        return [
            EjercicioFraccion(
                tipo="comparar",
                enunciado="Usa multiplicación cruzada y elige el signo correcto:",
                izq_num=1,
                izq_den=2,
                der_num=1,
                der_den=8,
                respuesta=">",
                opciones=("<", "=", ">"),
                pista="1×8 = 8  y  1×2 = 2 → Como 8 es mayor que 2, va '>'",
            ),
            EjercicioFraccion(
                tipo="comparar",
                enunciado="Compara estas dos fracciones del cuaderno:",
                izq_num=2,
                izq_den=5,
                der_num=8,
                der_den=10,
                respuesta="<",
                opciones=("<", "=", ">"),
                pista="2×10 = 20  y  8×5 = 40 → El pico señala al menor: '<'",
            ),
            EjercicioFraccion(
                tipo="comparar",
                enunciado="¿Son equivalentes o cuál es mayor?",
                izq_num=1,
                izq_den=3,
                der_num=2,
                der_den=6,
                respuesta="=",
                opciones=("<", "=", ">"),
                pista="1×6 = 6  y  2×3 = 6 → ¡Valen exactamente lo mismo!",
            ),
            EjercicioFraccion(
                tipo="decimal",
                enunciado="Convierte esta fracción decimal a número decimal:",
                izq_num=7,
                izq_den=10,
                respuesta="0.7",
                opciones=("0.7", "0.07", "7.10"),
                pista="Denominador 10 = 1 cifra después del punto decimal.",
            ),
            EjercicioFraccion(
                tipo="decimal",
                enunciado="Convierte esta fracción decimal a número decimal:",
                izq_num=46,
                izq_den=100,
                respuesta="0.46",
                opciones=("4.6", "0.46", "0.046"),
                pista="Denominador 100 = 2 cifras después del punto decimal.",
            ),
            EjercicioFraccion(
                tipo="decimal",
                enunciado="¡Cuidado con los ceros! Convierte a decimal:",
                izq_num=9,
                izq_den=1000,
                respuesta="0.009",
                opciones=("0.9", "0.09", "0.009"),
                pista="Denominador 1000 = 3 cifras después del punto → 0.009.",
            ),
            EjercicioFraccion(
                tipo="decimal",
                enunciado="División con cociente decimal: ¿cuánto es 5 ÷ 20?",
                izq_num=5,
                izq_den=20,
                respuesta="0.25",
                opciones=("0.25", "0.5", "0.04"),
                pista="Agrega 0 y punto: 50÷20=2 (sobran 10), 100÷20=5 → 0.25.",
            ),
        ]

    @staticmethod
    def recta_numerica() -> List[EjercicioRecta]:
        return [
            EjercicioRecta(
                modo="salto",
                enunciado="Empieza en 7 y AVANZA 6 lugares (7 + 6). ¡Salta con D-Pad y pulsa A!",
                min_val=0,
                max_val=20,
                paso=1,
                inicio=7,
                objetivo=13,
                pista="Los números CRECEN hacia la derecha: 7 + 6 = 13.",
            ),
            EjercicioRecta(
                modo="salto",
                enunciado="Empieza en 18 y RETROCEDE 9 lugares (18 - 9). ¡Llega al destino!",
                min_val=0,
                max_val=20,
                paso=1,
                inicio=18,
                objetivo=9,
                pista="Los números DISMINUYEN hacia la izquierda: 18 - 9 = 9.",
            ),
            EjercicioRecta(
                modo="salto",
                enunciado="Empieza en -4 y AVANZA 2 lugares. ¿Dónde quedas en la recta?",
                min_val=-6,
                max_val=6,
                paso=1,
                inicio=-4,
                objetivo=-2,
                pista="De -4 hacia la derecha pasas por -3 y llegas a -2.",
            ),
            EjercicioRecta(
                modo="salto",
                enunciado="Empieza en 0 y RETROCEDE 3 lugares hacia los negativos.",
                min_val=-6,
                max_val=6,
                paso=1,
                inicio=0,
                objetivo=-3,
                pista="A la izquierda del cero están los negativos: -1, -2, -3.",
            ),
            EjercicioRecta(
                modo="escala",
                enunciado="Recta de escalas: ubica el número 178 entre 160 y 180.",
                min_val=160,
                max_val=180,
                paso=1,
                inicio=160,
                objetivo=178,
                pista="Está 2 rayitas antes del 180.",
            ),
            EjercicioRecta(
                modo="escala",
                enunciado="Recta de escalas: ubica el número 774 entre 760 y 780.",
                min_val=760,
                max_val=780,
                paso=1,
                inicio=760,
                objetivo=774,
                pista="Avanza 4 rayitas después del 770.",
            ),
        ]

    @staticmethod
    def cuadrados_magicos() -> List[CuadradoMagico]:
        return [
            CuadradoMagico(
                titulo="Cuadrado Mágico = 15",
                suma_objetivo=15,
                solucion=((8, 1, 6), (3, 5, 7), (4, 9, 2)),
                fijas=((True, False, True), (False, True, False), (True, False, True)),
            ),
            CuadradoMagico(
                titulo="Cuadrado Mágico = 18",
                suma_objetivo=18,
                solucion=((9, 2, 7), (4, 6, 8), (5, 10, 3)),
                fijas=((True, True, False), (False, True, True), (True, False, True)),
            ),
            CuadradoMagico(
                titulo="Cuadrado Mágico = 30",
                suma_objetivo=30,
                solucion=((16, 2, 12), (6, 10, 14), (8, 18, 4)),
                fijas=((True, False, True), (True, True, False), (False, True, True)),
            ),
            CuadradoMagico(
                titulo="Reto de 5° B: Suma = 96",
                suma_objetivo=96,
                solucion=((30, 37, 29), (31, 32, 33), (35, 27, 34)),
                fijas=((True, False, True), (True, True, False), (False, True, True)),
            ),
        ]

    @staticmethod
    def cadenas_laberinto() -> List[CadenaMatematica]:
        return [
            CadenaMatematica(
                titulo="Laberinto Matemático (× y ÷)",
                valor_inicial="9",
                pasos=(
                    PasoCadena("× 5", "45"),
                    PasoCadena("÷ 3", "15"),
                    PasoCadena("× 4", "60"),
                    PasoCadena("÷ 5", "12"),
                ),
                usa_decimal=False,
            ),
            CadenaMatematica(
                titulo="Cadena de Enteros #1",
                valor_inicial="2400",
                pasos=(
                    PasoCadena("+ 1800", "4200"),
                    PasoCadena("- 900", "3300"),
                    PasoCadena("+ 2700", "6000"),
                ),
                usa_decimal=False,
            ),
            CadenaMatematica(
                titulo="Cadena de Enteros #2",
                valor_inicial="6500",
                pasos=(
                    PasoCadena("- 2800", "3700"),
                    PasoCadena("+ 1900", "5600"),
                    PasoCadena("- 1300", "4300"),
                ),
                usa_decimal=False,
            ),
            CadenaMatematica(
                titulo="Cadena Decimal #1",
                valor_inicial="18.75",
                pasos=(
                    PasoCadena("+ 6.8", "25.55"),
                    PasoCadena("- 9.35", "16.2"),
                    PasoCadena("+ 4.6", "20.8"),
                ),
                usa_decimal=True,
            ),
            CadenaMatematica(
                titulo="Cadena Decimal #2",
                valor_inicial="32.5",
                pasos=(
                    PasoCadena("- 12.75", "19.75"),
                    PasoCadena("+ 8.9", "28.65"),
                    PasoCadena("- 5.25", "23.4"),
                ),
                usa_decimal=True,
            ),
        ]

    @staticmethod
    def articulos_papeleria() -> List[ArticuloPapeleria]:
        return [
            ArticuloPapeleria("Libreta", 29.90, "libreta"),
            ArticuloPapeleria("Colores", 23.50, "colores"),
            ArticuloPapeleria("Lápiz", 3.15, "lapiz"),
            ArticuloPapeleria("Sacapuntas", 1.20, "sacapuntas"),
            ArticuloPapeleria("Regla", 2.10, "regla"),
            ArticuloPapeleria("Borrador", 0.85, "borrador"),
        ]

    @staticmethod
    def operaciones_y_papeleria() -> List[ProblemaOperacion]:
        return [
            ProblemaOperacion(
                categoria="papeleria",
                titulo="La Papelería de Itzel #1",
                enunciado="Una señora compra 4 libretas ($29.90 c/u) y 1 caja de colores ($23.50). ¿Cuánto paga en total?",
                datos=("4 × $29.90 = $119.60", "+ $23.50 caja de colores"),
                respuesta="143.1",
                pista="Suma 119.60 + 23.50 cuidando el punto decimal → 143.10",
                usa_decimal=True,
            ),
            ProblemaOperacion(
                categoria="papeleria",
                titulo="El Cambio en la Papelería",
                enunciado="Si la señora paga $143.10 con un billete de $200, ¿cuánto cambio le deben dar?",
                datos=("Billete: $200.00", "Compra: $143.10"),
                respuesta="56.9",
                pista="Resta 200.00 - 143.10 → 56.90",
                usa_decimal=True,
            ),
            ProblemaOperacion(
                categoria="papeleria",
                titulo="Pedido de Dibujo",
                enunciado="Una niña pidió 3 lápices ($3.15 c/u) y 2 borradores ($0.85 c/u). ¿Cuánto debe cobrar?",
                datos=("3 lápices = $9.45", "2 borradores = $1.70"),
                respuesta="11.15",
                pista="Suma 9.45 + 1.70 = 11.15",
                usa_decimal=True,
            ),
            ProblemaOperacion(
                categoria="combinada",
                titulo="Jerarquía de Operaciones #1",
                enunciado="Resuelve respetando primero la multiplicación:   8 × 7 + 15 = ?",
                datos=("Primero: 8 × 7 = 56", "Luego: 56 + 15"),
                respuesta="71",
                pista="56 + 15 = 71",
                usa_decimal=False,
            ),
            ProblemaOperacion(
                categoria="combinada",
                titulo="Jerarquía de Operaciones #2",
                enunciado="Resuelve primero la multiplicación y luego resta:   9 × 6 - 20 = ?",
                datos=("Primero: 9 × 6 = 54", "Luego: 54 - 20"),
                respuesta="34",
                pista="54 - 20 = 34",
                usa_decimal=False,
            ),
            ProblemaOperacion(
                categoria="decimal",
                titulo="Multiplicación Decimal",
                enunciado="Multiplica contando las cifras decimales:   5.3 × 7.4 = ?",
                datos=("53 × 74 = 3922", "Hay 2 cifras decimales en total"),
                respuesta="39.22",
                pista="Recorre el punto 2 lugares a la izquierda → 39.22",
                usa_decimal=True,
            ),
            ProblemaOperacion(
                categoria="decimal",
                titulo="Multiplicación Decimal #2",
                enunciado="Multiplica cuidando el punto decimal:   4.9 × 8.1 = ?",
                datos=("49 × 81 = 3969", "1 decimal + 1 decimal = 2 decimales"),
                respuesta="39.69",
                pista="Coloca el punto dejando 2 cifras decimales → 39.69",
                usa_decimal=True,
            ),
        ]

    @staticmethod
    def graficas_barras() -> List[RetoGrafica]:
        return [
            RetoGrafica(
                titulo="Encuesta: Cuidar la Escuela",
                descripcion="Ajusta la altura de cada barra según los votos de la encuesta:",
                categorias=("Aulas", "Agua", "Basura", "Respeto"),
                valor_max=25,
                paso_eje=5,
                series=(
                    SerieGrafica("Votos", "turquesa", (15, 10, 5, 20)),
                ),
                pregunta_analisis="Según tu gráfica, ¿qué acción tuvo MÁS votos?",
                opciones_analisis=("Respetar instalaciones (20)", "Separar basura (5)", "Cuidar el agua (10)"),
                indice_correcto=0,
            ),
            RetoGrafica(
                titulo="Barras Dobles: Cuadernos y Lápices",
                descripcion="Construye la gráfica doble (Azul=Cuadernos, Rosa=Lápices):",
                categorias=("Lun", "Mar", "Mié", "Jue", "Vie"),
                valor_max=30,
                paso_eje=5,
                series=(
                    SerieGrafica("Cuadernos", "azul_cielo", (15, 10, 20, 18, 25)),
                    SerieGrafica("Lápices", "rosa", (20, 25, 15, 18, 22)),
                ),
                pregunta_analisis="¿Qué día se vendieron EXACTAMENTE los mismos cuadernos y lápices?",
                opciones_analisis=("Lunes", "Jueves (18 y 18)", "Viernes"),
                indice_correcto=1,
            ),
        ]

    @staticmethod
    def ciencias() -> List[PreguntaCiencia]:
        return [
            PreguntaCiencia(
                tema="Calor",
                icono="conduccion",
                enunciado="¿Cómo se llama la transferencia de calor cuando dos objetos están en CONTACTO DIRECTO?",
                opciones=("Conducción", "Convección", "Radiación"),
                correcta=0,
                dato_curioso="Como cuando una cuchara de metal se calienta al tocar una sopa caliente.",
            ),
            PreguntaCiencia(
                tema="Calor",
                icono="conveccion",
                enunciado="En líquidos y gases, el calor sube y baja formando corrientes. ¿Qué transferencia es?",
                opciones=("Conducción", "Convección", "Fusión"),
                correcta=1,
                dato_curioso="El agua caliente sube y la fría baja al hervir en una olla.",
            ),
            PreguntaCiencia(
                tema="Calor",
                icono="radiacion",
                enunciado="El calor del Sol llega a la Tierra SIN contacto directo. Eso se llama:",
                opciones=("Oxidación", "Conducción", "Radiación"),
                correcta=2,
                dato_curioso="¡La radiación viaja incluso a través del espacio vacío!",
            ),
            PreguntaCiencia(
                tema="Energía",
                icono="friccion",
                enunciado="Al frotar tus manos rápido se sienten tibias porque el movimiento se vuelve calor. Es la:",
                opciones=("Fricción", "Electricidad", "Descomposición"),
                correcta=0,
                dato_curioso="La fricción también puede generar chispas o electricidad estática.",
            ),
            PreguntaCiencia(
                tema="Cambios",
                icono="fusion",
                enunciado="Cuando un cubo de hielo se derrite (pasa de sólido a líquido), ocurre una FUSIÓN. ¿Qué tipo de cambio es?",
                opciones=("Cambio Físico", "Cambio Químico", "Combustión"),
                correcta=0,
                dato_curioso="Sigue siendo agua (H₂O): ¡si lo vuelves a congelar regresa a hielo!",
            ),
            PreguntaCiencia(
                tema="Cambios",
                icono="oxidacion",
                enunciado="Una manzana cortada se pone café al reaccionar con el oxígeno del aire (oxidación). Es un:",
                opciones=("Cambio Físico", "Cambio Químico", "Cambio de posición"),
                correcta=1,
                dato_curioso="En un cambio químico la sustancia se transforma en otra nueva.",
            ),
            PreguntaCiencia(
                tema="Numeración",
                icono="maya",
                enunciado="El sistema de numeración MAYA (con caracol, punto y raya) es un sistema posicional con base:",
                opciones=("Base 2 (binario)", "Base 10 (decimal)", "Base 20 (vigesimal)"),
                correcta=2,
                dato_curioso="Los mayas fueron de las primeras culturas en usar el símbolo del cero.",
            ),
            PreguntaCiencia(
                tema="Numeración",
                icono="binario",
                enunciado="Las computadoras y consolas como tu R36 Ultra usan el sistema binario con los dígitos 0 y 1. Su base es:",
                opciones=("Base 2", "Base 60 (Babilonia)", "Base 20"),
                correcta=0,
                dato_curioso="¡Cada pixel de tus dibujos se guarda usando millones de ceros y unos!",
            ),
        ]

    @staticmethod
    def mosaico_planeta() -> List[ZonaMosaico]:
        return [
            ZonaMosaico("ovni", "OVNI", "34,056 + 21,538 = ?", "azul_marino", "55,594", ("55,594", "54,594", "56,584")),
            ZonaMosaico("sol", "Sol", "2,134,905 + 3,107,886 = ?", "amarillo", "5,242,791", ("5,242,791", "5,142,791", "5,232,791")),
            ZonaMosaico("alien_izq", "Alien Morado", "43,064 + 75,817 = ?", "morado", "118,881", ("118,881", "117,881", "119,871")),
            ZonaMosaico("pies_izq", "Patitas", "126,305 + 403,125 = ?", "verde", "529,430", ("529,430", "528,430", "539,430")),
            ZonaMosaico("alien_cen", "Alien Central", "732,158,765 + 154,863,527 = ?", "azul_cielo", "887,022,292", ("887,022,292", "886,022,292", "887,122,292")),
            ZonaMosaico("botas_cen", "Botas", "687,176 + 702,590 = ?", "rosa", "1,389,766", ("1,389,766", "1,379,766", "1,388,766")),
            ZonaMosaico("robot_der", "Robot", "162,609 + 832,285 = ?", "naranja", "994,894", ("994,894", "993,894", "984,894")),
        ]

    @staticmethod
    def mosaico_frida() -> List[ZonaMosaico]:
        return [
            ZonaMosaico("collar", "Collar y Aretes", "¿Qué figura no tiene lados rectos y es redonda?", "amarillo", "Círculo", ("Círculo", "Rombo", "Trapecio")),
            ZonaMosaico("hojas", "Hojas de Selva", "¿Qué figura tiene exactamente 3 lados y 3 vértices?", "verde", "Triángulo", ("Cuadrado", "Triángulo", "Hexágono")),
            ZonaMosaico("rostro", "Rostro Central", "¿Qué figura tiene 4 lados iguales y 4 ángulos rectos?", "beige", "Cuadrado", ("Cuadrado", "Pentágono", "Triángulo")),
            ZonaMosaico("fondo", "Vitral de Fondo", "¿Qué figura tiene 4 ángulos rectos y lados opuestos iguales?", "azul_cielo", "Rectángulo", ("Círculo", "Rectángulo", "Pentágono")),
            ZonaMosaico("flores_rombo", "Flores del Cabello", "¿Qué figura parece un diamante con 4 lados iguales?", "rojo", "Rombo", ("Rombo", "Triángulo", "Círculo")),
            ZonaMosaico("corona", "Corona y Moño", "¿Qué cuadrilátero tiene solo 1 par de lados paralelos?", "morado", "Trapecio", ("Trapecio", "Círculo", "Triángulo")),
            ZonaMosaico("petalos", "Pétalos", "¿Qué polígono tiene exactamente 5 lados?", "rosa", "Pentágono", ("Hexágono", "Pentágono", "Cuadrado")),
        ]

    @staticmethod
    def mosaico_artista() -> List[ZonaMosaico]:
        return [
            ZonaMosaico("cielo", "Fondo", "2,745 × 63 = ?", "azul_cielo", "172,935", ("172,935", "162,935", "173,935")),
            ZonaMosaico("cabello", "Cabello", "6,084 × 21 = ?", "cafe", "127,764", ("127,764", "126,764", "128,764")),
            ZonaMosaico("cara", "Rostro", "3,572 × 61 = ?", "beige", "217,892", ("217,892", "216,892", "218,892")),
            ZonaMosaico("playera", "Playera", "2,549 × 18 = ?", "verde", "45,882", ("45,882", "44,882", "46,882")),
            ZonaMosaico("lapiz", "Lápiz Gigante", "4,563 × 24 = ?", "amarillo", "109,512", ("109,512", "108,512", "110,512")),
            ZonaMosaico("borrador", "Borrador", "7,021 × 38 = ?", "rosa", "266,798", ("266,798", "265,798", "267,798")),
            ZonaMosaico("mesa", "Escritorio", "5,194 × 70 = ?", "naranja", "363,580", ("363,580", "362,580", "364,580")),
        ]

    @staticmethod
    def patrones_pixel_7x7() -> List[PatronCuadricula]:
        return [
            PatronCuadricula(
                id="calaverita",
                titulo="Calaverita de Azúcar",
                subtitulo="Día de Muertos · Cuadrícula 7×7 (A–G / 1–7)",
                leyenda={"Y": "amarillo", "G": "gris", "P": "morado", "R": "rosa"},
                filas=(
                    "..YYY..",
                    ".Y.Y.Y.",
                    "YGGYGGY",
                    "YGGYGGY",
                    ".YYPYY.",
                    "..RRR..",
                    "..R.R..",
                ),
            ),
            PatronCuadricula(
                id="flor_cempasuchil",
                titulo="Flor de Cempasúchil",
                subtitulo="Día de Muertos · Copia el patrón con colores",
                leyenda={"R": "rosa", "Y": "amarillo", "V": "verde", "N": "naranja"},
                filas=(
                    "..RRR..",
                    ".RNNNR.",
                    "RNYNYNR",
                    "RNYYYNR",
                    "RNYNYNR",
                    ".V.V.V.",
                    "..VVV..",
                ),
            ),
            PatronCuadricula(
                id="vela_ofrenda",
                titulo="Vela de Ofrenda",
                subtitulo="Día de Muertos · Luz y color en cuadrícula",
                leyenda={"Y": "amarillo", "N": "naranja", "T": "turquesa", "C": "cafe"},
                filas=(
                    "...Y...",
                    "..NYN..",
                    "...Y...",
                    "..TTT..",
                    "..TYT..",
                    ".CCTCC.",
                    "CCCCCCC",
                ),
            ),
            PatronCuadricula(
                id="mariposa_itzel",
                titulo="Mariposa de Itzel",
                subtitulo="Inspirada en tu cartel 'Amo a mi familia'",
                leyenda={"R": "rosa", "M": "morado", "T": "turquesa", "Y": "amarillo"},
                filas=(
                    "RR...RR",
                    "RMR.RMR",
                    "RMYMYMR",
                    ".RTYTR.",
                    "RTM.MTR",
                    "RR...RR",
                    ".......",
                ),
            ),
            PatronCuadricula(
                id="portal_magico",
                titulo="Portal Estelar",
                subtitulo="¡El portal mágico de tu libreta!",
                leyenda={"M": "morado", "T": "turquesa", "Y": "amarillo", "R": "rosa"},
                filas=(
                    "..MMM..",
                    ".MTTTM.",
                    "MTYRTM.",
                    "MTYYTM.",
                    "MTRYTM.",
                    ".MTTTM.",
                    "..MMM..",
                ),
            ),
        ]

    @staticmethod
    def multiplicaciones_decimales() -> List[EjercicioMultiplicacionDecimal]:
        """25 ejercicios en 5 niveles progresivos enfocados en multiplicación con punto decimal."""
        return [
            # NIVEL 1: 1 decimal x 1 cifra entera (calentamiento)
            EjercicioMultiplicacionDecimal(1, "Nivel 1 · Primer Paso", "2.4", "3", "72", 1, "7.2", "24 × 3 = 72 · Recorre 1 lugar: 7.2"),
            EjercicioMultiplicacionDecimal(1, "Nivel 1 · Primer Paso", "3.5", "2", "70", 1, "7.0", "35 × 2 = 70 · Recorre 1 lugar: 7.0 (o 7)"),
            EjercicioMultiplicacionDecimal(1, "Nivel 1 · Primer Paso", "4.2", "4", "168", 1, "16.8", "42 × 4 = 168 · Recorre 1 lugar: 16.8"),
            EjercicioMultiplicacionDecimal(1, "Nivel 1 · Primer Paso", "6.3", "5", "315", 1, "31.5", "63 × 5 = 315 · Recorre 1 lugar: 31.5"),
            EjercicioMultiplicacionDecimal(1, "Nivel 1 · Primer Paso", "7.8", "4", "312", 1, "31.2", "78 × 4 = 312 · Recorre 1 lugar: 31.2"),
            # NIVEL 2: Centésimos x 1 cifra entera
            EjercicioMultiplicacionDecimal(2, "Nivel 2 · Centésimos", "1.25", "4", "500", 2, "5.00", "125 × 4 = 500 · Recorre 2 lugares: 5.00 (o 5)"),
            EjercicioMultiplicacionDecimal(2, "Nivel 2 · Centésimos", "2.34", "2", "468", 2, "4.68", "234 × 2 = 468 · Recorre 2 lugares: 4.68"),
            EjercicioMultiplicacionDecimal(2, "Nivel 2 · Centésimos", "3.15", "3", "945", 2, "9.45", "315 × 3 = 945 · Recorre 2 lugares: 9.45"),
            EjercicioMultiplicacionDecimal(2, "Nivel 2 · Centésimos", "4.08", "5", "2040", 2, "20.40", "408 × 5 = 2040 · Recorre 2 lugares: 20.40"),
            EjercicioMultiplicacionDecimal(2, "Nivel 2 · Centésimos", "6.45", "6", "3870", 2, "38.70", "645 × 6 = 3870 · Recorre 2 lugares: 38.70"),
            # NIVEL 3: Decimal x Decimal (del cuaderno Trabajo #17)
            EjercicioMultiplicacionDecimal(3, "Nivel 3 · Dos Puntos", "5.3", "7.4", "3922", 2, "39.22", "53 × 74 = 3922 · 1 + 1 = 2 decimales → 39.22"),
            EjercicioMultiplicacionDecimal(3, "Nivel 3 · Dos Puntos", "4.9", "8.1", "3969", 2, "39.69", "49 × 81 = 3969 · 1 + 1 = 2 decimales → 39.69"),
            EjercicioMultiplicacionDecimal(3, "Nivel 3 · Dos Puntos", "1.8", "8.3", "1494", 2, "14.94", "18 × 83 = 1494 · 1 + 1 = 2 decimales → 14.94"),
            EjercicioMultiplicacionDecimal(3, "Nivel 3 · Dos Puntos", "8.2", "5.3", "4346", 2, "43.46", "82 × 53 = 4346 · 1 + 1 = 2 decimales → 43.46"),
            EjercicioMultiplicacionDecimal(3, "Nivel 3 · Dos Puntos", "9.4", "1.3", "1222", 2, "12.22", "94 × 13 = 1222 · 1 + 1 = 2 decimales → 12.22"),
            # NIVEL 4: 3 cifras x 2 cifras con decimales (del cuaderno)
            EjercicioMultiplicacionDecimal(4, "Nivel 4 · Reto 3×2", "7.42", "4.6", "34132", 3, "34.132", "742 × 46 = 34132 · 2 + 1 = 3 decimales → 34.132"),
            EjercicioMultiplicacionDecimal(4, "Nivel 4 · Reto 3×2", "6.71", "3.6", "24156", 3, "24.156", "671 × 36 = 24156 · 2 + 1 = 3 decimales → 24.156"),
            EjercicioMultiplicacionDecimal(4, "Nivel 4 · Reto 3×2", "36.8", "6.3", "23184", 2, "231.84", "368 × 63 = 23184 · 1 + 1 = 2 decimales → 231.84"),
            EjercicioMultiplicacionDecimal(4, "Nivel 4 · Reto 3×2", "34.3", "8.2", "28126", 2, "281.26", "343 × 82 = 28126 · 1 + 1 = 2 decimales → 281.26"),
            EjercicioMultiplicacionDecimal(4, "Nivel 4 · Reto 3×2", "12.5", "3.4", "4250", 2, "42.50", "125 × 34 = 4250 · 1 + 1 = 2 decimales → 42.50"),
            # NIVEL 5: Experta 5° B (Centésimos x Centésimos)
            EjercicioMultiplicacionDecimal(5, "Nivel 5 · Experta 5°B", "15.26", "4.06", "619556", 4, "61.9556", "1526 × 406 = 619556 · 2 + 2 = 4 decimales → 61.9556"),
            EjercicioMultiplicacionDecimal(5, "Nivel 5 · Experta 5°B", "45.15", "5.25", "2370375", 4, "237.0375", "4515 × 525 = 2370375 · 2 + 2 = 4 decimales → 237.0375"),
            EjercicioMultiplicacionDecimal(5, "Nivel 5 · Experta 5°B", "12.35", "2.4", "29640", 3, "29.640", "1235 × 24 = 29640 · 2 + 1 = 3 decimales → 29.640"),
            EjercicioMultiplicacionDecimal(5, "Nivel 5 · Experta 5°B", "32.16", "1.25", "402000", 4, "40.2000", "3216 × 125 = 402000 · 2 + 2 = 4 decimales → 40.2"),
            EjercicioMultiplicacionDecimal(5, "Nivel 5 · Experta 5°B", "18.45", "3.12", "575640", 4, "57.5640", "1845 × 312 = 575640 · 2 + 2 = 4 decimales → 57.564"),
        ]
