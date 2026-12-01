# Guion – Presentación Entrega 2 / PoC (martes 1 dic 2026, 11:25, online)

**Entregable que se presenta:** el notebook `notebooks/01_PoC_preliminar.ipynb`, ejecutado en vivo con "Run All".
Repo público: <https://github.com/Pmiqueles-usach/exp-computacional-proyecto>. El dataset (5.167 portadoras) se
descarga en la Celda 2 desde Drive público. Ya verificado de extremo a extremo desde una cuenta externa.

**Duración estimada:** ≈ 9–10 min + preguntas.
**Qué evalúan en N1:** Evidencia de **código** (50 %), **hipótesis** (30 %), **plan de trabajo** (20 %).
Un PoC es un *programa que prueba la plausibilidad* del proyecto final: usa **datos reales**, **valida la idea**
y expone los **posibles problemas** de la solución. El guion está ordenado para que esas cuatro cosas se vean.

**Antes de empezar:** abre el notebook en Colab desde GitHub y lanza "Run All" ANTES de hablar (o ten una copia
ya ejecutada abierta). Mientras corre (~1 min con datos cacheados; ~2 min si descarga), vas narrando.

**Hilo:** qué valida el PoC (portada) → que corre desde cualquier cuenta (Celdas 1–2) → protocolo con datos reales
(Sec. 1) → que la "traducción" cambia la imagen (Sec. 2) → que el detector es viable y cuánto cuesta (Sec. 3) →
la brecha CSM existe y es heterogénea (Sec. 4) → las hipótesis corren, sin potencia aún (Sec. 5) →
problemas detectados y plan (Sec. 6).

---

### Portada / Celda de título (≈45 s)

> Esta semana traigo la prueba de concepto: el mismo diseño de la Entrega 1, pero **corriendo con datos reales
> de principio a fin**. La pregunta sigue siendo la misma: un detector entrenado con una sola cámara Kodak,
> evaluado en 9 cámaras que nunca vio, ¿recupera acierto si **normalizo la imagen de prueba** —recomprimiéndola
> en JPEG o alineando sus características con CORAL— **sin reentrenar**? El PoC no busca demostrar la hipótesis
> todavía; busca mostrar cuatro cosas: que el pipeline corre completo, que la **brecha CSM existe y es medible**,
> que las normalizaciones **cambian** el desempeño, y **cuánto cuesta** la corrida completa. Todo esto se ejecuta
> con "Run All" desde una cuenta externa; lo verifiqué clonando el repo en limpio y descargando el dataset.

### Celda 1 — Ambiente portable (≈30 s) · *Evidencia de código*

> La primera celda hace el proyecto reproducible: detecta si está en Colab, clona el repositorio público,
> instala las dependencias y fija la semilla. Cualquiera puede apretar "Run All" sin configurar nada.
> Esto es parte de lo que pide la entrega: *el código debe correr sin errores desde una cuenta externa*.

### Celda 2 — Datos y Dask (≈45 s) · *Datos reales*

*Señala la tabla de imágenes por cámara.*

> La segunda celda descarga el subconjunto Dresden —**5.167 portadoras** en gris 256×256, de **10 modelos** de
> cámara— desde un enlace público, y levanta un cliente Dask para paralelizar. El detalle importante: uso
> **hilos, no procesos**, porque el núcleo de características está compilado con numba y libera el GIL; con
> procesos habría que recompilar en cada uno. La tabla muestra cuántas imágenes aporta cada cámara: Kodak
> domina (es la fuente), y las Agfa son las más escasas.

### Sección 1 — Datos y protocolo (≈1 min) · *Diseño*

*Muestra la grilla de una imagen por dominio.*

> El protocolo separa tres roles. **Entreno** con unidades Kodak 0–2. Tengo un **control** con otras unidades
> Kodak, las 3 y 4: mismo modelo, dispositivo distinto. Y **pruebo** con 9 modelos nuevos. Ese control es clave:
> separa el efecto de *cambiar de dispositivo* del de *cambiar de modelo*. La figura muestra una portadora de
> cada dominio: a ojo son fotos normales; la huella que confunde al detector está en la textura fina, no en el
> contenido.

