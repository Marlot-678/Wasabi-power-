import math
import matplotlib.pyplot as plt
import numpy as np

print("--- GRAFICADORA DE FUNCIONES ---")
print("1. Lineal:     y = mx + b")
print("2. Cuadrática: y = ax² + bx + c")
print("3. Cúbica:     y = ax³ + bx² + cx + d")
print("4. Seno:       y = a * sen(bx)")
print("5. Coseno:     y = a * cos(bx)")
print("6. Tangente:   y = a * tan(bx)")

opcion = input("\nElige el tipo de función (1-6): ")

if opcion not in ["1", "2", "3", "4", "5", "6"]:
  print("Opción no válida.")
  exit()

print("\n¿Qué dato conoces?")
print("A. Tengo los valores de X (calcular Y)")
print("B. Solo tengo los valores de Y (calcular X)")
modo = input("Elige A o B: ").strip().upper()

if modo not in ["A", "B"]:
  print("Modo no válido.")
  exit()

# 1. Pedir coeficientes de la función elegida
if opcion == "1":
  m = float(input("Ingresa el valor de m: "))
  b = float(input("Ingresa el valor de b: "))
  etiqueta = f"y = {m}x + {b}"

elif opcion == "2":
  a = float(input("Ingresa el valor de a: "))
  b = float(input("Ingresa el valor de b: "))
  c = float(input("Ingresa el valor de c: "))
  etiqueta = f"y = {a}x² + {b}x + {c}"

elif opcion == "3":
  a = float(input("Ingresa el valor de a: "))
  b = float(input("Ingresa el valor de b: "))
  c = float(input("Ingresa el valor de c: "))
  d = float(input("Ingresa el valor de d: "))
  etiqueta = f"y = {a}x³ + {b}x² + {c}x + {d}"

elif opcion in ["4", "5", "6"]:
  a = float(input("Ingresa la amplitud (a): "))
  b = float(input("Ingresa la frecuencia (b): "))
  if opcion == "4":
    etiqueta = f"y = {a} * sen({b}x)"
  elif opcion == "5":
    etiqueta = f"y = {a} * cos({b}x)"
  elif opcion == "6":
    etiqueta = f"y = {a} * tan({b}x)"

x_puntos = []
y_puntos = []


# Función matemática centralizada para evaluar cualquier arreglo X
def evaluar_funcion(x_arr):
  if opcion == "1":
    return m * x_arr + b
  elif opcion == "2":
    return a * (x_arr**2) + b * x_arr + c
  elif opcion == "3":
    return a * (x_arr**3) + b * (x_arr**2) + c * x_arr + d
  elif opcion == "4":
    return a * np.sin(b * x_arr)
  elif opcion == "5":
    return a * np.cos(b * x_arr)
  elif opcion == "6":
    y_arr = a * np.tan(b * x_arr)
    y_arr[:-1][np.abs(np.diff(y_arr)) > 10] = np.nan
    return y_arr


# ==========================================
# MODO A: Se conoce X, se calcula Y
# ==========================================
if modo == "A":
  for i in range(5):
    val_x = float(input(f"Ingresa el valor {i + 1} de X: "))
    val_y = float(evaluar_funcion(np.array([val_x]))[0])
    x_puntos.append(val_x)
    y_puntos.append(val_y)

# ==========================================
# MODO B: Solo se conoce Y, se calcula X
# ==========================================
elif modo == "B":
  for i in range(5):
    val_y = float(input(f"Ingresa el valor {i + 1} de Y: "))

    if opcion == "1":
      if m == 0:
        print("  -> Error: m no puede ser 0 para despejar X.")
      else:
        x_puntos.append((val_y - b) / m)
        y_puntos.append(val_y)

    elif opcion == "2":
      raices = np.roots([a, b, c - val_y])
      reales = [r.real for r in raices if np.isclose(r.imag, 0)]
      if not reales:
        print(f"  -> No hay solución real en X para Y = {val_y}")
      for rx in reales:
        x_puntos.append(rx)
        y_puntos.append(val_y)

    elif opcion == "3":
      raices = np.roots([a, b, c, d - val_y])
      reales = [r.real for r in raices if np.isclose(r.imag, 0)]
      for rx in reales:
        x_puntos.append(rx)
        y_puntos.append(val_y)

    elif opcion == "4":
      if a == 0 or abs(val_y / a) > 1:
        print("  -> Sin solución: Y/a debe estar entre -1 y 1 para Seno.")
      else:
        x_puntos.append(math.asin(val_y / a) / b)
        y_puntos.append(val_y)

    elif opcion == "5":
      if a == 0 or abs(val_y / a) > 1:
        print("  -> Sin solución: Y/a debe estar entre -1 y 1 para Coseno.")
      else:
        x_puntos.append(math.acos(val_y / a) / b)
        y_puntos.append(val_y)

    elif opcion == "6":
      if a == 0 or b == 0:
        print("  -> Error: a y b no pueden ser 0.")
      else:
        x_puntos.append(math.atan(val_y / a) / b)
        y_puntos.append(val_y)

