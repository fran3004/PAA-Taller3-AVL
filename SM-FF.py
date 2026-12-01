"""
Taller 3 - Arbol AVL (Grupo 5: Santiago Moreno y Franier Fernandez)

Variables de entrada:
- operacion (boton), claves enteras, clave nueva para modificar,
  ruta del archivo y decision de cargar datos al iniciar.

Variables de salida:
- arbol dibujado con el factor de balance, rotacion aplicada,
  camino de busqueda, recorridos pre/in/postorden y datos_avl.txt.
"""


class Nodo:
    def __init__(self, clave):
        self.clave = clave
        self.altura = 1
        self.activo = True
        self.izq = None
        self.der = None


class ArbolAVL:
    def __init__(self):
        self.raiz = None
        self.eventos = []
        self.observador = None

    @staticmethod
    def _altura(n):
        return n.altura if n else 0

    @classmethod
    def _balance(cls, n):
        return cls._altura(n.izq) - cls._altura(n.der) if n else 0

    @classmethod
    def _actualizar(cls, n):
        n.altura = 1 + max(cls._altura(n.izq), cls._altura(n.der))

    def _evento(self, tipo, **datos):
        datos["tipo"] = tipo
        self.eventos.append(datos)
        if self.observador:
            self.observador(datos, self.raiz)

    def _rotar_derecha(self, y):
        x = y.izq
        y.izq = x.der
        x.der = y
        self._actualizar(y)
        self._actualizar(x)
        return x

    def _rotar_izquierda(self, x):
        y = x.der
        x.der = y.izq
        y.izq = x
        self._actualizar(x)
        self._actualizar(y)
        return y

    def _balancear(self, n):
        self._actualizar(n)
        fb = self._balance(n)
        self._evento("balance", nodo=n.clave, fb=fb)

        if fb > 1:
            if self._balance(n.izq) >= 0:
                self._evento("rotacion", caso="LL", nodo=n.clave, fb=fb)
                return self._rotar_derecha(n)
            self._evento("rotacion", caso="LR", nodo=n.clave, fb=fb)
            n.izq = self._rotar_izquierda(n.izq)
            return self._rotar_derecha(n)

        if fb < -1:
            if self._balance(n.der) <= 0:
                self._evento("rotacion", caso="RR", nodo=n.clave, fb=fb)
                return self._rotar_izquierda(n)
            self._evento("rotacion", caso="RL", nodo=n.clave, fb=fb)
            n.der = self._rotar_derecha(n.der)
            return self._rotar_izquierda(n)

        return n

    def crear(self):
        self.raiz = None
        self.eventos = []

    def esta_vacio(self):
        return self.raiz is None

    def insertar(self, clave):
        self.eventos = []
        self._existe = False
        self.raiz = self._insertar(self.raiz, clave)
        if self._existe:
            return False
        self._evento("insertado", clave=clave)
        return True

    def _insertar(self, n, clave):
        if n is None:
            self._evento("nuevo", clave=clave)
            return Nodo(clave)
        self._evento("camino", nodo=n.clave, buscado=clave)
        if clave < n.clave:
            n.izq = self._insertar(n.izq, clave)
        elif clave > n.clave:
            n.der = self._insertar(n.der, clave)
        else:
            self._existe = True
            self._evento("duplicado", clave=clave, activo=n.activo)
            return n
        if self._existe:
            return n
        return self._balancear(n)

    def eliminar(self, clave):
        self.eventos = []
        self._borrado = False
        self.raiz = self._eliminar(self.raiz, clave)
        if self._borrado:
            self._evento("eliminado", clave=clave)
        return self._borrado

    def _eliminar(self, n, clave):
        if n is None:
            self._evento("no_existe", clave=clave)
            return None
        self._evento("camino", nodo=n.clave, buscado=clave)
        if clave < n.clave:
            n.izq = self._eliminar(n.izq, clave)
        elif clave > n.clave:
            n.der = self._eliminar(n.der, clave)
        else:
            self._borrado = True
            if n.izq is None or n.der is None:
                hijo = n.izq if n.izq else n.der
                self._evento("caso_borrado",
                             caso="hoja" if hijo is None else "un hijo",
                             nodo=clave)
                return hijo
            suc = n.der
            while suc.izq:
                suc = suc.izq
            self._evento("caso_borrado", caso="dos hijos", nodo=clave,
                         sucesor=suc.clave)
            n.clave, n.activo = suc.clave, suc.activo
            n.der = self._quitar_minimo(n.der)
        if not self._borrado:
            return n
        return self._balancear(n)

    def _quitar_minimo(self, n):
        if n.izq is None:
            return n.der
        n.izq = self._quitar_minimo(n.izq)
        return self._balancear(n)

    def buscar(self, clave):
        self.eventos = []
        camino = []
        n = self.raiz
        while n is not None:
            camino.append(n.clave)
            self._evento("camino", nodo=n.clave, buscado=clave)
            if clave == n.clave:
                estado = "activo" if n.activo else "desactivado"
                self._evento("encontrado", clave=clave, estado=estado)
                return estado, camino
            n = n.izq if clave < n.clave else n.der
        self._evento("no_existe", clave=clave)
        return "no existe", camino

    def _nodo(self, clave):
        n = self.raiz
        while n is not None and n.clave != clave:
            n = n.izq if clave < n.clave else n.der
        return n

    def estado(self, clave):
        n = self._nodo(clave)
        if n is None:
            return "no existe"
        return "activo" if n.activo else "desactivado"

    def desactivar(self, clave):
        self.eventos = []
        n = self._nodo(clave)
        if n is None or not n.activo:
            return False
        n.activo = False
        self._evento("desactivado", clave=clave)
        return True

    def activar(self, clave):
        self.eventos = []
        n = self._nodo(clave)
        if n is None or n.activo:
            return False
        n.activo = True
        self._evento("activado", clave=clave)
        return True

    def modificar(self, clave_vieja, clave_nueva):
        if self._nodo(clave_vieja) is None:
            return False, "la clave a modificar no existe"
        if clave_vieja == clave_nueva:
            return False, "la clave nueva es igual a la actual"
        if self._nodo(clave_nueva) is not None:
            return False, "la clave nueva ya existe"
        activo = self._nodo(clave_vieja).activo
        self.eliminar(clave_vieja)
        pasos = self.eventos
        self.insertar(clave_nueva)
        if not activo:
            self.desactivar(clave_nueva)
        self.eventos = pasos + self.eventos
        return True, "ok"

    def preorden(self):
        salida = []

        def rec(n):
            if n:
                salida.append((n.clave, n.activo))
                rec(n.izq)
                rec(n.der)
        rec(self.raiz)
        return salida

    def inorden(self):
        salida = []

        def rec(n):
            if n:
                rec(n.izq)
                salida.append((n.clave, n.activo))
                rec(n.der)
        rec(self.raiz)
        return salida

    def postorden(self):
        salida = []

        def rec(n):
            if n:
                rec(n.izq)
                rec(n.der)
                salida.append((n.clave, n.activo))
        rec(self.raiz)
        return salida

    def guardar(self, ruta):
        nodos = self.preorden()
        with open(ruta, "w", encoding="utf-8") as f:
            f.write("# clave,activo (1 = activo, 0 = desactivado)\n")
            for clave, activo in nodos:
                f.write("%d,%d\n" % (clave, 1 if activo else 0))
        return len(nodos)

    def cargar(self, ruta):
        datos = []
        with open(ruta, "r", encoding="utf-8") as f:
            for num, linea in enumerate(f, start=1):
                linea = linea.strip()
                if not linea or linea.startswith("#"):
                    continue
                partes = linea.split(",")
                try:
                    if len(partes) != 2 or partes[1].strip() not in ("0", "1"):
                        raise ValueError
                    datos.append((int(partes[0]), partes[1].strip() == "1"))
                except ValueError:
                    raise ValueError(
                        "linea %d invalida: '%s' (se espera clave,activo "
                        "con activo 0 o 1)" % (num, linea))
        claves = [c for c, _ in datos]
        if len(set(claves)) != len(claves):
            raise ValueError("el archivo tiene claves repetidas")

        nuevo = ArbolAVL()
        for clave, activo in datos:
            nodo = Nodo(clave)
            nodo.activo = activo
            if nuevo.raiz is None:
                nuevo.raiz = nodo
                continue
            actual = nuevo.raiz
            while True:
                if clave < actual.clave:
                    if actual.izq is None:
                        actual.izq = nodo
                        break
                    actual = actual.izq
                else:
                    if actual.der is None:
                        actual.der = nodo
                        break
                    actual = actual.der

        def recalcular(n):
            if n:
                recalcular(n.izq)
                recalcular(n.der)
                ArbolAVL._actualizar(n)
        recalcular(nuevo.raiz)

        try:
            nuevo.es_avl_valido()
        except AssertionError:
            nuevo = ArbolAVL()
            for clave, activo in datos:
                nuevo.insertar(clave)
                if not activo:
                    nuevo.desactivar(clave)

        self.raiz = nuevo.raiz
        self.eventos = []
        return len(datos)

    def es_avl_valido(self):
        def rec(n, minimo, maximo):
            if n is None:
                return 0
            if (minimo is not None and n.clave <= minimo) or \
               (maximo is not None and n.clave >= maximo):
                raise AssertionError("orden roto en %d" % n.clave)
            hi = rec(n.izq, minimo, n.clave)
            hd = rec(n.der, n.clave, maximo)
            if abs(hi - hd) > 1:
                raise AssertionError("desbalance en %d" % n.clave)
            h = 1 + max(hi, hd)
            if n.altura != h:
                raise AssertionError("altura mal guardada en %d" % n.clave)
            return h
        rec(self.raiz, None, None)
        return True

    def cantidad(self):
        return len(self.preorden())


