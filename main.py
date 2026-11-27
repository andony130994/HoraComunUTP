import csv
from pathlib import Path


CARPETA = Path(__file__).resolve().parent
DIAS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")


def leer_hora(texto):
    partes = texto.split(":")
    if len(partes) != 2 or any(len(p) != 2 or not p.isdigit() for p in partes):
        raise ValueError("Usa el formato HH:MM, por ejemplo, 19:30.")

    hora, minuto = map(int, partes)
    if not 0 <= hora <= 23 or minuto not in (0, 30):
        raise ValueError("La hora debe estar entre 00 y 23 y los minutos deben ser 00 o 30.")

    return hora * 60 + minuto


def formato_hora(minutos):
    return f"{minutos // 60:02d}:{minutos % 60:02d}"


def cargar_horarios(ruta):
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo)
        if lector.fieldnames != ["integrante", "dia", "inicio", "fin"]:
            raise ValueError("La primera fila debe ser: integrante,dia,inicio,fin")

        horarios = []
        for fila in lector:
            try:
                if None in fila or not all(valor and valor.strip() for valor in fila.values()):
                    raise ValueError("Cada fila debe tener cuatro campos completos.")

                nombre = fila["integrante"].strip()
                dia = fila["dia"].strip().lower()
                dia = {"miercoles": "miércoles", "sabado": "sábado"}.get(dia, dia)
                if dia not in DIAS:
                    raise ValueError("El día de la semana no es válido.")

                inicio = leer_hora(fila["inicio"].strip())
                fin = leer_hora(fila["fin"].strip())
                if fin <= inicio:
                    raise ValueError("La hora de fin debe ser posterior al inicio.")

            except ValueError as error:
                raise ValueError(f"Fila {lector.line_num}: {error}") from None

            horarios.append((nombre, dia, inicio, fin))

    return horarios


class Integrante:
    def __init__(self, nombre):
        self.nombre = nombre
        self.disponibilidad = {}

    def agregar_intervalo(self, dia, inicio, fin):
        bloques = self.disponibilidad.setdefault(dia, set())
        bloques.update(range(inicio, fin, 30))

    def minutos_disponibles(self, dia, bloques_reunion):
        disponibles = self.disponibilidad.get(dia, set())
        return len(disponibles & bloques_reunion) * 30


def pedir_duracion():
    while True:
        entrada = input("Duración de la reunión en minutos: ")
        try:
            duracion = int(entrada)
        except ValueError:
            print("Escribe un número entero, por ejemplo, 60.")
            continue

        if duracion > 0 and duracion % 30 == 0:
            return duracion

        print("La duración debe ser un múltiplo positivo de 30 minutos.")


def buscar_reuniones(horarios, duracion):
    equipo = {}
    for nombre, dia, inicio, fin in horarios:
        if nombre not in equipo:
            equipo[nombre] = Integrante(nombre)
        equipo[nombre].agregar_intervalo(dia, inicio, fin)

    mejores = []
    mayor_asistencia = 0

    for dia in DIAS:
        intervalos = [(inicio, fin) for _, d, inicio, fin in horarios if d == dia]
        if not intervalos:
            continue

        primer_inicio = min(inicio for inicio, _ in intervalos)
        ultimo_fin = max(fin for _, fin in intervalos)

        for inicio in range(primer_inicio, ultimo_fin - duracion + 1, 30):
            bloques_reunion = set(range(inicio, inicio + duracion, 30))
            completos, parciales, ausentes = [], [], []

            for persona in equipo.values():
                minutos = persona.minutos_disponibles(dia, bloques_reunion)
                if minutos == duracion:
                    completos.append(persona.nombre)
                elif minutos > 0:
                    parciales.append(f"{persona.nombre} ({minutos} min)")
                else:
                    ausentes.append(persona.nombre)

            cantidad = len(completos)
            if cantidad == 0 or cantidad < mayor_asistencia:
                continue

            if cantidad > mayor_asistencia:
                mejores.clear()
                mayor_asistencia = cantidad

            mejores.append((dia, inicio, completos, parciales, ausentes))

    return mejores


def consultar_reunion(horarios):
    duracion = pedir_duracion()
    print(f"Duración aceptada: {duracion} minutos.")
    opciones = buscar_reuniones(horarios, duracion)

    if not opciones:
        print("Ningún integrante puede cubrir la duración solicitada.")

    for dia, inicio, completos, parciales, ausentes in opciones:
        print(f"\nHorario recomendado: {dia} de {formato_hora(inicio)} "
              f"a {formato_hora(inicio + duracion)}")
        print(f"Asistencia completa ({len(completos)}): {', '.join(completos)}")
        print(f"Asistencia parcial ({len(parciales)}): {', '.join(parciales) or 'Ninguno'}")
        print(f"Ausentes ({len(ausentes)}): {', '.join(ausentes) or 'Ninguno'}")


def iniciar():
    horarios = []
    archivo_activo = "ninguno"
    print("HoraComún UTP - Versión multiparadigma")

    while True:
        print(f"\nArchivo activo: {archivo_activo}")
        print("1. Cargar horarios desde un CSV")
        print("2. Consultar una reunión")
        print("3. Salir")
        opcion = input("Elige una opción: ").strip()

        if opcion == "1":
            nombre = input("Nombre del CSV [disponibilidad.csv]: ").strip()
            ruta = CARPETA / (nombre or "disponibilidad.csv")
            try:
                nuevos_horarios = cargar_horarios(ruta)
                if not nuevos_horarios:
                    raise ValueError("El archivo contiene el encabezado y ningún horario.")
            except (OSError, ValueError, csv.Error) as error:
                print(f"No se pudo cargar el archivo. {error}")
                continue

            horarios = nuevos_horarios
            archivo_activo = ruta.name
            print(f"Total de horarios leídos: {len(horarios)}")

        elif opcion == "2":
            if horarios:
                consultar_reunion(horarios)
            else:
                print("Primero carga un archivo con la opción 1.")

        elif opcion == "3":
            break

        else:
            print("Elige 1, 2 o 3.")


if __name__ == "__main__":
    iniciar()