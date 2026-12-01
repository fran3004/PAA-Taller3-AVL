# PAA — Programa de Aprendizaje de Árboles AVL (Taller 3)

**Universidad Popular del Cesar** · Facultad de Ingenierías y Tecnológicas · Ingeniería de Sistemas  
**Asignatura:** Estructura de Datos — **Taller 3** (Grupo 5 · 2026-2)  
**Docente:** Ing. Adith Pérez (`adithperez@unicesar.edu.co`)  
**Integrantes:**
- **Santiago Moreno** (`santiagomoreno@unicesar.edu.co`) — Iniciales: **SM**
- **Franier Fernandez** (`franierfernandez@unicesar.edu.co`) — Iniciales: **FF**

---

## Descripción

El **Programa de Aprendizaje de Árboles (PAA)** es una herramienta didáctica desarrollada en **Python (GUI con Tkinter)** y **C++17 (consola Windows con `GotoXY()`)** para enseñar visualmente cómo funciona un **árbol binario balanceado AVL**.

Al insertar o eliminar claves, el programa muestra el recorrido de búsqueda, el cálculo del **factor de balance** (`fb = h(izq) - h(der)`) en cada nodo y la ejecución de las cuatro rotaciones de balanceo (**LL, RR, LR y RL**), manteniendo visibles en todo momento los recorridos **preorden, inorden y postorden**.

---

## Estructura del repositorio

```text
PAA-Taller3-AVL/
├── SM-FF.py                         # Programa en Python (interfaz gráfica interactiva + autopruebas)
├── SM-FF.cpp                        # Programa en C++17 (consola Windows con GotoXY + autopruebas)
├── datos_avl.txt                    # Archivo de persistencia de ejemplo (clave,activo)
├── identificacion.txt               # Identificación oficial de los integrantes del grupo
├── SM-FF_Especificacion.docx        # Documento técnico IEEE 830 (requisitos, diseño, UML y capturas)
├── README.md                        # Documentación de ejecución y cumplimiento
└── docs/
    ├── enunciado/
    │   └── Taller 3 EdD (2026-11-17).pdf
    ├── uml/                         # Diagramas UML (Casos de Uso, Secuencia, Estados y Clases)
    └── capturas/                    # Capturas de ejecución verificadas
```

---

## Requisitos previos

| Programa | Requisitos |
|---|---|
| **Python (`SM-FF.py`)** | Python **3.10 o superior** (solo usa la librería estándar `tkinter`; **no requiere instalar paquetes externos**). |
| **C++ (`SM-FF.cpp`)** | Sistema operativo **Windows** (usa `windows.h` / `SetConsoleCursorPosition` para `GotoXY()`) y un compilador C++17 (`g++` de MinGW/MSYS2 o MSVC `cl`). |

---

## Guía de ejecución

Clone el repositorio y ubíquese en la carpeta raíz del proyecto:

```bash
git clone https://github.com/fran3004/PAA-Taller3-AVL.git
cd PAA-Taller3-AVL
```

### 1. Programa en Python (`SM-FF.py`)

**Abrir la interfaz gráfica:**
```bash
python SM-FF.py
```
Al iniciar, el programa pregunta si desea cargar un archivo existente (por ejemplo `datos_avl.txt`) o iniciar con el árbol vacío.

**Ejecutar las pruebas automáticas (incluye 5.000 operaciones aleatorias):**
```bash
python SM-FF.py --probar
```

Salida esperada:
```text
OK  4 casos de rotacion (LL, RR, LR, RL)
OK  3 casos de borrado (hoja, un hijo, dos hijos)
OK  duplicados, desactivar, activar, buscar, modificar, recorridos
OK  guardar y cargar (misma forma, estados y errores de archivo)
OK  5000 operaciones aleatorias; el arbol siempre fue AVL valido
TODAS LAS PRUEBAS PASARON
```

---

### 2. Programa en C++17 (`SM-FF.cpp`)

**Compilar con `g++` (MinGW / MSYS2 en Windows):**
```bash
g++ -std=c++17 -O2 -static SM-FF.cpp -o SM-FF.exe
```

