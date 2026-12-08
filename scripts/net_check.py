"""python -m scripts.net_check -> finds where the connection to the database breaks (prints no password)."""
import socket
import ssl
import time
from urllib.parse import urlsplit

from app.core.config import settings

u = urlsplit(settings.DATABASE_URL)
hosts = [u.hostname]
if u.hostname and "-pooler" in u.hostname:
    hosts.append(u.hostname.replace("-pooler", ""))
port = u.port or 5432

for host in hosts:
    print(f"\n== {host}:{port}")
    try:
        ips = sorted({a[4][0] for a in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)})
        print("DNS ok:", ips[:3])
    except Exception as e:
        print("DNS FAIL:", e)
        continue
    t0 = time.time()
    try:
        s = socket.create_connection((host, port), timeout=10)
        print(f"TCP ok in {time.time() - t0:.1f}s")
    except Exception as e:
        print("TCP FAIL (network or firewall blocks the port):", e.__class__.__name__, e)
        continue
    try:
        s.settimeout(10)
        s.sendall(b"\x00\x00\x00\x08\x04\xd2\x16\x2f")  # Postgres SSLRequest
        reply = s.recv(1)
        print("server SSL reply:", reply)
        if reply != b"S":
            print("server did not offer SSL")
            s.close()
            continue
        tls = ssl.create_default_context().wrap_socket(s, server_hostname=host)
        print("TLS handshake ok:", tls.version())
        tls.close()
    except Exception as e:
        print("TLS/RESET FAIL (something is cutting the connection):", e.__class__.__name__, e)