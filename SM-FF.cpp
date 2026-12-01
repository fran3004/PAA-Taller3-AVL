/*
 * Taller 3 - Arbol AVL (Grupo 5: Santiago Moreno y Franier Fernandez)
 *
 * Variables de entrada:
 * - opcion del menu, claves enteras, clave nueva para modificar,
 *   ruta del archivo y decision de cargar datos al iniciar.
 *
 * Variables de salida:
 * - arbol dibujado con el factor de balance, rotacion aplicada,
 *   camino de busqueda, recorridos pre/in/postorden y datos_avl.txt.
 */

#define NOMINMAX
#include <windows.h>

#include <algorithm>
#include <climits>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using namespace std;

enum ColorConsola : WORD {
    COL_TEXTO = 7,
    COL_GRIS = 8,
    COL_VERDE = 10,
    COL_CIAN = 11,
    COL_ROJO = 12,
    COL_AMARILLO = 14,
    COL_BLANCO = 15,
    COL_BANNER = 32 | 15
};

void fijarColor(WORD atributo) {
    SetConsoleTextAttribute(GetStdHandle(STD_OUTPUT_HANDLE), atributo);
}

struct Nodo {
    int clave;
    int altura;
    bool activo;
    Nodo* izq;
    Nodo* der;

    explicit Nodo(int valor)
        : clave(valor), altura(1), activo(true), izq(nullptr), der(nullptr) {}
};

class ArbolAVL {
private:
    Nodo* raiz_ = nullptr;
    vector<string> rotacionesUltima_;

    static int altura(Nodo* nodo) {
        return nodo ? nodo->altura : 0;
    }

    static int factorBalance(Nodo* nodo) {
        return nodo ? altura(nodo->izq) - altura(nodo->der) : 0;
    }

    static void actualizarAltura(Nodo* nodo) {
        nodo->altura = 1 + max(altura(nodo->izq), altura(nodo->der));
    }

    static void liberar(Nodo* nodo) {
        if (!nodo) {
            return;
        }
        liberar(nodo->izq);
        liberar(nodo->der);
        delete nodo;
    }

    Nodo* rotarDerecha(Nodo* y) {
        Nodo* x = y->izq;
        Nodo* temporal = x->der;
        x->der = y;
        y->izq = temporal;
        actualizarAltura(y);
        actualizarAltura(x);
        return x;
    }

    Nodo* rotarIzquierda(Nodo* x) {
        Nodo* y = x->der;
        Nodo* temporal = y->izq;
        y->izq = x;
        x->der = temporal;
        actualizarAltura(x);
        actualizarAltura(y);
        return y;
    }

    Nodo* balancear(Nodo* nodo) {
        actualizarAltura(nodo);
        int fb = factorBalance(nodo);

        if (fb > 1) {
            if (factorBalance(nodo->izq) >= 0) {
                rotacionesUltima_.push_back("LL: rotacion simple a la derecha en " +
                                             to_string(nodo->clave));
                return rotarDerecha(nodo);
            }
            rotacionesUltima_.push_back("LR: rotacion doble izquierda-derecha en " +
                                         to_string(nodo->clave));
            nodo->izq = rotarIzquierda(nodo->izq);
            return rotarDerecha(nodo);
        }

        if (fb < -1) {
            if (factorBalance(nodo->der) <= 0) {
                rotacionesUltima_.push_back("RR: rotacion simple a la izquierda en " +
                                             to_string(nodo->clave));
                return rotarIzquierda(nodo);
            }
            rotacionesUltima_.push_back("RL: rotacion doble derecha-izquierda en " +
                                         to_string(nodo->clave));
            nodo->der = rotarDerecha(nodo->der);
            return rotarIzquierda(nodo);
        }

        return nodo;
    }

    Nodo* insertarRec(Nodo* nodo, int clave, bool& insertado) {
        if (!nodo) {
            insertado = true;
            return new Nodo(clave);
        }
        if (clave < nodo->clave) {
            nodo->izq = insertarRec(nodo->izq, clave, insertado);
        } else if (clave > nodo->clave) {
            nodo->der = insertarRec(nodo->der, clave, insertado);
        } else {
            return nodo;
        }
        return insertado ? balancear(nodo) : nodo;
    }

