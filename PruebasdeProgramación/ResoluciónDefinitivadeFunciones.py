import math
import matplotlib.pyplot as plt
import numpy as np
import json
from datetime import datetime
from pathlib import Path

# ====================== CONFIGURACIÓN ======================
CARPETA_DATOS = Path("datos")
CARPETA_DATOS.mkdir(exist_ok=True)

ARCHIVO_DB = CARPETA_DATOS / "historial_funciones.json"
ARCHIVO_REPORTE = CARPETA_DATOS / "reporte_procedimiento.txt"
ARCHIVO_GRAFICA = CARPETA_DATOS / "grafica_funcion.png"


# ====================== UTILIDADES ======================
def leer_float(mensaje: str) -> float:
    """Lee un número float con validación."""
    while True:
        try:
            return float(input(mensaje).strip().replace(",", "."))
        except ValueError:
            print("  ⚠ Error: ingresa un número válido.")


def leer_entero(mensaje: str, minimo: int = 1, maximo: int = 20) -> int:
    """Lee un entero dentro de un rango."""
    while True:
        try:
            valor = int(input(mensaje).strip())
            if minimo <= valor <= maximo:
                return valor
            print(f"  ⚠ Debe ser un número entre {minimo} y {maximo}.")
        except ValueError:
            print("  ⚠ Error: ingresa un número entero.")


def leer_opcion(mensaje: str, opciones_validas: list) -> str:
    """Lee una opción de una lista de valores permitidos."""
    while True:
        valor = input(mensaje).strip().upper()
        if valor in opciones_validas:
            return valor
        print(f"  ⚠ Opción no válida. Elige entre: {', '.join(opciones_validas)}")


# ====================== HISTORIAL ======================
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


# ====================== EVALUACIÓN DE FUNCIONES ======================
def evaluar_funcion(x, opcion: str, coef: dict):
    """Evalúa la función según el tipo. Acepta escalar o array."""
    x = np.asarray(x, dtype=float)

    if opcion == "1":      # Lineal
        return coef["m"] * x + coef["b"]
    elif opcion == "2":    # Cuadrática
        return coef["a"] * x**2 + coef["b"] * x + coef["c"]
    elif opcion == "3":    # Cúbica
        return coef["a"] * x**3 + coef["b"] * x**2 + coef["c"] * x + coef["d"]
    elif opcion == "4":    # Seno
        return coef["a"] * np.sin(coef["b"] * x)
    elif opcion == "5":    # Coseno
        return coef["a"] * np.cos(coef["b"] * x)
    elif opcion == "6":    # Tangente
        y = coef["a"] * np.tan(coef["b"] * x)
        y = np.asarray(y, dtype=float)
        y[np.abs(y) > 1e3] = np.nan
        return y
    raise ValueError("Opción de función no válida")


def resolver_x_desde_y(val_y: float, opcion: str, coef: dict, max_soluciones: int = 4) -> list:
    """Encuentra valores de X a partir de Y. Devuelve lista de soluciones reales."""
    soluciones = []

    if opcion == "1":  # Lineal
        m, b = coef["m"], coef["b"]
        if abs(m) < 1e-12:
            return []
        soluciones.append((val_y - b) / m)

    elif opcion == "2":  # Cuadrática
        a, b, c = coef["a"], coef["b"], coef["c"]
        raices = np.roots([a, b, c - val_y])
        for r in raices:
            if np.isclose(r.imag, 0):
                soluciones.append(float(r.real))

    elif opcion == "3":  # Cúbica
        a, b, c, d = coef["a"], coef["b"], coef["c"], coef["d"]
        raices = np.roots([a, b, c, d - val_y])
        for r in raices:
            if np.isclose(r.imag, 0):
                soluciones.append(float(r.real))

    elif opcion == "4":  # Seno
        a, b = coef["a"], coef["b"]
        if abs(a) < 1e-12 or abs(b) < 1e-12 or abs(val_y / a) > 1:
            return []
        arg = math.asin(val_y / a)
        for k in range(-2, 3):
            sol1 = (arg + 2 * math.pi * k) / b
            sol2 = (math.pi - arg + 2 * math.pi * k) / b
            soluciones.extend([sol1, sol2])

    elif opcion == "5":  # Coseno
        a, b = coef["a"], coef["b"]
        if abs(a) < 1e-12 or abs(b) < 1e-12 or abs(val_y / a) > 1:
            return []
        arg = math.acos(val_y / a)
        for k in range(-2, 3):
            sol1 = (arg + 2 * math.pi * k) / b
            sol2 = (-arg + 2 * math.pi * k) / b
            soluciones.extend([sol1, sol2])

    elif opcion == "6":  # Tangente
        a, b = coef["a"], coef["b"]
        if abs(a) < 1e-12 or abs(b) < 1e-12:
            return []
        arg = math.atan(val_y / a)
        for k in range(-2, 3):
            sol = (arg + math.pi * k) / b
            soluciones.append(sol)

    # Eliminar duplicados y ordenar
    soluciones_unicas = []
    for s in sorted(soluciones):
        if not any(abs(s - existente) < 1e-6 for existente in soluciones_unicas):
            soluciones_unicas.append(s)

    return soluciones_unicas[:max_soluciones]


