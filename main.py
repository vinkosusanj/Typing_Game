import time
import sys
import tkinter as tk
from tkinter import ttk

from typing_game import (
    PENALIZACION_POR_ERROR,
    actualizar_records,
    calcular_precision,
    calcular_tiempo_total,
    cargar_records,
    elegir_frase,
    encontrar_errores,
    guardar_records,
    jugar,
)


class AppEscrituraRapida:
    def __init__(self, root):
        self.root = root
        self.root.title("Escritura Rapida")
        self.root.geometry("620x460")
        self.root.resizable(False, False)

        self.records = cargar_records()
        self.frase_actual = ""
        self.inicio = None

        self._crear_ui()
        self._mostrar_records()
        self.nueva_ronda()

    def _crear_ui(self):
        frame = ttk.Frame(self.root, padding=16)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Juego de Escritura Rapida").pack(anchor="w")
        ttk.Label(
            frame,
            text=f"Penalizacion: {PENALIZACION_POR_ERROR}s por error",
        ).pack(anchor="w", pady=(0, 8))

        self.lbl_frase = ttk.Label(frame, text="", wraplength=580)
        self.lbl_frase.pack(anchor="w", pady=(0, 8))

        self.entry_texto = ttk.Entry(frame, width=85)
        self.entry_texto.pack(fill="x", pady=(0, 8))
        self.entry_texto.bind("<Return>", self.evaluar_ronda)

        botones = ttk.Frame(frame)
        botones.pack(anchor="w", pady=(0, 10))

        self.btn_nueva = ttk.Button(botones, text="Nueva ronda", command=self.nueva_ronda)
        self.btn_nueva.pack(side="left")

        self.btn_evaluar = ttk.Button(botones, text="Evaluar", command=self.evaluar_ronda)
        self.btn_evaluar.pack(side="left", padx=(8, 0))

        ttk.Separator(frame).pack(fill="x", pady=8)

        self.lbl_resultado = ttk.Label(frame, text="Resultado: -", justify="left")
        self.lbl_resultado.pack(anchor="w", pady=(0, 10))

        self.lbl_records = ttk.Label(frame, text="", justify="left")
        self.lbl_records.pack(anchor="w")

    def _mostrar_records(self):
        texto = (
            "Records\n"
            f"Partidas jugadas: {self.records['partidas_jugadas']}\n"
            f"Mejor tiempo total: {self._formatear_valor(self.records['mejor_tiempo_total'], 's')}\n"
            f"Mejor tiempo bruto: {self._formatear_valor(self.records['mejor_tiempo_bruto'], 's')}\n"
            f"Menor errores: {self._formatear_valor(self.records['menor_errores'])}\n"
            f"Mejor precision: {self._formatear_valor(self.records['mejor_precision'], '%')}"
        )
        self.lbl_records.config(text=texto)

    @staticmethod
    def _formatear_valor(valor, sufijo=""):
        if valor is None:
            return "-"
        return f"{valor} {sufijo}".strip()

    def nueva_ronda(self):
        self.frase_actual = elegir_frase()
        self.inicio = time.time()
        self.lbl_frase.config(text=f"Escribe esta frase:\n{self.frase_actual}")
        self.lbl_resultado.config(text="Resultado: en progreso...")
        self.entry_texto.delete(0, tk.END)
        self.entry_texto.focus_set()

    def evaluar_ronda(self, event=None):
        if self.inicio is None:
            return

        texto_usuario = self.entry_texto.get()
        tiempo_escritura = round(time.time() - self.inicio, 2)
        errores = encontrar_errores(self.frase_actual, texto_usuario)
        tiempo_total = calcular_tiempo_total(errores, tiempo_escritura)
        precision = calcular_precision(self.frase_actual, errores)

        resultado = {
            "tiempo_escritura": tiempo_escritura,
            "errores": errores,
            "tiempo_total": tiempo_total,
            "precision": precision,
        }

        actualizar_records(self.records, resultado)
        guardar_records(self.records)
        self._mostrar_records()

        self.lbl_resultado.config(
            text=(
                "Resultado\n"
                f"Errores: {errores}\n"
                f"Tiempo bruto: {tiempo_escritura}s\n"
                f"Tiempo total: {tiempo_total}s\n"
                f"Precision: {precision}%"
            )
        )
        self.inicio = None


def main():
    # Fallback preventivo para entornos conocidos con crash de Tk en macOS.
    es_macos = sys.platform == "darwin"
    usa_clt_python = "CommandLineTools" in sys.executable
    python_antiguo = sys.version_info < (3, 10)

    if es_macos and usa_clt_python and python_antiguo:
        print("GUI no disponible en este entorno de Python. Ejecutando modo terminal...")
        jugar()
        return

    try:
        root = tk.Tk()
        AppEscrituraRapida(root)
        root.mainloop()
    except Exception:
        print("No se pudo iniciar la ventana. Ejecutando modo terminal...")
        jugar()


if __name__ == "__main__":
    main()