    Nodo* quitarMinimo(Nodo* nodo) {
        if (!nodo->izq) {
            Nodo* hijo = nodo->der;
            delete nodo;
            return hijo;
        }
        nodo->izq = quitarMinimo(nodo->izq);
        return balancear(nodo);
    }

    Nodo* eliminarRec(Nodo* nodo, int clave, bool& eliminado, string& caso) {
        if (!nodo) {
            return nullptr;
        }
        if (clave < nodo->clave) {
            nodo->izq = eliminarRec(nodo->izq, clave, eliminado, caso);
        } else if (clave > nodo->clave) {
            nodo->der = eliminarRec(nodo->der, clave, eliminado, caso);
        } else {
            eliminado = true;
            if (!nodo->izq || !nodo->der) {
                Nodo* hijo = nodo->izq ? nodo->izq : nodo->der;
                caso = hijo ? "un hijo" : "hoja";
                delete nodo;
                return hijo;
            }

            Nodo* sucesor = nodo->der;
            while (sucesor->izq) {
                sucesor = sucesor->izq;
            }
            caso = "dos hijos; sucesor " + to_string(sucesor->clave);
            nodo->clave = sucesor->clave;
            nodo->activo = sucesor->activo;
            nodo->der = quitarMinimo(nodo->der);
        }
        return eliminado ? balancear(nodo) : nodo;
    }

    static void preordenRec(Nodo* nodo, vector<pair<int, bool>>& salida) {
        if (!nodo) {
            return;
        }
        salida.push_back({nodo->clave, nodo->activo});
        preordenRec(nodo->izq, salida);
        preordenRec(nodo->der, salida);
    }

    static void inordenRec(Nodo* nodo, vector<pair<int, bool>>& salida) {
        if (!nodo) {
            return;
        }
        inordenRec(nodo->izq, salida);
        salida.push_back({nodo->clave, nodo->activo});
        inordenRec(nodo->der, salida);
    }

    static void postordenRec(Nodo* nodo, vector<pair<int, bool>>& salida) {
        if (!nodo) {
            return;
        }
        postordenRec(nodo->izq, salida);
        postordenRec(nodo->der, salida);
        salida.push_back({nodo->clave, nodo->activo});
    }

    static int validarRec(Nodo* nodo, long long minimo, long long maximo) {
        if (!nodo) {
            return 0;
        }
        if (nodo->clave <= minimo || nodo->clave >= maximo) {
            throw runtime_error("se incumplio el orden del arbol binario");
        }
        int alturaIzq = validarRec(nodo->izq, minimo, nodo->clave);
        int alturaDer = validarRec(nodo->der, nodo->clave, maximo);
        int calculada = 1 + max(alturaIzq, alturaDer);
        if (nodo->altura != calculada || abs(alturaIzq - alturaDer) > 1) {
            throw runtime_error("altura o balance AVL invalido");
        }
        return calculada;
    }

public:
    ArbolAVL() = default;

    ~ArbolAVL() {
        liberar(raiz_);
    }

    ArbolAVL(const ArbolAVL&) = delete;
    ArbolAVL& operator=(const ArbolAVL&) = delete;

    Nodo* raiz() const {
        return raiz_;
    }

    int alturaTotal() const {
        return altura(raiz_);
    }

    void crear() {
        liberar(raiz_);
        raiz_ = nullptr;
        rotacionesUltima_.clear();
    }

    bool estaVacio() const {
        return raiz_ == nullptr;
    }

    bool insertar(int clave) {
        rotacionesUltima_.clear();
        bool insertado = false;
        raiz_ = insertarRec(raiz_, clave, insertado);
        return insertado;
    }

    bool eliminar(int clave, string& caso) {
        rotacionesUltima_.clear();
        bool eliminado = false;
        caso.clear();
        raiz_ = eliminarRec(raiz_, clave, eliminado, caso);
        return eliminado;
    }

    Nodo* buscar(int clave, vector<int>& camino) const {
        camino.clear();
        Nodo* actual = raiz_;
        while (actual) {
            camino.push_back(actual->clave);
            if (clave == actual->clave) {
                return actual;
            }
            actual = clave < actual->clave ? actual->izq : actual->der;
        }
        return nullptr;
    }

    bool desactivar(int clave) {
        vector<int> camino;
        Nodo* nodo = buscar(clave, camino);
        if (!nodo || !nodo->activo) {
            return false;
        }
        nodo->activo = false;
        return true;
    }

