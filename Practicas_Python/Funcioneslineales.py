import math 
import matplotlib.pyplot as plt  
import numpy as np

# Crear listas para guardar los valores
x = []
y = []

print("GRAFICADORA DE LA FUNCION Y = 2x + 1")

# Solicitar 5 valores
for i in range(5):
    numero = float(input(f"Ingresa el valor {i + 1} de X: "))

    resultado = 2 * numero + 3

    x.append(numero)
    y.append(resultado)

# Mostrar resultados
print("\nTabla de resultados:")
for i in range(5):
    print(f"X = {x[i]}  |  Y = {y[i]}")

# Crear gráfica
plt.plot(x, y, marker="o", color="blue", label="Y = 2X + 3")

plt.title("Gráfica de una función lineal")
plt.xlabel("Valores de X")
plt.ylabel("Valores de Y")
plt.grid(True)
plt.legend()

plt.show()
