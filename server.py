"""
server.py
=========
Python translation of:
  JAVA_RMI_IV/server/Server.java
  JAVA_RMI_IV/server/ProductImpl.java
  JAVA_RMI_IV/server/ServerImpl.java   (an empty file in the original repo)

Mapping between the Java original and this translation
------------------------------------------------------
Java RMI                                   Python / Pyro5
------------------------------------------  ------------------------------------------
interface Product extends Remote            class Product (product.py, ABC)
class ProductImpl implements Product        class ProductImpl(Product)
UnicastRemoteObject.exportObject(p, 0)      Pyro5.server.Daemon.register(p)
rmiregistry on 127.0.0.1:9000               Pyro5 NameServer on 127.0.0.1:9000
registry.bind("laptop", stub1)              ns.register("laptop", uri)

The Java server assumes ``rmiregistry`` is already running on port 9000. For
convenience this script starts an equivalent Pyro5 name server (registry) in a
background thread when one is not already running, so a single command is
enough. If you prefer the exact Java workflow, start the registry yourself in
another terminal with:

    python -m Pyro5.nameserver --host 127.0.0.1 --port 9000

and this script will simply reuse it.
"""

import threading
import time

import Pyro5.api
import Pyro5.errors
import Pyro5.server
from Pyro5.nameserver import NameServer

from product import Product

HOST = "127.0.0.1"
REGISTRY_PORT = 9000  # same port the Java RMI registry uses


@Pyro5.api.expose
class ProductImpl(Product):
    """Equivalent of ProductImpl.java: the remotely accessible object."""

    def __init__(self, new_name: str, new_description: str, new_price: float):
        self.name = new_name
        self.description = new_description
        self.price = new_price

    def getName(self) -> str:
        return self.name

    def getDescription(self) -> str:
        return self.description

    def getPrice(self) -> float:
        return self.price


def _start_registry_if_needed():
    """Return a NameServer proxy, starting the registry in a thread if needed.

    Java needs ``rmiregistry`` running before the server starts; here the
    server starts it automatically when it is missing.
    """
    try:
        return Pyro5.api.locate_ns(host=HOST, port=REGISTRY_PORT)
    except Pyro5.errors.NamingError:
        pass

    ns_daemon = Pyro5.server.Daemon(host=HOST, port=REGISTRY_PORT)
    ns = NameServer()
    ns_daemon.register(ns, "Pyro.NameServer")
    threading.Thread(
        target=ns_daemon.requestLoop, name="pyro-nameserver", daemon=True
    ).start()

    # Wait until the freshly started registry accepts connections.
    for _ in range(50):
        try:
            return Pyro5.api.locate_ns(host=HOST, port=REGISTRY_PORT)
        except Pyro5.errors.NamingError:
            time.sleep(0.1)
    raise RuntimeError("The Pyro5 name server did not start.")


def main():
    print("Server is booting....")

    # Same objects as Server.java.
    products = {
        "laptop": ProductImpl("Laptop", "Lenovo laptop", 800000.0),
        "ram": ProductImpl("Mobile", "MI 9 mobile", 24000.0),
        "bag": ProductImpl("Bag", "Branded bag", 800.0),
        "charger": ProductImpl("Charger", "MI Charger", 230.0),
    }

    registry = _start_registry_if_needed()

    # port=0 lets the OS pick a free port, exactly like
    # UnicastRemoteObject.exportObject(p1, 0) in Server.java.
    with Pyro5.server.Daemon(host=HOST, port=0) as daemon:
        for name, product in products.items():
            uri = daemon.register(product, objectId=f"product.{name}")
            registry.register(name, uri)
            print(f"Registered {name!r} -> {uri}")

        print("Server is ready. Press Ctrl+C to stop.")
        daemon.requestLoop()


if __name__ == "__main__":
    main()