    bool activar(int clave) {
        vector<int> camino;
        Nodo* nodo = buscar(clave, camino);
        if (!nodo || nodo->activo) {
            return false;
        }
        nodo->activo = true;
        return true;
    }

    pair<bool, string> modificar(int anterior, int nueva) {
        vector<int> camino;
        Nodo* viejo = buscar(anterior, camino);
        if (!viejo) {
            return {false, "la clave a modificar no existe"};
        }
        if (anterior == nueva) {
            return {false, "la clave nueva es igual a la actual"};
        }
        if (buscar(nueva, camino)) {
            return {false, "la clave nueva ya existe"};
        }

        bool estabaActivo = viejo->activo;
        bool eliminado = false;
        string caso;
        rotacionesUltima_.clear();
        raiz_ = eliminarRec(raiz_, anterior, eliminado, caso);
        vector<string> rotacionesBorrado = rotacionesUltima_;
        bool insertado = false;
        raiz_ = insertarRec(raiz_, nueva, insertado);
        if (!estabaActivo) {
            desactivar(nueva);
        }
        rotacionesUltima_.insert(rotacionesUltima_.begin(),
                                 rotacionesBorrado.begin(), rotacionesBorrado.end());
        return {true, "ok"};
    }

    vector<pair<int, bool>> preorden() const {
        vector<pair<int, bool>> salida;
        preordenRec(raiz_, salida);
        return salida;
    }

    vector<pair<int, bool>> inorden() const {
        vector<pair<int, bool>> salida;
        inordenRec(raiz_, salida);
        return salida;
    }

    vector<pair<int, bool>> postorden() const {
        vector<pair<int, bool>> salida;
        postordenRec(raiz_, salida);
        return salida;
    }

    const vector<string>& rotacionesUltima() const {
        return rotacionesUltima_;
    }

    int guardar(const string& ruta) const {
        ofstream archivo(ruta);
        if (!archivo) {
            throw runtime_error("no se pudo abrir el archivo para escribir");
        }
        vector<pair<int, bool>> nodos = preorden();
        archivo << "# clave,activo (1 = activo, 0 = desactivado)\n";
        for (const auto& [clave, activo] : nodos) {
            archivo << clave << ',' << (activo ? 1 : 0) << '\n';
        }
        if (!archivo) {
            throw runtime_error("fallo al escribir el archivo");
        }
        return static_cast<int>(nodos.size());
    }

    int cargar(const string& ruta) {
        ifstream archivo(ruta);
        if (!archivo) {
            throw runtime_error("no se pudo abrir el archivo para leer");
        }

        vector<pair<int, bool>> datos;
        string linea;
        int numeroLinea = 0;
        while (getline(archivo, linea)) {
            ++numeroLinea;
            size_t primero = linea.find_first_not_of(" \t\r\n");
            if (primero == string::npos || linea[primero] == '#') {
                continue;
            }
            size_t coma = linea.find(',', primero);
            if (coma == string::npos || linea.find(',', coma + 1) != string::npos) {
                throw runtime_error("linea " + to_string(numeroLinea) + " invalida");
            }

            string textoClave = linea.substr(primero, coma - primero);
            string textoActivo = linea.substr(coma + 1);
            size_t finActivo = textoActivo.find_last_not_of(" \t\r\n");
            if (finActivo != string::npos) {
                textoActivo.erase(finActivo + 1);
            }
            size_t inicioActivo = textoActivo.find_first_not_of(" \t\r\n");
            if (inicioActivo != string::npos) {
                textoActivo.erase(0, inicioActivo);
            }
            if (textoActivo != "0" && textoActivo != "1") {
                throw runtime_error("linea " + to_string(numeroLinea) + " invalida");
            }

            size_t usados = 0;
            int clave;
            try {
                clave = stoi(textoClave, &usados);
            } catch (...) {
                throw runtime_error("linea " + to_string(numeroLinea) + " invalida");
            }
            if (textoClave.find_first_not_of(" \t", usados) != string::npos) {
                throw runtime_error("linea " + to_string(numeroLinea) + " invalida");
            }
            datos.push_back({clave, textoActivo == "1"});
        }
        if (!archivo.eof()) {
            throw runtime_error("fallo al leer el archivo");
        }

        ArbolAVL temporal;
        size_t siguiente = 0;
        auto reconstruir = [&](auto&& self, Nodo*& nodo, long long minimo,
                               long long maximo, size_t profundidad) -> void {
            if (siguiente == datos.size() || profundidad == 2 * sizeof(size_t) * CHAR_BIT) {
                return;
            }
            const auto& [clave, activo] = datos[siguiente];
            if (clave <= minimo || clave >= maximo) {
                return;
            }
            ++siguiente;
            nodo = new Nodo(clave);
            nodo->activo = activo;
            self(self, nodo->izq, minimo, clave, profundidad + 1);
            self(self, nodo->der, clave, maximo, profundidad + 1);
            actualizarAltura(nodo);
        };
        reconstruir(reconstruir, temporal.raiz_, LLONG_MIN, LLONG_MAX, 0);

        if (siguiente != datos.size() || !temporal.esAVLValido()) {
            temporal.crear();
            for (const auto& [clave, activo] : datos) {
                if (!temporal.insertar(clave)) {
                    throw runtime_error("el archivo tiene claves repetidas");
                }
                if (!activo) {
                    temporal.desactivar(clave);
                }
            }
        }
        swap(raiz_, temporal.raiz_);
        rotacionesUltima_.clear();
        return static_cast<int>(datos.size());
    }

