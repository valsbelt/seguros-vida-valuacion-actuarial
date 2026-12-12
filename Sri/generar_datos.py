"""
generar_datos.py
----------------
Genera los insumos de datos del proyecto de forma reproducible:

1. data/tabla_mortalidad.csv
   Tabla de mortalidad construida con la ley de Gompertz-Makeham:
       mu(x) = A + B * c**x
   Las probabilidades anuales de muerte se obtienen integrando la fuerza
   de mortalidad:
       q(x) = 1 - exp( -A - B * c**x * (c - 1) / ln(c) )

2. data/cartera_polizas.csv
   Cartera sintética de 600 pólizas de vida individual (edad, producto,
   plazo y suma asegurada) que se valúa en el script principal.

Uso:
    python src/generar_datos.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "data"

# Parámetros de Gompertz-Makeham (ilustrativos, del orden de magnitud de
# tablas de experiencia de población asegurada mexicana).
A_MAKEHAM = 0.00022   # mortalidad accidental, independiente de la edad
B_GOMPERTZ = 0.000027 # nivel de la mortalidad por senescencia
C_GOMPERTZ = 1.1020   # tasa de envejecimiento
EDAD_MAX = 110        # edad omega: q(omega) = 1
SEMILLA = 2026


def tabla_gompertz_makeham() -> pd.DataFrame:
    """Construye q(x) para x = 0, ..., omega."""
    x = np.arange(0, EDAD_MAX + 1)
    ln_c = np.log(C_GOMPERTZ)
    qx = 1 - np.exp(-A_MAKEHAM - B_GOMPERTZ * C_GOMPERTZ**x * (C_GOMPERTZ - 1) / ln_c)
    # Mortalidad infantil: ajuste de los primeros años de vida
    infantil = np.array([0.0110, 0.0009, 0.0005, 0.0004, 0.0003])
    qx[: len(infantil)] = np.maximum(qx[: len(infantil)], infantil)
    qx = np.clip(qx, 0, 1)
    qx[-1] = 1.0  # cierre de la tabla
    return pd.DataFrame({"edad": x, "qx": np.round(qx, 8)})


def cartera_sintetica(n: int = 600) -> pd.DataFrame:
    """Simula una cartera de pólizas con distribuciones realistas."""
    rng = np.random.default_rng(SEMILLA)
    productos = rng.choice(
        ["vida_entera", "temporal", "dotal"], size=n, p=[0.35, 0.45, 0.20]
    )
    edad = np.clip(np.round(rng.normal(38, 10, n)), 20, 65).astype(int)
    plazo = np.where(productos == "vida_entera", 0,
                     rng.choice([10, 15, 20, 25], size=n))
    # Las pólizas temporales y dotales deben vencer antes de los 85 años
    plazo = np.where((productos != "vida_entera") & (edad + plazo > 85), 85 - edad, plazo)
    # Suma asegurada log-normal, redondeada a miles de pesos
    suma = np.round(rng.lognormal(mean=np.log(800_000), sigma=0.6, size=n), -3)
    antiguedad = np.array([rng.integers(0, max(1, p if p > 0 else 30)) for p in plazo])
    antiguedad = np.minimum(antiguedad, np.where(plazo > 0, plazo - 1, 30))
    return pd.DataFrame({
        "id_poliza": [f"POL-{i:04d}" for i in range(1, n + 1)],
        "producto": productos,
        "edad_emision": edad,
        "plazo_anios": plazo,
        "antiguedad_anios": antiguedad,
        "suma_asegurada_mxn": suma,
    })


def main() -> None:
    DATOS.mkdir(exist_ok=True)
    tabla = tabla_gompertz_makeham()
    tabla.to_csv(DATOS / "tabla_mortalidad.csv", index=False)
    cartera = cartera_sintetica()
    cartera.to_csv(DATOS / "cartera_polizas.csv", index=False)
    print(f"Tabla de mortalidad: {len(tabla)} edades -> data/tabla_mortalidad.csv")
    print(f"Cartera: {len(cartera)} pólizas -> data/cartera_polizas.csv")


if __name__ == "__main__":
    main()
