import random
print ("comienzo")
cuenta_cinco = 0
for i in range (120):
    dado = random.randrange(1, 10)
    print (f"Tirada {i + 1}: {dado} ")
    if dado == 5:
        cuenta_cinco += 1
if cuenta_cinco > 0:
    print ("¡Felicidades! Sacaste un 5 en alguna de las tiradas.")
else:
    print ("No sacaste un 5 en ninguna de las tiradas.")
if cuenta_cinco == 0:
    print("No sacaste un 5 en ninguna de las tiradas.")
else:
    print(f"En total ha(n) salido {cuenta_cinco} cinco(s).")
print ("Final del bucle")