    bool esAVLValido() const {
        try {
            validarRec(raiz_, LLONG_MIN, LLONG_MAX);
            return true;
        } catch (...) {
            return false;
        }
    }
};

void gotoxy(short x, short y) {
    SetConsoleCursorPosition(GetStdHandle(STD_OUTPUT_HANDLE), {x, y});
}

void limpiarConsola() {
    HANDLE consola = GetStdHandle(STD_OUTPUT_HANDLE);
    fijarColor(COL_TEXTO);
    CONSOLE_SCREEN_BUFFER_INFO informacion{};
    if (!GetConsoleScreenBufferInfo(consola, &informacion)) {
        return;
    }
    DWORD celdas = informacion.dwSize.X * informacion.dwSize.Y;
    DWORD escritas = 0;
    COORD origen{0, 0};
    FillConsoleOutputCharacterA(consola, ' ', celdas, origen, &escritas);
    FillConsoleOutputAttribute(consola, COL_TEXTO, celdas, origen, &escritas);
    SetConsoleCursorPosition(consola, origen);
}

void imprimirRecorridoColor(const vector<pair<int, bool>>& recorrido) {
    if (recorrido.empty()) {
        fijarColor(COL_GRIS);
        cout << "(vacio)";
        fijarColor(COL_TEXTO);
        return;
    }
    for (size_t i = 0; i < recorrido.size(); ++i) {
        if (i > 0) {
            fijarColor(COL_GRIS);
            cout << " -> ";
        }
        if (recorrido[i].second) {
            fijarColor(COL_BLANCO);
            cout << recorrido[i].first;
        } else {
            fijarColor(COL_GRIS);
            cout << "(" << recorrido[i].first << " X)";
        }
    }
    fijarColor(COL_TEXTO);
}