def _casos_rotacion():
    casos = {
        "LL": [30, 20, 10],
        "RR": [10, 20, 30],
        "LR": [30, 10, 20],
        "RL": [10, 30, 20],
    }
    for esperado, claves in casos.items():
        a = ArbolAVL()
        for c in claves:
            a.insertar(c)
        usados = [e["caso"] for e in a.eventos if e["tipo"] == "rotacion"]
        assert usados == [esperado], (esperado, usados)
        assert a.preorden() == [(20, True), (10, True), (30, True)]
        a.es_avl_valido()
    print("OK  4 casos de rotacion (LL, RR, LR, RL)")


def _casos_borrado():
    a = ArbolAVL()
    for c in [50, 30, 70, 20, 40, 60, 80, 10]:
        a.insertar(c)
    assert a.eliminar(10)
    assert [e for e in a.eventos if e["tipo"] == "caso_borrado"][0]["caso"] \
        == "hoja"
    a.es_avl_valido()
    a.insertar(10)
    a.eliminar(20)
    assert [e for e in a.eventos if e["tipo"] == "caso_borrado"][0]["caso"] \
        == "un hijo"
    a.es_avl_valido()
    a.eliminar(50)
    assert [e for e in a.eventos if e["tipo"] == "caso_borrado"][0]["caso"] \
        == "dos hijos"
    a.es_avl_valido()
    assert a.eliminar(999) is False
    print("OK  3 casos de borrado (hoja, un hijo, dos hijos)")


def _casos_estado():
    a = ArbolAVL()
    for c in [40, 20, 60]:
        a.insertar(c)
    assert a.insertar(20) is False
    assert a.desactivar(20) is True
    assert a.buscar(20)[0] == "desactivado"
    assert a.buscar(99)[0] == "no existe"
    assert a.activar(20) is True and a.buscar(20)[0] == "activo"
    a.desactivar(60)
    assert a.modificar(60, 65) == (True, "ok")
    assert a.buscar(65)[0] == "desactivado"
    assert a.modificar(99, 1)[0] is False
    assert a.modificar(20, 40)[0] is False
    assert a.inorden() == [(20, True), (40, True), (65, False)]
    assert a.preorden() == [(40, True), (20, True), (65, False)]
    assert a.postorden() == [(20, True), (65, False), (40, True)]
    print("OK  duplicados, desactivar, activar, buscar, modificar, recorridos")


def _persistencia():
    import os
    import tempfile
    import random
    a = ArbolAVL()
    for c in random.sample(range(1, 200), 60):
        a.insertar(c)
    for c in random.sample([x for x, _ in a.inorden()], 10):
        a.desactivar(c)
    ruta = os.path.join(tempfile.gettempdir(), "avl_prueba.txt")
    assert a.guardar(ruta) == 60
    b = ArbolAVL()
    assert b.cargar(ruta) == 60
    assert b.preorden() == a.preorden()
    b.es_avl_valido()
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("10,1\nabc,1\n")
    try:
        b.cargar(ruta)
        raise SystemExit("deberia fallar con linea invalida")
    except ValueError as e:
        assert "linea 2" in str(e)
    assert b.cantidad() == 60
    os.remove(ruta)
    print("OK  guardar y cargar (misma forma, estados y errores de archivo)")


def _aleatoria():
    import random
    random.seed(7)
    a = ArbolAVL()
    guardadas = set()
    for _ in range(5000):
        c = random.randint(1, 400)
        if random.random() < 0.55:
            assert a.insertar(c) == (c not in guardadas)
            guardadas.add(c)
        else:
            assert a.eliminar(c) == (c in guardadas)
            guardadas.discard(c)
        a.es_avl_valido()
    assert [x for x, _ in a.inorden()] == sorted(guardadas)
    print("OK  5000 operaciones aleatorias; el arbol siempre fue AVL valido")


def probar():
    _casos_rotacion()
    _casos_borrado()
    _casos_estado()
    _persistencia()
    _aleatoria()
    print("TODAS LAS PRUEBAS PASARON")


import os
import re

try:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
except ImportError:
    tk = None
    ttk = None

CARPETA = os.path.dirname(os.path.abspath(__file__))
VERDE = "#0b5d34"
FUENTE = "Segoe UI"

TEMAS = {
    "claro": {
        "bg": "#f3f6f4",
        "card": "#ffffff",
        "border": "#d5e0da",
        "header": "#0b5d34",
        "header_hi": "#147a46",
        "header_sub": "#cfe9dc",
        "kpi_bg": "#084727",
        "kpi_fg": "#e9f7ef",
        "text": "#18241e",
        "muted": "#5a6e63",
        "canvas": "#ffffff",
        "grid": "#eef3f0",
        "grid_txt": "#9cb0a5",
        "edge": "#7b9085",
        "shadow": "#dfe7e2",
        "entry_bg": "#f9fbfa",
        "entry_bd": "#c5d3cb",
        "btn_bg": "#f1f5f2",
        "btn_hover": "#e2ece6",
        "btn_fg": "#18241e",
        "btn_pri": "#0b5d34",
        "btn_pri_hover": "#137544",
        "btn_danger_bg": "#fdf0f0",
        "btn_danger_hover": "#fae0e0",
        "btn_danger_fg": "#9e1c20",
        "step_bg": "#eef6f1",
        "step_fg": "#133a26",
        "bar_bg": "#f6f9f7",
        "chip_bg": "#edf5f0",
        "chip_bd": "#b7d4c4",
        "chip_fg": "#143d28",
        "chip_off_bg": "#ecefed",
        "chip_off_bd": "#b8c0bc",
        "chip_off_fg": "#76827c",
        "fb_ok_bg": "#e6f4ec",
        "fb_ok_bd": "#2d6a4f",
        "fb_ok_fg": "#1b4332",
        "fb_bad_bg": "#fde2e4",
        "fb_bad_bd": "#c1121f",
        "fb_bad_fg": "#9b0f1a",
        "log_bg": "#fbfdfc",
        "status_bg": "#e8efeb",
    },
    "oscuro": {
        "bg": "#0f1714",
        "card": "#17231e",
        "border": "#283b33",
        "header": "#094828",
        "header_hi": "#126b3c",
        "header_sub": "#b9e2cc",
        "kpi_bg": "#06331c",
        "kpi_fg": "#dff5e8",
        "text": "#e7f1ec",
        "muted": "#94ada0",
        "canvas": "#131d19",
        "grid": "#1c2b25",
        "grid_txt": "#5c7569",
        "edge": "#658375",
        "shadow": "#0a100e",
        "entry_bg": "#101915",
        "entry_bd": "#31493f",
        "btn_bg": "#203029",
        "btn_hover": "#2b4037",
        "btn_fg": "#e7f1ec",
        "btn_pri": "#16804a",
        "btn_pri_hover": "#1d995a",
        "btn_danger_bg": "#361c1f",
        "btn_danger_hover": "#4a2429",
        "btn_danger_fg": "#ffb3b8",
        "step_bg": "#1b2c24",
        "step_fg": "#d8f3e3",
        "bar_bg": "#14201b",
        "chip_bg": "#1e3329",
        "chip_bd": "#355c49",
        "chip_fg": "#d8f3e3",
        "chip_off_bg": "#222926",
        "chip_off_bd": "#45524c",
        "chip_off_fg": "#8a9690",
        "fb_ok_bg": "#1b382a",
        "fb_ok_bd": "#40916c",
        "fb_ok_fg": "#95d5b2",
        "fb_bad_bg": "#47191d",
        "fb_bad_bd": "#e63946",
        "fb_bad_fg": "#ffb3b8",
        "log_bg": "#121b17",
        "status_bg": "#0b120f",
    },
}

