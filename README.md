# La Libreta Mágica de Itzel — R36 Ultra (720×720, POO + Pygame)

Videojuego educativo y creativo diseñado especialmente para **Guadalupe Itzel Aragón Castillo** (5° B · *Niños Héroes de Chapultepec*), construido con **Programación Orientada a Objetos (POO)** en Python 3 + Pygame para la pantalla cuadrada **720×720 IPS** de la consola **R36 Ultra (ArkOS)**.

## ¿Qué incluye la libreta? (17 hojas interactivas)

- **Portada personalizada en sus colores favoritos (Negro y Azul):** Pasta oscura con espiral azul brillante, arcoíris, mariposas animadas, avatar de Itzel con sus lentes magenta y accesos directos (más 4 temas extra con `R2`).
- **Multiplicación con Decimales — Entrenador Progresivo (5 Niveles · 25 Retos):**
  - Sube poco a poco desde *Nivel 1 (2.4 × 3)* y *Nivel 2 (3.15 × 3)* hasta *Nivel 3 (5.3 × 7.4)*, *Nivel 4 (7.42 × 4.6)* y *Nivel 5 Experta 5° B (15.26 × 4.06)*.
  - Muestra la multiplicación vertical escolar con resaltado azul de las cifras decimales y **pistas graduales paso a paso (`X`)**.
- **2 modos de cambio de hoja seleccionables con `L2`:**
  - **Portal Mágico:** vórtice giratorio de anillos y estrellas que teletransporta a la siguiente página.
  - **Vuelta de Hoja:** doblez suave simulando el paso real de una hoja de cuaderno.
- **Estudio de Dibujo de Itzel (Cuadros Pequeños 72×52 + Objetos + Galería + Imprimir):**
  - **Cuadros pequeños (72×52)** con paleta de 12 colores encabezada por **Negro y Azul**, pincel de 3 grosores, bote de relleno, borrador, sellos y deshacer.
  - **Elegir Objetos para dibujar/colorear:** *Casita, Carro, Flor, Mariposa, Perrito, Cohete, Portal Mágico* y *Lienzo en Blanco*.
  - **Galería de Mis Dibujos:** menú con miniaturas de todas las obras que Itzel ya hizo para reabrirlas o imprimirlas.
  - **Botón IMPRIMIR:** genera una lámina PNG de alta resolución (`1200×1320`) con su nombre en `para_imprimir/`, imprime por CUPS si hay impresora local y abre una página Wi-Fi (`http://<IP-R36>:8085`) para imprimir en 1 toque desde el celular.
- **Copia en Cuadrícula 7×7 y 3 Hojas de Resuelve y Colorea:** Calaverita, Flor de Cempasúchil, Vela, Planeta Extraño, Vitral Geométrico (Frida) y Artista con Lápiz Gigante.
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