int dibujarNodo(Nodo* nodo, int x, int y, int separacion) {
    if (!nodo) {
        return y;
    }
    int fb = (nodo->izq ? nodo->izq->altura : 0) - (nodo->der ? nodo->der->altura : 0);
    ostringstream fbTxt;
    if (fb > 0) {
        fbTxt << '+' << fb;
    } else {
        fbTxt << fb;
    }
    ostringstream etiqueta;
    etiqueta << (nodo->activo ? '[' : '(') << nodo->clave
             << (nodo->activo ? "" : " X") << "|fb:" << fbTxt.str()
             << (nodo->activo ? ']' : ')');

    int inicio = max(0, x - static_cast<int>(etiqueta.str().size()) / 2);
    gotoxy(static_cast<short>(inicio), static_cast<short>(y));

    if (!nodo->activo) {
        fijarColor(COL_GRIS);
        cout << etiqueta.str();
    } else {
        fijarColor(COL_VERDE);
        cout << '[';
        fijarColor(COL_BLANCO);
        cout << nodo->clave;
        fijarColor(COL_GRIS);
        cout << "|fb:";
        fijarColor(abs(fb) > 1 ? COL_ROJO : (fb == 0 ? COL_VERDE : COL_AMARILLO));
        cout << fbTxt.str();
        fijarColor(COL_VERDE);
        cout << ']';
    }
    fijarColor(COL_TEXTO);

    int proximaSeparacion = max(6, separacion / 2);
    int maxY = y;
    if (nodo->izq) {
        int xHijo = max(6, x - separacion);
        int xMedio = (x + xHijo) / 2;
        gotoxy(static_cast<short>(max(0, xMedio)), static_cast<short>(y + 1));
        fijarColor(COL_CIAN);
        cout << '/';
        fijarColor(COL_TEXTO);
        maxY = max(maxY, dibujarNodo(nodo->izq, xHijo, y + 2, proximaSeparacion));
    }
    if (nodo->der) {
        int xHijo = x + separacion;
        int xMedio = (x + xHijo) / 2;
        gotoxy(static_cast<short>(xMedio), static_cast<short>(y + 1));
        fijarColor(COL_CIAN);
        cout << '\\';
        fijarColor(COL_TEXTO);
        maxY = max(maxY, dibujarNodo(nodo->der, xHijo, y + 2, proximaSeparacion));
    }
    return maxY;
}

string repetir(const string& s, int n) {
    string r;
    for (int i = 0; i < n; ++i) {
        r += s;
    }
    return r;
}

int dibujarArbol(const ArbolAVL& arbol, const string& mensaje) {
    limpiarConsola();
    vector<pair<int, bool>> pre = arbol.preorden();
    int activos = 0;
    for (const auto& p : pre) {
        if (p.second) {
            ++activos;
        }
    }

    const int ANCHO_CAJA = 94;
    gotoxy(0, 0);
    fijarColor(COL_VERDE);
    cout << "╔" << repetir("═", ANCHO_CAJA) << "╗\n";
    cout << "║ ";
    fijarColor(COL_BLANCO);
    string titulo = "UNIVERSIDAD POPULAR DEL CESAR  -  ESTRUCTURA DE DATOS  -  TALLER 3 (PAA ARBOL AVL)";
    if (static_cast<int>(titulo.size()) < ANCHO_CAJA - 2) {
        titulo += string(ANCHO_CAJA - 2 - titulo.size(), ' ');
    }
    cout << titulo;
    fijarColor(COL_VERDE);
    cout << " ║\n";
    cout << "║ ";
    fijarColor(COL_CIAN);
    ostringstream meta;
    meta << "Grupo 5 (SM-FF) | Nodos: " << pre.size()
         << "  Activos: " << activos
         << "  Altura: " << arbol.alturaTotal()
         << "  | [k]=activo  (k X)=desactivado";
    string metaStr = meta.str();
    if (static_cast<int>(metaStr.size()) > ANCHO_CAJA - 2) {
        metaStr = metaStr.substr(0, ANCHO_CAJA - 2);
    } else if (static_cast<int>(metaStr.size()) < ANCHO_CAJA - 2) {
        metaStr += string(ANCHO_CAJA - 2 - metaStr.size(), ' ');
    }
    cout << metaStr;
    fijarColor(COL_VERDE);
    cout << " ║\n";
    cout << "╚" << repetir("═", ANCHO_CAJA) << "╝\n";

    bool esError = mensaje.find("Error") != string::npos ||
                   mensaje.find("invalida") != string::npos ||
                   mensaje.find("no existe") != string::npos ||
                   mensaje.find("ya existe") != string::npos ||
                   mensaje.find("fuera del menu") != string::npos ||
                   mensaje.find("desactivado") != string::npos;
    fijarColor(esError ? COL_AMARILLO : COL_VERDE);
    cout << "  ► ";
    fijarColor(esError ? COL_AMARILLO : COL_BLANCO);
    cout << mensaje << "\n";
    fijarColor(COL_TEXTO);

    int filaInicioArbol = 6;
    int ultimaFila = filaInicioArbol;
    if (arbol.estaVacio()) {
        gotoxy(32, static_cast<short>(filaInicioArbol + 1));
        fijarColor(COL_GRIS);
        cout << "( Arbol vacio - use la opcion 2 o 9 para comenzar )";
        fijarColor(COL_TEXTO);
        ultimaFila = filaInicioArbol + 2;
    } else {
        ultimaFila = dibujarNodo(arbol.raiz(), 52, filaInicioArbol, 24);
    }

    int filaRecorridos = ultimaFila + 2;
    gotoxy(0, static_cast<short>(filaRecorridos));
    fijarColor(COL_VERDE);
    cout << "┌─ Recorridos (siempre visibles) " << repetir("─", 62) << "┐\n";
    cout << "│ ";
    fijarColor(COL_AMARILLO);
    cout << "Preorden  : ";
    imprimirRecorridoColor(pre);
    cout << '\n';

    fijarColor(COL_VERDE);
    cout << "│ ";
    fijarColor(COL_AMARILLO);
    cout << "Inorden   : ";
    imprimirRecorridoColor(arbol.inorden());
    cout << '\n';

    fijarColor(COL_VERDE);
    cout << "│ ";
    fijarColor(COL_AMARILLO);
    cout << "Postorden : ";
    imprimirRecorridoColor(arbol.postorden());
    cout << '\n';

    fijarColor(COL_VERDE);
    cout << "│ ";
    fijarColor(COL_AMARILLO);
    cout << "Rotacion  : ";
    if (arbol.rotacionesUltima().empty()) {
        fijarColor(COL_GRIS);
        cout << "ninguna\n";
    } else {
        fijarColor(COL_ROJO);
        for (size_t i = 0; i < arbol.rotacionesUltima().size(); ++i) {
            cout << (i ? " | " : "") << arbol.rotacionesUltima()[i];
        }
        cout << '\n';
    }
    fijarColor(COL_VERDE);
    cout << "└" << repetir("─", 94) << "┘\n";
    fijarColor(COL_TEXTO);
    return filaRecorridos + 7;
}

