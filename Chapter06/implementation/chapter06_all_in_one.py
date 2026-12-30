"""
chapter06_all_in_one.py - one small program that uses the main functions from Chapter 6.

  python chapter06_all_in_one.py socket          TCP time server and file server, each with a client (no setup)
  python chapter06_all_in_one.py celery          Celery task. Needs RabbitMQ, and in another terminal:
                                                     celery -A chapter06_all_in_one worker --loglevel=info
                                                 (Windows: add --pool=solo)
  python chapter06_all_in_one.py pyro-service    Pyro4 greeter. Needs the name server first, in another terminal:
                                                     python -m Pyro4.naming
  python chapter06_all_in_one.py pyro            Pyro4 greeter client, while pyro-service is running
  python chapter06_all_in_one.py chain 1         Pyro4 chain node 1 (then start chain 2 and chain 3 in other terminals)
  python chapter06_all_in_one.py chain-client    sends a message through the chain of nodes 1, 2 and 3
"""
import os
import socket
import sys
import threading
import time

# Celery and Pyro4 are optional: the socket mode works without them.
try:
    import Pyro4
except ImportError:
    Pyro4 = None
try:
    from celery import Celery
except ImportError:
    Celery = None

HERE = os.path.dirname(os.path.abspath(__file__))
TIME_PORT = 9999
FILE_PORT = 60000
PAYLOAD = "line of text\n" * 200  # about 2.6 KB, so the file needs several chunks
THANK_YOU = b"->Thank you for connecting"


# ---------- sockets ----------

def listen(port):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    if os.name != "nt":  # on Windows this would let two programs share the port
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("localhost", port))
    server.listen(5)
    return server


def time_server(server):
    """Sends the current time to one client, then closes the connection."""
    conn, _ = server.accept()
    with conn:
        conn.sendall((time.ctime(time.time()) + "\r\n").encode("ascii"))
    server.close()


def file_server(server):
    """Sends the whole payload in 1024-byte chunks. Every chunk is sent before closing."""
    conn, _ = server.accept()
    with conn:
        conn.recv(1024)  # the client's greeting
        data = PAYLOAD.encode()
        for start in range(0, len(data), 1024):
            conn.sendall(data[start:start + 1024])
        conn.sendall(THANK_YOU)
    server.close()


def socket_demo():
    print("== sockets: time server ==")
    t = threading.Thread(target=time_server, args=(listen(TIME_PORT),))
    t.start()
    with socket.create_connection(("localhost", TIME_PORT)) as s:
        print("time server says:", s.recv(1024).decode("ascii").strip())
    t.join()

    print("== sockets: file server ==")
    t = threading.Thread(target=file_server, args=(listen(FILE_PORT),))
    t.start()
    received = bytearray()
    with socket.create_connection(("localhost", FILE_PORT)) as s:
        s.sendall(b"HelloServer!")
        while chunk := s.recv(1024):  # read until the server closes the connection
            received.extend(chunk)
    t.join()
    print(f"file client got {len(received)} bytes of {len(PAYLOAD) + len(THANK_YOU)} expected; "
          f"complete: {bytes(received) == PAYLOAD.encode() + THANK_YOU}")


# ---------- Celery ----------

def add(x, y):
    return x + y


if Celery is not None:
    app = Celery("chapter06", broker=os.environ.get("BROKER_URL", "amqp://guest@localhost//"), backend="rpc://")
    # explicit name: without it, running this file gives the task a __main__ name
    add = app.task(name="chapter06.add")(add)


def celery_demo():
    print("== Celery ==")
    result = add.delay(5, 5)
    print("worker result:", result.get(timeout=30))


# ---------- Pyro4: remote object ----------

class Greeter(object):
    def hello(self, name):
        return f"hello {name}"


def pyro_service():
    print("== Pyro4 service ==")
    daemon = Pyro4.Daemon()
    ns = Pyro4.locateNS()
    uri = daemon.register(Pyro4.expose(Greeter)())
    ns.register("ch6.greeter", uri)
    print("Greeter registered; waiting for calls")
    daemon.requestLoop()


def pyro_client():
    print("== Pyro4 client ==")
    print(Pyro4.Proxy("PYRONAME:ch6.greeter").hello("student"))


# ---------- Pyro4: chain of objects that call each other ----------

NEXT_NODE = {"1": "2", "2": "3", "3": "1"}


class ChainNode(object):
    def __init__(self, name):
        self.name = name
        self.next_proxy = None

    def process(self, message):
        if self.name in message:  # the message has been around the whole ring
            return ["complete at " + self.name]
        message.append(self.name)
        if self.next_proxy is None:
            self.next_proxy = Pyro4.Proxy("PYRONAME:ch6.chain." + NEXT_NODE[self.name])
        result = self.next_proxy.process(message)
        result.insert(0, "passed on from " + self.name)
        return result


def chain_node(name):
    daemon = Pyro4.Daemon()
    ns = Pyro4.locateNS()
    uri = daemon.register(Pyro4.expose(ChainNode)(name))
    ns.register("ch6.chain." + name, uri)
    print(f"chain node {name} ready, forwards to node {NEXT_NODE[name]}")
    daemon.requestLoop()


def chain_client():
    print("== Pyro4 chain ==")
    print("Result:", Pyro4.Proxy("PYRONAME:ch6.chain.1").process(["hello"]))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "socket"
    if mode == "celery" and Celery is None:
        sys.exit("this mode needs Celery: python -m pip install celery")
    if mode in ("pyro-service", "pyro", "chain", "chain-client") and Pyro4 is None:
        sys.exit("this mode needs Pyro4: python -m pip install pyro4")
    if mode == "socket":
        socket_demo()
    elif mode == "celery":
        celery_demo()
    elif mode == "pyro-service":
        pyro_service()
    elif mode == "pyro":
        pyro_client()
    elif mode == "chain" and len(sys.argv) > 2 and sys.argv[2] in NEXT_NODE:
        chain_node(sys.argv[2])
    elif mode == "chain-client":
        chain_client()
    else:
        print(__doc__)
