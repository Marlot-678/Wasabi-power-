import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import json
import os
import sys
from datetime import datetime

ARCHIVO_DB = "historial_funciones.json"
ARCHIVO_REPORTE = "reporte_procedimiento.txt"
ARCHIVO_GRAFICA = "grafica_funcion.png"


def cargar_historial():
    if not os.path.exists(ARCHIVO_DB):
        return []
    with open(ARCHIVO_DB, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def guardar_ejercicio(tipo_opcion, etiqueta, modo, coeficientes, x_puntos, y_puntos, pasos):
    historial = cargar_historial()
    nuevo_id = len(historial) + 1
    registro = {
        "id": nuevo_id,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "opcion": tipo_opcion,
        "funcion": etiqueta,
        "modo": "X -> Y" if modo == "A" else "Y -> X",
        "coeficientes": coeficientes,
        "puntos": [{"x": round(x, 6), "y": round(y, 6)} for x, y in zip(x_puntos, y_puntos)],
        "procedimiento": pasos,
    }
    historial.append(registro)
    with open(ARCHIVO_DB, "w", encoding="utf-8") as f:
        json.dump(historial, f, indent=4, ensure_ascii=False)
    return nuevo_id


def evaluar_funcion(x_arr, opcion, m, a, b, c, d):
    if opcion == "1":
        return m * x_arr + b
    if opcion == "2":
        return a * (x_arr**2) + b * x_arr + c
    if opcion == "3":
        return a * (x_arr**3) + b * (x_arr**2) + c * x_arr + d
    if opcion == "4":
        return a * np.sin(b * x_arr)
    if opcion == "5":
        return a * np.cos(b * x_arr)
    if opcion == "6":
        y_arr = a * np.tan(b * x_arr)
        y_arr = np.asarray(y_arr, dtype=float)
        y_arr[np.abs(y_arr) > 1e3] = np.nan
        return y_arr
    raise ValueError("Opción de función no válida")


def leer_float(mensaje):
    return float(input(mensaje).strip())


def main():
    print("====================================================")
    print("      SISTEMA DE FUNCIONES Y BIBLIOTECA ARCHIVO     ")
    print("====================================================")

    print("1. Resolver y archivar una NUEVA función")
    print("2. Consultar y graficar una función GUARDADA")
    accion = input("\nElige una opción (1 o 2): ").strip()

    if accion not in ["1", "2"]:
        print("Opción no válida.")
        sys.exit(1)

    opcion = ""
    etiqueta = ""
    m = a = b = c = d = 0.0
    x_puntos = []
    y_puntos = []
    pasos = []

    if accion == "1":
        print("\n--- TIPO DE FUNCIÓN ---")
        print("1. Lineal: y = mx + b")
        print("2. Cuadrática: y = ax² + bx + c")
        print("3. Cúbica: y = ax³ + bx² + cx + d")
        print("4. Seno: y = a * sen(bx)")
        print("5. Coseno: y = a * cos(bx)")
        print("6. Tangente: y = a * tan(bx)")

        opcion = input("\nElige el tipo de función (1-6): ").strip()
        if opcion not in ["1", "2", "3", "4", "5", "6"]:
            print("Opción no válida.")
            sys.exit(1)

        print("\n¿Qué dato conoces?")
        print("A. Tengo los valores de X (calcular Y)")
        print("B. Solo tengo los valores de Y (calcular X)")
        modo = input("Elige A o B: ").strip().upper()
        if modo not in ["A", "B"]:
            print("Modo no válido.")
            sys.exit(1)

        pasos.append("====================================================")
        pasos.append("      PROCEDIMIENTO DE RESOLUCIÓN DEL PROBLEMA      ")
        pasos.append("====================================================")

        coeficientes_dict = {}

        if opcion == "1":
            m = leer_float("Ingresa el valor de m: ")
            b = leer_float("Ingresa el valor de b: ")
            etiqueta = f"y = {m}x + {b}"
            coeficientes_dict = {"m": m, "b": b}
            pasos.append("\nPASO 1: Definición de la función (Lineal)")
            pasos.append("  • Fórmula general: y = m·x + b")
            pasos.append(f"  • Función sustituida: {etiqueta}")
        elif opcion == "2":
            a = leer_float("Ingresa el valor de a: ")
            b = leer_float("Ingresa el valor de b: ")
            c = leer_float("Ingresa el valor de c: ")
            etiqueta = f"y = {a}x² + {b}x + {c}"
            coeficientes_dict = {"a": a, "b": b, "c": c}
            pasos.append("\nPASO 1: Definición de la función (Cuadrática)")
            pasos.append("  • Fórmula general: y = a·x² + b·x + c")
            pasos.append(f"  • Función sustituida: {etiqueta}")
        elif opcion == "3":
            a = leer_float("Ingresa el valor de a: ")
            b = leer_float("Ingresa el valor de b: ")
            c = leer_float("Ingresa el valor de c: ")
            d = leer_float("Ingresa el valor de d: ")
            etiqueta = f"y = {a}x³ + {b}x² + {c}x + {d}"
            coeficientes_dict = {"a": a, "b": b, "c": c, "d": d}
            pasos.append("\nPASO 1: Definición de la función (Cúbica)")
            pasos.append("  • Fórmula general: y = a·x³ + b·x² + c·x + d")
            pasos.append(f"  • Función sustituida: {etiqueta}")
        else:
            a = leer_float("Ingresa la amplitud (a): ")
            b = leer_float("Ingresa la frecuencia (b): ")
            coeficientes_dict = {"a": a, "b": b}
            if opcion == "4":
                etiqueta, f_gen, nombre_f = f"y = {a} * sen({b}x)", "y = a · sen(b·x)", "Seno"
            elif opcion == "5":
                etiqueta, f_gen, nombre_f = f"y = {a} * cos({b}x)", "y = a · cos(b·x)", "Coseno"
            else:
                etiqueta, f_gen, nombre_f = f"y = {a} * tan({b}x)", "y = a · tan(b·x)", "Tangente"
            pasos.append(f"\nPASO 1: Definición de la función (Trigonométrica {nombre_f})")
            pasos.append(f"  • Fórmula general: {f_gen}")
            pasos.append(f"  • Función sustituida: {etiqueta}")

        pasos.append("\nPASO 2: Evaluación y verificación de la fórmula")

        if modo == "A":
            pasos.append("  • Método: Sustitución directa de X en la función.")
            for i in range(5):
                val_x = leer_float(f"Ingresa el valor {i + 1} de X: ")
                if opcion == "1":
                    val_y = m * val_x + b
                    des = f"y = ({m})({val_x}) + ({b}) = {round(val_y, 4)}"
                elif opcion == "2":
                    val_y = a * (val_x**2) + b * val_x + c
                    des = f"y = ({a})({val_x})² + ({b})({val_x}) + ({c}) = {round(val_y, 4)}"
                elif opcion == "3":
                    val_y = a * (val_x**3) + b * (val_x**2) + c * val_x + d
                    des = f"y = ({a})({val_x})³ + ({b})({val_x})² + ({c})({val_x}) + ({d}) = {round(val_y, 4)}"
                elif opcion == "4":
                    val_y = a * math.sin(b * val_x)
                    des = f"y = {a}·sen({b}·{val_x}) = {round(val_y, 4)}"
                elif opcion == "5":
                    val_y = a * math.cos(b * val_x)
                    des = f"y = {a}·cos({b}·{val_x}) = {round(val_y, 4)}"
                else:
                    val_y = a * math.tan(b * val_x)
                    des = f"y = {a}·tan({b}·{val_x}) = {round(val_y, 4)}"

                x_puntos.append(val_x)
                y_puntos.append(val_y)
                pasos.append(f"  [Dato {i+1}] X = {val_x} -> {des}")
                pasos.append(f"     ✓ Verificado: ({round(val_x, 4)}, {round(val_y, 4)})")

        else:
            pasos.append("  • Método: Despeje de X a partir de Y y comprobación.")
            for i in range(5):
                val_y = leer_float(f"Ingresa el valor {i + 1} de Y: ")
                pasos.append(f"  [Dato {i+1}] Para Y = {val_y}:")
                if opcion == "1" and m != 0:
                    rx = (val_y - b) / m
                    x_puntos.append(rx)
                    y_puntos.append(val_y)
                    pasos.append(f"     Despeje: x = ({val_y} - {b}) / {m} = {round(rx, 4)}")
                    pasos.append(f"     ✓ Comprobación: {m}({round(rx, 4)}) + {b} = {round(m * rx + b, 4)}")
                elif opcion == "2":
                    raices = np.roots([a, b, c - val_y])
                    for r in raices:
                        if np.isclose(r.imag, 0):
                            rx = r.real
                            x_puntos.append(rx)
                            y_puntos.append(val_y)
                            verif = a * (rx**2) + b * rx + c
                            pasos.append(f"     ✓ x = {round(rx, 4)} -> Comprobación y = {round(verif, 4)}")
                elif opcion == "3":
                    raices = np.roots([a, b, c, d - val_y])
                    for r in raices:
                        if np.isclose(r.imag, 0):
                            rx = r.real
                            x_puntos.append(rx)
                            y_puntos.append(val_y)
                            verif = a * (rx**3) + b * (rx**2) + c * rx + d
                            pasos.append(f"     ✓ x = {round(rx, 4)} -> Comprobación y = {round(verif, 4)}")
                elif opcion == "4" and a != 0 and b != 0 and abs(val_y / a) <= 1:
                    rx = math.asin(val_y / a) / b
                    x_puntos.append(rx)
                    y_puntos.append(val_y)
                    pasos.append(f"     ✓ x = {round(rx, 4)} -> Comprobación y = {round(a * math.sin(b * rx), 4)}")
                elif opcion == "5" and a != 0 and b != 0 and abs(val_y / a) <= 1:
                    rx = math.acos(val_y / a) / b
                    x_puntos.append(rx)
                    y_puntos.append(val_y)
                    pasos.append(f"     ✓ x = {round(rx, 4)} -> Comprobación y = {round(a * math.cos(b * rx), 4)}")
                elif opcion == "6" and a != 0 and b != 0:
                    rx = math.atan(val_y / a) / b
                    x_puntos.append(rx)
                    y_puntos.append(val_y)
                    pasos.append(f"     ✓ x = {round(rx, 4)} -> Comprobación y = {round(a * math.tan(b * rx), 4)}")

        if len(x_puntos) == 0:
            print("\n".join(pasos))
            print("\nNo se encontraron puntos reales para graficar.")
            sys.exit(0)

        puntos_ordenados = sorted(zip(x_puntos, y_puntos))
        x_puntos = [p[0] for p in puntos_ordenados]
        y_puntos = [p[1] for p in puntos_ordenados]

        pasos.append("\nPASO 3: Tabulación final ordenada (de menor a mayor en X)")
        for i in range(len(x_puntos)):
            pasos.append(f"  • P{i+1}: X = {round(x_puntos[i], 4)}  |  Y = {round(y_puntos[i], 4)}")

        id_guardado = guardar_ejercicio(
            opcion, etiqueta, modo, coeficientes_dict, x_puntos, y_puntos, pasos
        )
        print(f"\n[✔] Función archivada en biblioteca con el ID #{id_guardado}")

    else:
        historial = cargar_historial()
        if not historial:
            print("\n[!] La biblioteca está vacía. Aún no has guardado funciones.")
            sys.exit(0)

        print("\n====================================================")
        print("           BIBLIOTECA DE FUNCIONES GUARDADAS        ")
        print("====================================================")
        for item in historial:
            print(f"ID #{item['id']} | {item['fecha']} | {item['funcion']} | Modo: {item['modo']}")
        print("====================================================")

        try:
            id_sel = int(input("\nIngresa el ID de la función que deseas abrir: ").strip())
        except ValueError:
            print("ID no válido.")
            sys.exit(1)

        registro = next((item for item in historial if item["id"] == id_sel), None)
        if not registro:
            print("ID no encontrado.")
            sys.exit(1)

        opcion = registro["opcion"]
        etiqueta = registro["funcion"]
        coef = registro["coeficientes"]
        m = coef.get("m", 0.0)
        a = coef.get("a", 0.0)
        b = coef.get("b", 0.0)
        c = coef.get("c", 0.0)
        d = coef.get("d", 0.0)
        x_puntos = [p["x"] for p in registro["puntos"]]
        y_puntos = [p["y"] for p in registro["puntos"]]
        pasos = registro["procedimiento"]
        print(f"\n[✔] Cargando ejercicio #{id_sel}: {etiqueta}")

    if opcion == "1":
        x_min, x_max = min(x_puntos) - 2, max(x_puntos) + 2
    elif opcion == "2":
        x_centro = -b / (2 * a) if a != 0 else np.mean(x_puntos)
        radio = max([abs(x - x_centro) for x in x_puntos]) + 1.5
        x_min, x_max = x_centro - radio, x_centro + radio
    elif opcion == "3":
        x_centro = -b / (3 * a) if a != 0 else np.mean(x_puntos)
        radio = max([abs(x - x_centro) for x in x_puntos]) + 1.5
        x_min, x_max = x_centro - radio, x_centro + radio
    else:
        periodo = (2 * math.pi) / abs(b) if b != 0 else 2 * math.pi
        x_min = min(min(x_puntos) - 1, -periodo)
        x_max = max(max(x_puntos) + 1, periodo)

    x_vista = np.linspace(x_min, x_max, 500)
    y_vista = evaluar_funcion(x_vista, opcion, m, a, b, c, d)

    if opcion == "6":
        limite_y = max(abs(a) * 4, max([abs(y) for y in y_puntos]) + 2)
        y_min, y_max = -limite_y, limite_y
    else:
        y_min = min(np.nanmin(y_vista), min(y_puntos), 0) - 2
        y_max = max(np.nanmax(y_vista), max(y_puntos), 0) + 2

    texto_completo = "\n".join(pasos)
    print("\n" + texto_completo)

    with open(ARCHIVO_REPORTE, "w", encoding="utf-8") as archivo:
        archivo.write(texto_completo)

    fig = plt.figure(figsize=(15, 7.5))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.8, 1.2], height_ratios=[1, 1.3])

    ax = fig.add_subplot(gs[:, 0])
    ax_tabla = fig.add_subplot(gs[0, 1])
    ax_pasos = fig.add_subplot(gs[1, 1])

    ancho_inicial = x_max - x_min
    x_curva = np.linspace(x_min - ancho_inicial * 0.5, x_max + ancho_inicial * 0.5, 1000)
    (linea_funcion,) = ax.plot(x_curva, evaluar_funcion(x_curva, opcion, m, a, b, c, d), color="blue", label=etiqueta)
    ax.scatter(x_puntos, y_puntos, color="red", zorder=5, label="Puntos evaluados")

    for i, (px, py) in enumerate(zip(x_puntos, y_puntos)):
        ax.plot([px, px], [0, py], color="gray", linestyle="--", linewidth=0.8, alpha=0.6)
        ax.plot([0, px], [py, py], color="gray", linestyle="--", linewidth=0.8, alpha=0.6)
        ax.annotate(
            f"P{i+1} ({round(px, 2)}, {round(py, 2)})",
            xy=(px, py),
            xytext=(6, 6),
            textcoords="offset points",
            fontsize=8.5,
            fontweight="bold",
            color="darkred",
            bbox=dict(boxstyle="round,pad=0.2", fc="lightyellow", ec="red", alpha=0.85),
        )

    ax.annotate(
        f"Intervalo X evaluado: [{round(min(x_puntos), 2)}, {round(max(x_puntos), 2)}]",
        xy=(0.02, 0.03),
        xycoords="axes fraction",
        fontsize=9,
        bbox=dict(boxstyle="round,pad=0.3", fc="aliceblue", ec="steelblue"),
    )

    ax.axhline(0, color="black", linewidth=0.8)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.set_title(f"Gráfica de {etiqueta}", fontweight="bold", fontsize=12)
    ax.set_xlabel("Eje X")
    ax.set_ylabel("Eje Y")
    ax.legend(loc="upper right")
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)

    def extender_al_infinito(event_ax):
        lim_izq, lim_der = event_ax.get_xlim()
        rango = lim_der - lim_izq
        nuevo_x = np.linspace(lim_izq - rango * 0.5, lim_der + rango * 0.5, 1000)
        linea_funcion.set_data(nuevo_x, evaluar_funcion(nuevo_x, opcion, m, a, b, c, d))

    ax.callbacks.connect("xlim_changed", extender_al_infinito)

    ax_tabla.axis("off")
    datos_tabla = [[f"P{i+1}", f"{round(px, 4)}", f"{round(py, 4)}"] for i, (px, py) in enumerate(zip(x_puntos, y_puntos))]
    tabla = ax_tabla.table(
        cellText=datos_tabla,
        colLabels=["Punto", "X", "Y"],
        loc="center",
        cellLoc="center",
    )
    tabla.auto_set_font_size(False)
    tabla.set_fontsize(9)
    tabla.scale(1, 1.35)
    ax_tabla.set_title("Tabla de Resultados", fontweight="bold", fontsize=11)

    ax_pasos.axis("off")
    ax_pasos.set_title("Seguimiento y Verificación", fontweight="bold", fontsize=11)
    lineas_visuales = [l for l in pasos if not l.startswith("===") and "PROCEDIMIENTO DE RESOLUCIÓN" not in l]
    ax_pasos.text(
        0.01,
        0.98,
        "\n".join(lineas_visuales).strip(),
        transform=ax_pasos.transAxes,
        fontsize=7.8,
        verticalalignment="top",
        family="monospace",
        bbox=dict(boxstyle="round,pad=0.5", fc="#f8f9fa", ec="#ced4da"),
    )

    plt.tight_layout()
    plt.savefig(ARCHIVO_GRAFICA, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"\n[✔] Gráfica guardada en: {ARCHIVO_GRAFICA}")


if __name__ == "__main__":
    main()