bool leerEntero(const string& texto, int& valor) {
    fijarColor(COL_CIAN);
    cout << "  " << texto;
    fijarColor(COL_BLANCO);
    string linea;
    if (!getline(cin, linea)) {
        fijarColor(COL_TEXTO);
        return false;
    }
    fijarColor(COL_TEXTO);
    size_t usados = 0;
    try {
        valor = stoi(linea, &usados);
    } catch (...) {
        return false;
    }
    return linea.find_first_not_of(" \t", usados) == string::npos;
}

string leerRuta(const string& texto, const string& rutaPredeterminada) {
    fijarColor(COL_CIAN);
    cout << "  " << texto << " [" << rutaPredeterminada << "]: ";
    fijarColor(COL_BLANCO);
    string ruta;
    getline(cin, ruta);
    fijarColor(COL_TEXTO);
    return ruta.empty() ? rutaPredeterminada : ruta;
}

void imprimirItemMenu(const string& num, const string& etiqueta, int ancho) {
    fijarColor(COL_AMARILLO);
    cout << "[" << num << "] ";
    fijarColor(COL_TEXTO);
    cout << left << setw(ancho) << etiqueta;
}

void mostrarMenu(int fila) {
    gotoxy(0, static_cast<short>(fila));
    fijarColor(COL_VERDE);
    cout << "┌─ Menu de Operaciones " << repetir("─", 72) << "┐\n";
    cout << "│ ";
    imprimirItemMenu("1", "Crear arbol vacio", 20);
    imprimirItemMenu("2", "Insertar clave", 19);
    imprimirItemMenu("3", "Eliminar clave", 19);
    imprimirItemMenu("4", "Buscar clave", 18);
    fijarColor(COL_VERDE);
    cout << " │\n│ ";
    imprimirItemMenu("5", "Desactivar nodo", 20);
    imprimirItemMenu("6", "Activar nodo", 19);
    imprimirItemMenu("7", "Modificar clave", 19);
    imprimirItemMenu("8", "Guardar (.txt)", 18);
    fijarColor(COL_VERDE);
    cout << " │\n│ ";
    imprimirItemMenu("9", "Cargar (.txt)", 20);
    imprimirItemMenu("0", "Salir", 64);
    fijarColor(COL_VERDE);
    cout << " │\n└" << repetir("─", 94) << "┘\n";
    fijarColor(COL_TEXTO);
}

void comprobar(bool condicion, const string& nombre, int& fallos) {
    fijarColor(condicion ? COL_VERDE : COL_ROJO);
    cout << (condicion ? "OK  " : "FALLO  ");
    fijarColor(COL_TEXTO);
    cout << nombre << '\n';
    if (!condicion) {
        ++fallos;
    }
}

