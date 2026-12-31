# Guía de Programación Orientada a Objetos (POO) aplicada a Ciencia de Datos

Este proyecto está diseñado con dos objetivos: que **Itzel** disfrute su libreta mágica en la R36 Ultra y que tú (como estudiante de **Ciencia de Datos**) tengas un proyecto real, limpio y fácil de leer para dominar la **POO en Python**.

## Mapa de Clases del Proyecto vs. Ciencia de Datos

| Concepto POO | Dónde verlo en este proyecto | Equivalente en Ciencia de Datos |
| --- | --- | --- |
| **Separación Configuración vs. Código** | `config.py` (temas, paleta, geometría 720×720) | `config.yaml` / hiperparámetros de entrenamiento |
| **`@dataclass` (Esquemas de Datos)** | `game/models.py` (`EjercicioDecimal`, `RetoGrafica`, `PerfilEstudiante`) | Esquemas tipados en `Pydantic` o filas estructuradas de un dataset |
| **Repositorio / DataLoader** | `game/curriculum.py` (`RepositorioTemario`) | `torch.utils.data.Dataset` / funciones de carga de datos |
| **Clase Abstracta (`ABC`) y Herencia** | `game/pages/base.py` (`PaginaBase`) → 12 clases hijas | `BaseEstimator` + `TransformerMixin` en `scikit-learn`, `nn.Module` en `PyTorch` |
| **Polimorfismo** | `game/notebook.py` llama `self.pagina_actual.draw(screen)` sin `if/elif` por tipo | `Pipeline` en `scikit-learn` ejecutando `.transform()` en pasos distintos |
| **Composición ("tiene un")** | `LibretaApp` compone `InputManager`, `SintetizadorAudio`, `GestorProgreso`, `GestorTransiciones`; varias hojas componen `TecladoNumerico` | Un modelo compuesto que contiene `preprocessor`, `encoder` y `classifier` |
| **Patrón Strategy (Estrategia)** | `game/transitions.py` (`TransicionHoja` vs. `TransicionPortal`) | Cambiar `optimizer=Adam(...)` por `SGD(...)` o métricas de distancia en vivo |
| **Serialización (Persistencia)** | `game/storage.py` (`GestorProgreso` + `to_dict()` / `from_dict()`) | `model.state_dict()` / `joblib.dump()` / guardar checkpoints JSON |

## Cómo practicar modificando este proyecto

1. **Agrega un ejercicio nuevo (sin tocar la lógica):**
   Abre `game/curriculum.py` y agrega un nuevo `EjercicioDecimal(...)` o `PreguntaCiencia(...)`. Observa que no necesitas tocar ninguna línea de dibujo en `math_pages.py` ni `data_science_pages.py`.
2. **Crea una página nueva heredando de `PaginaBase`:**
   - Crea una subclase `class PaginaMiTema(PaginaBase):`
   - Implementa `handle_input(self, frame)` y `draw(self, surf, theme)`
   - Agrégala a la lista `self.paginas` en `game/notebook.py`
   - ¡Automáticamente aparecerá en el Índice, funcionará con el Portal Mágico, la Vuelta de Hoja y los sellos!
3. **Crea una tercera transición (Patrón Strategy):**
   En `game/transitions.py`, crea `class TransicionMariposas(TransicionBase)` implementando solo `draw()`. Regístrala en `GestorTransiciones._estrategias` y listo.
4. **Ejecuta las pruebas unitarias:**
   ```bash
   python3 -m unittest discover -s tests -v
   ```
   Probar tu código automáticamente es el mismo hábito que garantiza pipelines confiables en producción de Ciencia de Datos.