### Sección 2 — Inserción y normalizaciones (≈1 min) · *Validar la idea*

*Lee la lista de |Δ| medio.*

> Aquí verifico las dos piezas de la intervención. Primero las **normalizaciones**: mido cuánto cambia cada
> píxel respecto del original. "Ninguna" y "CORAL" dan 0 —CORAL no toca la imagen, trabaja sobre las
> características—; recomprimir en JPEG sí la cambia, más cuanto más baja la calidad (Q95 ≈ 0,7; Q75 ≈ 1,4).
> Segundo, la **inserción del mensaje**: con payload 0,1 cambia el **10 %** de los píxeles en ±1, justo lo
> esperado. Y el orden importa: **normalizo la portadora y recién después inserto el mensaje**; si recomprimiera
> el stego, dañaría el mensaje. Ese orden es una decisión de diseño, no un detalle.

### Sección 3 — Características SPAM y costo (≈1 min) · *Viabilidad + plan*

*Señala los tres números: ms/imagen, segundos/500, y el total estimado (ojo: dependen del equipo).*

> El detector usa SPAM, un vector de **686 dimensiones** de co-ocurrencias del ruido. Compilado con numba corre
> en **~1 ms por imagen en un equipo local, ~4–5 ms en Colab gratis**. Con eso **estimo el costo del diseño
> completo**: unas **631 mil extracciones**, que son **~10 minutos en equipo local o ~3 horas en Colab gratis**
> —la celda imprime el número del equipo donde corra—. Es una corrida de una sola vez, así que en cualquiera de
> los dos es **perfectamente viable**; y justifica por qué el PoC usa una grilla reducida.

### Sección 4 — PoC: grilla reducida y brecha CSM (≈1.5 min ⭐) · *La idea funciona*

*Primero la tabla BACC por condición; luego el heatmap y la columna de FPR.*

> Esta es la evidencia central. Con **1 semilla, 300 imágenes de entrenamiento y 60 por dominio** corro la grilla:
> 3 payloads × 6 condiciones × 10 dominios.
> - **La brecha CSM existe y es medible:** en payload 0,1 el control Kodak llega a **0,98**, pero las cámaras no
>   vistas promedian **0,82**.
> - **Es muy heterogénea:** el heatmap lo muestra —Canon Ixus55 se va a azar (FPR = **1,00**: marca *todas* las
>   limpias como stego), Agfa DC-733s y Pentax W60 también sufren (FPR ≈ 0,7), mientras Nikon casi no pierde.
>   Por eso la **unidad de análisis es la cámara**, no la imagen.
> - **Las normalizaciones cambian el desempeño:** en la tabla, la BACC media sube de **0,836** sin hacer nada a
>   **0,90–0,92** con CORAL o JPEG; y a payload bajo (0,05) CORAL pasa a ser claramente el mejor. El resultado
>   **no es trivial**: hay condiciones y cámaras donde cuesta. Eso es justo lo que el experimento completo debe
>   resolver.

### Sección 5 — Pruebas preliminares H1–H3 (≈1.5 min ⭐⭐) · *Hipótesis*

*Aclara de entrada que es solo verificación de código.*

> Acá conecto con las tres hipótesis preregistradas. **Importante: esto corre solo para verificar que el código
> estadístico funciona; el PoC tiene una sola semilla, no tiene potencia**, así que no afirmo nada todavía.
> - **H1** (recomprimir a Q85 sube el acierto): Wilcoxon da mediana de mejora +0,05 y **p = 0,082** — la misma
>   señal del piloto de la Entrega 1, aún no significativa.
> - **H2** (da lo mismo la tabla de Kodak que una estándar): TOST, aún no concluyente.
> - **H3** (la mejora crece con el payload): Page da **p = 0,021**, pero con la corrección de Holm queda en 0,064.
>
> O sea: el **aparato de prueba está completo y corre** —Wilcoxon, TOST, Page, Holm, bootstrap—; lo único que
> falta es **potencia estadística**, que llega con las 10 semillas confirmatorias de la Entrega 3.