int probar() {
    int fallos = 0;
    const vector<pair<vector<int>, string>> casos = {
        {{30, 20, 10}, "LL"}, {{10, 20, 30}, "RR"},
        {{30, 10, 20}, "LR"}, {{10, 30, 20}, "RL"}
    };
    for (const auto& [claves, caso] : casos) {
        ArbolAVL arbol;
        for (int clave : claves) {
            arbol.insertar(clave);
        }
        bool rotacionCorrecta = !arbol.rotacionesUltima().empty() &&
                                 arbol.rotacionesUltima().back().rfind(caso, 0) == 0;
        comprobar(rotacionCorrecta && arbol.esAVLValido(),
                  "rotacion " + caso, fallos);
    }

    ArbolAVL borradoHoja;
    for (int clave : {20, 10, 30}) {
        borradoHoja.insertar(clave);
    }
    string casoHoja;
    comprobar(borradoHoja.eliminar(10, casoHoja) && casoHoja == "hoja" &&
                  borradoHoja.esAVLValido(),
              "eliminar hoja", fallos);

    ArbolAVL borradoUnHijo;
    borradoUnHijo.insertar(20);
    borradoUnHijo.insertar(10);
    string casoUnHijo;
    comprobar(borradoUnHijo.eliminar(20, casoUnHijo) && casoUnHijo == "un hijo" &&
                  borradoUnHijo.raiz() && borradoUnHijo.raiz()->clave == 10 &&
                  borradoUnHijo.esAVLValido(),
              "eliminar nodo con un hijo", fallos);

    ArbolAVL arbol;
    for (int clave : {40, 20, 60, 10, 30, 50, 70}) {
        arbol.insertar(clave);
    }
    vector<int> camino;
    comprobar(arbol.buscar(30, camino) && camino == vector<int>({40, 20, 30}),
              "buscar muestra el camino", fallos);
    comprobar(arbol.desactivar(30) && !arbol.buscar(30, camino)->activo,
              "desactivar", fallos);
    comprobar(arbol.activar(30) && arbol.buscar(30, camino)->activo,
              "activar", fallos);
    arbol.desactivar(60);
    auto modificacion = arbol.modificar(60, 65);
    Nodo* modificado = arbol.buscar(65, camino);
    comprobar(modificacion.first && modificado && !modificado->activo,
              "modificar conserva el estado", fallos);
    string casoBorrado;
    comprobar(arbol.eliminar(20, casoBorrado) && casoBorrado.rfind("dos hijos", 0) == 0 &&
                  arbol.esAVLValido(),
              "eliminar nodo con dos hijos", fallos);

    filesystem::create_directories("capturas");
    const string ruta = "capturas/cpp_prueba_persistencia.txt";
    int guardados = arbol.guardar(ruta);
    ArbolAVL copia;
    int cargados = copia.cargar(ruta);
    comprobar(guardados == cargados && copia.preorden() == arbol.preorden() &&
                  copia.esAVLValido(),
              "guardar y cargar clave,activo", fallos);

    fijarColor(fallos == 0 ? COL_VERDE : COL_ROJO);
    cout << (fallos == 0 ? "RESULTADO: TODAS LAS PRUEBAS PASARON\n"
                         : "RESULTADO: " + to_string(fallos) + " PRUEBA(S) FALLARON\n");
    fijarColor(COL_TEXTO);
    return fallos == 0 ? 0 : 1;
}

