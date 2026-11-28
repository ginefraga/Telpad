import socket
import threading
import my_vars
from network_utils import get_local_ip

#_______________________________________________________________________________________________
# region Server
#_______________________________________________________________________________________________

def start_discovery_server():
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    udp_socket.bind(('', my_vars.UDP_PORT))
    
    print(f"[DISCOVERY] In ascolto sulla porta UDP {my_vars.UDP_PORT}...")
    
    while True:
        data, addr = udp_socket.recvfrom(1024)
        if data == my_vars.SECRET_KEY:
            server_ip = get_local_ip()
            udp_socket.sendto(server_ip.encode('utf-8'), addr)
            print(f"[DISCOVERY] Richiesta da {addr[0]}. Inviato l'IP: {server_ip}")


def start_server(host="localhost", port=9999, on_status_update=None, on_message_received=None):
    server_ip = get_local_ip()

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server.bind((server_ip, my_vars.TCP_PORT))
        server.listen(1)
    except Exception as e:
        if on_status_update:
            on_status_update(f"Errore bind server: {e}")
        return

    while True:
        if on_status_update:
            on_status_update("In attesa di un client...")
        
        try:
            my_vars.conn, addr = server.accept()
            # Disabilita l'algoritmo di Nagle per azzerare l'input lag sul server
            my_vars.conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except Exception:
            break

        if on_status_update:
            on_status_update(f"Connesso con: {addr}")

        # Uso del makefile per leggere lo stream riga per riga senza intasarsi a 60 FPS
        try:
            with my_vars.conn.makefile('r', encoding='utf-8') as client_file:
                for line in client_file:
                    message = line.strip()
                    if not message:
                        continue
                        
                    if on_message_received:
                        on_message_received(message)
                        
                    if message == "exit":
                        break
        except Exception as e:
            print(f"Errore di connessione nel flusso: {e}")

        if my_vars.conn:
            try:
                my_vars.conn.close()
            except Exception:
                pass
            my_vars.conn = None
        
        if on_status_update:
            on_status_update("Client disconnesso. In attesa di riconnessione...")

    server.close()
    
    if on_status_update:
        on_status_update("Server disconnesso")


def send_server_message(message, on_success=None, on_error=None):
    if hasattr(my_vars, 'conn') and my_vars.conn and message:
        try:
            my_vars.conn.sendall((message + "\n").encode())
            if on_success:
                on_success(message)
        except Exception as e:
            if on_error:
                on_error(str(e))

#_______________________________________________________________________________________________
# endregion Server
# region Client
#_______________________________________________________________________________________________

def find_server_automatically():
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    udp_socket.settimeout(3.0)
    
    print("[CLIENT] Cerco il server sulla rete locale...")
    try:
        udp_socket.sendto(my_vars.SECRET_KEY, ('<broadcast>', my_vars.UDP_PORT))
        data, addr = udp_socket.recvfrom(1024)
        server_ip = data.decode('utf-8')
        print(f"[CLIENT] Server trovato! L'IP è: {server_ip}")
        return server_ip
    except socket.timeout:
        print("[CLIENT] Errore: Nessun server trovato sulla rete (Timeout).")
        return None
    finally:
        udp_socket.close()


def connect_to_server(host="localhost", port=9999, on_status_update=None, on_message_received=None):
    server_ip = find_server_automatically()
    if not server_ip:
        if on_status_update:
            on_status_update("Impossibile trovare il server.")
        return

    try:
        my_vars.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        my_vars.client_socket.connect((server_ip, my_vars.TCP_PORT))
        # Disabilita Nagle anche sul client per inviare i pacchetti istantaneamente
        my_vars.client_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        
        if on_status_update:
            on_status_update("Connesso al server!")

        while True:
            data = my_vars.client_socket.recv(1024)
            if not data:
                break
                
            message = data.decode().strip()
            if on_message_received:
                on_message_received(message)
                
            if message == "exit":
                break
                
    except Exception as e:
        if on_status_update:
            on_status_update(f"Errore: {e}")
            
    finally:
        if hasattr(my_vars, 'client_socket') and my_vars.client_socket:
            my_vars.client_socket.close()


def send_client_message(message, on_error=None):
    if hasattr(my_vars, 'client_socket') and my_vars.client_socket and message:
        try:
            my_vars.client_socket.sendall((message + "\n").encode())
        except Exception as e:
            if on_error:
                on_error(str(e))