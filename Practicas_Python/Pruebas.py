import math
import json
from datetime import datetime
from pathlib import Path
from tkinter import (
    Tk, Frame, Label, Button, Entry, StringVar, IntVar, DoubleVar,
    Radiobutton, OptionMenu, Text, Scrollbar, END, BOTH, X, Y, LEFT, RIGHT,
    TOP, BOTTOM, W, E, N, S, messagebox, filedialog, ttk
)
from tkinter.font import Font

import numpy as np
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

# ====================== CONFIGURACIÓN ======================
CARPETA_DATOS = Path("datos")
CARPETA_DATOS.mkdir(exist_ok=True)

ARCHIVO_DB = CARPETA_DATOS / "historial_funciones.json"
ARCHIVO_REPORTE = CARPETA_DATOS / "reporte_procedimiento.txt"
ARCHIVO_GRAFICA = CARPETA_DATOS / "grafica_funcion.png"

# ====================== LÓGICA MATEMÁTICA ======================
def cargar_historial() -> list:
    if not ARCHIVO_DB.exists():
        return []
    try:
        with open(ARCHIVO_DB, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def guardar_ejercicio(tipo_opcion, etiqueta, modo, coeficientes, x_puntos, y_puntos, pasos) -> int:
    historial = cargar_historial()
    nuevo_id = len(historial) + 1
    registro = {
        "id": nuevo_id,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "opcion": tipo_opcion,
        "funcion": etiqueta,
        "modo": "X → Y" if modo == "A" else "Y → X",
        "coeficientes": coeficientes,
        "puntos": [{"x": round(x, 6), "y": round(y, 6)} for x, y in zip(x_puntos, y_puntos)],
        "procedimiento": pasos,
    }
    historial.append(registro)
    with open(ARCHIVO_DB, "w", encoding="utf-8") as f:
        json.dump(historial, f, indent=4, ensure_ascii=False)
    return nuevo_id


def evaluar_funcion(x, opcion: str, coef: dict):
    x = np.asarray(x, dtype=float)
    if opcion == "1":
        return coef["m"] * x + coef["b"]
    elif opcion == "2":
        return coef["a"] * x**2 + coef["b"] * x + coef["c"]
    elif opcion == "3":
        return coef["a"] * x**3 + coef["b"] * x**2 + coef["c"] * x + coef["d"]
    elif opcion == "4":
        return coef["a"] * np.sin(coef["b"] * x)
    elif opcion == "5":
        return coef["a"] * np.cos(coef["b"] * x)
    elif opcion == "6":
        y = coef["a"] * np.tan(coef["b"] * x)
        y = np.asarray(y, dtype=float)
        y[np.abs(y) > 1e3] = np.nan
        return y
    raise ValueError("Opción no válida")


def resolver_x_desde_y(val_y: float, opcion: str, coef: dict, max_soluciones: int = 4) -> list:
    soluciones = []
    if opcion == "1":
        m, b = coef["m"], coef["b"]
        if abs(m) < 1e-12:
            return []
        soluciones.append((val_y - b) / m)
    elif opcion == "2":
        a, b, c = coef["a"], coef["b"], coef["c"]
        raices = np.roots([a, b, c - val_y])
        for r in raices:
            if np.isclose(r.imag, 0):
                soluciones.append(float(r.real))
    elif opcion == "3":
        a, b, c, d = coef["a"], coef["b"], coef["c"], coef["d"]
        raices = np.roots([a, b, c, d - val_y])
        for r in raices:
            if np.isclose(r.imag, 0):
                soluciones.append(float(r.real))
    elif opcion == "4":
        a, b = coef["a"], coef["b"]
        if abs(a) < 1e-12 or abs(b) < 1e-12 or abs(val_y / a) > 1:
            return []
        arg = math.asin(val_y / a)
        for k in range(-2, 3):
            sol1 = (arg + 2 * math.pi * k) / b
            sol2 = (math.pi - arg + 2 * math.pi * k) / b
            soluciones.extend([sol1, sol2])
    elif opcion == "5":
        a, b = coef["a"], coef["b"]
        if abs(a) < 1e-12 or abs(b) < 1e-12 or abs(val_y / a) > 1:
            return []
        arg = math.acos(val_y / a)
        for k in range(-2, 3):
            sol1 = (arg + 2 * math.pi * k) / b
            sol2 = (-arg + 2 * math.pi * k) / b
            soluciones.extend([sol1, sol2])
    elif opcion == "6":
        a, b = coef["a"], coef["b"]
        if abs(a) < 1e-12 or abs(b) < 1e-12:
            return []
        arg = math.atan(val_y / a)
        for k in range(-2, 3):
            sol = (arg + math.pi * k) / b
            soluciones.append(sol)

    unicas = []
    for s in sorted(soluciones):
        if not any(abs(s - e) < 1e-6 for e in unicas):
            unicas.append(s)
    return unicas[:max_soluciones]


def crear_etiqueta(opcion: str, coef: dict) -> str:
    if opcion == "1":
        return f"y = {coef['m']}x + {coef['b']}"
    elif opcion == "2":
        return f"y = {coef['a']}x² + {coef['b']}x + {coef['c']}"
    elif opcion == "3":
        return f"y = {coef['a']}x³ + {coef['b']}x² + {coef['c']}x + {coef['d']}"
    elif opcion == "4":
        return f"y = {coef['a']} · sen({coef['b']}x)"
    elif opcion == "5":
        return f"y = {coef['a']} · cos({coef['b']}x)"
    elif opcion == "6":
        return f"y = {coef['a']} · tan({coef['b']}x)"
    return "Función"


# ====================== APLICACIÓN GUI ======================
class AppFunciones:
    def __init__(self, root: Tk):
        self.root = root
        self.root.title("📐 Sistema de Funciones y Biblioteca")
        self.root.geometry("1280x800")
        self.root.minsize(1000, 650)
        # Maximizar la ventana al iniciar
        try:
            self.root.state("zoomed")  # Windows
        except Exception:
            self.root.attributes("-zoomed", True)  # Linux/otros

        # Variables
        self.opcion = StringVar(value="1")
        self.modo = StringVar(value="A")
        self.cantidad = IntVar(value=3)
        self.coef_vars = {}
        self.punto_vars = []

        # Colores
        self.bg = "#f0f4f8"
        self.card = "#ffffff"
        self.accent = "#2563eb"
        self.accent_dark = "#1e40af"
        self.text = "#1e293b"
        self.muted = "#64748b"

        self.root.configure(bg=self.bg)
        self._crear_ui()
        self._actualizar_coeficientes()
        self._actualizar_puntos()

    # ---------- UI principal ----------
    def _crear_ui(self):
        # Header
        header = Frame(self.root, bg=self.accent, height=60)
        header.pack(fill=X)
        header.pack_propagate(False)
        Label(
            header, text="📐  Sistema de Funciones y Biblioteca",
            font=("Segoe UI", 18, "bold"), bg=self.accent, fg="white"
        ).pack(side=LEFT, padx=20, pady=12)

        # Notebook (pestañas)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background=self.bg, borderwidth=0)
        style.configure("TNotebook.Tab", font=("Segoe UI", 11, "bold"), padding=[16, 8])
        style.map("TNotebook.Tab", background=[("selected", self.card)], foreground=[("selected", self.accent)])

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=BOTH, expand=True, padx=12, pady=12)

        # Pestaña 1: Nueva función
        self.tab_nueva = Frame(self.notebook, bg=self.bg)
        self.notebook.add(self.tab_nueva, text="  🆕 Nueva función  ")
        self._construir_tab_nueva()

        # Pestaña 2: Historial
        self.tab_historial = Frame(self.notebook, bg=self.bg)
        self.notebook.add(self.tab_historial, text="  📚 Historial  ")
        self._construir_tab_historial()

        # Pestaña 3: Resultados
        self.tab_resultados = Frame(self.notebook, bg=self.bg)
        self.notebook.add(self.tab_resultados, text="  📊 Resultados  ")
        self._construir_tab_resultados()

    # ---------- Pestaña Nueva ----------
    def _construir_tab_nueva(self):
        # Contenedor con scroll si hace falta
        left = Frame(self.tab_nueva, bg=self.bg)
        left.pack(side=LEFT, fill=BOTH, expand=True, padx=(0, 8))

        right = Frame(self.tab_nueva, bg=self.bg, width=320)
        right.pack(side=RIGHT, fill=Y)
        right.pack_propagate(False)

        # --- Tipo de función ---
        card1 = self._card(left, "1. Tipo de función")
        tipos = [
            ("1", "Lineal:  y = mx + b"),
            ("2", "Cuadrática:  y = ax² + bx + c"),
            ("3", "Cúbica:  y = ax³ + bx² + cx + d"),
            ("4", "Seno:  y = a · sen(bx)"),
            ("5", "Coseno:  y = a · cos(bx)"),
            ("6", "Tangente:  y = a · tan(bx)"),
        ]
        for val, txt in tipos:
            Radiobutton(
                card1, text=txt, variable=self.opcion, value=val,
                font=("Segoe UI", 10), bg=self.card, fg=self.text,
                activebackground=self.card, selectcolor=self.card,
                command=self._actualizar_coeficientes
            ).pack(anchor=W, padx=12, pady=2)

        # --- Coeficientes ---
        self.card_coef = self._card(left, "2. Coeficientes")
        self.frame_coef = Frame(self.card_coef, bg=self.card)
        self.frame_coef.pack(fill=X, padx=12, pady=8)

        # --- Modo ---
        card3 = self._card(left, "3. Modo de evaluación")
        Radiobutton(
            card3, text="A. Tengo X  →  calcular Y", variable=self.modo, value="A",
            font=("Segoe UI", 10), bg=self.card, fg=self.text,
            activebackground=self.card, selectcolor=self.card,
            command=self._actualizar_puntos
        ).pack(anchor=W, padx=12, pady=2)
        Radiobutton(
            card3, text="B. Tengo Y  →  calcular X", variable=self.modo, value="B",
            font=("Segoe UI", 10), bg=self.card, fg=self.text,
            activebackground=self.card, selectcolor=self.card,
            command=self._actualizar_puntos
        ).pack(anchor=W, padx=12, pady=2)

        # --- Cantidad de puntos ---
        card4 = self._card(left, "4. Puntos a evaluar")
        fila = Frame(card4, bg=self.card)
        fila.pack(fill=X, padx=12, pady=6)
        Label(fila, text="Cantidad:", font=("Segoe UI", 10), bg=self.card, fg=self.text).pack(side=LEFT)
        spin = ttk.Spinbox(
            fila, from_=1, to=15, textvariable=self.cantidad, width=5,
            command=self._actualizar_puntos
        )
        spin.pack(side=LEFT, padx=8)
        self.cantidad.trace_add("write", lambda *_: self._actualizar_puntos())

        self.frame_puntos = Frame(card4, bg=self.card)
        self.frame_puntos.pack(fill=X, padx=12, pady=(0, 10))

        # --- Botón calcular (derecha) ---
        Label(right, text="Acción", font=("Segoe UI", 12, "bold"), bg=self.bg, fg=self.text).pack(pady=(10, 6))
        btn = Button(
            right, text="🚀  Calcular, graficar\ny guardar",
            font=("Segoe UI", 12, "bold"), bg=self.accent, fg="white",
            activebackground=self.accent_dark, activeforeground="white",
            relief="flat", cursor="hand2", padx=16, pady=14,
            command=self._calcular
        )
        btn.pack(fill=X, padx=12, pady=6)

        self.lbl_funcion = Label(
            right, text="Función: —", font=("Segoe UI", 10),
            bg=self.bg, fg=self.muted, wraplength=280, justify=LEFT
        )
        self.lbl_funcion.pack(padx=12, pady=10, anchor=W)

        self.lbl_estado = Label(
            right, text="", font=("Segoe UI", 9),
            bg=self.bg, fg=self.muted, wraplength=280, justify=LEFT
        )
        self.lbl_estado.pack(padx=12, pady=4, anchor=W)

    def _card(self, parent, titulo: str) -> Frame:
        outer = Frame(parent, bg=self.bg)
        outer.pack(fill=X, pady=6)
        Label(outer, text=titulo, font=("Segoe UI", 11, "bold"), bg=self.bg, fg=self.text).pack(anchor=W)
        card = Frame(outer, bg=self.card, highlightbackground="#e2e8f0", highlightthickness=1)
        card.pack(fill=X, pady=(4, 0))
        return card

    def _actualizar_coeficientes(self):
        for w in self.frame_coef.winfo_children():
            w.destroy()
        self.coef_vars.clear()
        op = self.opcion.get()

        def add_field(nombre, key, default=0.0):
            fila = Frame(self.frame_coef, bg=self.card)
            fila.pack(fill=X, pady=3)
            Label(fila, text=f"{nombre}:", font=("Segoe UI", 10), bg=self.card, fg=self.text, width=12, anchor=W).pack(side=LEFT)
            var = DoubleVar(value=default)
            Entry(fila, textvariable=var, font=("Segoe UI", 10), width=14).pack(side=LEFT, padx=4)
            self.coef_vars[key] = var

        if op == "1":
            add_field("m (pendiente)", "m", 1.0)
            add_field("b (intercepto)", "b", 0.0)
        elif op == "2":
            add_field("a", "a", 1.0)
            add_field("b", "b", 0.0)
            add_field("c", "c", 0.0)
        elif op == "3":
            add_field("a", "a", 1.0)
            add_field("b", "b", 0.0)
            add_field("c", "c", 0.0)
            add_field("d", "d", 0.0)
        else:
            add_field("Amplitud (a)", "a", 1.0)
            add_field("Frecuencia (b)", "b", 1.0)

        self._actualizar_etiqueta()

    def _actualizar_etiqueta(self):
        try:
            coef = {k: v.get() for k, v in self.coef_vars.items()}
            etiq = crear_etiqueta(self.opcion.get(), coef)
            self.lbl_funcion.config(text=f"Función: {etiq}")
        except Exception:
            self.lbl_funcion.config(text="Función: —")

    def _actualizar_puntos(self):
        for w in self.frame_puntos.winfo_children():
            w.destroy()
        self.punto_vars.clear()
        try:
            n = max(1, min(15, int(self.cantidad.get())))
        except Exception:
            n = 3
        modo = self.modo.get()
        prefijo = "X" if modo == "A" else "Y"

        # Grid de entradas
        for i in range(n):
            fila = Frame(self.frame_puntos, bg=self.card)
            fila.pack(side=LEFT, padx=4, pady=4)
            Label(fila, text=f"{prefijo}{i+1}", font=("Segoe UI", 9), bg=self.card, fg=self.muted).pack()
            var = DoubleVar(value=float(i - n // 2))
            Entry(fila, textvariable=var, font=("Segoe UI", 10), width=8).pack()
            self.punto_vars.append(var)

    # ---------- Calcular ----------
    def _calcular(self):
        try:
            opcion = self.opcion.get()
            modo = self.modo.get()
            coef = {k: float(v.get()) for k, v in self.coef_vars.items()}
            etiqueta = crear_etiqueta(opcion, coef)
            valores = [float(v.get()) for v in self.punto_vars]
        except Exception as e:
            messagebox.showerror("Error", f"Revisa los datos ingresados.\n{e}")
            return

        pasos = []
        x_puntos, y_puntos = [], []

        pasos.append("=" * 60)
        pasos.append("      PROCEDIMIENTO DE RESOLUCIÓN DEL PROBLEMA")
        pasos.append("=" * 60)

        nombres = {"1": "Lineal", "2": "Cuadrática", "3": "Cúbica", "4": "Seno", "5": "Coseno", "6": "Tangente"}
        pasos.append(f"\nPASO 1: Definición de la función ({nombres[opcion]})")
        if opcion == "1":
            pasos.append("  • Fórmula general: y = m·x + b")
        elif opcion == "2":
            pasos.append("  • Fórmula general: y = a·x² + b·x + c")
        elif opcion == "3":
            pasos.append("  • Fórmula general: y = a·x³ + b·x² + c·x + d")
        else:
            abrev = {"4": "sen", "5": "cos", "6": "tan"}[opcion]
            pasos.append(f"  • Fórmula general: y = a · {abrev}(b·x)")
        pasos.append(f"  • Función sustituida: {etiqueta}")
        pasos.append("\nPASO 2: Evaluación y verificación de la fórmula")

        if modo == "A":
            pasos.append("  • Método: Sustitución directa de X en la función.")
            for i, val_x in enumerate(valores):
                val_y = float(evaluar_funcion(val_x, opcion, coef))
                x_puntos.append(val_x)
                y_puntos.append(val_y)
                if opcion == "1":
                    des = f"y = ({coef['m']})({val_x}) + ({coef['b']}) = {round(val_y, 4)}"
                elif opcion == "2":
                    des = f"y = ({coef['a']})({val_x})² + ({coef['b']})({val_x}) + ({coef['c']}) = {round(val_y, 4)}"
                elif opcion == "3":
                    des = f"y = ({coef['a']})({val_x})³ + ({coef['b']})({val_x})² + ({coef['c']})({val_x}) + ({coef['d']}) = {round(val_y, 4)}"
                else:
                    abrev = ["sen", "cos", "tan"][int(opcion) - 4]
                    des = f"y = {coef['a']} · {abrev}({coef['b']}·{val_x}) = {round(val_y, 4)}"
                pasos.append(f"  [Dato {i+1}] X = {val_x} → {des}")
                pasos.append(f"     ✓ Verificado: ({round(val_x, 4)}, {round(val_y, 4)})")
        else:
            pasos.append("  • Método: Despeje de X a partir de Y y comprobación.")
            for i, val_y in enumerate(valores):
                sols = resolver_x_desde_y(val_y, opcion, coef)
                if not sols:
                    pasos.append(f"  [Dato {i+1}] Para Y = {val_y}: No se encontraron soluciones reales.")
                    continue
                pasos.append(f"  [Dato {i+1}] Para Y = {val_y}:")
                for rx in sols:
                    x_puntos.append(rx)
                    y_puntos.append(val_y)
                    verif = float(evaluar_funcion(rx, opcion, coef))
                    pasos.append(f"     ✓ x ≈ {round(rx, 4)} → Comprobación y ≈ {round(verif, 4)}")

        if not x_puntos:
            messagebox.showwarning("Sin puntos", "No se generaron puntos reales para graficar.")
            self._mostrar_texto("\n".join(pasos))
            return

        puntos_ordenados = sorted(zip(x_puntos, y_puntos))
        x_puntos = [p[0] for p in puntos_ordenados]
        y_puntos = [p[1] for p in puntos_ordenados]

        pasos.append("\nPASO 3: Tabulación final ordenada (de menor a mayor en X)")
        for i, (px, py) in enumerate(zip(x_puntos, y_puntos)):
            pasos.append(f"  • P{i+1}: X = {round(px, 4)}  |  Y = {round(py, 4)}")

        id_guardado = guardar_ejercicio(opcion, etiqueta, modo, coef, x_puntos, y_puntos, pasos)
        texto = "\n".join(pasos)
        with open(ARCHIVO_REPORTE, "w", encoding="utf-8") as f:
            f.write(texto)

        self.lbl_estado.config(text=f"✅ Guardado con ID #{id_guardado}", fg="#16a34a")
        self._mostrar_resultados(opcion, etiqueta, coef, x_puntos, y_puntos, pasos)
        self.notebook.select(self.tab_resultados)
        self._refrescar_historial()
        messagebox.showinfo("Listo", f"Función archivada con ID #{id_guardado}")

    # ---------- Pestaña Historial ----------
    def _construir_tab_historial(self):
        top = Frame(self.tab_historial, bg=self.bg)
        top.pack(fill=X, pady=6)
        Label(top, text="Funciones guardadas", font=("Segoe UI", 12, "bold"), bg=self.bg, fg=self.text).pack(side=LEFT)
        Button(
            top, text="🔄 Actualizar", font=("Segoe UI", 9),
            bg="#e2e8f0", relief="flat", cursor="hand2",
            command=self._refrescar_historial
        ).pack(side=RIGHT, padx=4)

        # Tabla
        cols = ("ID", "Fecha", "Función", "Modo", "Puntos")
        self.tree = ttk.Treeview(self.tab_historial, columns=cols, show="headings", height=12)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120 if c != "Función" else 280, anchor="center")
        self.tree.pack(fill=BOTH, expand=True, padx=4, pady=6)

        scroll = Scrollbar(self.tree, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side=RIGHT, fill=Y)

        btn_frame = Frame(self.tab_historial, bg=self.bg)
        btn_frame.pack(fill=X, pady=8)
        Button(
            btn_frame, text="📂 Cargar y graficar selección",
            font=("Segoe UI", 11, "bold"), bg=self.accent, fg="white",
            activebackground=self.accent_dark, relief="flat", cursor="hand2",
            padx=12, pady=8, command=self._cargar_seleccion
        ).pack()

        self._refrescar_historial()

    def _refrescar_historial(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for reg in cargar_historial():
            self.tree.insert("", END, values=(
                reg["id"], reg["fecha"], reg["funcion"], reg["modo"], len(reg["puntos"])
            ))

    def _cargar_seleccion(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona una fila del historial.")
            return
        valores = self.tree.item(sel[0], "values")
        id_sel = int(valores[0])
        historial = cargar_historial()
        registro = next((r for r in historial if r["id"] == id_sel), None)
        if not registro:
            messagebox.showerror("Error", "No se encontró el registro.")
            return

        opcion = registro["opcion"]
        etiqueta = registro["funcion"]
        coef = registro["coeficientes"]
        x_puntos = [p["x"] for p in registro["puntos"]]
        y_puntos = [p["y"] for p in registro["puntos"]]
        pasos = registro["procedimiento"]

        self._mostrar_resultados(opcion, etiqueta, coef, x_puntos, y_puntos, pasos)
        self.notebook.select(self.tab_resultados)
        messagebox.showinfo("Cargado", f"Ejercicio #{id_sel}: {etiqueta}")

    # ---------- Pestaña Resultados ----------
    def _construir_tab_resultados(self):
        # Frame superior: gráfica
        self.frame_graf = Frame(self.tab_resultados, bg=self.card, highlightbackground="#e2e8f0", highlightthickness=1)
        self.frame_graf.pack(fill=BOTH, expand=True, padx=4, pady=(4, 2))

        # Frame inferior: procedimiento
        bottom = Frame(self.tab_resultados, bg=self.bg)
        bottom.pack(fill=BOTH, expand=False, padx=4, pady=4)

        Label(bottom, text="Procedimiento", font=("Segoe UI", 11, "bold"), bg=self.bg, fg=self.text).pack(anchor=W)
        text_frame = Frame(bottom, bg=self.card)
        text_frame.pack(fill=BOTH, expand=True)
        self.txt_proc = Text(text_frame, font=("Consolas", 9), height=10, wrap="word", bg="#f8fafc")
        scroll = Scrollbar(text_frame, command=self.txt_proc.yview)
        self.txt_proc.configure(yscrollcommand=scroll.set)
        self.txt_proc.pack(side=LEFT, fill=BOTH, expand=True)
        scroll.pack(side=RIGHT, fill=Y)

        # Placeholder
        Label(
            self.frame_graf, text="Aquí aparecerá la gráfica después de calcular",
            font=("Segoe UI", 12), bg=self.card, fg=self.muted
        ).pack(expand=True)

    def _mostrar_texto(self, texto: str):
        self.txt_proc.delete("1.0", END)
        self.txt_proc.insert(END, texto)

    def _mostrar_resultados(self, opcion, etiqueta, coef, x_puntos, y_puntos, pasos):
        self._mostrar_texto("\n".join(pasos))

        # Limpiar gráfica anterior
        for w in self.frame_graf.winfo_children():
            w.destroy()

        # Rango de visualización
        if opcion == "1":
            x_min = min(x_puntos) - 2
            x_max = max(x_puntos) + 2
        elif opcion in ("2", "3"):
            if opcion == "2" and abs(coef.get("a", 0)) > 1e-12:
                x_centro = -coef["b"] / (2 * coef["a"])
            elif opcion == "3" and abs(coef.get("a", 0)) > 1e-12:
                x_centro = -coef["b"] / (3 * coef["a"])
            else:
                x_centro = np.mean(x_puntos)
            radio = max(abs(x - x_centro) for x in x_puntos) + 2
            x_min, x_max = x_centro - radio, x_centro + radio
        else:
            periodo = (2 * math.pi) / abs(coef.get("b", 1)) if abs(coef.get("b", 0)) > 1e-12 else 2 * math.pi
            x_min = min(min(x_puntos) - 1, -periodo)
            x_max = max(max(x_puntos) + 1, periodo)

        x_vista = np.linspace(x_min, x_max, 800)
        y_vista = evaluar_funcion(x_vista, opcion, coef)

        if opcion == "6":
            limite_y = max(abs(coef.get("a", 1)) * 4, max(abs(y) for y in y_puntos) + 2)
            y_min, y_max = -limite_y, limite_y
        else:
            y_min = min(np.nanmin(y_vista), min(y_puntos), 0) - 2
            y_max = max(np.nanmax(y_vista), max(y_puntos), 0) + 2

        fig = Figure(figsize=(10, 5), dpi=100)
        ax = fig.add_subplot(111)

        x_curva = np.linspace(x_min - (x_max - x_min) * 0.25, x_max + (x_max - x_min) * 0.25, 1200)
        ax.plot(x_curva, evaluar_funcion(x_curva, opcion, coef), color="steelblue", linewidth=2, label=etiqueta)
        ax.scatter(x_puntos, y_puntos, color="crimson", s=50, zorder=5, label="Puntos evaluados")

        for i, (px, py) in enumerate(zip(x_puntos, y_puntos)):
            ax.plot([px, px], [0, py], color="gray", linestyle="--", linewidth=0.6, alpha=0.5)
            ax.plot([0, px], [py, py], color="gray", linestyle="--", linewidth=0.6, alpha=0.5)
            ax.annotate(
                f"P{i+1}", xy=(px, py), xytext=(5, 5), textcoords="offset points",
                fontsize=8, fontweight="bold", color="darkred",
                bbox=dict(boxstyle="round,pad=0.2", fc="lightyellow", ec="red", alpha=0.85),
            )

        ax.axhline(0, color="black", linewidth=0.7)
        ax.axvline(0, color="black", linewidth=0.7)
        ax.grid(True, linestyle=":", alpha=0.55)
        ax.set_title(f"Gráfica de {etiqueta}", fontweight="bold", fontsize=12)
        ax.set_xlabel("Eje X")
        ax.set_ylabel("Eje Y")
        ax.legend(loc="best")
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.frame_graf)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=BOTH, expand=True)

        toolbar = NavigationToolbar2Tk(canvas, self.frame_graf)
        toolbar.update()

        # Guardar imagen
        try:
            fig.savefig(ARCHIVO_GRAFICA, dpi=180, bbox_inches="tight")
        except Exception:
            pass


# ====================== MAIN ======================
if __name__ == "__main__":
    root = Tk()
    app = AppFunciones(root)
    root.mainloop()