# ====================== PROGRAMA PRINCIPAL ======================
def main():
    print("=" * 60)
    print("      SISTEMA DE FUNCIONES Y BIBLIOTECA ARCHIVO")
    print("=" * 60)
    print("1. Resolver y archivar una NUEVA función")
    print("2. Consultar y graficar una función GUARDADA")

    accion = leer_opcion("\nElige una opción (1 o 2): ", ["1", "2"])

    opcion = ""
    etiqueta = ""
    coef = {}
    x_puntos = []
    y_puntos = []
    pasos = []

    # -------------------- NUEVA FUNCIÓN --------------------
    if accion == "1":
        print("\n--- TIPO DE FUNCIÓN ---")
        print("1. Lineal:     y = mx + b")
        print("2. Cuadrática: y = ax² + bx + c")
        print("3. Cúbica:     y = ax³ + bx² + cx + d")
        print("4. Seno:       y = a · sen(bx)")
        print("5. Coseno:     y = a · cos(bx)")
        print("6. Tangente:   y = a · tan(bx)")

        opcion = leer_opcion("\nElige el tipo de función (1-6): ", ["1", "2", "3", "4", "5", "6"])

        print("\n¿Qué dato conoces?")
        print("A. Tengo los valores de X (calcular Y)")
        print("B. Solo tengo los valores de Y (calcular X)")
        modo = leer_opcion("Elige A o B: ", ["A", "B"])

        pasos.append("=" * 60)
        pasos.append("      PROCEDIMIENTO DE RESOLUCIÓN DEL PROBLEMA")
        pasos.append("=" * 60)

        # --- Coeficientes ---
        if opcion == "1":
            m = leer_float("Ingresa el valor de m: ")
            b = leer_float("Ingresa el valor de b: ")
            coef = {"m": m, "b": b}
            etiqueta = f"y = {m}x + {b}"
            pasos.append("\nPASO 1: Definición de la función (Lineal)")
            pasos.append("  • Fórmula general: y = m·x + b")
            pasos.append(f"  • Función sustituida: {etiqueta}")

        elif opcion == "2":
            a = leer_float("Ingresa el valor de a: ")
            b = leer_float("Ingresa el valor de b: ")
            c = leer_float("Ingresa el valor de c: ")
            coef = {"a": a, "b": b, "c": c}
            etiqueta = f"y = {a}x² + {b}x + {c}"
            pasos.append("\nPASO 1: Definición de la función (Cuadrática)")
            pasos.append("  • Fórmula general: y = a·x² + b·x + c")
            pasos.append(f"  • Función sustituida: {etiqueta}")

        elif opcion == "3":
            a = leer_float("Ingresa el valor de a: ")
            b = leer_float("Ingresa el valor de b: ")
            c = leer_float("Ingresa el valor de c: ")
            d = leer_float("Ingresa el valor de d: ")
            coef = {"a": a, "b": b, "c": c, "d": d}
            etiqueta = f"y = {a}x³ + {b}x² + {c}x + {d}"
            pasos.append("\nPASO 1: Definición de la función (Cúbica)")
            pasos.append("  • Fórmula general: y = a·x³ + b·x² + c·x + d")
            pasos.append(f"  • Función sustituida: {etiqueta}")

        else:  # Trigonométricas
            a = leer_float("Ingresa la amplitud (a): ")
            b = leer_float("Ingresa la frecuencia (b): ")
            coef = {"a": a, "b": b}
            nombres = {"4": ("Seno", "sen"), "5": ("Coseno", "cos"), "6": ("Tangente", "tan")}
            nombre, abrev = nombres[opcion]
            etiqueta = f"y = {a} · {abrev}({b}x)"
            pasos.append(f"\nPASO 1: Definición de la función (Trigonométrica {nombre})")
            pasos.append(f"  • Fórmula general: y = a · {abrev}(b·x)")
            pasos.append(f"  • Función sustituida: {etiqueta}")

        # --- Evaluación ---
        cantidad = leer_entero("\n¿Cuántos puntos deseas evaluar? (1-15): ", 1, 15)
        pasos.append("\nPASO 2: Evaluación y verificación de la fórmula")

        if modo == "A":  # X → Y
            pasos.append("  • Método: Sustitución directa de X en la función.")
            for i in range(cantidad):
                val_x = leer_float(f"Ingresa el valor {i+1} de X: ")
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
                    des = f"y = {coef['a']} · {['sen','cos','tan'][int(opcion)-4]}({coef['b']}·{val_x}) = {round(val_y, 4)}"

                pasos.append(f"  [Dato {i+1}] X = {val_x} → {des}")
                pasos.append(f"     ✓ Verificado: ({round(val_x, 4)}, {round(val_y, 4)})")

        else:  # Y → X
            pasos.append("  • Método: Despeje de X a partir de Y y comprobación.")
            for i in range(cantidad):
                val_y = leer_float(f"Ingresa el valor {i+1} de Y: ")
                soluciones = resolver_x_desde_y(val_y, opcion, coef)

                if not soluciones:
                    pasos.append(f"  [Dato {i+1}] Para Y = {val_y}: No se encontraron soluciones reales.")
                    continue

                pasos.append(f"  [Dato {i+1}] Para Y = {val_y}:")
                for rx in soluciones:
                    x_puntos.append(rx)
                    y_puntos.append(val_y)
                    verif = float(evaluar_funcion(rx, opcion, coef))
                    pasos.append(f"     ✓ x ≈ {round(rx, 4)} → Comprobación y ≈ {round(verif, 4)}")

        if not x_puntos:
            print("\n".join(pasos))
            print("\n⚠ No se generaron puntos reales para graficar.")
            return

        # Ordenar por X
        puntos_ordenados = sorted(zip(x_puntos, y_puntos))
        x_puntos = [p[0] for p in puntos_ordenados]
        y_puntos = [p[1] for p in puntos_ordenados]

        pasos.append("\nPASO 3: Tabulación final ordenada (de menor a mayor en X)")
        for i, (px, py) in enumerate(zip(x_puntos, y_puntos)):
            pasos.append(f"  • P{i+1}: X = {round(px, 4)}  |  Y = {round(py, 4)}")

        id_guardado = guardar_ejercicio(opcion, etiqueta, modo, coef, x_puntos, y_puntos, pasos)
        print(f"\n[✔] Función archivada en biblioteca con el ID #{id_guardado}")

    # -------------------- CONSULTAR GUARDADA --------------------
    else:
        historial = cargar_historial()
        if not historial:
            print("\n[!] La biblioteca está vacía. Aún no has guardado funciones.")
            return

        print("\n" + "=" * 60)
        print("           BIBLIOTECA DE FUNCIONES GUARDADAS")
        print("=" * 60)
        for item in historial:
            print(f"ID #{item['id']:02d} | {item['fecha']} | {item['funcion']} | Modo: {item['modo']}")
        print("=" * 60)

        while True:
            try:
                id_sel = int(input("\nIngresa el ID de la función que deseas abrir: ").strip())
                registro = next((item for item in historial if item["id"] == id_sel), None)
                if registro:
                    break
                print("  ⚠ ID no encontrado.")
            except ValueError:
                print("  ⚠ Ingresa un número válido.")

        opcion = registro["opcion"]
        etiqueta = registro["funcion"]
        coef = registro["coeficientes"]
        x_puntos = [p["x"] for p in registro["puntos"]]
        y_puntos = [p["y"] for p in registro["puntos"]]
        pasos = registro["procedimiento"]
        print(f"\n[✔] Cargando ejercicio #{id_sel}: {etiqueta}")

    # -------------------- RANGO DE VISUALIZACIÓN --------------------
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
    else:  # Trigonométricas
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

    # -------------------- MOSTRAR PROCEDIMIENTO --------------------
    texto_completo = "\n".join(pasos)
    print("\n" + texto_completo)

    with open(ARCHIVO_REPORTE, "w", encoding="utf-8") as f:
        f.write(texto_completo)

    # -------------------- CREAR GRÁFICA --------------------
    fig = plt.figure(figsize=(15, 7.5))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.8, 1.2], height_ratios=[1, 1.3])

    ax = fig.add_subplot(gs[:, 0])
    ax_tabla = fig.add_subplot(gs[0, 1])
    ax_pasos = fig.add_subplot(gs[1, 1])

    # Curva
    x_curva = np.linspace(x_min - (x_max - x_min) * 0.3, x_max + (x_max - x_min) * 0.3, 1200)
    ax.plot(x_curva, evaluar_funcion(x_curva, opcion, coef), color="steelblue", linewidth=2, label=etiqueta)
    ax.scatter(x_puntos, y_puntos, color="crimson", s=60, zorder=5, label="Puntos evaluados")

    for i, (px, py) in enumerate(zip(x_puntos, y_puntos)):
        ax.plot([px, px], [0, py], color="gray", linestyle="--", linewidth=0.7, alpha=0.5)
        ax.plot([0, px], [py, py], color="gray", linestyle="--", linewidth=0.7, alpha=0.5)
        ax.annotate(
            f"P{i+1} ({round(px, 2)}, {round(py, 2)})",
            xy=(px, py),
            xytext=(6, 6),
            textcoords="offset points",
            fontsize=8,
            fontweight="bold",
            color="darkred",
            bbox=dict(boxstyle="round,pad=0.25", fc="lightyellow", ec="red", alpha=0.9),
        )

    ax.axhline(0, color="black", linewidth=0.8)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.set_title(f"Gráfica de {etiqueta}", fontweight="bold", fontsize=13)
    ax.set_xlabel("Eje X")
    ax.set_ylabel("Eje Y")
    ax.legend(loc="best")
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)

    # Tabla de resultados
    ax_tabla.axis("off")
    datos_tabla = [[f"P{i+1}", f"{round(px, 4)}", f"{round(py, 4)}"] for i, (px, py) in enumerate(zip(x_puntos, y_puntos))]
    tabla = ax_tabla.table(cellText=datos_tabla, colLabels=["Punto", "X", "Y"], loc="center", cellLoc="center")
    tabla.auto_set_font_size(False)
    tabla.set_fontsize(9)
    tabla.scale(1, 1.4)
    ax_tabla.set_title("Tabla de Resultados", fontweight="bold", fontsize=11)

    # Resumen de pasos
    ax_pasos.axis("off")
    ax_pasos.set_title("Seguimiento y Verificación", fontweight="bold", fontsize=11)
    lineas_visuales = [l for l in pasos if not l.startswith("=") and "PROCEDIMIENTO" not in l]
    texto_pasos = "\n".join(lineas_visuales).strip()
    if len(texto_pasos) > 1800:
        texto_pasos = texto_pasos[:1800] + "\n... (ver reporte completo)"
    ax_pasos.text(
        0.02, 0.98, texto_pasos,
        transform=ax_pasos.transAxes,
        fontsize=7.5,
        verticalalignment="top",
        family="monospace",
        bbox=dict(boxstyle="round,pad=0.5", fc="#f8f9fa", ec="#ced4da"),
    )

    plt.tight_layout()

    # Guardar la gráfica
    plt.savefig(ARCHIVO_GRAFICA, dpi=200, bbox_inches="tight")
    print(f"\n[✔] Gráfica guardada en: {ARCHIVO_GRAFICA}")
    print(f"[✔] Reporte guardado en: {ARCHIVO_REPORTE}")

    # Maximizar la ventana de la gráfica
    mng = plt.get_current_fig_manager()
    try:
        mng.window.state('zoomed')          # Windows
    except Exception:
        try:
            mng.window.showMaximized()     # Qt
        except Exception:
            try:
                mng.resize(*mng.window.maxsize())
            except Exception:
                pass

    # Mostrar de forma interactiva
    print("\n[ℹ] Abriendo gráfica interactiva maximizada... (cierra la ventana para continuar)")
    plt.show()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nPrograma interrumpido por el usuario.")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")