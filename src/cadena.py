"""Cadena, reglas comunes de validación y persistencia."""
import json
from pathlib import Path
from .bloque import Bloque


class Cadena:
    MIN_DIFICULTAD = 2
    MAX_DIFICULTAD = 5
    GENESIS_DATOS = {'tipo': 'genesis', 'red': 'NetTrace-v1'}
    GENESIS_TIEMPO = 0  # Constante del protocolo de laboratorio, no fecha de un incidente.

    def __init__(self, dificultad=2):
        self.comprobar_dificultad(dificultad)
        self.dificultad = dificultad
        self._genesis_hash = self.crear_genesis().hash
        self.bloques = [self.crear_genesis()]

    @classmethod
    def comprobar_dificultad(cls, dificultad):
        if type(dificultad) is not int or not cls.MIN_DIFICULTAD <= dificultad <= cls.MAX_DIFICULTAD:
            raise ValueError('Dificultad de cadena permitida: 2–5')

    @classmethod
    def crear_genesis(cls):
        b = Bloque(0, cls.GENESIS_DATOS, '0' * 64, 1, cls.GENESIS_TIEMPO)
        b.minar()
        return b

    def ultimo(self):
        return self.bloques[-1]

    def agregar_bloque(self, datos):
        self.comprobar_dificultad(self.dificultad)
        b = Bloque(len(self.bloques), datos, self.ultimo().hash, self.dificultad)
        b.minar()
        self.bloques.append(b)
        return b

    def validar(self):
        if not self.bloques:
            return False, 'Cadena vacía'
        for i, b in enumerate(self.bloques):
            if type(b.indice) is not int or b.indice != i:
                return False, f'Bloque {i}: índice incorrecto'
            if type(b.nonce) is not int or b.nonce < 0:
                return False, f'Bloque {i}: nonce inválido'
            if type(b.marca_tiempo) is not int or b.marca_tiempo < 0:
                return False, f'Bloque {i}: marca de tiempo inválida'
            if i == 0:
                if type(b.dificultad) is not int or b.dificultad != 1 or b.hash != self._genesis_hash:
                    return False, 'Bloque 0: génesis incorrecto'
            else:
                try:
                    self.comprobar_dificultad(b.dificultad)
                except ValueError:
                    return False, f'Bloque {i}: dificultad no permitida'
                if b.hash_previo != self.bloques[i-1].hash:
                    return False, f'Bloque {i}: enlace roto'
            try:
                huella = b.calcular_hash()
            except (ValueError, TypeError):
                return False, f'Bloque {i}: contenido inválido'
            if b.hash != huella:
                return False, f'Bloque {i}: hash no coincide con el contenido'
            if not huella.startswith('0' * b.dificultad):
                return False, f'Bloque {i}: prueba de trabajo inválida'
        return True, 'Cadena válida'

    def trabajo_acumulado(self):
        """Trabajo esperado, no intentos efectivamente ejecutados."""
        return sum(16 ** b.dificultad for b in self.bloques)


def guardar(cadena, ruta):
    ok, motivo = cadena.validar()
    if not ok:
        raise ValueError(motivo)
    Path(ruta).write_text(json.dumps({'dificultad': cadena.dificultad,
        'bloques': [b.a_dict() for b in cadena.bloques]}, indent=2, ensure_ascii=False), encoding='utf-8')


def cargar(ruta):
    try:
        d = json.loads(Path(ruta).read_text(encoding='utf-8'))
        c = Cadena(d['dificultad'])
        c.bloques = [Bloque.desde_dict(b) for b in d['bloques']]
        ok, motivo = c.validar()
    except (KeyError, TypeError, ValueError) as e:
        raise ValueError(f'Archivo rechazado: {e}') from e
    if not ok:
        raise ValueError(f'Archivo rechazado: {motivo}')
    return c
