"""
client.py
=========
Python translation of JAVA_RMI_IV/client/Client.java.

Java:  LocateRegistry.getRegistry("127.0.0.1", 9000) -> registry.lookup("laptop")
Pyro5: Pyro5.api.locate_ns(host, port)             -> ns.lookup("laptop")

The Java client only needs the Product interface; with Pyro5 a Proxy makes
the same remote calls without any generated stub classes.
"""

import Pyro5.api


HOST = "127.0.0.1"
REGISTRY_PORT = 9000
PRODUCT_NAME = "laptop"


def main():
    try:
        registry = Pyro5.api.locate_ns(host=HOST, port=REGISTRY_PORT)

        # Look up the laptop object, exactly like the Java client.
        with Pyro5.api.Proxy(registry.lookup(PRODUCT_NAME)) as laptop:
            laptop_name = laptop.getName()
            laptop_description = laptop.getDescription()
            price = laptop.getPrice()

        print("Name:" + laptop_name)
        print("Description: " + laptop_description)
        print("Price: " + str(price))
    except Exception as e:
        print("Exception in client side" + str(e))


if __name__ == "__main__":
    main()
