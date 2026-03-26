import random
import time
import json
from pathlib import Path

PENALIZACION_POR_ERROR = 0.1
RUTA_RECORDS = Path("records_escritura.json")
FRASES = [
    "Python es facil de aprender",
    "La practica hace al maestro",
    "Escribir rapido requiere concentracion",
    "Esternocleidomastoideo",
    "Con mirar una vez el texto basta",
    "Die Geschwindigkeitsbegrenzung",
]


def cargar_records():
    if not RUTA_RECORDS.exists():
        return {
            "partidas_jugadas": 0,
            "mejor_tiempo_total": None,
            "mejor_tiempo_bruto": None,
            "menor_errores": None,
            "mejor_precision": None,
        }

    try:
        with RUTA_RECORDS.open("r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except (json.JSONDecodeError, OSError):
        # Si el archivo esta corrupto o no se puede leer, se reinicia.
        return {
            "partidas_jugadas": 0,
            "mejor_tiempo_total": None,
            "mejor_tiempo_bruto": None,
            "menor_errores": None,
            "mejor_precision": None,
        }


def guardar_records(records):
    with RUTA_RECORDS.open("w", encoding="utf-8") as archivo:
        json.dump(records, archivo, indent=2, ensure_ascii=False)


def actualizar_records(records, resultado):
    records["partidas_jugadas"] += 1

    if (
        records["mejor_tiempo_total"] is None
        or resultado["tiempo_total"] < records["mejor_tiempo_total"]
    ):
        records["mejor_tiempo_total"] = resultado["tiempo_total"]

    if (
        records["mejor_tiempo_bruto"] is None
        or resultado["tiempo_escritura"] < records["mejor_tiempo_bruto"]
    ):
        records["mejor_tiempo_bruto"] = resultado["tiempo_escritura"]

    if records["menor_errores"] is None or resultado["errores"] < records["menor_errores"]:
        records["menor_errores"] = resultado["errores"]

    if (
        records["mejor_precision"] is None
        or resultado["precision"] > records["mejor_precision"]
    ):
        records["mejor_precision"] = resultado["precision"]


def mostrar_records(records):
    print("\nTus records")
    print(f"Partidas jugadas: {records['partidas_jugadas']}")
    print(f"Mejor tiempo total: {records['mejor_tiempo_total']} s")
    print(f"Mejor tiempo bruto: {records['mejor_tiempo_bruto']} s")
    print(f"Menor errores: {records['menor_errores']}")
    print(f"Mejor precision: {records['mejor_precision']}%")


def elegir_frase():
    return random.choice(FRASES)


def encontrar_errores(frase_objetivo, texto_usuario):
    """Cuenta caracteres diferentes y diferencia de longitud."""
    errores = 0
    limite = min(len(frase_objetivo), len(texto_usuario))
    for i in range(limite):
        if frase_objetivo[i] != texto_usuario[i]:
            errores += 1

    errores += abs(len(frase_objetivo) - len(texto_usuario))
    return errores


def calcular_tiempo_total(errores, tiempo_escritura):
    tiempo_penalizacion = round(errores * PENALIZACION_POR_ERROR, 2)
    return round(tiempo_escritura + tiempo_penalizacion, 2)


def calcular_precision(frase_objetivo, errores):
    if not frase_objetivo:
        return 100.0
    precision = ((len(frase_objetivo) - errores) / len(frase_objetivo)) * 100
    return max(0.0, round(precision, 2))


def jugar_ronda():
    frase = elegir_frase()
    print("\nEscribe la siguiente frase:")
    print(frase)
    input("Presiona ENTER para empezar...")

    inicio = time.time()
    texto_usuario = input("> ")
    fin = time.time()

    tiempo_escritura = round(fin - inicio, 2)
    errores = encontrar_errores(frase, texto_usuario)
    tiempo_total = calcular_tiempo_total(errores, tiempo_escritura)
    precision = calcular_precision(frase, errores)

    return {
        "frase": frase,
        "texto_usuario": texto_usuario,
        "tiempo_escritura": tiempo_escritura,
        "errores": errores,
        "tiempo_total": tiempo_total,
        "precision": precision,
    }


def mostrar_resumen(resultado):
    print("\nResultado de la ronda")
    print(f"Errores: {resultado['errores']}")
    print(f"Tiempo bruto: {resultado['tiempo_escritura']} s")
    print(f"Penalizacion por error: {PENALIZACION_POR_ERROR}s")
    print(f"Tiempo total: {resultado['tiempo_total']} s")
    print(f"Precision: {resultado['precision']}%")


def jugar():
    records = cargar_records()
    print("=== Juego de Escritura Rapida ===")
    mostrar_records(records)

    while True:
        resultado = jugar_ronda()
        mostrar_resumen(resultado)
        actualizar_records(records, resultado)
        guardar_records(records)
        mostrar_records(records)

        continuar = input("\nQuieres jugar otra ronda? (s/n): ").strip().lower()
        if continuar != "s":
            print("Gracias por jugar. Sigue practicando.")
            break
