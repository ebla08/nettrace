"""Simulación en memoria: nodos independientes, sin comunicación TCP/IP real."""
from copy import deepcopy
from .cadena import Cadena


class Nodo:
    def __init__(self, nombre, cadena):
        self.nombre = nombre
        self.cadena = deepcopy(cadena)

    def recibir(self, otra):
        # Las reglas son las de la red local, no las declaradas por el remitente.
        candidata = Cadena(2)
        candidata.bloques = deepcopy(otra.bloques)
        ok, motivo = candidata.validar()
        if not ok:
            return False, 'Rechazada: ' + motivo
        if candidata.trabajo_acumulado() <= self.cadena.trabajo_acumulado():
            return False, 'Ignorada: no tiene más trabajo'
        self.cadena.bloques = candidata.bloques
        return True, 'Adoptada: mayor trabajo acumulado'


class Red:
    def __init__(self, nombres, cadena):
        self.nodos = {n: Nodo(n, cadena) for n in nombres}

    def difundir(self, origen):
        return {n: nodo.recibir(self.nodos[origen].cadena)
                for n, nodo in self.nodos.items() if n != origen}

    def consenso(self):
        return len({n.cadena.ultimo().hash for n in self.nodos.values()}) == 1

    def estado(self):
        return [(n, nodo.cadena.ultimo().indice, nodo.cadena.ultimo().hash[:12])
                for n, nodo in self.nodos.items()]