int main(int argc, char* argv[]) {
    SetConsoleOutputCP(CP_UTF8);
    SetConsoleCP(CP_UTF8);
    if (argc == 2 && string(argv[1]) == "--probar") {
        return probar();
    }

    ArbolAVL arbol;
    string mensaje = "Programa iniciado.";
    fijarColor(COL_VERDE);
    cout << "╔" << repetir("═", 70) << "╗\n";
    cout << "║  PAA ARBOL AVL - UNIVERSIDAD POPULAR DEL CESAR (Grupo 5: SM - FF)    ║\n";
    cout << "╚" << repetir("═", 70) << "╝\n";
    fijarColor(COL_CIAN);
    cout << "  Desea cargar datos_avl.txt al iniciar? (s/n): ";
    fijarColor(COL_BLANCO);
    string respuesta;
    getline(cin, respuesta);
    fijarColor(COL_TEXTO);
    if (!respuesta.empty() && (respuesta[0] == 's' || respuesta[0] == 'S')) {
        try {
            int cantidad = arbol.cargar("datos_avl.txt");
            mensaje = "Se cargaron " + to_string(cantidad) + " nodos desde datos_avl.txt.";
        } catch (const exception& error) {
            mensaje = string("No se cargo el archivo: ") + error.what();
        }
    } else {
        mensaje = "Se inicio con un arbol vacio.";
    }

    bool continuar = true;
    while (continuar) {
        int filaMenu = dibujarArbol(arbol, mensaje);
        mostrarMenu(filaMenu);
        int opcion = -1;
        if (!leerEntero("Opcion: ", opcion)) {
            if (cin.eof()) {
                break;
            }
            mensaje = "Entrada invalida: escriba un numero del menu.";
            continue;
        }

        int clave = 0;
        int nueva = 0;
        vector<int> camino;
        string caso;
        try {
            switch (opcion) {
                case 1:
                    arbol.crear();
                    mensaje = "Arbol creado vacio.";
                    break;
                case 2:
                    if (!leerEntero("Clave a insertar: ", clave)) {
                        mensaje = "Clave invalida.";
                    } else {
                        mensaje = arbol.insertar(clave) ? "Clave insertada."
                                                       : "La clave ya existe.";
                    }
                    break;
                case 3:
                    if (!leerEntero("Clave a eliminar: ", clave)) {
                        mensaje = "Clave invalida.";
                    } else if (arbol.eliminar(clave, caso)) {
                        mensaje = "Clave eliminada (caso: " + caso + ").";
                    } else {
                        mensaje = "La clave no existe.";
                    }
                    break;
                case 4: {
                    if (!leerEntero("Clave a buscar: ", clave)) {
                        mensaje = "Clave invalida.";
                        break;
                    }
                    Nodo* encontrado = arbol.buscar(clave, camino);
                    ostringstream texto;
                    texto << "Camino: ";
                    for (size_t i = 0; i < camino.size(); ++i) {
                        texto << (i ? " -> " : "") << camino[i];
                    }
                    texto << (encontrado ? (encontrado->activo ? ". Nodo activo."
                                                              : ". Nodo desactivado.")
                                              : ". La clave no existe.");
                    mensaje = texto.str();
                    break;
                }
                case 5:
                    if (!leerEntero("Clave a desactivar: ", clave)) {
                        mensaje = "Clave invalida.";
                    } else {
                        mensaje = arbol.desactivar(clave)
                                      ? "Nodo desactivado."
                                      : "No existe o ya estaba desactivado.";
                    }
                    break;
                case 6:
                    if (!leerEntero("Clave a activar: ", clave)) {
                        mensaje = "Clave invalida.";
                    } else {
                        mensaje = arbol.activar(clave)
                                      ? "Nodo activado."
                                      : "No existe o ya estaba activo.";
                    }
                    break;
                case 7: {
                    if (!leerEntero("Clave actual: ", clave) ||
                        !leerEntero("Clave nueva: ", nueva)) {
                        mensaje = "Clave invalida.";
                        break;
                    }
                    auto resultado = arbol.modificar(clave, nueva);
                    mensaje = resultado.first ? "Clave modificada." : resultado.second;
                    break;
                }
                case 8: {
                    string ruta = leerRuta("Ruta para guardar", "datos_avl.txt");
                    mensaje = "Se guardaron " + to_string(arbol.guardar(ruta)) +
                              " nodos en " + ruta + ".";
                    break;
                }
                case 9: {
                    string ruta = leerRuta("Ruta para cargar", "datos_avl.txt");
                    mensaje = "Se cargaron " + to_string(arbol.cargar(ruta)) +
                              " nodos desde " + ruta + ".";
                    break;
                }
                case 0:
                    continuar = false;
                    break;
                default:
                    mensaje = "Opcion fuera del menu.";
            }
        } catch (const exception& error) {
            mensaje = string("Error: ") + error.what();
        }
    }

    limpiarConsola();
    fijarColor(COL_VERDE);
    cout << "Programa finalizado.\n";
    fijarColor(COL_TEXTO);
    return 0;
}
