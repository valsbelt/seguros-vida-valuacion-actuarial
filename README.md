<p align="center">
  <img src="assets/banner.svg" alt="Valuación actuarial de seguros de vida" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-B83280?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/pandas-NumPy-EC4899?style=for-the-badge&logo=pandas&logoColor=white" alt="pandas">
  <img src="https://img.shields.io/badge/Área-Seguros%20de%20vida-8E2A5E?style=for-the-badge" alt="Área">
  <img src="https://img.shields.io/badge/Licencia-MIT-F472B6?style=for-the-badge" alt="Licencia">
</p>

<p align="center">
  <a href="#-resumen-ejecutivo">Resumen</a> ·
  <a href="#-resultados-principales">Resultados</a> ·
  <a href="#%EF%B8%8F-requisitos-del-entorno">Requisitos</a> ·
  <a href="#-guía-de-ejecución-paso-a-paso">Ejecución</a> ·
  <a href="#-datos">Datos</a> ·
  <a href="docs/documento_teorico.pdf">Documento teórico (PDF)</a>
</p>

---

## 🌸 Resumen ejecutivo

Motor de **valuación actuarial de seguros de vida y anualidades** escrito en Python. A partir de una tabla de mortalidad (ley de Gompertz-Makeham) y una tasa técnica de interés, el proyecto:

1. Construye la **tabla de vida** ($l_x$, $d_x$, $q_x$, $\mathring e_x$) y los **valores conmutados** $D_x, N_x, C_x, M_x$.
2. Calcula **valores presentes actuariales** de seguros de vida entera, temporales, dotales puros y mixtos, y de anualidades contingentes.
3. Obtiene **primas netas niveladas** con el principio de equivalencia.
4. Calcula **reservas matemáticas prospectivas** año con año.
5. **Valúa una cartera de 600 pólizas** y mide la **sensibilidad a la tasa técnica**.

> [!NOTE]
> **Problema de negocio:** ¿cuánto debe cobrar una aseguradora por cada producto y edad, y cuánto debe reservar para cumplir sus compromisos futuros? Es el trabajo diario de las áreas de tarificación y reservas técnicas, regulado en México por la CNSF (LISF y CUSF).

## 💭 Por qué hice este proyecto

En México, buena parte de las familias no cuenta con un seguro de vida, y cuando falta quien sostiene el hogar, la pérdida también se vuelve económica. Como estudiante de Actuaría en una universidad pública, me interesa entender **cómo se calcula el precio justo de esa protección**: si la prima es demasiado alta, el seguro queda fuera del alcance de muchas personas; si es demasiado baja, la aseguradora no podrá pagar cuando se necesite. Este proyecto me permitió ver, con números, que la suficiencia de primas y reservas es lo que hace que una promesa de protección se cumpla.

## 📊 Resultados principales

| Indicador (tasa técnica 5 %) | Valor |
|---|---:|
| Esperanza de vida al nacer | 76.8 años |
| Prima neta anual vida entera, 35 años (SA \$1 M) | \$8,034 |
| Prima neta anual temporal 20 años, 35 años (SA \$1 M) | \$2,224 |
| Reserva matemática total de la cartera | **\$80.9 millones** |
| Aumento de prima si la tasa técnica baja de 5 % a 4 % | **+22 %** |

<table>
  <tr>
    <td width="50%"><img src="figures/fig02_primas_por_edad.png" alt="Primas por edad"></td>
    <td width="50%"><img src="figures/fig03_reservas.png" alt="Reservas"></td>
  </tr>
  <tr>
    <td align="center"><sub>Prima neta anual por edad de emisión</sub></td>
    <td align="center"><sub>Trayectoria de la reserva matemática</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="figures/fig04_sensibilidad_tasa.png" alt="Sensibilidad"></td>
    <td width="50%"><img src="figures/fig01_mortalidad_supervivencia.png" alt="Mortalidad"></td>
  </tr>
  <tr>
    <td align="center"><sub>Sensibilidad a la tasa técnica</sub></td>
    <td align="center"><sub>Mortalidad y supervivencia</sub></td>
  </tr>
</table>

<p align="center"><img src="figures/fig05_cartera.png" alt="Cartera" width="90%"></p>

## 📁 Estructura del repositorio

```
seguros-vida-valuacion-actuarial/
├── README.md                     ← este archivo
├── requirements.txt              ← dependencias con versiones mínimas
├── LICENSE
├── assets/banner.svg
├── data/                         ← insumos de datos
│   ├── tabla_mortalidad.csv      (edad, qx)
│   └── cartera_polizas.csv       (600 pólizas)
├── docs/                         ← documento teórico y metodológico
│   ├── documento_teorico.pdf
│   └── documento_teorico.md
├── src/                          ← producto principal (código fuente)
│   ├── generar_datos.py          genera los CSV de data/
│   ├── valuacion_actuarial.py    motor de valuación (script principal)
│   └── estilo.py                 paleta y estilo de las gráficas
├── notebooks/
│   └── analisis_valuacion.ipynb  recorrido interactivo con resultados
├── figures/                      ← gráficas generadas (PNG)
└── resultados/                   ← tablas generadas (CSV)
```

