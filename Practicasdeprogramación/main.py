from math import pi
PI = pi
Valores: list[float] = [PI, 50, 30, 22.2]
print("Agregando 0 a cada valor de la lista")
for i in range(len(Valores)):
    Valores[i] += 0
print(Valores)
Ingresar = (Valores)
verdaderos = [] 
falsos = []
for valor in Valores:
    if valor % 1 == 0:
        falsos.append(valor)      # Termina en .5
    else:
        verdaderos.append(valor)  # No termina en .5
print("True:", verdaderos)
print("False:", falsos)
