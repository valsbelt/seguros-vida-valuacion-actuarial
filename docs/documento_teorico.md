---
title: "Valuación actuarial de seguros de vida y anualidades"
subtitle: "Primas netas, reservas matemáticas y valuación de cartera con valores conmutados"
author: 'Valeria Giovanna Beltrán González`\\[4pt]`{=latex}Licenciatura en Actuaría · Universidad Michoacana de San Nicolás de Hidalgo`\\`{=latex}[valegbgleo@gmail.com](mailto:valegbgleo@gmail.com)`\\[4pt]`{=latex}GitHub: [github.com/valsbelt](https://github.com/valsbelt) · LinkedIn: [Valeria Beltrán](https://www.linkedin.com/in/valeria-giovanna-beltr%C3%A1n-gonz%C3%A1lez-80aa4a455)`\\`{=latex}Repositorio del proyecto: [github.com/valsbelt/seguros-vida-valuacion-actuarial](https://github.com/valsbelt/seguros-vida-valuacion-actuarial)'
date: "Diciembre 2026"
lang: es
toc: true
numbersections: true
---

# Porqué: problemática y contexto

Un seguro de vida es una promesa de pago a largo plazo: la aseguradora recibe hoy primas pequeñas a cambio de pagar una suma asegurada en una fecha incierta, que puede llegar 40 o 50 años después de emitida la póliza. Esto genera dos problemas que la empresa debe resolver con rigor matemático:

1. **Suficiencia de la prima.** Si la prima es menor al valor presente de la obligación, la cartera produce pérdidas sistemáticas; si es mayor, el producto deja de ser competitivo.
2. **Suficiencia de la reserva.** En los seguros de prima nivelada, los asegurados jóvenes pagan más de lo que "cuesta" su riesgo anual y los mayores pagan menos. El excedente de los primeros años debe acumularse en una **reserva matemática** que respalde los compromisos futuros.

En México, la Ley de Instituciones de Seguros y de Fianzas (LISF) y la Circular Única de Seguros y Fianzas (CUSF) de la Comisión Nacional de Seguros y Fianzas (CNSF) obligan a las aseguradoras a registrar notas técnicas, valuar sus reservas técnicas con métodos actuariales y sostener un requerimiento de capital de solvencia. El cálculo de primas y reservas es, por tanto, una de las funciones centrales del actuario en la industria.

Además, el contexto financiero importa: las variaciones de la tasa de interés cambian directamente el costo de los productos. Un actuario debe medir esa sensibilidad para fijar la **tasa técnica** de forma prudente.

Desde una perspectiva social, en México una proporción importante de la población no cuenta con seguro de vida, por lo que el fallecimiento de quien sostiene el hogar suele convertirse también en una crisis económica. Calcular primas suficientes pero accesibles es una forma concreta en que la ciencia actuarial puede ampliar la protección financiera de las familias. Esta es la motivación personal de la autora, estudiante de Actuaría en la Universidad Michoacana de San Nicolás de Hidalgo, con enfoque en bases de datos y finanzas.

# Para qué: objetivos e impacto

**Objetivo general.** Construir un motor de valuación actuarial reproducible que, a partir de una tabla de mortalidad y una tasa técnica, calcule primas netas y reservas matemáticas de los principales productos de vida individual y valúe una cartera completa de pólizas.

**Objetivos específicos.**

- Construir la tabla de vida ($l_x$, $d_x$, $p_x$, $q_x$, $\mathring{e}_x$) a partir de una ley de mortalidad paramétrica.
- Calcular los valores conmutados $D_x$, $N_x$, $C_x$ y $M_x$.
- Obtener valores presentes actuariales (VPA) de seguros de vida entera, temporales, dotales puros y dotales mixtos, así como de anualidades contingentes.
- Calcular primas netas niveladas por el principio de equivalencia.
- Calcular reservas matemáticas prospectivas año con año.
- Valuar una cartera de 600 pólizas y medir la sensibilidad de las primas a la tasa técnica.

