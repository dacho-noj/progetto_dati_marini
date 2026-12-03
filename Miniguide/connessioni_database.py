import sqlite3                                                                  #<--- Importa sqlite3 per le funzioni dei database
                                                                                        
conn = sqlite3.connect("esempio.db")                                            #<--- Afferma che la connessione avviene al dataabse "esempio.db", se non esiste lo crea
cursor = conn.cursor()
cursor.execute()                                                                #<--- All'interno delle parentesi si eseguono le query e azioni puntate al database ( CREATE, INSERT, SELECT )

conn.commit()                                                                   #<--- Committa tutte le azioni nel database, senza questo è come non aver eseguito nessuna query
conn.close()                                                                    #<--- Conferma le azioni nel database e chiude la connessione ( dopo questo comando non è possibile eseguire altre azioni sul databse finché non si riapre il database )