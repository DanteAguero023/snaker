# 🐍 Snake Game

Un juego clásico de la serpiente construido con **Python** y **Pygame**, usando
Programación Orientada a Objetos y una arquitectura organizada por capas
(modelos, pantallas y utilidades).

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Pygame](https://img.shields.io/badge/Pygame--CE-2.5%2B-green)

## Características

- 🎮 Menú principal, pantalla de juego y pantalla de *Game Over*, cada una como su propia clase
- 🧩 Arquitectura modular: `models/`, `screens/`, `utils/` y `ai/`
- �️ Resolución horizontal (apaisada): tablero cuadrado de **12×12** celdas con
  marco blanco (grosor de una casilla) y panel lateral negro con el HUD
- 🏆 Puntuación y récord persistente (guardado en `highscore.json`)
- ⚡ Velocidad progresiva: la serpiente acelera a medida que suma puntos
- ⏸️ Pausa en cualquier momento
- 🤖 **Modo IA** (`SHIFT + T`): la serpiente se controla sola usando búsqueda A*
- 🎨 Interfaz con cuadrícula, HUD y efectos visuales simples (brillo de la comida, ojos de la serpiente)

## Requisitos

- Python 3.10 o superior
- [pygame-ce](https://pyga.me/) (o `pygame`, si tu versión de Python ya tiene wheels disponibles)

## Instalación

1. (Opcional pero recomendado) Crea un entorno virtual:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

2. Instala las dependencias:

   ```powershell
   pip install -r requirements.txt
   ```

## Ejecución

```powershell
python main.py
```

## Controles

| Tecla                 | Acción                              |
| ---------------------- | ------------------------------------ |
| Flechas / `W A S D`    | Mover la serpiente                   |
| `ENTER`                | Iniciar juego / Reintentar           |
| `P`                    | Pausar / Reanudar                    |
| `ESC`                  | Volver al menú (en juego) / Salir    |

## Estructura del proyecto

```
snake/
├── main.py                        # Punto de entrada del juego
├── requirements.txt                # Dependencias del proyecto
├── highscore.json                  # Se genera automáticamente para guardar el récord
├── README.md
└── src/
    ├── game.py                     # Clase Game: bucle principal y gestor de pantallas
    │
    ├── models/                     # Lógica pura del juego (sin dependencias de Pygame para dibujar)
    │   ├── direction.py             # Enum Direction (arriba/abajo/izquierda/derecha)
    │   ├── snake.py                 # Clase Snake: cuerpo, movimiento, colisiones
    │   └── food.py                  # Clase Food: posición y reaparición
    │
    ├── screens/                     # Pantallas del juego (eventos + renderizado)
    │   ├── base_screen.py            # Clase abstracta Screen
    │   ├── menu_screen.py            # Pantalla de menú principal
    │   ├── game_screen.py            # Pantalla de juego (incluye la pausa)
    │   └── game_over_screen.py       # Pantalla de fin de partida
    │
    ├── ai/                           # Agente autónomo que controla la serpiente
    │   ├── pathfinding.py             # Búsqueda A* con heurística Manhattan
    │   └── snake_agent.py             # SnakeAgent: decide la dirección de cada movimiento
    │
    └── utils/                       # Utilidades transversales
        ├── config.py                 # Constantes: tablero, ventana, dificultad, rutas
        ├── colors.py                  # Paleta de colores
        ├── fonts.py                   # Clase Fonts: carga centralizada de tipografías
        ├── score_manager.py           # Clase ScoreManager: persistencia del récord
        └── ui.py                      # Funciones de dibujo reutilizables (cuadrícula, overlays, texto)
```

## Arquitectura

El juego sigue un patrón de **gestor de pantallas** (*screen manager*):

- `Game` (en [src/game.py](src/game.py)) contiene el bucle principal, crea la ventana y guarda
  una instancia de cada pantalla en un diccionario.
- Cada pantalla hereda de `Screen` (clase abstracta en [src/screens/base_screen.py](src/screens/base_screen.py))
  e implementa `handle_event()` y `draw()`. Al manejar un evento, una pantalla puede
  devolver el nombre de otra pantalla (por ejemplo `"game"` o `"menu"`) para indicarle
  a `Game` que debe cambiar de pantalla.
- Los modelos (`Snake`, `Food`, `Direction`) solo contienen datos y lógica de
  cuadrícula; toda la lógica de dibujo con Pygame vive en las pantallas.

## 🤖 Modo IA (piloto automático)

Al presionar `SHIFT + T` durante una partida, la serpiente pasa a moverse sola,
sin ninguna indicación visual adicional en pantalla. Puedes volver a presionar
la combinación para retomar el control manual en cualquier momento.

Mientras el modo IA está activo, presionar `D` activa/desactiva un **modo debug**
que dibuja en tiempo real cómo razona el agente:

- **Azul**: encontró un camino seguro hacia la comida (resalta las celdas del
  camino A*, una línea conectando sus centros y un anillo en la comida).
- **Naranja**: comer ahora no es seguro, así que persigue su propia cola para
  mantener el máximo espacio de maniobra.
- **Morado**: ni siquiera puede alcanzar su cola; resalta el área libre
  (flood-fill) que evaluó para elegir el movimiento más seguro posible.

El modo debug se apaga automáticamente al desactivar el modo IA.

### Estrategia del agente

La estrategia de [src/ai/snake_agent.py](src/ai/snake_agent.py) sigue un enfoque de 3 niveles,
inspirado en el algoritmo de búsqueda en grafo de
[chuyangliu/snake](https://github.com/chuyangliu/snake) (proyecto con ~1.8k
estrellas que documenta una tasa de éxito del 94% llenando el tablero por
completo), mejorando así el enfoque más simple de
[nlxntz/snake_ia](https://github.com/nlxntz/snake_ia) usado en la primera versión:

1. **Camino más corto y seguro hacia la comida**: se calcula el camino más
   corto con A* (heurística Manhattan) y, antes de comprometerse a seguirlo,
   se **simula** comer la comida y se comprueba que la serpiente aún podrá
   alcanzar su propia cola después. Si comer ahora la dejaría encerrada sin
   salida, se descarta ese camino aunque sea el más corto. Esta verificación
   por simulación es la mejora clave: sin ella, un agente "greedy" que
   siempre va directo a la comida termina atrapándose a sí mismo con
   frecuencia.
2. **Perseguir la propia cola**: si comer ahora no es seguro, moverse hacia
   la cola es la estrategia estándar de supervivencia, ya que mantiene el
   máximo espacio de maniobra disponible (la cola siempre se libera, por lo
   que perseguirla nunca encierra más a la serpiente de lo que ya está).
3. **Maximizar espacio libre**: si ni siquiera puede alcanzar su cola, elige
   entre los movimientos válidos el que deja más celdas libres alcanzables
   (flood-fill), desempatando a favor de alejarse de la comida (para
   "reservarla" hasta que exista un camino seguro).
4. Si ningún movimiento es válido, la muerte es inevitable.

**Validación empírica** (simulación headless, tablero 16×16, 40 episodios,
máx. 2500 pasos cada uno, mismas semillas aleatorias para ambos agentes):

| Métrica                       | Agente anterior | Agente nuevo |
| ------------------------------ | ---------------: | ------------: |
| Puntuación promedio            |             59.0 |     **75.1** (+27%) |
| Puntuación mínima               |                2 |         **16** |
| Puntuación máxima               |               92 |        **125** |
| Episodios sin ningún movimiento válido | 35 / 40   |       **0 / 40** |

El problema principal del agente anterior era quedar completamente atrapado
(sin ningún movimiento válido) por perseguir la comida sin evaluar las
consecuencias; el chequeo de seguridad y la persecución de cola lo eliminan
casi por completo. En partidas muy largas (miles de pasos) el agente puede
seguir muriendo eventualmente por colisión, ya que esta estrategia es una
heurística —no una garantía absoluta como un ciclo Hamiltoniano completo—,
pero el rendimiento mejora sustancialmente frente al enfoque anterior.

## Personalización rápida

- Tamaño del tablero y ventana: `CELL_SIZE`, `GRID_WIDTH`, `GRID_HEIGHT` en [src/utils/config.py](src/utils/config.py)
- Grosor del marco y ancho del panel lateral: `BORDER_SIZE`, `SIDE_PANEL_WIDTH` en el mismo archivo
- Dificultad y curva de velocidad: `INITIAL_SPEED_MS`, `MIN_SPEED_MS`, `SPEED_STEP`
- Paleta de colores: [src/utils/colors.py](src/utils/colors.py)

¡Diviértete! 🎉

