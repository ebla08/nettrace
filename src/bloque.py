"""Bloques de NetTrace y funciones criptográficas elementales."""
import hashlib
import json
import time
from copy import deepcopy


def serializar(objeto):
    """JSON canónico: el orden de las claves no cambia la huella."""
    return json.dumps(objeto, sort_keys=True, ensure_ascii=False,
                      separators=(',', ':'), allow_nan=False)


def sha256(texto):
    """Devuelve la huella SHA-256 hexadecimal de un texto UTF-8."""
    return hashlib.sha256(texto.encode('utf-8')).hexdigest()


class Bloque:
    def __init__(self, indice, datos, hash_previo, dificultad, marca_tiempo=None):
        self.indice = indice
        self.datos = deepcopy(datos)
        self.hash_previo = hash_previo
        self.dificultad = dificultad
        self.marca_tiempo = time.time_ns() if marca_tiempo is None else marca_tiempo
        self.nonce = 0
        self.hash = self.calcular_hash()

    def contenido(self):
        return dict(indice=self.indice, datos=self.datos, hash_previo=self.hash_previo,
                    dificultad=self.dificultad, marca_tiempo=self.marca_tiempo,
                    nonce=self.nonce)

    def calcular_hash(self):
        return sha256(serializar(self.contenido()))

    def minar(self):
        """Busca un nonce que produzca el prefijo de ceros exigido."""
        if type(self.dificultad) is not int or not 1 <= self.dificultad <= 5:
            raise ValueError('Dificultad fuera del rango 1–5')
        self.nonce = 0
        objetivo = '0' * self.dificultad
        while True:
            self.hash = self.calcular_hash()
            if self.hash.startswith(objetivo):
                return self.nonce + 1
            self.nonce += 1

    def a_dict(self):
        return {**deepcopy(self.contenido()), 'hash': self.hash}

    @classmethod
    def desde_dict(cls, d):
        b = cls(d['indice'], d['datos'], d['hash_previo'], d['dificultad'], d['marca_tiempo'])
        b.nonce = d['nonce']
        b.hash = d['hash']  # Conservar la huella original para detectar alteraciones.
        return b