**Impacto profesional.** El proyecto reproduce, a escala, el trabajo de las áreas de tarificación y de reservas técnicas de una aseguradora. Las mismas funciones sirven para validar notas técnicas, comparar escenarios de tasa y estimar el pasivo de una cartera.

# Cómo: marco teórico

## Modelo de supervivencia

Sea $T_x$ el tiempo futuro de vida de una persona de edad $x$. La **fuerza de mortalidad** $\mu_x$ es la tasa instantánea de fallecimiento. La ley de **Gompertz-Makeham** propone

$$\mu_x = A + B c^{x}, \qquad A>0,\; B>0,\; c>1,$$

donde $A$ representa la mortalidad accidental (independiente de la edad) y $Bc^x$ el envejecimiento biológico, que crece exponencialmente. La probabilidad de sobrevivir un año es

$$p_x = \exp\left(-\int_0^1 \mu_{x+s}\,ds\right) = \exp\left(-A - \frac{B c^{x}(c-1)}{\ln c}\right), \qquad q_x = 1 - p_x.$$

Los parámetros utilizados son $A = 0.00022$, $B = 0.000027$ y $c = 1.102$, con edad límite $\omega = 110$ ($q_{110}=1$) y un ajuste de mortalidad infantil para las edades 0 a 4. Con esta tabla, la esperanza de vida al nacer es de 76.8 años, cifra del orden de la observada en México.

## Tabla de vida

Partiendo de una cohorte hipotética de $l_0 = 100{,}000$ personas:

$$l_{x+1} = l_x\,p_x, \qquad d_x = l_x\,q_x, \qquad \mathring{e}_x \approx \frac{1}{l_x}\sum_{k\geq 1} l_{x+k} + \frac{1}{2}.$$

## Valor del dinero en el tiempo

Con una tasa técnica efectiva anual $i$, el factor de descuento es $v = (1+i)^{-1}$ y la tasa de descuento es $d = i/(1+i)$.

## Valores conmutados

Los conmutados combinan supervivencia y descuento en una sola tabla y simplifican todos los cálculos:

$$D_x = v^{x} l_x, \qquad N_x = \sum_{k=x}^{\omega} D_k, \qquad C_x = v^{x+1} d_x, \qquad M_x = \sum_{k=x}^{\omega} C_k.$$

## Valores presentes actuariales

Para una suma asegurada unitaria pagadera al final del año de fallecimiento:

| Beneficio | Notación | Fórmula |
|---|---|---|
| Seguro de vida entera | $A_x$ | $M_x / D_x$ |
| Seguro temporal a $n$ años | $A^{1}_{x:\overline{n}\vert}$ | $(M_x - M_{x+n})/D_x$ |
| Dotal puro | ${}_nE_x$ | $D_{x+n}/D_x$ |
| Dotal mixto | $A_{x:\overline{n}\vert}$ | $A^{1}_{x:\overline{n}\vert} + {}_nE_x$ |
| Anualidad vitalicia anticipada | $\ddot a_x$ | $N_x / D_x$ |
| Anualidad temporal anticipada | $\ddot a_{x:\overline{n}\vert}$ | $(N_x - N_{x+n})/D_x$ |

## Principio de equivalencia y prima neta

La prima neta nivelada $P$ iguala el valor presente actuarial de las primas con el de los beneficios:

$$P\,\ddot a = A \quad\Longrightarrow\quad P = \frac{A}{\ddot a}.$$

Así, $P_x = A_x/\ddot a_x$ para vida entera; $P^{1}_{x:\overline{n}\vert} = A^{1}_{x:\overline{n}\vert}/\ddot a_{x:\overline{n}\vert}$ para temporal, y $P_{x:\overline{n}\vert} = A_{x:\overline{n}\vert}/\ddot a_{x:\overline{n}\vert}$ para dotal mixto.

## Reserva matemática prospectiva

Al final del año $t$, la reserva es la diferencia entre lo que la aseguradora debe y lo que todavía recibirá:

$${}_tV = \text{VPA}_{x+t}(\text{beneficios futuros}) - P\cdot\text{VPA}_{x+t}(\text{primas futuras}).$$

Por ejemplo, en vida entera ${}_tV_x = A_{x+t} - P_x\,\ddot a_{x+t}$, y en el dotal mixto ${}_tV = A_{x+t:\overline{n-t}\vert} - P\,\ddot a_{x+t:\overline{n-t}\vert}$, con ${}_nV = 1$.

## Identidades de control

Para auditar la implementación se verifican dos identidades exactas:

$$A_x = 1 - d\,\ddot a_x, \qquad A_{x:\overline{n}\vert} = A^{1}_{x:\overline{n}\vert} + {}_nE_x.$$

En el cuaderno `notebooks/analisis_valuacion.ipynb` ambas se cumplen con diferencias del orden de $10^{-15}$ (error de redondeo de máquina).

# Cómo: metodología paso a paso

1. **Generación de insumos** (`src/generar_datos.py`). Se construye $q_x$ con Gompertz-Makeham y se simula una cartera de 600 pólizas: producto (35 % vida entera, 45 % temporal, 20 % dotal), edad de emisión ~ Normal(38, 10) acotada a [20, 65], plazos de 10 a 25 años, suma asegurada log-normal con mediana de \$800,000 y antigüedad aleatoria. La semilla fija garantiza reproducibilidad.
2. **Tabla de vida y conmutados** (`TablaActuarial.desde_qx`). Se calculan recursivamente $l_x$, $d_x$, $\mathring e_x$ y los cuatro conmutados con sumas acumuladas inversas.
3. **Valores presentes actuariales.** Cada fórmula del cuadro anterior es un método de la clase, lo que permite reutilizarla y probarla por separado.
4. **Primas netas.** Se aplica el principio de equivalencia para los tres productos y edades de 20 a 65 años.
5. **Reservas.** Se evalúa la fórmula prospectiva para cada año $t$ de vigencia.
6. **Valuación de cartera.** Para cada póliza se calculan la prima anual y la reserva a su antigüedad actual, multiplicadas por su suma asegurada; después se agregan por producto.
7. **Sensibilidad.** Se recalcula toda la tabla con tasas técnicas de 2 % a 10 %.
8. **Validación.** Se comprueban las identidades de control y la coherencia de las reservas (${}_0V = 0$, ${}_nV = 1$ en el dotal y ${}_nV = 0$ en el temporal).

# Resultados

## Mortalidad

![Probabilidad de muerte y sobrevivientes de la tabla construida.](../figures/fig01_mortalidad_supervivencia.png){width=100%}

La curva de $q_x$ en escala logarítmica es casi una recta a partir de los 30 años, que es la firma característica de la ley de Gompertz.

## Primas netas

Primas netas anuales por cada \$1,000,000 de suma asegurada, con tasa técnica de 5 %:

| Edad | $\mathring e_x$ | Vida entera | Temporal 20 | Dotal mixto 20 |
|---:|---:|---:|---:|---:|
| 25 | 53.2 | \$4,912 | \$976 | \$29,300 |
| 35 | 43.6 | \$8,034 | \$2,224 | \$29,900 |
| 45 | 34.2 | \$13,388 | \$5,457 | \$31,484 |
| 55 | 25.3 | \$22,824 | \$13,584 | \$35,672 |
| 65 | 17.3 | \$40,127 | \$32,558 | \$46,709 |

![Prima neta anual por edad de emisión.](../figures/fig02_primas_por_edad.png){width=88%}

El temporal es el producto más barato porque solo cubre el riesgo de muerte durante el plazo. El dotal mixto es el más caro porque garantiza el pago de la suma asegurada, sea por fallecimiento o por supervivencia; su prima depende poco de la edad, ya que está dominada por el componente de ahorro.

## Reservas

![Trayectoria de la reserva matemática para un asegurado de 35 años.](../figures/fig03_reservas.png){width=88%}

