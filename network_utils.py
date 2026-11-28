import socket

def get_local_ip():

    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:

#_________________________________________________________________________________________________

        # Si "connette" a un IP fittizio esterno (10.255.255.255). 
        # Non invia dati reali, ma costringe il sistema operativo a scegliere 
        # quale interfaccia di rete (Wi-Fi o LAN) usare per uscire.

#_________________________________________________________________________________________________
        
        s.connect(('10.255.255.255', 1))
    
        ip = s.getsockname()[0] # Estrae l'indirizzo IP locale assegnato a questa macchina dalla scheda di rete
    except Exception:

        ip = '127.0.0.1'    # Se qualcosa va storto (es. assenza totale di rete), usa il localhost di fallback
    finally:

        s.close()   # Assicura la chiusura del socket in ogni caso per liberare la memoria
    
    return ip  # Restituisce l'indirizzo IP trovato