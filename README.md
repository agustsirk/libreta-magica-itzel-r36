# La Libreta Mágica de Itzel — R36 Ultra (720×720, POO + Pygame)

Videojuego educativo y creativo diseñado especialmente para **Guadalupe Itzel Aragón Castillo** (5° B · *Niños Héroes de Chapultepec*), construido con **Programación Orientada a Objetos (POO)** en Python 3 + Pygame para la pantalla cuadrada **720×720 IPS** de la consola **R36 Ultra (ArkOS)**.

## ¿Qué incluye la libreta? (16 hojas interactivas)

- **Portada personalizada:** Pasta turquesa con espiral rosa, arcoíris, mariposas animadas, avatar de Itzel con sus lentes magenta y acceso directo al índice o al estudio de dibujo.
- **2 modos de cambio de hoja seleccionables con `L2`:**
  - **Portal Mágico ✨:** vórtice giratorio de anillos y estrellas que teletransporta a la siguiente página.
  - **Vuelta de Hoja 📄:** doblez suave simulando el paso real de una hoja de cuaderno.
- **Arte y Dibujo (lo que más le gusta a Itzel):**
  - **Estudio de Dibujo Libre:** 12 colores, 3 grosores, borrador, bote de relleno, sellos (estrella, corazón, mariposa), deshacer y guardado automático.
  - **Copia en Cuadrícula 7×7 (A–G / 1–7):** Calaverita de azúcar, Flor de Cempasúchil, Vela de Ofrenda, Mariposa de Itzel y Portal Estelar.
  - **3 Hojas de Resuelve y Colorea:** *Planeta Extraño* (OVNI, Sol y Aliens), *Vitral Geométrico estilo Frida* (figuras geométricas) y *Artista con Lápiz Gigante*.
- **Saberes y Pensamiento Científico (5° B):**
  - Cantidades con punto decimal (`C·D·U . d·c·m` + playeritas estampadas)
  - Fracciones (`<`, `=`, `>` con multiplicación cruzada) y fracciones decimales (`/10, /100, /1000`)
  - Saltos en la Recta Numérica (negativos, cero, positivos y escalas)
  - Cuadrados Mágicos 3×3 con sumas en vivo
  - Laberinto Matemático y Cadenas Numéricas (enteros y decimales)
  - La Papelería de Itzel (precios decimales, total y cambio), jerarquía de operaciones y multiplicación decimal
  - **Gráficas de Barras y Barras Dobles** (*Encuesta escolar* y *Cuadernos vs. Lápices*)
  - **Laboratorio de Ciencias y Numeración** (Calor: conducción/convección/radiación, Energía, Cambios Físicos/Químicos, Sistema Maya y Binario)
  - **Tablas de Multiplicar (1–10)** + Modo Repaso Relámpago
- **Sello animado "¡BUEN TRABAJO, ITZEL!"** con estrellas y persistencia automática en `save_itzel.json`.

## Controles en R36 Ultra

| Botón | Acción |
| --- | --- |
| **D-Pad / Stick Izq.** | Mover cursor, pincel o seleccionar opciones |
| **A** | Confirmar / Pintar / Escribir número |
| **B** | Borrar / Deshacer trazo / Volver |
| **X** | Cambiar color (en arte/gráficas) o ver Pista (en mate) |
| **Y** | Cambiar herramienta/sello o pasar al siguiente reto/dibujo |
| **L1 / R1** | Hoja anterior / Hoja siguiente |
| **L2** | Alternar transición **Portal Mágico ✨** ↔ **Vuelta de Hoja 📄** |
| **R2** | Cambiar tema visual de la libreta (4 temas) |
| **SELECT** | Cambiar grosor de pincel (en Estudio de Dibujo) |
| **START** | Abrir Menú de la Libreta (Índice, Dibujo, Sonido, Guardar y Salir) |
| **SELECT + START** | Salida rápida segura a EmulationStation |

## Instalación en R36 Ultra (1 comando vía SSH / Termux)

Conecta tu R36 Ultra al Wi-Fi y ejecuta por SSH (desde Termux en Android o tu PC):

```bash
curl -fsSL https://raw.githubusercontent.com/agustsirk/libreta-magica-itzel-r36/main/instalar_r36ultra.sh | bash
```

Luego reinicia EmulationStation (o entra directo a **Ports → Libreta_de_Itzel**).

## Guía de POO aplicada a Ciencia de Datos

Consulta [GUIA_POO_CIENCIA_DE_DATOS.md](GUIA_POO_CIENCIA_DE_DATOS.md) para explorar paso a paso cómo cada clase del juego (`PaginaBase`, `@dataclass`, Patrón Strategy, Composición y Serialización JSON) corresponde directamente a los patrones usados en `scikit-learn`, `PyTorch` y pipelines de Ciencia de Datos.
