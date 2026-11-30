from copy import deepcopy
import json
import pytest
from src.bloque import sha256, serializar
from src.cadena import Cadena, guardar, cargar
from src.caso import cadena_ejemplo, ACTORES, RAIZ, hash_archivo
from src.merkle import hoja, raiz_merkle, prueba_merkle, verificar_merkle
from src.red import Red


def test_serializacion():
    assert sha256(serializar({'a':1,'b':2})) == sha256(serializar({'b':2,'a':1}))


def test_cadena_y_pow():
    c = cadena_ejemplo()
    assert c.validar()[0] and len(c.bloques) == 7
    assert all(b.hash.startswith('00') for b in c.bloques[1:])
    assert c.bloques[1].datos['hash_contenido'] == hash_archivo(RAIZ/'datos/configs/r1-bgp.conf')


def test_alteracion_y_enlace():
    c = cadena_ejemplo(); c.bloques[1].datos['motivo'] = 'Falso'
    assert c.validar() == (False, 'Bloque 1: hash no coincide con el contenido')
    c.bloques[1].minar()
    assert c.validar() == (False, 'Bloque 2: enlace roto')


def test_dificultad_minima():
    c = cadena_ejemplo(); c.bloques[-1].dificultad = 1; c.bloques[-1].minar()
    assert not c.validar()[0]


def test_cadena_vacia():
    c = Cadena(); c.bloques = []
    assert not c.validar()[0]


def test_json(tmp_path):
    c = cadena_ejemplo(); p = tmp_path/'cadena.json'; guardar(c, p)
    assert cargar(p).ultimo().hash == c.ultimo().hash
    d = json.loads(p.read_text(encoding='utf-8')); d['bloques'][1]['datos']['motivo'] = 'Falso'
    p.write_text(json.dumps(d), encoding='utf-8')
    with pytest.raises(ValueError, match='Bloque 1'): cargar(p)


def test_merkle():
    rs = [{'i': i} for i in range(5)]; hs = [hoja(r) for r in rs]; raiz = raiz_merkle(hs)
    for i, r in enumerate(rs):
        assert verificar_merkle(r, prueba_merkle(hs, i), raiz)
    assert not verificar_merkle({'i': 999}, prueba_merkle(hs, 0), raiz)


def test_red():
    c = cadena_ejemplo(); red = Red(ACTORES, c); a,b,d = ACTORES
    red.nodos[a].cadena.agregar_bloque({'cambio':'A'})
    red.nodos[b].cadena.agregar_bloque({'cambio':'B'})
    red.difundir(a); red.difundir(b); assert not red.consenso()
    red.nodos[d].cadena.agregar_bloque({'cambio':'C'}); red.difundir(d)
    assert red.consenso()
    falsa = deepcopy(red.nodos[a].cadena); falsa.bloques[1].datos['motivo'] = 'Falso'
    assert not red.nodos[b].recibir(falsa)[0]


def test_reescritura_empate():
    c = cadena_ejemplo(); falsa = deepcopy(c); falsa.bloques[1].datos['motivo']='Falso'
    for i in range(1, len(falsa.bloques)):
        falsa.bloques[i].hash_previo = falsa.bloques[i-1].hash; falsa.bloques[i].minar()
    assert falsa.validar()[0] and falsa.ultimo().hash != c.ultimo().hash
    assert not Red(['A'], c).nodos['A'].recibir(falsa)[0]
