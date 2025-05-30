import socket

def run_fake_ldap_server(host='0.0.0.0', port=389):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((host, port))
        s.listen(5)
        print(f"[+] Fake LDAP server running on {host}:{port}")
        while True:
            conn, addr = s.accept()
            with conn:
                print(f"[+] Received connection from {addr}")
                data = conn.recv(1024)
                print(f"[+] Data received: {data}")
                conn.sendall(b'')  # Puedes cambiar esto según el comportamiento esperado

if __name__ == "__main__":
    run_fake_ldap_server()
