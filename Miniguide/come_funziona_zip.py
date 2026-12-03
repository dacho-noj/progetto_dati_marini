prima_lista = ["Uno", "Due", "Tre"]           #<--- Prima Lista
seconda_lista = [1, 2, 3]                     #<--- Seconda Lista
zippa_1 = zip(prima_lista, seconda_lista)     #<--- Zippiamo le due liste, zippa ora è una tuple

print(zippa_1)                                #<--- Restituisce l'oggetto in memoria
print(tuple(zippa_1))                         #<--- Restituisce la tupla con i dati reali delle liste



terza_lista = ["Uno", "Due", "Tre", "Quattro"]
quarta_lista = [1, 2, 3]
zippa_2 = zip(terza_lista, quarta_lista)

print(tuple(zippa_2))                         #<--- Restituisce la tupla, ma non include "Quattro" (('Uno', 1), ('Due', 2), ('Tre', 3))                        



quinta_lista = ["Uno", "Due", "Tre", "Quattro"]
sesta_lista = [1, 2, 3]
zippa_3 = zip(quinta_lista, sesta_lista)

for x in zippa_3:                             #<--- Itera per tutti gli elementi in zippa_3   
    print(f"Ciclo for: {x}")                  #<--- Stampa a turno tutti gli elementi in zippa_3 ( "Quattro" escluso )



#Alternativamente, possiamo zippare dentro il ciclo for:
for x in zip(quinta_lista, sesta_lista):
    print(f"Zip dentro al for: {x}")



#Per renderlo ancora più leggibile ( senza parentesi e specificando cosa si stampa )
for stringa, intero in zip(quinta_lista, sesta_lista):
    print(f"Alta leggibilità!!  Stringa: {stringa}  |  Intero: {intero}") #<--- Stampa Stringa: Uno  |  Intero: 1 e gli altri valori allo stesso modo