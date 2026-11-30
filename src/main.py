"""Interfaz de terminal para la defensa, sin exponer código fuente."""
from .caso import cadena_ejemplo, registro, RAIZ
from .cadena import guardar, cargar
from .demo import mostrar, manipulacion, merkle, consenso, persistencia
from .medicion import ejecutar_medicion


def main():
    ruta = RAIZ/'datos'/'cadena.json'
    c = cargar(ruta) if ruta.exists() else cadena_ejemplo()
    guardar(c, ruta)
    while True:
        print('\nNETTRACE | Auditoría de configuraciones de red')
        print('1. Registrar cambio desde archivo\n2. Mostrar cadena\n3. Validar integridad\n4. Simular manipulación\n5. Prueba de inclusión Merkle\n6. Simular consenso\n7. Medir minado\n8. Guardar y recargar\n9. Restaurar datos de laboratorio\n0. Salir')
        op = input('Opción: ').strip()
        try:
            if op == '0': break
            if op == '1':
                d = registro(input('Equipo: '), input('Ruta del archivo: ').strip('"'),
                             input('Actor (OPERADOR/CONTRATISTA/CLIENTE): ').strip().upper(), input('Motivo: '))
                b = c.agregar_bloque(d); guardar(c, ruta)
                print('Registrado bloque', b.indice, '|', b.hash)
            elif op == '2': mostrar(c)
            elif op == '3': print(c.validar())
            elif op == '4': manipulacion(c)
            elif op == '5': merkle(c)
            elif op == '6': consenso(c)
            elif op == '7': ejecutar_medicion()
            elif op == '8': persistencia(c)
            elif op == '9': c = cadena_ejemplo(); guardar(c, ruta); print('Datos de laboratorio restaurados.')
            else: print('Opción inválida')
        except (ValueError, OSError) as e:
            print('Error:', e)


if __name__ == '__main__':
    main()
