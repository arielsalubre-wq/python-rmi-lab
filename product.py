"""
product.py
==========
Python translation of JAVA_RMI_IV/client/Product.java and
JAVA_RMI_IV/server/Product.java.

In Java RMI, Product is a remote interface that extends java.rmi.Remote and
every method declares ``throws RemoteException``.

Pyro5 has no such requirement: any exposed class can be called remotely. We
still define Product as an abstract base class so the architecture of the
Java original (interface -> implementation -> server -> client) is preserved,
and so ProductImpl is forced to implement the same three methods.
"""

from abc import ABC, abstractmethod


class Product(ABC):
    """Remote interface: the behaviour every Product exposes to clients."""

    @abstractmethod
    def getName(self) -> str:
        """Return the product name (Java: String getName())."""

    @abstractmethod
    def getDescription(self) -> str:
        """Return the product description (Java: String getDescription())."""

    @abstractmethod
    def getPrice(self) -> float:
        """Return the product price (Java: double getPrice())."""
