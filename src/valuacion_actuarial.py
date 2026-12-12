"""
valuacion_actuarial.py
----------------------
Motor de valuación actuarial de seguros de vida y anualidades.

A partir de una tabla de mortalidad y una tasa técnica de interés:
  1. Construye la tabla de vida (l_x, d_x, p_x, e_x).
  2. Calcula los valores conmutados D_x, N_x, C_x, M_x.
  3. Obtiene valores presentes actuariales (seguros y anualidades).
  4. Calcula primas netas niveladas para tres productos:
        - Vida entera (primas vitalicias)
        - Temporal a n años
        - Dotal mixto a n años
  5. Calcula reservas matemáticas prospectivas.
  6. Valúa una cartera completa de pólizas y realiza análisis de
     sensibilidad a la tasa técnica.

Uso:
    python src/valuacion_actuarial.py                 # tasa técnica 5 %
    python src/valuacion_actuarial.py --tasa 0.045    # otra tasa técnica

Salidas:
    resultados/*.csv   tablas numéricas
    figures/*.png      gráficas del análisis
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from estilo import (CIRUELA, FRAMBUESA, GRIS, PALO_ROSA, ROSA, RUBOR, VINO,
                    aplicar_estilo)

# Rutas RELATIVAS a la raíz del repositorio (reproducibles en cualquier equipo)
RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "data"
FIGURAS = RAIZ / "figures"
RESULTADOS = RAIZ / "resultados"

RADIX = 100_000          # l_0: tamaño de la cohorte inicial
SUMA_REFERENCIA = 1_000_000  # suma asegurada de referencia (MXN)


# ---------------------------------------------------------------------------
# 1. Tabla de vida y conmutados
# ---------------------------------------------------------------------------
@dataclass
class TablaActuarial:
    """Tabla de vida + valores conmutados a una tasa técnica i."""
    tabla: pd.DataFrame
    i: float

    @classmethod
    def desde_qx(cls, qx: pd.DataFrame, i: float) -> "TablaActuarial":
        t = qx.copy().reset_index(drop=True)
        v = 1 / (1 + i)
        # l_x: sobrevivientes. l_{x+1} = l_x * (1 - q_x)
        lx = np.empty(len(t))
        lx[0] = RADIX
        for k in range(1, len(t)):
            lx[k] = lx[k - 1] * (1 - t.loc[k - 1, "qx"])
        t["lx"] = lx
        t["dx"] = t["lx"] * t["qx"]                    # muertes entre x y x+1
        t["px"] = 1 - t["qx"]
        # Esperanza de vida completa: e_x ≈ (sum_{k>=1} l_{x+k}) / l_x + 1/2
        cola = t["lx"][::-1].cumsum()[::-1] - t["lx"]
        t["ex"] = np.where(t["lx"] > 0, cola / t["lx"] + 0.5, 0)
        # Conmutados
        x = t["edad"].to_numpy()
        t["Dx"] = v**x * t["lx"]
        t["Nx"] = t["Dx"][::-1].cumsum()[::-1]
        t["Cx"] = v ** (x + 1) * t["dx"]
        t["Mx"] = t["Cx"][::-1].cumsum()[::-1]
        return cls(tabla=t.set_index("edad"), i=i)

    # -- utilidades -------------------------------------------------------
    def _val(self, col: str, x: int) -> float:
        """Valor de una columna en la edad x (0 si x supera omega)."""
        return float(self.tabla[col].get(x, 0.0))

    # -- valores presentes actuariales -------------------------------------
    def A(self, x: int) -> float:
        """Seguro de vida entera: A_x = M_x / D_x."""
        return self._val("Mx", x) / self._val("Dx", x)

    def A_temporal(self, x: int, n: int) -> float:
        """Seguro temporal n años: A^1_{x:n} = (M_x - M_{x+n}) / D_x."""
        return (self._val("Mx", x) - self._val("Mx", x + n)) / self._val("Dx", x)

    def E(self, x: int, n: int) -> float:
        """Dotal puro: nE_x = D_{x+n} / D_x."""
        return self._val("Dx", x + n) / self._val("Dx", x)

    def A_dotal(self, x: int, n: int) -> float:
        """Dotal mixto: A_{x:n} = A^1_{x:n} + nE_x."""
        return self.A_temporal(x, n) + self.E(x, n)

    def a(self, x: int) -> float:
        """Anualidad vitalicia anticipada: ä_x = N_x / D_x."""
        return self._val("Nx", x) / self._val("Dx", x)

    def a_temporal(self, x: int, n: int) -> float:
        """Anualidad temporal anticipada: ä_{x:n} = (N_x - N_{x+n}) / D_x."""
        return (self._val("Nx", x) - self._val("Nx", x + n)) / self._val("Dx", x)

    # -- primas y reservas -------------------------------------------------
    def prima_neta(self, producto: str, x: int, n: int = 0) -> float:
        """Prima neta nivelada anual por unidad de suma asegurada."""
        if producto == "vida_entera":
            return self.A(x) / self.a(x)
        if producto == "temporal":
            return self.A_temporal(x, n) / self.a_temporal(x, n)
        if producto == "dotal":
            return self.A_dotal(x, n) / self.a_temporal(x, n)
        raise ValueError(f"Producto no reconocido: {producto}")

    def reserva(self, producto: str, x: int, n: int, t: int) -> float:
        """
        Reserva matemática prospectiva al final del año t (por unidad):
            tV = VPA(beneficios futuros) - P * VPA(primas futuras)
        """
        P = self.prima_neta(producto, x, n)
        y = x + t
        if producto == "vida_entera":
            return self.A(y) - P * self.a(y)
        if t >= n:
            return 1.0 if producto == "dotal" else 0.0
        resto = n - t
        if producto == "temporal":
            return self.A_temporal(y, resto) - P * self.a_temporal(y, resto)
        return self.A_dotal(y, resto) - P * self.a_temporal(y, resto)


# ---------------------------------------------------------------------------
# 2. Valuación de cartera
# ---------------------------------------------------------------------------
def valuar_cartera(ta: TablaActuarial, cartera: pd.DataFrame) -> pd.DataFrame:
    """Calcula prima neta anual y reserva vigente de cada póliza."""
    filas = []
    for p in cartera.itertuples(index=False):
        prima_u = ta.prima_neta(p.producto, p.edad_emision, p.plazo_anios)
        res_u = ta.reserva(p.producto, p.edad_emision, p.plazo_anios, p.antiguedad_anios)
        filas.append({
            "id_poliza": p.id_poliza,
            "prima_neta_anual_mxn": prima_u * p.suma_asegurada_mxn,
            "reserva_mxn": res_u * p.suma_asegurada_mxn,
        })
    return cartera.merge(pd.DataFrame(filas), on="id_poliza")


# ---------------------------------------------------------------------------
# 3. Gráficas
# ---------------------------------------------------------------------------
def _miles(v, _pos=None):
    return f"${v/1000:,.0f} k"


def graficar(ta: TablaActuarial, valuada: pd.DataFrame) -> None:
    FIGURAS.mkdir(exist_ok=True)
    t = ta.tabla
    edades = t.index.to_numpy()

    # Fig 1. Mortalidad y supervivencia
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4))
    ax1.semilogy(edades, t["qx"], color=FRAMBUESA)
    ax1.set_title("Probabilidad de muerte $q_x$ (escala log)")
    ax1.set_xlabel("Edad")
    ax2.plot(edades, t["lx"], color=VINO)
    ax2.fill_between(edades, t["lx"], color=PALO_ROSA, alpha=0.35)
    ax2.set_title("Sobrevivientes $l_x$ (radix 100,000)")
    ax2.set_xlabel("Edad")
    ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    fig.tight_layout()
    fig.savefig(FIGURAS / "fig01_mortalidad_supervivencia.png")
    plt.close(fig)

    # Fig 2. Prima neta anual por edad de emisión
    ed = np.arange(20, 66)
    fig, ax = plt.subplots()
    for prod, n, col, lab in [("vida_entera", 0, VINO, "Vida entera"),
                              ("dotal", 20, ROSA, "Dotal mixto 20 años"),
                              ("temporal", 20, FRAMBUESA, "Temporal 20 años")]:
        ax.plot(ed, [ta.prima_neta(prod, int(x), n) * SUMA_REFERENCIA for x in ed],
                color=col, label=lab)
    ax.set_title("Prima neta anual por edad de emisión (SA = $1,000,000)")
    ax.set_xlabel("Edad de emisión")
    ax.set_ylabel("Prima neta anual (MXN)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(_miles))
    ax.legend()
    fig.savefig(FIGURAS / "fig02_primas_por_edad.png")
    plt.close(fig)

    # Fig 3. Trayectoria de reservas (asegurado de 35 años)
    fig, ax = plt.subplots()
    x0 = 35
    tt = np.arange(0, 41)
    ax.plot(tt, [ta.reserva("vida_entera", x0, 0, int(s)) * SUMA_REFERENCIA for s in tt],
            color=VINO, label="Vida entera")
    t20 = np.arange(0, 21)
    ax.plot(t20, [ta.reserva("dotal", x0, 20, int(s)) * SUMA_REFERENCIA for s in t20],
            color=ROSA, label="Dotal mixto 20 años")
    ax.plot(t20, [ta.reserva("temporal", x0, 20, int(s)) * SUMA_REFERENCIA for s in t20],
            color=FRAMBUESA, ls="--", label="Temporal 20 años")
    ax.set_title(f"Reserva matemática prospectiva, edad de emisión {x0}")
    ax.set_xlabel("Años transcurridos desde la emisión ($t$)")
    ax.set_ylabel("Reserva $_tV$ (MXN)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(_miles))
    ax.legend()
    fig.savefig(FIGURAS / "fig03_reservas.png")
    plt.close(fig)

    # Fig 4. Sensibilidad a la tasa técnica
    tasas = np.linspace(0.02, 0.10, 33)
    fig, ax = plt.subplots()
    for prod, n, col, lab in [("vida_entera", 0, VINO, "Vida entera"),
                              ("dotal", 20, ROSA, "Dotal mixto 20 años"),
                              ("temporal", 20, FRAMBUESA, "Temporal 20 años")]:
        primas = [TablaActuarial.desde_qx(ta.tabla.reset_index()[["edad", "qx"]], i)
                  .prima_neta(prod, 35, n) * SUMA_REFERENCIA for i in tasas]
        ax.plot(tasas * 100, primas, color=col, label=lab)
    ax.axvline(ta.i * 100, color=GRIS, ls="--", lw=1.2)
    ax.text(ta.i * 100 + 0.1, ax.get_ylim()[1] * 0.92, f"Tasa base {ta.i:.1%}", color=CIRUELA, fontsize=9)
    ax.set_title("Sensibilidad de la prima a la tasa técnica (edad 35)")
    ax.set_xlabel("Tasa técnica de interés (%)")
    ax.set_ylabel("Prima neta anual (MXN)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(_miles))
    ax.legend()
    fig.savefig(FIGURAS / "fig04_sensibilidad_tasa.png")
    plt.close(fig)

    # Fig 5. Composición de la cartera
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4))
    nombres = {"vida_entera": "Vida entera", "temporal": "Temporal", "dotal": "Dotal mixto"}
    res = valuada.groupby("producto")["reserva_mxn"].sum().rename(nombres) / 1e6
    res = res.sort_values()
    ax1.barh(res.index, res.values, color=[PALO_ROSA, ROSA, VINO])
    for k, v in enumerate(res.values):
        ax1.text(v, k, f"  {v:,.1f} M", va="center", color=CIRUELA, fontsize=9.5)
    ax1.set_title("Reserva por producto (millones MXN)")
    ax1.set_xlim(0, res.max() * 1.25)
    ax1.grid(axis="y", visible=False)
    ax2.hist(valuada["suma_asegurada_mxn"] / 1e6, bins=30, color=FRAMBUESA, edgecolor="white")
    ax2.set_title("Distribución de sumas aseguradas")
    ax2.set_xlabel("Suma asegurada (millones MXN)")
    ax2.set_ylabel("Número de pólizas")
    fig.tight_layout()
    fig.savefig(FIGURAS / "fig05_cartera.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# 4. Programa principal
# ---------------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(description="Valuación actuarial de seguros de vida")
    parser.add_argument("--tasa", type=float, default=0.05, help="Tasa técnica anual (default 0.05)")
    args = parser.parse_args()

    aplicar_estilo()
    RESULTADOS.mkdir(exist_ok=True)

    qx = pd.read_csv(DATOS / "tabla_mortalidad.csv")
    cartera = pd.read_csv(DATOS / "cartera_polizas.csv")
    ta = TablaActuarial.desde_qx(qx, args.tasa)

    # Exportar tabla de vida y conmutados
    ta.tabla.round(6).to_csv(RESULTADOS / "tabla_vida_conmutados.csv")

    # Tabla de primas de referencia
    filas = []
    for x in range(20, 66, 5):
        filas.append({
            "edad": x,
            "e_x (años)": ta.tabla.loc[x, "ex"],
            "A_x": ta.A(x),
            "ä_x": ta.a(x),
            "P vida entera": ta.prima_neta("vida_entera", x) * SUMA_REFERENCIA,
            "P temporal 20": ta.prima_neta("temporal", x, 20) * SUMA_REFERENCIA,
            "P dotal 20": ta.prima_neta("dotal", x, 20) * SUMA_REFERENCIA,
        })
    primas = pd.DataFrame(filas).round(4)
    primas.to_csv(RESULTADOS / "primas_referencia.csv", index=False)

    # Valuación de la cartera
    valuada = valuar_cartera(ta, cartera)
    valuada.round(2).to_csv(RESULTADOS / "valuacion_cartera.csv", index=False)
    resumen = valuada.groupby("producto").agg(
        polizas=("id_poliza", "count"),
        suma_asegurada=("suma_asegurada_mxn", "sum"),
        prima_neta_anual=("prima_neta_anual_mxn", "sum"),
        reserva=("reserva_mxn", "sum"),
    )
    resumen.loc["TOTAL"] = resumen.sum()
    resumen.round(2).to_csv(RESULTADOS / "resumen_cartera.csv")

    graficar(ta, valuada)

    pd.options.display.float_format = "{:,.2f}".format
    print(f"\n=== Valuación actuarial | tasa técnica {args.tasa:.2%} ===\n")
    print("Primas netas anuales de referencia (SA = $1,000,000):")
    print(primas.to_string(index=False))
    print("\nResumen de la cartera (MXN):")
    print(resumen.to_string())
    print("\nArchivos generados en resultados/ y figures/")


if __name__ == "__main__":
    matplotlib.use("Agg")  # backend sin ventana: funciona en cualquier equipo/servidor
    main()