COLORES_CLARO = {
    "normal":     ("#ffffff", "#2f3e36", "#18241e"),
    "camino":     ("#fff6cc", "#c99700", "#5c4500"),
    "actual":     ("#ffe066", "#996e00", "#3d2c00"),
    "ok":         ("#c7f0d8", "#1e7a4c", "#0d3b23"),
    "nuevo":      ("#8ce0b1", "#0b5d34", "#072e19"),
    "desbalance": ("#ffd6d9", "#c1121f", "#6b0810"),
    "borrar":     ("#ffe0bd", "#c25e00", "#592a00"),
    "sucesor":    ("#cfe4ff", "#1d5bbf", "#0b2c66"),
    "gris":       ("#e9edeb", "#8b9690", "#6c7872"),
}

COLORES_OSCURO = {
    "normal":     ("#1e2e27", "#5a7a6b", "#eaf4ee"),
    "camino":     ("#4a3d10", "#e0b020", "#fff0b3"),
    "actual":     ("#665008", "#ffd043", "#fff8d6"),
    "ok":         ("#16422b", "#40c07b", "#d4f7e2"),
    "nuevo":      ("#1b5c39", "#65e09d", "#ebfff3"),
    "desbalance": ("#52181e", "#ff5c6a", "#ffd9dc"),
    "borrar":     ("#4f2c0c", "#ff9f43", "#ffe5cc"),
    "sucesor":    ("#16325c", "#5ea4ff", "#dcebff"),
    "gris":       ("#232a27", "#59635e", "#8e9993"),
}

LEYENDA = [
    ("Camino", "camino"),
    ("Comparando", "actual"),
    ("Balanceado / nuevo", "ok"),
    ("Desbalanceado", "desbalance"),
    ("Por eliminar", "borrar"),
    ("Sucesor / nueva raíz", "sucesor"),
    ("Desactivado", "gris"),
]

EXPLICA_ROTACION = {
    "LL": "rotación simple a la derecha",
    "RR": "rotación simple a la izquierda",
    "LR": "rotación doble: izquierda sobre el hijo, luego derecha",
    "RL": "rotación doble: derecha sobre el hijo, luego izquierda",
}


def instantanea(n):
    if n is None:
        return None
    return (n.clave, n.activo, instantanea(n.izq), instantanea(n.der))


def metricas_snap(snap):
    if snap is None:
        return 0, 0, 0

    def rec(s):
        if s is None:
            return 0, 0, 0
        nt_i, ac_i, h_i = rec(s[2])
        nt_d, ac_d, h_d = rec(s[3])
        return (1 + nt_i + nt_d,
                (1 if s[1] else 0) + ac_i + ac_d,
                1 + max(h_i, h_d))

    return rec(snap)


def recorrido_de(snap, tipo):
    salida = []

    def rec(s):
        if s is None:
            return
        if tipo == "pre":
            salida.append((s[0], s[1]))
        rec(s[2])
        if tipo == "in":
            salida.append((s[0], s[1]))
        rec(s[3])
        if tipo == "post":
            salida.append((s[0], s[1]))
    rec(snap)
    return salida


def texto_recorrido(lista):
    if not lista:
        return "(vacío)"
    return "  ".join(str(c) if a else "(%d)" % c for c, a in lista)