## ⚙️ Requisitos del entorno

| Software | Versión mínima | Probado con |
|---|---|---|
| Python | 3.10 | 3.13 |
| numpy | 1.24 | 2.5 |
| pandas | 2.2 | 3.0 |
| matplotlib | 3.7 | 3.11 |
| jupyter *(opcional, para el cuaderno)* | 1.0 | — |

No se requiere ningún software comercial. Funciona en Windows, macOS y Linux. **Todas las rutas son relativas** a la raíz del repositorio.

## 🚀 Guía de ejecución paso a paso

**1. Clonar el repositorio**

```bash
git clone https://github.com/valsbelt/seguros-vida-valuacion-actuarial.git
cd seguros-vida-valuacion-actuarial
```

**2. Crear y activar un entorno virtual** *(recomendado)*

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

**3. Instalar dependencias**

```bash
pip install -r requirements.txt
```

**4. (Opcional) Regenerar los datos.** Los CSV ya vienen incluidos en `data/`; este paso los recrea de forma idéntica gracias a la semilla fija.

```bash
python src/generar_datos.py
```

**5. Ejecutar la valuación**

```bash
python src/valuacion_actuarial.py              # tasa técnica de 5 %
python src/valuacion_actuarial.py --tasa 0.04  # cualquier otra tasa
```

**6. Revisar las salidas.** La consola muestra la tabla de primas y el resumen de la cartera; además se generan:

| Carpeta | Archivo | Contenido |
|---|---|---|
| `resultados/` | `tabla_vida_conmutados.csv` | $q_x, l_x, d_x, e_x, D_x, N_x, C_x, M_x$ por edad |
| `resultados/` | `primas_referencia.csv` | primas netas por edad y producto |
| `resultados/` | `valuacion_cartera.csv` | prima y reserva de cada póliza |
| `resultados/` | `resumen_cartera.csv` | totales por producto |
| `figures/` | `fig01` … `fig05` | gráficas del análisis |

**7. (Opcional) Explorar el cuaderno interactivo**

```bash
jupyter notebook notebooks/analisis_valuacion.ipynb
```

El cuaderno incluye una **verificación de identidades actuariales** ($A_x = 1 - d\,\ddot a_x$) que se cumplen con error del orden de $10^{-15}$.

## 🗂 Datos

| Archivo | Descripción | Columnas |
|---|---|---|
| `data/tabla_mortalidad.csv` | Probabilidades anuales de muerte, edades 0 a 110, ley de Gompertz-Makeham ($A=0.00022$, $B=0.000027$, $c=1.102$) | `edad`, `qx` |
| `data/cartera_polizas.csv` | 600 pólizas sintéticas de vida individual | `id_poliza`, `producto` (vida_entera / temporal / dotal), `edad_emision`, `plazo_anios`, `antiguedad_anios`, `suma_asegurada_mxn` |

> [!TIP]
> **Usar una tabla real:** reemplace `data/tabla_mortalidad.csv` por cualquier tabla con columnas `edad, qx` (por ejemplo, una tabla de experiencia publicada por la CNSF) y vuelva a ejecutar el paso 5. El código no requiere ningún otro cambio.

## 📐 Metodología (resumen)

| Concepto | Fórmula |
|---|---|
| Conmutados | $D_x = v^x l_x$, $N_x = \sum_{k\ge x} D_k$, $C_x = v^{x+1}d_x$, $M_x=\sum_{k \ge x} C_k$ |
| Vida entera | $A_x = M_x/D_x$ |
| Temporal | $A^1_{x:\overline{n}\vert} = (M_x - M_{x+n})/D_x$ |
| Anualidad | $\ddot a_x = N_x / D_x$ |
| Prima neta | $P = A / \ddot a$ (principio de equivalencia) |
| Reserva | ${}_tV = \text{VPA}(\text{beneficios}) - P\cdot\text{VPA}(\text{primas})$ |

📄 La justificación completa (porqué, para qué y cómo), el marco teórico y la discusión de resultados están en el **[documento teórico (PDF)](docs/documento_teorico.pdf)**.

## 👩‍💼 Autoría

**Valeria Giovanna Beltrán González** · Actuaría, UMSNH · [valegbgleo@gmail.com](mailto:valegbgleo@gmail.com) · [LinkedIn](https://www.linkedin.com/in/valeria-giovanna-beltr%C3%A1n-gonz%C3%A1lez-80aa4a455) · [Portafolio](https://github.com/valsbelt)

Proyecto de autoría propia desarrollado para la materia de Cálculo Actuarial. Distribuido bajo licencia [MIT](LICENSE).
