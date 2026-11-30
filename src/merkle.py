"""Prueba de inclusión en un conjunto de registros (instantánea de auditoría)."""
from .bloque import sha256, serializar


def hoja(registro):
    return sha256('hoja:' + serializar(registro))


def par(a, b):
    return sha256('nodo:' + a + b)


def raiz_merkle(hojas):
    if not hojas:
        raise ValueError('Se necesita al menos una hoja')
    nivel = list(hojas)
    while len(nivel) > 1:
        if len(nivel) % 2:
            nivel.append(nivel[-1])
        nivel = [par(nivel[i], nivel[i+1]) for i in range(0, len(nivel), 2)]
    return nivel[0]


def prueba_merkle(hojas, posicion):
    if not 0 <= posicion < len(hojas):
        raise IndexError('Posición de hoja inválida')
    nivel, camino = list(hojas), []
    while len(nivel) > 1:
        if len(nivel) % 2:
            nivel.append(nivel[-1])
        camino.append(('izquierda', nivel[posicion-1]) if posicion % 2
                      else ('derecha', nivel[posicion+1]))
        nivel = [par(nivel[i], nivel[i+1]) for i in range(0, len(nivel), 2)]
        posicion //= 2
    return camino


def verificar_merkle(registro, camino, raiz):
    actual = hoja(registro)
    for lado, hermana in camino:
        if lado == 'izquierda':
            actual = par(hermana, actual)
        elif lado == 'derecha':
            actual = par(actual, hermana)
        else:
            return False
    return actual == raiz