class AplicacionAVL:
    def __init__(self, raiz_tk, preguntar_inicio=True):
        self.root = raiz_tk
        self.arbol = ArbolAVL()
        self.modo = "claro"
        self.tema = TEMAS[self.modo]
        self.paleta_nodos = COLORES_CLARO
        self.capturas = []
        self.cola = []
        self.ocupado = False
        self.saltar = False
        self.vista = (None, {})
        self.nivel_paso = "titulo"
        self.botones = []
        self._meta_botones = []
        self._tarjetas = []
        self._etiquetas_sec = []
        self._etiquetas_mut = []
        self.lbl_rec = {}
        self.canvas_rec = {}
        self.archivo_actual = "Sin archivo cargado"
        self._configurar_ttk()
        self._construir()
        self._aplicar_tema()
        self._mostrar_vista(None, {})
        self._log("Bienvenido. Inserte claves enteras para observar paso a "
                  "paso el ordenamiento y rebalanceo del árbol AVL.", "titulo")
        if preguntar_inicio:
            self.root.after(300, self._preguntar_carga_inicial)

    def _configurar_ttk(self):
        if ttk is None:
            return
        self.estilo = ttk.Style(self.root)
        try:
            self.estilo.theme_use("clam")
        except tk.TclError:
            pass

    def _cargar_logo(self):
        ruta = os.path.join(CARPETA, "logo_upc.png")
        if not os.path.exists(ruta):
            return None
        try:
            img = tk.PhotoImage(file=ruta)
            factor = max(1, -(-img.height() // 56))
            return img.subsample(factor, factor) if factor > 1 else img
        except tk.TclError:
            return None

    def _dibujar_emblema(self, cv):
        cv.delete("all")
        t = self.tema
        cv.configure(bg=t["header"])
        cv.create_oval(4, 4, 48, 48, fill="#127944", outline="#a3dec0", width=1.5)
        cv.create_line(26, 15, 16, 31, fill="#e9f7ef", width=2)
        cv.create_line(26, 15, 36, 31, fill="#e9f7ef", width=2)
        cv.create_oval(21, 10, 31, 20, fill="#ffffff", outline=t["header"], width=1.5)
        cv.create_oval(11, 27, 21, 37, fill="#8ce0b1", outline=t["header"], width=1.5)
        cv.create_oval(31, 27, 41, 37, fill="#8ce0b1", outline=t["header"], width=1.5)

    def _crear_tarjeta(self, padre, titulo):
        marco = tk.Frame(padre, bd=0, highlightthickness=1)
        cab = tk.Frame(marco, bd=0)
        cab.pack(fill="x", padx=12, pady=(7, 3))
        lbl = tk.Label(cab, text=titulo, font=(FUENTE, 9, "bold"), anchor="w")
        lbl.pack(side="left")
        cuerpo = tk.Frame(marco, bd=0)
        cuerpo.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        self._tarjetas.append((marco, cab, lbl, cuerpo))
        return marco, cuerpo

    def _crear_boton(self, padre, texto, comando, rol="normal", ancho=12):
        b = tk.Button(
            padre, text=texto, command=comando, width=ancho,
            font=(FUENTE, 9, "bold" if rol == "primario" else "normal"),
            relief="flat", bd=0, cursor="hand2", padx=6, pady=5,
            activeforeground="#ffffff" if rol == "primario" else "#18241e",
        )
        meta = {"btn": b, "rol": rol}
        self._meta_botones.append(meta)

        def al_entrar(_e, m=meta):
            if str(m["btn"]["state"]) == "disabled":
                return
            tm = self.tema
            if m["rol"] == "primario":
                m["btn"].configure(bg=tm["btn_pri_hover"])
            elif m["rol"] == "peligro":
                m["btn"].configure(bg=tm["btn_danger_hover"])
            else:
                m["btn"].configure(bg=tm["btn_hover"])

        def al_salir(_e, m=meta):
            if str(m["btn"]["state"]) == "disabled":
                return
            self._estilizar_boton(m)

        b.bind("<Enter>", al_entrar)
        b.bind("<Leave>", al_salir)
        return b

    def _estilizar_boton(self, meta):
        b, rol = meta["btn"], meta["rol"]
        tm = self.tema
        deshab = str(b["state"]) == "disabled"
        if rol == "primario":
            bg = tm["border"] if deshab else tm["btn_pri"]
            fg = tm["muted"] if deshab else "#ffffff"
            abg = tm["btn_pri_hover"]
            afg = "#ffffff"
        elif rol == "peligro":
            bg = tm["btn_bg"] if deshab else tm["btn_danger_bg"]
            fg = tm["muted"] if deshab else tm["btn_danger_fg"]
            abg = tm["btn_danger_hover"]
            afg = tm["btn_danger_fg"]
        else:
            bg = tm["bg"] if deshab else tm["btn_bg"]
            fg = tm["muted"] if deshab else tm["btn_fg"]
            abg = tm["btn_hover"]
            afg = tm["btn_fg"]
        b.configure(bg=bg, fg=fg, activebackground=abg, activeforeground=afg,
                    disabledforeground=tm["muted"])

    def _construir(self):
        r = self.root
        r.title("PAA — Programa de Aprendizaje de Árboles AVL · "
                "Universidad Popular del Cesar")
        ancho = min(1240, r.winfo_screenwidth() - 40)
        alto = min(820, r.winfo_screenheight() - 80)
        r.geometry("%dx%d+16+14" % (ancho, alto))
        r.minsize(980, 660)
        r.columnconfigure(0, weight=1)
        r.rowconfigure(1, weight=1)

        self.enc = tk.Frame(r, bd=0)
        self.enc.grid(row=0, column=0, sticky="ew")
        self.enc_banda = tk.Frame(self.enc, height=3, bd=0)
        self.enc_banda.pack(side="bottom", fill="x")

        enc_int = tk.Frame(self.enc, bd=0)
        enc_int.pack(fill="x", padx=14, pady=9)
        self.enc_int = enc_int

        self.logo = self._cargar_logo()
        if self.logo:
            self.lbl_logo = tk.Label(enc_int, image=self.logo, bd=0)
            self.lbl_logo.pack(side="left", padx=(0, 10))
            self.cv_emblema = None
        else:
            self.lbl_logo = None
            self.cv_emblema = tk.Canvas(enc_int, width=52, height=52,
                                        highlightthickness=0, bd=0)
            self.cv_emblema.pack(side="left", padx=(0, 10))

        textos = tk.Frame(enc_int, bd=0)
        textos.pack(side="left")
        self.enc_textos = textos
        self.lbl_uni = tk.Label(textos, text="UNIVERSIDAD POPULAR DEL CESAR",
                                font=(FUENTE, 14, "bold"), anchor="w")
        self.lbl_uni.pack(anchor="w")
        self.lbl_sub = tk.Label(
            textos,
            text="Ingeniería de Sistemas  ·  Estructura de Datos  ·  "
                 "Taller 3 — Árbol Binario Balanceado AVL",
            font=(FUENTE, 9), anchor="w")
        self.lbl_sub.pack(anchor="w", pady=(1, 0))

        der_hdr = tk.Frame(enc_int, bd=0)
        der_hdr.pack(side="right")
        self.der_hdr = der_hdr

        self.btn_tema = tk.Button(
            der_hdr, text="☾ Modo oscuro", command=self.alternar_tema,
            font=(FUENTE, 9, "bold"), relief="flat", bd=0, cursor="hand2",
            padx=10, pady=5)
        self.btn_tema.pack(side="right", padx=(10, 0))

        self.kpi_box = tk.Frame(der_hdr, bd=0, padx=10, pady=5)
        self.kpi_box.pack(side="right")
        self.lbl_kpi = tk.Label(self.kpi_box, text="Nodos: 0   ·   Activos: 0   ·   Altura: 0",
                                font=(FUENTE, 9, "bold"))
        self.lbl_kpi.pack()

        self.centro = tk.Frame(r, bd=0)
        self.centro.grid(row=1, column=0, sticky="nsew", padx=12, pady=(10, 6))
        self.centro.columnconfigure(1, weight=1)
        self.centro.rowconfigure(0, weight=1)

        self.ctl = tk.Frame(self.centro, bd=0, width=260)
        self.ctl.grid(row=0, column=0, sticky="ns", padx=(0, 10))

        t_datos, c_datos = self._crear_tarjeta(self.ctl, "ENTRADA DE CLAVES")
        t_datos.pack(fill="x", pady=(0, 8))

        l1 = tk.Label(c_datos, text="Clave entera (o varias con coma):",
                      font=(FUENTE, 9), anchor="w")
        l1.pack(anchor="w", pady=(0, 3))
        self._etiquetas_sec.append(l1)
        self.wrap_clave = tk.Frame(c_datos, highlightthickness=1, bd=0)
        self.wrap_clave.pack(fill="x", pady=(0, 7))
        self.e_clave = tk.Entry(self.wrap_clave, width=24, font=(FUENTE, 11),
                                relief="flat", bd=4)
        self.e_clave.pack(fill="x")
        self.e_clave.bind("<Return>", lambda _e: self.insertar())
        self.e_clave.bind("<FocusIn>", lambda _e: self.wrap_clave.configure(
            highlightbackground=VERDE))
        self.e_clave.bind("<FocusOut>", lambda _e: self.wrap_clave.configure(
            highlightbackground=self.tema["entry_bd"]))

        l2 = tk.Label(c_datos, text="Clave nueva (para modificar):",
                      font=(FUENTE, 9), anchor="w")
        l2.pack(anchor="w", pady=(0, 3))
        self._etiquetas_sec.append(l2)
        self.wrap_nueva = tk.Frame(c_datos, highlightthickness=1, bd=0)
        self.wrap_nueva.pack(fill="x")
        self.e_nueva = tk.Entry(self.wrap_nueva, width=24, font=(FUENTE, 11),
                                relief="flat", bd=4)
        self.e_nueva.pack(fill="x")
        self.e_nueva.bind("<FocusIn>", lambda _e: self.wrap_nueva.configure(
            highlightbackground=VERDE))
        self.e_nueva.bind("<FocusOut>", lambda _e: self.wrap_nueva.configure(
            highlightbackground=self.tema["entry_bd"]))

        t_ops, c_ops = self._crear_tarjeta(self.ctl, "OPERACIONES AVL")
        t_ops.pack(fill="x", pady=(0, 8))
        c_ops.columnconfigure(0, weight=1)
        c_ops.columnconfigure(1, weight=1)

        defs_ops = [
            ("＋ Insertar", self.insertar, "primario"),
            ("✕ Eliminar", self.eliminar, "peligro"),
            ("⌕ Buscar", self.buscar, "normal"),
            ("✎ Modificar", self.modificar, "normal"),
            ("⊘ Desactivar", self.desactivar, "normal"),
            ("✓ Activar", self.activar, "normal"),
        ]
        for i, (texto, cmd, rol) in enumerate(defs_ops):
            b = self._crear_boton(c_ops, texto, cmd, rol=rol, ancho=12)
            b.grid(row=i // 2, column=i % 2, sticky="ew",
                   padx=(0, 4) if i % 2 == 0 else (4, 0), pady=3)
            self.botones.append(b)

        t_arch, c_arch = self._crear_tarjeta(self.ctl, "ÁRBOL Y PERSISTENCIA (.TXT)")
        t_arch.pack(fill="x", pady=(0, 8))
        for i in range(3):
            c_arch.columnconfigure(i, weight=1)
        for i, (texto, cmd) in enumerate([("✦ Nuevo", self.nuevo),
                                          ("↓ Guardar", self.guardar_archivo),
                                          ("↑ Cargar", self.cargar_archivo)]):
            b = self._crear_boton(c_arch, texto, cmd, rol="normal", ancho=8)
            b.grid(row=0, column=i, sticky="ew",
                   padx=(0 if i == 0 else 3, 0 if i == 2 else 3), pady=2)
            self.botones.append(b)

        t_nota, c_nota = self._crear_tarjeta(self.ctl, "PROPIEDAD DE BALANCE")
        t_nota.pack(fill="x")
        lbl_nota = tk.Label(
            c_nota,
            text="Pastilla en cada nodo: fb = h(izq) − h(der).\n"
                 "Un árbol AVL mantiene fb ∈ {−1, 0, +1}.",
            justify="left", wraplength=228, font=(FUENTE, 8))
        lbl_nota.pack(anchor="w", pady=(1, 2))
        self._etiquetas_mut.append(lbl_nota)

        self.dib = tk.Frame(self.centro, bd=0, highlightthickness=1)
        self.dib.grid(row=0, column=1, sticky="nsew")
        self.dib.columnconfigure(0, weight=1)
        self.dib.rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(self.dib, highlightthickness=0, bd=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        sx = ttk.Scrollbar(self.dib, orient="horizontal", command=self.canvas.xview)
        sy = ttk.Scrollbar(self.dib, orient="vertical", command=self.canvas.yview)
        sx.grid(row=1, column=0, sticky="ew")
        sy.grid(row=0, column=1, sticky="ns")
        self.canvas.configure(xscrollcommand=sx.set, yscrollcommand=sy.set)
        self.canvas.bind("<Configure>", lambda _e: self._redibujar())

        self.paso_wrap = tk.Frame(self.dib, bd=0)
        self.paso_wrap.grid(row=2, column=0, columnspan=2, sticky="ew")
        self.paso_ind = tk.Frame(self.paso_wrap, width=4, bd=0)
        self.paso_ind.pack(side="left", fill="y")
        self.lbl_paso = tk.Label(
            self.paso_wrap, text="", anchor="w", justify="left",
            font=(FUENTE, 10, "bold"), padx=10, pady=6, wraplength=820)
        self.lbl_paso.pack(side="left", fill="x", expand=True)

        self.barra = tk.Frame(self.dib, bd=0)
        self.barra.grid(row=3, column=0, columnspan=2, sticky="ew")

        self.animar = tk.BooleanVar(value=True)
        self.chk_anim = tk.Checkbutton(
            self.barra, text="Animación paso a paso", variable=self.animar,
            font=(FUENTE, 9), bd=0, highlightthickness=0)
        self.chk_anim.pack(side="left", padx=(8, 10), pady=4)

        self.lbl_pausa = tk.Label(self.barra, text="Pausa:", font=(FUENTE, 9))
        self.lbl_pausa.pack(side="left")
        self.pausa_var = tk.DoubleVar(value=700.0)
        self.velocidad = ttk.Scale(
            self.barra, from_=150, to=1800, orient="horizontal",
            length=140, variable=self.pausa_var,
            command=self._actualizar_etiqueta_pausa,
            style="PAA.Horizontal.TScale")
        self.velocidad.pack(side="left", padx=(6, 6))
        self.lbl_pausa_val = tk.Label(
            self.barra, text="700 ms", width=7,
            font=(FUENTE, 8, "bold"), padx=6, pady=2)
        self.lbl_pausa_val.pack(side="left", padx=(0, 12))

        self.btn_saltar = self._crear_boton(
            self.barra, "⏭ Saltar animación", self._saltar, rol="normal", ancho=16)
        self.btn_saltar.configure(state="disabled")
        self.btn_saltar.pack(side="left", pady=4)

        self.ley = tk.Frame(self.dib, bd=0)
        self.ley.grid(row=4, column=0, columnspan=2, sticky="ew")
        self.items_leyenda = []
        for texto, clave in LEYENDA:
            sw = tk.Canvas(self.ley, width=14, height=14, highlightthickness=0, bd=0)
            sw.pack(side="left", padx=(10, 3), pady=5)
            lb = tk.Label(self.ley, text=texto, font=(FUENTE, 8))
            lb.pack(side="left", padx=(0, 2))
            self.items_leyenda.append((sw, lb, clave))

        self.inf = tk.Frame(r, bd=0)
        self.inf.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 6))
        self.inf.columnconfigure(0, weight=3)
        self.inf.columnconfigure(1, weight=2)

        t_rec, c_rec = self._crear_tarjeta(
            self.inf, "RECORRIDOS SIEMPRE VISIBLES  ·  (clave) = nodo desactivado")
        t_rec.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        c_rec.columnconfigure(1, weight=1)

        for i, (nombre, clave) in enumerate([("Preorden", "pre"),
                                             ("Inorden", "in"),
                                             ("Postorden", "post")]):
            et = tk.Label(c_rec, text=nombre, font=(FUENTE, 9, "bold"),
                          width=9, anchor="w")
            et.grid(row=i, column=0, padx=(0, 6), pady=3, sticky="w")
            self._etiquetas_sec.append(et)
            cv_chip = tk.Canvas(c_rec, height=28, highlightthickness=0, bd=0)
            cv_chip.grid(row=i, column=1, sticky="ew", pady=2)
            cv_chip.bind("<Configure>", lambda _e, k=clave: self._dibujar_chips(k))
            self.canvas_rec[clave] = cv_chip
            lbl_hidden = tk.Label(c_rec, text="")
            self.lbl_rec[clave] = lbl_hidden

        t_reg, c_reg = self._crear_tarjeta(self.inf, "BITÁCORA DIDÁCTICA DE PASOS")
        t_reg.grid(row=0, column=1, sticky="nsew")
        c_reg.columnconfigure(0, weight=1)
        c_reg.rowconfigure(0, weight=1)
        self.txt = tk.Text(c_reg, height=5, width=38, state="disabled",
                           wrap="word", font=(FUENTE, 9), relief="flat",
                           bd=0, padx=6, pady=4)
        self.txt.grid(row=0, column=0, sticky="nsew")
        sc = ttk.Scrollbar(c_reg, orient="vertical", command=self.txt.yview)
        sc.grid(row=0, column=1, sticky="ns")
        self.txt.configure(yscrollcommand=sc.set)

        self.barra_estado = tk.Frame(r, bd=0)
        self.barra_estado.grid(row=3, column=0, sticky="ew")
        self.lbl_estado_izq = tk.Label(
            self.barra_estado, text="Estado: Árbol AVL válido ✓",
            font=(FUENTE, 8), padx=12, pady=3, anchor="w")
        self.lbl_estado_izq.pack(side="left")
        self.lbl_estado_der = tk.Label(
            self.barra_estado, text="Atajo: Enter inserta claves  ·  Grupo 5 (SM - FF)",
            font=(FUENTE, 8), padx=12, pady=3, anchor="e")
        self.lbl_estado_der.pack(side="right")

    def _actualizar_etiqueta_pausa(self, val):
        paso = int(round(float(val) / 50.0) * 50)
        paso = max(150, min(1800, paso))
        self.pausa_var.set(paso)
        if hasattr(self, "lbl_pausa_val"):
            self.lbl_pausa_val.configure(text="%d ms" % paso)

    def alternar_tema(self):
        self.modo = "oscuro" if self.modo == "claro" else "claro"
        self.tema = TEMAS[self.modo]
        self.paleta_nodos = COLORES_OSCURO if self.modo == "oscuro" else COLORES_CLARO
        self._aplicar_tema()
        self._mostrar_vista(*self.vista)

    def _aplicar_tema(self):
        t = self.tema
        self.root.configure(bg=t["bg"])
        self.centro.configure(bg=t["bg"])
        self.ctl.configure(bg=t["bg"])
        self.inf.configure(bg=t["bg"])

        self.enc.configure(bg=t["header"])
        self.enc_int.configure(bg=t["header"])
        self.enc_textos.configure(bg=t["header"])
        self.der_hdr.configure(bg=t["header"])
        self.enc_banda.configure(bg=t["header_hi"])
        self.lbl_uni.configure(bg=t["header"], fg="#ffffff")
        self.lbl_sub.configure(bg=t["header"], fg=t["header_sub"])
        if self.lbl_logo:
            self.lbl_logo.configure(bg=t["header"])
        if self.cv_emblema:
            self._dibujar_emblema(self.cv_emblema)

        self.kpi_box.configure(bg=t["kpi_bg"])
        self.lbl_kpi.configure(bg=t["kpi_bg"], fg=t["kpi_fg"])
        self.btn_tema.configure(
            text="☀ Modo claro" if self.modo == "oscuro" else "☾ Modo oscuro",
            bg=t["kpi_bg"], fg="#ffffff", activebackground=t["header_hi"],
            activeforeground="#ffffff")

        for marco, cab, lbl, cuerpo in self._tarjetas:
            marco.configure(bg=t["card"], highlightbackground=t["border"])
            cab.configure(bg=t["card"])
            lbl.configure(bg=t["card"], fg=t["header"] if self.modo == "claro" else "#74c69d")
            cuerpo.configure(bg=t["card"])

        for lb in self._etiquetas_sec:
            lb.configure(bg=t["card"], fg=t["text"])
        for lb in self._etiquetas_mut:
            lb.configure(bg=t["card"], fg=t["muted"])

        for wr, en in ((self.wrap_clave, self.e_clave), (self.wrap_nueva, self.e_nueva)):
            wr.configure(bg=t["entry_bd"], highlightbackground=t["entry_bd"])
            en.configure(bg=t["entry_bg"], fg=t["text"], insertbackground=t["text"])

        for m in self._meta_botones:
            self._estilizar_boton(m)

        self.dib.configure(bg=t["card"], highlightbackground=t["border"])
        self.canvas.configure(bg=t["canvas"])
        self._colorear_banner_paso(self.nivel_paso)

        self.barra.configure(bg=t["bar_bg"])
        self.chk_anim.configure(
            bg=t["bar_bg"], fg=t["text"], selectcolor=t["entry_bg"],
            activebackground=t["bar_bg"], activeforeground=t["text"])
        self.lbl_pausa.configure(bg=t["bar_bg"], fg=t["muted"])
        self.lbl_pausa_val.configure(
            bg=t["chip_bg"], fg=t["chip_fg"],
            highlightbackground=t["chip_bd"], highlightthickness=1)
        if ttk is not None:
            self.estilo.configure(
                "PAA.Horizontal.TScale",
                background=t["bar_bg"],
                troughcolor=t["border"],
                bordercolor=t["border"],
                lightcolor=t["btn_pri"],
                darkcolor=t["btn_pri"])
            self.estilo.map(
                "PAA.Horizontal.TScale",
                background=[("active", t["btn_pri_hover"]), ("!disabled", t["btn_pri"])])

        self.ley.configure(bg=t["bar_bg"])
        for sw, lb, clave in self.items_leyenda:
            sw.configure(bg=t["bar_bg"])
            sw.delete("all")
            relleno, borde, _ = self.paleta_nodos[clave]
            sw.create_oval(2, 2, 12, 12, fill=relleno, outline=borde, width=1.5)
            lb.configure(bg=t["bar_bg"], fg=t["muted"])

        for cv in self.canvas_rec.values():
            cv.configure(bg=t["card"])

        self.txt.configure(bg=t["log_bg"], fg=t["text"])
        self.txt.tag_configure("titulo", font=(FUENTE, 9, "bold"),
                               foreground="#0b5d34" if self.modo == "claro" else "#74c69d")
        self.txt.tag_configure("rot", font=(FUENTE, 9, "bold"),
                               foreground="#c1121f" if self.modo == "claro" else "#ff758f")
        self.txt.tag_configure("ok",
                               foreground="#1b5e3a" if self.modo == "claro" else "#95d5b2")
        self.txt.tag_configure("err",
                               foreground="#b42318" if self.modo == "claro" else "#ff8fa3")

        self.barra_estado.configure(bg=t["status_bg"])
        self.lbl_estado_izq.configure(bg=t["status_bg"], fg=t["muted"])
        self.lbl_estado_der.configure(bg=t["status_bg"], fg=t["muted"])

    def _colorear_banner_paso(self, nivel):
        self.nivel_paso = nivel
        t = self.tema
        if nivel in ("rot", "err"):
            ind = "#c1121f" if self.modo == "claro" else "#ff5c6a"
        elif nivel == "ok":
            ind = "#1e7a4c" if self.modo == "claro" else "#40c07b"
        else:
            ind = VERDE
        self.paso_wrap.configure(bg=t["step_bg"])
        self.paso_ind.configure(bg=ind)
        self.lbl_paso.configure(bg=t["step_bg"], fg=t["step_fg"])

    def _dibujar_pastilla(self, c, x1, y1, x2, y2, relleno, borde):
        r = min(7, (y2 - y1) / 2)
        c.create_oval(x1, y1, x1 + 2 * r, y2, fill=relleno, outline=borde, width=1)
        c.create_oval(x2 - 2 * r, y1, x2, y2, fill=relleno, outline=borde, width=1)
        c.create_rectangle(x1 + r, y1, x2 - r, y2, fill=relleno, outline="")
        c.create_line(x1 + r, y1, x2 - r, y1, fill=borde, width=1)
        c.create_line(x1 + r, y2, x2 - r, y2, fill=borde, width=1)

    def _dibujar_chips(self, clave):
        cv = self.canvas_rec.get(clave)
        if cv is None:
            return
        cv.delete("all")
        t = self.tema
        snap = self.vista[0]
        lista = recorrido_de(snap, clave)
        if not lista:
            cv.create_text(6, 14, text="(vacío)", anchor="w",
                           fill=t["muted"], font=(FUENTE, 9, "italic"))
            return
        x = 4
        for idx, (val, act) in enumerate(lista):
            etiqueta = str(val) if act else "(%d)" % val
            w = max(28, 10 + len(etiqueta) * 8)
            if act:
                bg, bd, fg = t["chip_bg"], t["chip_bd"], t["chip_fg"]
            else:
                bg, bd, fg = t["chip_off_bg"], t["chip_off_bd"], t["chip_off_fg"]
            cv.create_rectangle(x, 4, x + w, 24, fill=bg, outline=bd,
                                width=1, dash=() if act else (3, 2))
            cv.create_text(x + w / 2, 14, text=etiqueta, fill=fg,
                           font=("Consolas", 9, "bold" if act else "normal"))
            x += w + 5
            if idx < len(lista) - 1:
                cv.create_text(x - 2.5, 14, text="›", fill=t["muted"],
                               font=(FUENTE, 9))
                x += 4

    def _redibujar(self):
        self._dibujar(*self.vista)

    def _dibujar(self, snap, resaltados):
        c = self.canvas
        c.delete("all")
        t = self.tema
        ancho = max(c.winfo_width(), 320)
        alto = max(c.winfo_height(), 220)
        if snap is None:
            cx, cy = ancho / 2, alto / 2
            c.create_oval(cx - 28, cy - 54, cx + 28, cy + 2,
                          fill=t["step_bg"], outline=t["border"], width=1.5, dash=(4, 3))
            c.create_text(cx, cy - 26, text="AVL", fill=t["muted"],
                          font=(FUENTE, 11, "bold"))
            c.create_text(cx, cy + 24, fill=t["text"], font=(FUENTE, 12, "bold"),
                          text="Árbol vacío")
            c.create_text(cx, cy + 46, fill=t["muted"], font=(FUENTE, 9),
                          text="Ingrese una o varias claves enteras en el panel izquierdo o cargue datos_avl.txt.")
            c.configure(scrollregion=(0, 0, ancho, alto))
            return

        info, contador = {}, [0]

        def rec(s, d):
            if s is None:
                return 0
            hi = rec(s[2], d + 1)
            idx = contador[0]
            contador[0] += 1
            hd = rec(s[3], d + 1)
            info[s[0]] = dict(idx=idx, d=d, fb=hi - hd, activo=s[1],
                              izq=s[2][0] if s[2] else None,
                              der=s[3][0] if s[3] else None)
            return 1 + max(hi, hd)
        rec(snap, 0)

        n = contador[0]
        dx = max(44, min(88, (ancho - 80) / max(n, 1)))
        X = lambda i: 44 + (i + 0.5) * dx
        prof = max(v["d"] for v in info.values())
        paso_y = max(56, min(78, (alto - 96) / max(prof, 1)))
        Y = lambda d: 46 + d * paso_y
        ancho_total = max(ancho, 88 + dx * n)

        for niv in range(prof + 1):
            yn = Y(niv)
            c.create_line(14, yn, ancho_total - 14, yn,
                          fill=t["grid"], width=1, dash=(3, 5))
            c.create_text(16, yn - 12, text="N%d" % niv, anchor="w",
                          fill=t["grid_txt"], font=(FUENTE, 8))

        for k, v in info.items():
            for hijo in (v["izq"], v["der"]):
                if hijo is not None:
                    c.create_line(X(v["idx"]), Y(v["d"]),
                                  X(info[hijo]["idx"]), Y(info[hijo]["d"]),
                                  fill=t["edge"], width=2.2)

        for k, v in info.items():
            estado = resaltados.get(k)
            if estado is None:
                estado = "gris" if not v["activo"] else "normal"
            relleno, borde, txt_col = self.paleta_nodos[estado]
            if not v["activo"] and estado != "gris":
                borde = self.paleta_nodos["gris"][1]
            x, y, rad = X(v["idx"]), Y(v["d"]), 22

            c.create_oval(x - rad + 2, y - rad + 3, x + rad + 2, y + rad + 3,
                          fill=t["shadow"], outline="")
            c.create_oval(x - rad, y - rad, x + rad, y + rad, fill=relleno,
                          outline=borde, width=2,
                          dash=(4, 3) if not v["activo"] else ())
            c.create_text(x, y, text=str(k),
                          font=(FUENTE, 11 if len(str(k)) < 4 else 9, "bold"),
                          fill=txt_col)

            malo = abs(v["fb"]) > 1
            txt_fb = "%+d" % v["fb"] if v["fb"] else "0"
            px1, py1 = x + rad - 5, y - rad - 8
            px2, py2 = px1 + 24, py1 + 15
            if malo:
                p_bg, p_bd, p_fg = t["fb_bad_bg"], t["fb_bad_bd"], t["fb_bad_fg"]
            else:
                p_bg, p_bd, p_fg = t["fb_ok_bg"], t["fb_ok_bd"], t["fb_ok_fg"]
            self._dibujar_pastilla(c, px1, py1, px2, py2, p_bg, p_bd)
            c.create_text((px1 + px2) / 2, (py1 + py2) / 2, text=txt_fb,
                          font=(FUENTE, 8, "bold"), fill=p_fg)

        c.configure(scrollregion=(0, 0, ancho_total, max(alto, Y(prof) + 46)))

    def _mostrar_vista(self, snap, resaltados):
        self.vista = (snap, resaltados)
        self._redibujar()
        for clave, lbl in self.lbl_rec.items():
            lbl.configure(text=texto_recorrido(recorrido_de(snap, clave)))
            self._dibujar_chips(clave)
        nt, ac, h = metricas_snap(snap)
        self.lbl_kpi.configure(
            text="Nodos: %d   ·   Activos: %d   ·   Altura: %d" % (nt, ac, h))
        self.lbl_estado_izq.configure(
            text="Estado: Árbol AVL válido ✓   ·   %s" % self.archivo_actual)

    def _log(self, texto, nivel=None):
        self.txt.configure(state="normal")
        self.txt.insert("end", texto + "\n", nivel or "")
        self.txt.see("end")
        self.txt.configure(state="disabled")

    def _bloquear(self, si):
        for b in self.botones:
            b.configure(state="disabled" if si else "normal")
        self.btn_saltar.configure(state="normal" if si else "disabled")
        for m in self._meta_botones:
            self._estilizar_boton(m)

    def _saltar(self):
        self.saltar = True

    def _capturar(self, evento, raiz):
        self.capturas.append((dict(evento), instantanea(raiz)))

    @staticmethod
    def _padre_de(snap, clave):
        pila = [snap]
        while pila:
            s = pila.pop()
            if s is None:
                continue
            for hijo in (s[2], s[3]):
                if hijo is not None and hijo[0] == clave:
                    return s[0]
            pila.extend((s[2], s[3]))
        return None

    def _frames(self, capturas):
        frames, camino, rot = [], [], None
        for ev, snap in capturas:
            t = ev["tipo"]
            if rot and t in ("balance", "camino", "insertado", "eliminado"):
                caso, nodo = rot
                padre = self._padre_de(snap, nodo)
                res = {nodo: "ok"}
                if padre is not None:
                    res[padre] = "sucesor"
                    msg = ("Rotación %s aplicada: %d es ahora la raíz de este "
                           "subárbol (en azul) y el tramo quedó balanceado."
                           % (caso, padre))
                else:
                    msg = "Rotación %s aplicada: el tramo quedó balanceado." \
                        % caso
                frames.append(dict(snap=snap, res=res, msg=msg, nivel="rot"))
                rot = None
            if t == "camino":
                camino.append(ev["nodo"])
                res = {k: "camino" for k in camino}
                res[ev["nodo"]] = "actual"
                b, n = ev["buscado"], ev["nodo"]
                if b == n:
                    msg = "Se compara %d con el nodo %d: son iguales." % (b, n)
                else:
                    msg = ("Se compara %d con el nodo %d: %d es %s, se va a "
                           "la %s." % (b, n, b, "menor" if b < n else "mayor",
                                       "izquierda" if b < n else "derecha"))
                nivel = None
            elif t == "nuevo":
                res = {k: "camino" for k in camino}
                msg = "Hay un espacio libre: se crea %d como hoja." % \
                    ev["clave"]
                nivel = None
            elif t == "balance":
                ok = abs(ev["fb"]) <= 1
                res = {ev["nodo"]: "ok" if ok else "desbalance"}
                msg = "Se revisa el nodo %d: factor de balance = %+d%s." % (
                    ev["nodo"], ev["fb"], "" if ok else " (fuera de -1..1)")
                nivel = None if ok else "rot"
            elif t == "rotacion":
                rot = (ev["caso"], ev["nodo"])
                res = {ev["nodo"]: "desbalance"}
                msg = "El nodo %d está desbalanceado (fb = %+d): caso %s, " \
                      "%s." % (ev["nodo"], ev["fb"], ev["caso"],
                               EXPLICA_ROTACION[ev["caso"]])
                nivel = "rot"
            elif t == "caso_borrado":
                res = {ev["nodo"]: "borrar"}
                if ev["caso"] == "dos hijos":
                    res[ev["sucesor"]] = "sucesor"
                    msg = ("Se elimina %d (tiene dos hijos): se reemplaza "
                           "por su sucesor inorden, %d." % (ev["nodo"],
                                                           ev["sucesor"]))
                else:
                    msg = "Se elimina %d (caso: %s)." % (ev["nodo"],
                                                         ev["caso"])
                nivel = None
            else:
                continue
            frames.append(dict(snap=snap, res=res, msg=msg, nivel=nivel))
        return frames

    def _reproducir(self, frames, final):
        frames = frames + [final]
        self._bloquear(True)
        self.saltar = False
        if not self.animar.get():
            for f in frames[:-1]:
                self._log(f["msg"], f["nivel"])
            self._mostrar_frame(frames[-1])
            self._terminar()
            return
        self._paso(frames, 0)

    def _paso(self, frames, i):
        if self.saltar:
            for f in frames[i:-1]:
                self._log(f["msg"], f["nivel"])
            i = len(frames) - 1
        self._mostrar_frame(frames[i])
        if i >= len(frames) - 1:
            self._terminar()
            return
        self.root.after(int(self.velocidad.get()), self._paso, frames, i + 1)

    def _mostrar_frame(self, f):
        self._colorear_banner_paso(f["nivel"])
        self._mostrar_vista(f["snap"], f["res"])
        self.lbl_paso.configure(text=f["msg"])
        self._log(f["msg"], f["nivel"])

    def _terminar(self):
        self.ocupado = False
        self._bloquear(False)
        self.root.after(30, self._correr_cola)

    def _correr_cola(self):
        if self.ocupado or not self.cola:
            return
        nombre, funcion = self.cola.pop(0)
        self.ocupado = True
        self.capturas = []
        self.arbol.observador = self._capturar
        try:
            msg, nivel, res = funcion()
        finally:
            self.arbol.observador = None
        frames = self._frames(self.capturas)
        final = dict(snap=instantanea(self.arbol.raiz), res=res, msg=msg,
                     nivel=nivel)
        self._log("— " + nombre + " —", "titulo")
        self._reproducir(frames, final)

    def _encolar(self, items):
        self.cola.extend(items)
        self._correr_cola()

    def _error(self, texto):
        self._colorear_banner_paso("err")
        self.lbl_paso.configure(text=texto)
        self._log(texto, "err")

    def _leer_claves(self, varias=False):
        texto = self.e_clave.get().strip()
        partes = [p for p in re.split(r"[,\s;]+", texto) if p]
        try:
            claves = [int(p) for p in partes]
        except ValueError:
            claves = []
        if not claves or (len(claves) > 1 and not varias):
            self._error("Escriba un número entero en el campo Clave."
                        if not varias else
                        "Escriba uno o varios números enteros separados por "
                        "coma.")
            return None
        return claves

    def insertar(self):
        if self.ocupado:
            return
        claves = self._leer_claves(varias=True)
        if claves is None:
            return
        self.e_clave.delete(0, "end")
        self._encolar([("Insertar %d" % c, lambda c=c: self._op_insertar(c))
                       for c in claves])

    def _op_insertar(self, c):
        if self.arbol.insertar(c):
            return ("Clave %d insertada; el árbol sigue balanceado." % c,
                    "ok", {c: "nuevo"})
        return ("La clave %d ya existe; no se permiten claves repetidas "
                "(si está desactivada, use Activar)." % c, "err", {})

    def eliminar(self):
        if self.ocupado:
            return
        claves = self._leer_claves()
        if claves is None:
            return
        self.e_clave.delete(0, "end")
        self._encolar([("Eliminar %d" % claves[0],
                        lambda c=claves[0]: self._op_eliminar(c))])

    def _op_eliminar(self, c):
        if self.arbol.eliminar(c):
            return "Clave %d eliminada; el árbol quedó balanceado." % c, \
                "ok", {}
        return "La clave %d no existe en el árbol." % c, "err", {}

    def buscar(self):
        if self.ocupado:
            return
        claves = self._leer_claves()
        if claves is None:
            return
        self._encolar([("Buscar %d" % claves[0],
                        lambda c=claves[0]: self._op_buscar(c))])

    def _op_buscar(self, c):
        estado, camino = self.arbol.buscar(c)
        res = {k: "camino" for k in camino}
        if estado == "activo":
            res[c] = "ok"
            return "Clave %d encontrada (activa) tras %d comparaciones." % (
                c, len(camino)), "ok", res
        if estado == "desactivado":
            res[c] = "actual"
            return ("La clave %d está en el árbol pero desactivada, por eso "
                    "la consulta no la da por válida." % c), "err", res
        return "La clave %d no está en el árbol." % c, "err", res

    def desactivar(self):
        if self.ocupado:
            return
        claves = self._leer_claves()
        if claves is None:
            return
        self._encolar([("Desactivar %d" % claves[0],
                        lambda c=claves[0]: self._op_cambiar_estado(c, False))])

    def activar(self):
        if self.ocupado:
            return
        claves = self._leer_claves()
        if claves is None:
            return
        self._encolar([("Activar %d" % claves[0],
                        lambda c=claves[0]: self._op_cambiar_estado(c, True))])

    def _op_cambiar_estado(self, c, activar):
        est = self.arbol.estado(c)
        if est == "no existe":
            return "La clave %d no existe en el árbol." % c, "err", {}
        if activar:
            if self.arbol.activar(c):
                return "Clave %d activada." % c, "ok", {c: "ok"}
            return "La clave %d ya estaba activa." % c, "err", {}
        if self.arbol.desactivar(c):
            return ("Clave %d desactivada: sigue en el árbol (en gris) pero "
                    "ya no se encuentra en las consultas." % c), "ok", \
                {c: "gris"}
        return "La clave %d ya estaba desactivada." % c, "err", {}

    def modificar(self):
        if self.ocupado:
            return
        claves = self._leer_claves()
        if claves is None:
            return
        try:
            nueva = int(self.e_nueva.get().strip())
        except ValueError:
            self._error("Escriba la clave nueva (número entero) para "
                        "modificar.")
            return
        self.e_clave.delete(0, "end")
        self.e_nueva.delete(0, "end")
        self._encolar([("Modificar %d por %d" % (claves[0], nueva),
                        lambda v=claves[0], n=nueva: self._op_modificar(v, n))])

    def _op_modificar(self, vieja, nueva):
        ok, motivo = self.arbol.modificar(vieja, nueva)
        if ok:
            return ("Clave %d cambiada por %d (se eliminó la vieja y se "
                    "insertó la nueva)." % (vieja, nueva)), "ok", \
                {nueva: "nuevo"}
        return "No se modificó: %s." % motivo, "err", {}

    def nuevo(self):
        if self.ocupado:
            return
        if not self.arbol.esta_vacio() and not messagebox.askyesno(
                "Nuevo árbol", "Se borrarán todos los datos del árbol "
                "actual (si no los guardó, se pierden).\n\n¿Continuar?"):
            return
        self._vaciar()

    def _vaciar(self):
        self.arbol.crear()
        self.archivo_actual = "Árbol en memoria (sin guardar)"
        self._colorear_banner_paso("titulo")
        self._mostrar_vista(None, {})
        self.lbl_paso.configure(text="Árbol nuevo y vacío.")
        self._log("Se creó un árbol vacío.", "titulo")

    def guardar_archivo(self):
        if self.ocupado:
            return
        ruta = filedialog.asksaveasfilename(
            title="Guardar árbol", initialdir=CARPETA,
            initialfile="datos_avl.txt", defaultextension=".txt",
            filetypes=[("Texto", "*.txt"), ("Todos", "*.*")])
        if not ruta:
            return
        try:
            n = self.arbol.guardar(ruta)
        except OSError as e:
            messagebox.showerror("No se pudo guardar", str(e))
            return
        self.archivo_actual = "Archivo: %s" % os.path.basename(ruta)
        self._colorear_banner_paso("ok")
        self._mostrar_vista(*self.vista)
        self.lbl_paso.configure(text="Se guardaron %d nodos." % n)
        self._log("Guardado: %d nodos en %s" % (n, ruta), "ok")

    def cargar_archivo(self):
        if self.ocupado:
            return
        ruta = filedialog.askopenfilename(
            title="Cargar árbol", initialdir=CARPETA,
            filetypes=[("Texto", "*.txt"), ("Todos", "*.*")])
        if ruta:
            self.cargar_ruta(ruta)

    def cargar_ruta(self, ruta):
        try:
            n = self.arbol.cargar(ruta)
        except (ValueError, OSError) as e:
            messagebox.showerror("No se pudo cargar el archivo", str(e))
            self._log("Error al cargar: %s" % e, "err")
            return False
        self.archivo_actual = "Archivo: %s (%d nodos)" % (
            os.path.basename(ruta), n)
        self._colorear_banner_paso("ok")
        self._mostrar_vista(instantanea(self.arbol.raiz), {})
        self.lbl_paso.configure(text="Se cargaron %d nodos." % n)
        self._log("Cargado: %d nodos desde %s" % (n, ruta), "ok")
        return True

    def _preguntar_carga_inicial(self):
        if messagebox.askyesno(
                "Datos iniciales",
                "¿Desea cargar los datos desde un archivo?\n\n"
                "Sí: elegir el archivo de datos.\n"
                "No: empezar con el árbol vacío."):
            self.cargar_archivo()


def iniciar():
    if tk is None:
        print("Este computador no tiene tkinter instalado.")
        print("En Windows reinstale Python marcando la opcion 'tcl/tk'.")
        return
    raiz = tk.Tk()
    AplicacionAVL(raiz)
    raiz.mainloop()


if __name__ == "__main__":
    import sys
    if "--probar" in sys.argv:
        probar()
    else:
        iniciar()