| Año $t$ | Vida entera | Dotal mixto 20 | Temporal 20 |
|---:|---:|---:|---:|
| 5 | \$39,870 | \$167,253 | \$6,019 |
| 10 | \$87,753 | \$379,546 | \$10,211 |
| 15 | \$144,352 | \$650,432 | \$9,864 |
| 20 | \$209,952 | \$1,000,000 | \$0 |

La reserva del dotal converge a la suma asegurada al vencimiento; la del temporal crece y luego se extingue, pues al final del plazo no queda obligación; la de vida entera crece de forma continua hasta la edad límite.

## Valuación de la cartera

| Producto | Pólizas | Suma asegurada | Prima neta anual | Reserva |
|---|---:|---:|---:|---:|
| Vida entera | 199 | \$187.0 M | \$2.04 M | \$34.54 M |
| Temporal | 285 | \$253.5 M | \$0.94 M | \$2.91 M |
| Dotal mixto | 116 | \$109.0 M | \$4.90 M | \$43.42 M |
| **Total** | **600** | **\$549.5 M** | **\$7.87 M** | **\$80.87 M** |

![Reserva por producto y distribución de sumas aseguradas.](../figures/fig05_cartera.png){width=100%}

Aunque el temporal concentra la mayor suma asegurada, aporta apenas el 3.6 % de la reserva: el pasivo de la cartera proviene de los productos con componente de ahorro.

## Sensibilidad a la tasa técnica

| Tasa técnica | 3 % | 4 % | 5 % | 6 % | 7 % |
|---|---:|---:|---:|---:|---:|
| Prima vida entera, edad 35 | \$12,058 | \$9,809 | \$8,034 | \$6,643 | \$5,555 |

![Sensibilidad de la prima a la tasa técnica.](../figures/fig04_sensibilidad_tasa.png){width=88%}

Una reducción de 100 puntos base en la tasa técnica (de 5 % a 4 %) encarece la prima de vida entera en 22 %. Esto muestra por qué el regulador exige tasas técnicas prudentes y por qué el riesgo de tasa es material en los productos de largo plazo.

# Limitaciones y extensiones

- La tabla de mortalidad es paramétrica e ilustrativa; en la práctica se usan tablas de experiencia (por ejemplo, las tablas CNSF 2000-I o EMSSA). El código acepta cualquier `tabla_mortalidad.csv` con columnas `edad, qx`.
- Se calculan **primas netas**; la prima de tarifa agrega recargos por gastos de adquisición, administración y utilidad.
- La tasa técnica es determinista; una extensión natural es usar un modelo estocástico de tasas (ver el proyecto de Vasicek de este portafolio).
- No se modelan caducidades ni rescates, que reducen la reserva efectiva.

# Conclusiones

El motor de valuación implementa de forma auditable la teoría clásica de matemáticas actuariales de vida. Los resultados son coherentes con la teoría (identidades de control exactas, reservas con condiciones de frontera correctas) y permiten responder preguntas de negocio: cuánto cobrar por producto y edad, cuánto reservar para una cartera y cuánto cambian ambas cifras si se mueve la tasa técnica.

# Referencias

- Bowers, N. L., Gerber, H. U., Hickman, J. C., Jones, D. A. y Nesbitt, C. J. (1997). *Actuarial Mathematics* (2.ª ed.). Society of Actuaries.
- Dickson, D. C. M., Hardy, M. R. y Waters, H. R. (2020). *Actuarial Mathematics for Life Contingent Risks* (3.ª ed.). Cambridge University Press.
- Gerber, H. U. (1997). *Life Insurance Mathematics* (3.ª ed.). Springer.
- Makeham, W. M. (1860). On the law of mortality. *Journal of the Institute of Actuaries*, 8, 301–310.
- Ley de Instituciones de Seguros y de Fianzas (2013) y Circular Única de Seguros y Fianzas, Comisión Nacional de Seguros y Fianzas.