*(Alternativa con MSVC Developer Command Prompt: `cl /std:c++17 /EHsc /utf-8 SM-FF.cpp /Fe:SM-FF.exe`)*

**Ejecutar la aplicación interactiva de consola (con `GotoXY()`):**
```bash
.\SM-FF.exe
```
Al iniciar, el programa pregunta `Desea cargar datos_avl.txt al iniciar? (s/n):` para elegir entre cargar los datos persistidos o comenzar vacío.

**Ejecutar las pruebas automáticas en C++ (12 casos):**
```bash
.\SM-FF.exe --probar
```

Salida esperada:
```text
OK  rotacion LL
OK  rotacion RR
OK  rotacion LR
OK  rotacion RL
OK  eliminar hoja
OK  eliminar nodo con un hijo
OK  buscar muestra el camino
OK  desactivar
OK  activar
OK  modificar conserva el estado
OK  eliminar nodo con dos hijos
OK  guardar y cargar clave,activo
RESULTADO: TODAS LAS PRUEBAS PASARON
```

---

## Variables de entrada y salida

- **Entradas:** decisión inicial de carga (`s/n`), operación seleccionada (botón en Python / opción `0–9` en C++), clave entera (o lista separada por comas en Python), nueva clave para modificación y ruta del archivo de persistencia (`datos_avl.txt`).
- **Salidas:** representación visual del árbol AVL con el factor de balance (`fb`) y estado (`activo`/`desactivado`) de cada nodo, nombre de la rotación aplicada (`LL`, `RR`, `LR`, `RL`), camino recorrido en búsquedas, recorridos **preorden, inorden y postorden** siempre visibles y archivo de persistencia `datos_avl.txt`.

### Formato de persistencia (`datos_avl.txt`)
Cada línea almacena `clave,activo` en recorrido preorden (`1` = activo, `0` = desactivado), permitiendo reconstruir exactamente la estructura y el estado de cada nodo:

```text
# clave,activo (1 = activo, 0 = desactivado)
40,1
20,1
10,1
5,1
30,1
35,0
60,1
50,1
70,1
```

---

## Cumplimiento con el enunciado (Taller 3)

| Requisito del PDF | Implementación | Estado |
|---|---|---|
| Enseñar visualmente ordenamiento y balanceo AVL | Animación paso a paso + `fb` en Python; dibujo con `GotoXY()` en C++ | Cumplido |
| Creación, inclusión, eliminación, desactivación, consulta, modificación y persistencia | Botones GUI en Python y menú `1–9` en C++ | Cumplido |
| Recorridos preorden, inorden y postorden siempre visibles | Panel inferior permanente en Python y sección fija en C++ | Cumplido |
| Dos programas: C/C++ y Python con iniciales | `SM-FF.cpp` y `SM-FF.py` | Cumplido |
| Uso de `GotoXY()` en C/C++ | Implementado en `SM-FF.cpp` mediante `SetConsoleCursorPosition` | Cumplido |
| Identificación de variables de entrada y salida | Cabecera de ambos programas y sección 3.4.3 de `SM-FF_Especificacion.docx` | Cumplido |
| Documento Word de especificación técnica (IEEE 830) con UML | `SM-FF_Especificacion.docx` (Casos de Uso, Secuencia, Estados y Clases) | Cumplido |
| Archivo de identificación de estudiantes | `identificacion.txt` | Cumplido |
| Archivo de persistencia + opción iniciar con o sin datos | `datos_avl.txt` y diálogo/pregunta al inicio en ambos programas | Cumplido |

---

## Vista previa

| Rotación LL (Python GUI) | Rotación LR (Python GUI) |
|---|---|
| ![Rotación LL](docs/capturas/02_rotacion_ll.png) | ![Rotación LR](docs/capturas/03_rotacion_lr.png) |

| Eliminación con dos hijos | Diagrama de Casos de Uso (UML) |
|---|---|
| ![Eliminación dos hijos](docs/capturas/04_eliminacion_dos_hijos.png) | ![Casos de Uso](docs/uml/casos_de_uso.png) |
