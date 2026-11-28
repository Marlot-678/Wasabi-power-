from typing import Any


number1 = int(input('Introduce primer numero: '))
number2 = int(input('Introduce segundo numero: '))
resultado= number1 + number2
print(f'La suma de {number1} mas {number2} da como resultado {resultado}')
Condicion: True
(Enunciado): {"Escribe un programa que pida al usuario dos números enteros y muestre la suma de ambos" }
Condicion: False
(Enunciado): {"Solo se debe mostrar la suma si el primer número es mayor que el segundo, de lo contrario, se debe mostrar un mensaje indicando que el primer número no es mayor que el segundo."}
print("El primer número es mayor que el segundo.") 
if number1 > number2:
    print(f'La suma de {number1} mas {number2} da como resultado {resultado}')
else:
    print("El primer número no es mayor que el segundo.")
Nuevaentrada= input("Ingrese un nuevo valor para comparar con el resultado de la suma: ")
if float(Nuevaentrada) > resultado:
    print("El nuevo valor ingresado es mayor que el resultado de la suma.")
else:
    print("El nuevo valor ingresado no es mayor que el resultado de la suma.")
if float(Nuevaentrada) == resultado:
    print("El nuevo valor ingresado es igual al resultado de la suma.")
if float(Nuevaentrada) < resultado:
    print("El nuevo valor ingresado es menor que el resultado de la suma.")
Comparacion= input("Si desea realizar otra comparación, ingrese 'si', de lo contrario, ingrese 'no': ")
Comparacion = Comparacion.lower()
if Comparacion == "si":
    Nuevaentrada2= input("Ingrese otro valor para comparar con el resultado de la suma: ")
    if float(Nuevaentrada2) > resultado:
        print("El nuevo valor ingresado es mayor que el resultado de la suma.")
    else:
        print("El nuevo valor ingresado no es mayor que el resultado de la suma.")
    if float(Nuevaentrada2) == resultado:
        print("El nuevo valor ingresado es igual al resultado de la suma.")
    if float(Nuevaentrada2) < resultado:
        print("El nuevo valor ingresado es menor que el resultado de la suma.")
ResultadoFinal= ("Agrupar los resultados de las comparaciones y mostrar un mensaje final")
if (float(Nuevaentrada) > resultado and float(Nuevaentrada2) > resultado):
    print("Ambos valores ingresados son mayores que el resultado de la suma.")
elif (float(Nuevaentrada) < resultado and float(Nuevaentrada2) < resultado):
    print("Ambos valores ingresados son menores que el resultado de la suma.")
Suma1 = float(Nuevaentrada) + float(Nuevaentrada2)
if (Suma1 > resultado):
    print("La suma de los valores ingresados es mayor que el resultado de la suma.")
if (Suma1 < resultado):
    print("La suma de los valores ingresados es menor que el resultado de la suma.")
if (Suma1 == resultado):
    print("La suma de los valores ingresados es igual al resultado de la suma.")