conn = None          # Usato dal server per la connessione attiva
client_socket = None # Usato dal client per connettersi al server

SECRET_KEY = b"MIA_APP_SEGRETA_DISCOVER"  # La "parola d'ordine" in byte
UDP_PORT = 5001                             # Porta dedicata alla ricerca automatica
TCP_PORT = 5000                             # Porta dedicata alla chat/comunicazione vera