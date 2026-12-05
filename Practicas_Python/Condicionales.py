import math

ValoresdeEntrada = input("Ingrese los valores de entrada separados por comas: ")
valores = math.fsum([float(x) for x in str(ValoresdeEntrada).split(",")])
Totaldevalores = math.fsum([valores])
print("El total de valores es:", Totaldevalores)

Condicional = float(input("Ingrese un valor para comparar con el total: "))
if math.fsum([Totaldevalores, -float(Condicional)]) > 0:
    print("El total de valores es mayor que el primer valor ingresado.")
else:
    print("El total de valores es menor o igual al primer valor ingresado.")

Condicional2 = float(input("Ingrese otro valor para comparar con el total: "))
if math.fsum([Totaldevalores, -float(Condicional2)]) < 0:
    print("El total de valores es menor que el segundo valor ingresado.")
else:
    print("El total de valores es mayor o igual al segundo valor ingresado.")

Operacion1 = input("Ingrese una operación (suma, resta, multiplicación, división, potencia, raíz): ")

if Operacion1 == "suma":
    Resultado1 = math.fsum([Totaldevalores, float(Condicional), float(Condicional2)])
    print("El resultado de la suma es:", Resultado1)
elif Operacion1 == "resta":
    Resultado1 = math.fsum([Totaldevalores, -float(Condicional), -float(Condicional2)])
    print("El resultado de la resta es:", Resultado1)
elif Operacion1 == "multiplicación":
    Resultado1 = math.prod([Totaldevalores, float(Condicional), float(Condicional2)])
    print("El resultado de la multiplicación es:", Resultado1)
elif Operacion1 == "división":
    if float(Condicional) != 0 and float(Condicional2) != 0:
        Resultado1 = math.trunc(math.fsum([Totaldevalores, -float(Condicional), -float(Condicional2)]))
        print("El resultado de la división es:", Resultado1)
    else:
        print("Error: No se puede dividir entre cero.")
elif Operacion1 == "potencia":
    Resultado1 = math.pow(Totaldevalores, float(Condicional) + float(Condicional2))
    print("El resultado de la potencia es:", Resultado1)
elif Operacion1 == "raíz":
    Resultado1 = Totaldevalores + float(Condicional) + float(Condicional2)
    if Totaldevalores >= 0:
        Resultado2 = math.sqrt(Resultado1)
        print("La raíz cuadrada es:", Resultado2)
    else:
        print("No se puede calcular la raíz cuadrada real de un número negativo.")
else: 
     print("Operación no válida. Por favor, ingrese una operación válida.")

(Condicional3) = float(input("Ingresar un tercer valor menor que Resultado"))
if (Condicional3) < Resultado1:
    print("El tercer valor ingresado es menor que el resultado de la operación.")
elif (Condicional3) == Resultado1:
    print("El tercer valor ingresado es igual al resultado de la operación.")
else: 
    if (Condicional3) > Resultado1:
     print("El tercer valor ingresado es mayor que el resultado de la operación.")

ValoresdeEntrada2= input("Ingrese los valores de entrada separados por comas: ")
(Condicional4) = math.fsum([float(x) for x in str(ValoresdeEntrada2).split(",")])
if (Condicional4) < Resultado1:
    print("El total de valores ingresados es menor que el resultado de la operación.")
elif (Condicional4) == Resultado1:
    print("El total de valores ingresados es igual al resultado de la operación.")
else:
    if (Condicional4) > Resultado1:
        print("El total de valores ingresados es mayor que el resultado de la operación.")


