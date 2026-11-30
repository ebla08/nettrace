"""Demostraciones reutilizadas por la terminal y el notebook."""
from copy import deepcopy
from .cadena import guardar, cargar
from .caso import RAIZ, ACTORES, cadena_ejemplo
from .merkle import hoja, raiz_merkle, prueba_merkle, verificar_merkle
from .red import Red


def mostrar(c):
    print(f'{"N°":>3}  {"EQUIPO":<9} {"ACTOR":<13} {"HASH":<14} {"PREVIO":<14} MOTIVO')
    for b in c.bloques:
        d = b.datos
        print(f'{b.indice:>3}  {d.get("equipo", "-"):<9} {d.get("actor", "-"):<13} '
              f'{b.hash[:12]:<14} {b.hash_previo[:12]:<14} {d.get("motivo", d.get("tipo", "-"))}')
    print('Validación:', c.validar())


def manipulacion(c):
    if len(c.bloques) < 3:
        raise ValueError('Se necesitan al menos tres bloques')
    falsa = deepcopy(c)
    i = 1
    falsa.bloques[i].datos['motivo'] = 'Cambio no autorizado (alteración simulada)'
    print('1. Alterar registro:', falsa.validar())
    falsa.bloques[i].minar()
    print('2. Reminar solo el bloque:', falsa.validar())
    for j in range(i+1, len(falsa.bloques)):
        falsa.bloques[j].hash_previo = falsa.bloques[j-1].hash
        falsa.bloques[j].minar()
    print('3. Reminar toda la rama:', falsa.validar())
    print('¿Misma punta que la original?', falsa.ultimo().hash == c.ultimo().hash)
    print('Trabajo original / rama reescrita:', c.trabajo_acumulado(), falsa.trabajo_acumulado())
    print('Un nodo con la copia original:', Red(['A'], c).nodos['A'].recibir(falsa))


def merkle(c):
    registros = [b.datos for b in c.bloques if b.datos.get('tipo') == 'cambio']
    hojas = [hoja(r) for r in registros]
    raiz = raiz_merkle(hojas)
    camino = prueba_merkle(hojas, 0)
    # Compromiso explícito: un bloque de auditoría fija la raíz y número de registros.
    auditoria = deepcopy(c)
    compromiso = auditoria.agregar_bloque({'tipo': 'auditoria', 'raiz_merkle': raiz,
                                          'registros': len(registros)})
    print('Raíz de Merkle registrada:', raiz)
    print('Bloque de auditoría:', compromiso.indice, '| Cadena válida:', auditoria.validar()[0])
    print('Huellas hermanas necesarias:', len(camino), 'de', len(registros), 'registros')
    print('Registro original:', verificar_merkle(registros[0], camino, raiz))
    print('Registro alterado:', verificar_merkle(dict(registros[0], motivo='Falso'), camino, raiz))
    print('La raíz debe provenir de una copia de confianza del bloque de auditoría.')


def consenso(c):
    red = Red(ACTORES, c)
    a, b, d = ACTORES
    print('Inicial:', red.consenso(), red.estado())
    red.nodos[a].cadena.agregar_bloque({'tipo': 'revision', 'actor': a, 'motivo': 'Revisar R1'})
    red.nodos[b].cadena.agregar_bloque({'tipo': 'revision', 'actor': b, 'motivo': 'Revisar SW1'})
    print('Difusión A:', red.difundir(a))
    print('Difusión B:', red.difundir(b))
    print('Bifurcación:', red.consenso(), red.estado())
    red.nodos[d].cadena.agregar_bloque({'tipo': 'revision', 'actor': d, 'motivo': 'Confirmar revisión R1'})
    print('Difusión C:', red.difundir(d))
    print('Consenso final:', red.consenso(), red.estado())
    falsa = deepcopy(red.nodos[a].cadena)
    falsa.bloques[1].datos['motivo'] = 'Manipulación'
    print('Envío alterado:', red.nodos[b].recibir(falsa))
    print('La revisión SW1 descartada tendría que registrarse nuevamente.')


def persistencia(c):
    ruta = RAIZ/'datos'/'cadena.json'
    guardar(c, ruta)
    recargada = cargar(ruta)
    print('Archivo:', ruta.name, '|', recargada.validar())
    print('Misma punta:', recargada.ultimo().hash == c.ultimo().hash)
