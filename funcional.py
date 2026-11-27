from pathlib import Path

from main import DIAS, cargar_horarios, formato_hora, pedir_duracion


def bloques_disponibles(horarios, integrante, dia):
    """Devuelve los bloques de media hora que cubre una persona ese día."""
    return frozenset(
        bloque
        for nombre, dia_registrado, inicio, fin in horarios
        if nombre == integrante and dia_registrado == dia
        for bloque in range(inicio, fin, 30)
    )


def inicios_posibles(horarios, dia, duracion):
    """Genera los inicios que permiten evaluar una reunión dentro del día."""
    intervalos = [
        (inicio, fin)
        for _, dia_registrado, inicio, fin in horarios
        if dia_registrado == dia
    ]

    if not intervalos:
        return range(0)

    primero = min(inicio for inicio, _ in intervalos)
    ultimo = max(fin for _, fin in intervalos)
    return range(primero, ultimo - duracion + 1, 30)


def evaluar_opcion(horarios, integrantes, dia, inicio, duracion):
    reunion = frozenset(range(inicio, inicio + duracion, 30))

    minutos_por_persona = {
        nombre: 30 * len(reunion & bloques_disponibles(horarios, nombre, dia))
        for nombre in integrantes
    }

    completos = tuple(
        nombre for nombre, minutos in minutos_por_persona.items()
        if minutos == duracion
    )
    parciales = tuple(
        (nombre, minutos) for nombre, minutos in minutos_por_persona.items()
        if 0 < minutos < duracion
    )
    ausentes = tuple(
        nombre for nombre, minutos in minutos_por_persona.items()
        if minutos == 0
    )

    return {
        "dia": dia,
        "inicio": inicio,
        "fin": inicio + duracion,
        "completos": completos,
        "parciales": parciales,
        "ausentes": ausentes,
    }


def recomendar(horarios, duracion):
    integrantes = tuple(dict.fromkeys(nombre for nombre, _, _, _ in horarios))

    opciones = [
        evaluar_opcion(horarios, integrantes, dia, inicio, duracion)
        for dia in DIAS
        for inicio in inicios_posibles(horarios, dia, duracion)
    ]

    maximo = max((len(opcion["completos"]) for opcion in opciones), default=0)

    if maximo == 0:
        return []

    return [opcion for opcion in opciones if len(opcion["completos"]) == maximo]


if __name__ == "__main__":
    ruta = Path(__file__).with_name("disponibilidad.csv")
    horarios = cargar_horarios(ruta)

    print("HoraComún UTP - Versión funcional")
    print(f"Total de horarios leídos: {len(horarios)}")
    duracion = pedir_duracion()
    opciones = recomendar(horarios, duracion)

    if not opciones:
        print("Ningún integrante puede cubrir la duración solicitada.")

    for opcion in opciones:
        print(
            f"\nHorario recomendado: {opcion['dia']} "
            f"de {formato_hora(opcion['inicio'])} "
            f"a {formato_hora(opcion['fin'])}"
        )
        print("Asistencia completa:", ", ".join(opcion["completos"]))
        parciales = [
            f"{nombre} ({minutos} min)" for nombre, minutos in opcion["parciales"]
        ]
        print("Asistencia parcial:", ", ".join(parciales) or "Ninguno")
        print("Ausentes:", ", ".join(opcion["ausentes"]) or "Ninguno")