# Mostrar tabla de resultados obtenidos
if len(x_puntos) == 0:
  print("\nNo se encontraron puntos reales para graficar.")
  exit()

puntos_ordenados = sorted(zip(x_puntos, y_puntos))
x_puntos = [p[0] for p in puntos_ordenados]
y_puntos = [p[1] for p in puntos_ordenados]

print("\nTabla de resultados obtenidos:")
for i in range(len(x_puntos)):
  print(f"X = {round(x_puntos[i], 4)}  |  Y = {round(y_puntos[i], 4)}")

# ==========================================
# CALCULAR ENCUADRE INICIAL SEGÚN LA FUNCIÓN
# ==========================================
if opcion == "1":
  x_min = min(x_puntos) - 2
  x_max = max(x_puntos) + 2

elif opcion == "2":
  x_centro = -b / (2 * a) if a != 0 else np.mean(x_puntos)
  radio = max([abs(x - x_centro) for x in x_puntos]) + 1.5
  x_min, x_max = x_centro - radio, x_centro + radio

elif opcion == "3":
  x_centro = -b / (3 * a) if a != 0 else np.mean(x_puntos)
  radio = max([abs(x - x_centro) for x in x_puntos]) + 1.5
  x_min, x_max = x_centro - radio, x_centro + radio

elif opcion in ["4", "5", "6"]:
  periodo = (2 * math.pi) / abs(b) if b != 0 else 2 * math.pi
  x_min = min(min(x_puntos) - 1, -periodo)
  x_max = max(max(x_puntos) + 1, periodo)

# Calcular límites verticales iniciales
x_vista = np.linspace(x_min, x_max, 500)
y_vista = evaluar_funcion(x_vista)

if opcion == "6":
  limite_y = max(abs(a) * 4, max([abs(y) for y in y_puntos]) + 2)
  y_min, y_max = -limite_y, limite_y
else:
  y_min = min(np.nanmin(y_vista), min(y_puntos), 0) - 2
  y_max = max(np.nanmax(y_vista), max(y_puntos), 0) + 2

# ==========================================
# DIBUJAR CON CONTINUIDAD INFINITA
# ==========================================
fig, ax = plt.subplots()

# Generar la línea con un margen extra del 50% para que siempre toque los bordes
ancho_inicial = x_max - x_min
x_curva = np.linspace(
    x_min - ancho_inicial * 0.5, x_max + ancho_inicial * 0.5, 1000
)
(linea_funcion,) = ax.plot(
    x_curva, evaluar_funcion(x_curva), color="blue", label=etiqueta
)

ax.scatter(x_puntos, y_puntos, color="red", zorder=5, label="Puntos calculados")
ax.axhline(0, color="black", linewidth=0.8)
ax.axvline(0, color="black", linewidth=0.8)

# Fijar exactamente la ventana visible para eliminar espacios en blanco en los extremos
ax.set_xlim(x_min, x_max)
ax.set_ylim(y_min, y_max)

# Evento para recalcular la línea infinitamente al mover o hacer zoom
def extender_al_infinito(event_ax):
  lim_izq, lim_der = event_ax.get_xlim()
  rango = lim_der - lim_izq
  nuevo_x = np.linspace(lim_izq - rango * 0.5, lim_der + rango * 0.5, 1000)
  linea_funcion.set_data(nuevo_x, evaluar_funcion(nuevo_x))
  event_ax.figure.canvas.draw_idle()

ax.callbacks.connect("xlim_changed", extender_al_infinito)
ax.set_title("Gráfica de la función")
ax.set_xlabel("Valores de X")
ax.set_ylabel("Valores de Y")
ax.grid(True)
ax.legend()
plt.show()