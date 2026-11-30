"""Escenario de laboratorio, no registros de una empresa real."""
import hashlib
from pathlib import Path
from .cadena import Cadena

RAIZ = Path(__file__).resolve().parents[1]
ACTORES = ('OPERADOR', 'CONTRATISTA', 'CLIENTE')
CAMBIOS = [
    ('R1', 'r1-bgp.conf', 'OPERADOR', 'Actualizar sesión eBGP'),
    ('R2', 'r2-ruta.conf', 'CONTRATISTA', 'Registrar ruta estática'),
    ('SW1', 'sw1-vlan.conf', 'CONTRATISTA', 'Crear VLAN de gestión'),
    ('DNS1', 'dns-zone.conf', 'OPERADOR', 'Actualizar registro DNS'),
    ('WEB1', 'web-vhost.conf', 'CONTRATISTA', 'Actualizar VirtualHost'),
    ('FW1', 'fw1-rules.conf', 'OPERADOR', 'Actualizar regla HTTPS'),
]


def hash_archivo(ruta):
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def registro(equipo, ruta, actor, motivo):
    if actor not in ACTORES:
        raise ValueError('Actor no reconocido en el escenario')
    if not equipo.strip() or not motivo.strip():
        raise ValueError('Equipo y motivo son obligatorios')
    return {'tipo': 'cambio', 'equipo': equipo, 'archivo': Path(ruta).name,
            'hash_contenido': hash_archivo(ruta), 'actor': actor, 'motivo': motivo}


def cadena_ejemplo():
    c = Cadena(2)
    for equipo, archivo, actor, motivo in CAMBIOS:
        c.agregar_bloque(registro(equipo, RAIZ/'datos'/'configs'/archivo, actor, motivo))
    return c