### Sección 6 — Problemas detectados y decisiones (≈1 min) · *Posibles problemas de la solución*

> Un PoC también sirve para encontrar los problemas temprano, y encontré varios:
> 1. **Dask con procesos** recompilaba numba en cada worker y el piloto pasaba de 10 minutos → cambié a **hilos**
>    (el núcleo es `nogil`).
> 2. **CORAL** con `fractional_matrix_power` costaba ~1,6 s por llamada → lo reemplacé por `eigh` y precalculo la
>    raíz de la covarianza de la fuente.
> 3. La **brecha es heterogénea** → fija la decisión metodológica de analizar por cámara (n = 9).
> 4. El error de las cámaras no vistas es casi todo **falsas alarmas** (FPR alta), igual que con SRNet en mi tesis.

### Cierre / Plan (≈30 s)

> En resumen: el PoC demuestra que el proyecto es **plausible y ejecutable de punta a punta con datos reales**;
> la brecha CSM está medida y las normalizaciones mueven la aguja. El plan: **Entrega 3**, corrida completa con
> 10 semillas y las pruebas de hipótesis con potencia; **Entrega 4**, robustez (segundo detector, caso en que la
> recompresión también daña el mensaje) y reporte final. Gracias, quedo atento a preguntas.

---

## Preguntas probables y respuestas cortas

| Pregunta | Respuesta |
|---|---|
| ¿Por qué el p no es significativo? | Es un PoC con **1 semilla**: sin potencia a propósito. La prueba confirmatoria usa 10 semillas nuevas (E3). |
| ¿Por qué 300 imágenes y no 1.000? | Grilla reducida para que el PoC corra en ~1–2 min. El costo completo lo estimo en la Sección 3 (~10 min local / ~3 h en Colab gratis). |
| ¿3 horas en Colab no es mucho? | Es una corrida **única** de confirmación (E3). Colab aguanta una sesión activa larga; si no, se corre local en ~10 min o por tramos de β. El número depende del equipo y la celda lo imprime. |
| ¿El código corre desde otra cuenta? | Sí, verificado: clon limpio del repo + descarga del ZIP con gdown + "Run All", 0 errores. |
| ¿Por qué hilos y no procesos en Dask? | SPAM está en numba `nogil`; con procesos habría que serializar y recompilar en cada uno (>10 min). |
| ¿Por qué la cámara es la unidad y no la imagen? | Las semillas dentro de una cámara no son independientes; usar imágenes inflaría la n artificialmente. |
| ¿CORAL no mira las etiquetas de prueba? | No: alinea solo la covarianza de las características de prueba con la del entrenamiento; es no supervisado. |
| ¿Por qué se inserta el mensaje *después* de normalizar? | Para no dañar el ±1. Mido el caso favorable; el caso en que se recomprime un stego va como prueba exploratoria en E4. |
| ¿Qué muestra el heatmap? | BACC por cámara × condición en β = 0,1: dónde está la brecha (Canon, Agfa-733s, Pentax) y dónde no (Nikon). |
| ¿Dónde está el dato descargable? | Repo público en GitHub + ZIP del subconjunto en Drive público; ambos enlazados en el notebook. |

## Checklist antes de las 11:25

- [ ] Abrir el notebook en Colab desde GitHub y lanzar "Run All" (que termine sin errores en vivo o tener copia ejecutada).
- [ ] Probar compartir pantalla en la reunión online; tener el heatmap y la tabla BACC a la vista.
- [ ] Tener a mano el link del repo y del dataset.
- [ ] (Hecho) Token de GitHub revocado tras publicar.
