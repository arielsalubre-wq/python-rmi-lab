# Python RMI Lab with Pyro5

A Python translation of the Java RMI project
[`JAVA_RMI_IV`](https://github.com/nix1947/sunway_dpp/tree/master/JAVA_RMI_IV),
rebuilt with [Pyro5](https://pyro5.readthedocs.io/) instead of Java RMI.

The behaviour is identical: a server creates several `Product` objects,
publishes them in a registry under names (`laptop`, `ram`, `bag`, `charger`),
and a client looks up `laptop` and prints its name, description and price.

## Project structure

```
PYTHON_RMI_LAB/
│
├── product.py         # Java: Product.java  (remote interface / data definition)
├── server.py          # Java: Server.java + ProductImpl.java + ServerImpl.java
├── client.py          # Java: Client.java
└── README.md
```

`ServerImpl.java` is an empty (0-byte) file in the original repository, so it
has nothing to translate; its role lives inside `server.py`.

## How Java RMI maps to Pyro5

| Java RMI                                   | Python / Pyro5                          |
| ------------------------------------------ | --------------------------------------- |
| `interface Product extends Remote`         | `class Product(ABC)` in `product.py`     |
| `class ProductImpl implements Product`     | `class ProductImpl(Product)`            |
| `UnicastRemoteObject.exportObject(p, 0)`    | `daemon.register(p)` (port `0` = random) |
| `rmiregistry` on `127.0.0.1:9000`           | Pyro5 name server on `127.0.0.1:9000`    |
| `registry.bind("laptop", stub)`             | `ns.register("laptop", uri)`            |
| `registry.lookup("laptop")`                 | `ns.lookup("laptop")`                   |
| `throws RemoteException`                   | Pyro5 errors (`Pyro5.errors.*`)          |

## Requirements

- Python 3.9+ (tested with Python 3.15)
- Pyro5

```bash
pip install Pyro5
```

Or use a virtual environment (recommended):

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install Pyro5
```

## How to run

The server and the client need **two separate terminals**.

**Terminal 1 - server** (it also starts the registry if none is running):

```bash
python server.py
```

```
Server is booting....
Registered 'laptop' -> PYRO:product.laptop@127.0.0.1:50165
Registered 'ram' -> PYRO:product.ram@127.0.0.1:50165
Registered 'bag' -> PYRO:product.bag@127.0.0.1:50165
Registered 'charger' -> PYRO:product.charger@127.0.0.1:50165
Server is ready. Press Ctrl+C to stop.
```

**Terminal 2 - client:**

```bash
python client.py
```

```
Name:Laptop
Description: Lenovo laptop
Price: 800000.0
```

If the server is not running, the client mirrors the Java `catch` block:

```
Exception in client sideFailed to locate the nameserver
```

## Screenshots

Terminal captures from an actual local run, rendered as images:

**Server terminal**

![Server terminal](screenshots/server_terminal.png)

**Client terminal**

![Client terminal](screenshots/client_terminal.png)

## Optional: run the registry separately

Like Java's `rmiregistry`, the name server can run in its own terminal. The
server script will detect and reuse it:

```bash
python -m Pyro5.nameserver --host 127.0.0.1 --port 9000
```

Port `9000` is used deliberately to match the Java RMI registry in the
original project.

## Notes

- Method names (`getName`, `getDescription`, `getPrice`) are kept identical to
  the Java source to make the translation easy to compare.
- `ProductImpl` is decorated with `@Pyro5.api.expose` so its methods are
  callable from remote clients.
- Prices are `float` values, matching Java's `double`.

## Repository

https://github.com/arielsalubre-wq/python-rmi-lab
