# Guion – Presentación Entrega 3 / Corrida confirmatoria (martes 8 dic 2026, 11:25, online)

**Entregable que se presenta:** el notebook `notebooks/02_experimentos_hipotesis.ipynb`, ejecutado con "Run All"
sobre la corrida confirmatoria de **10 semillas** (`results/metrics_summary.csv`, **1.800 evaluaciones**).
Repo público: <https://github.com/Pmiqueles-usach/exp-computacional-proyecto>. El CSV ya generado viaja en el
repo, así que "Run All" en Colab carga los resultados al instante (no re-ejecuta las ~3 h de cómputo).

**Duración estimada:** ≈ 9–10 min + preguntas.
**Deck de apoyo:** `Presentacion_Entrega3_Modulo3_USACH.pptx` (11 láminas, plantilla institucional) / `.pdf`.

**El titular (dilo tú mismo, sin rodeos):** con potencia, **las tres hipótesis preregistradas NO alcanzan
significancia tras Holm**. No es un fracaso: el efecto de normalizar es **real y grande en promedio (+8 pp)**,
pero **heterogéneo** entre cámaras (ayuda donde hay brecha, estorba donde no la hay). Eso es un hallazgo
falsable y refina la pregunta hacia la **normalización según la fuente** (etapa 3 de la tesis).

**Por qué este resultado es bueno para la nota:** el profesor exige hipótesis falsables y validación con test
estadístico. Preinscribimos H1–H3 en la E1 *antes* de ver los datos, corrimos el test exigente y reportamos lo
que salió, con tamaños de efecto e intervalos de confianza. Eso es ciencia honesta, no "p-hacking".

**Antes de empezar:** ten el notebook ejecutado abierto (o lánzalo en Colab). La lámina clave es la **6**
(heterogeneidad por cámara): es la que explica todo. Ensaya el tránsito lámina 5 → 6.

**Hilo:** en qué etapa estamos y qué cambia (potencia) → recordatorio de H1–H3 → la corrida (1.800 evals,
10 min) → resultado confirmatorio honesto (no significativo) → **el porqué: heterogeneidad** ⭐ → exploratorio
con más potencia (sí ayuda) → brecha vs ganancia (pista para E4) → conclusión y plan → anexo.

---

### Portada (≈50 s)

> Esta semana traigo la corrida confirmatoria, ya con potencia: las 10 semillas nuevas que anuncié en el PoC,
> 1.800 evaluaciones. Adelanto el titular porque es el corazón de la entrega y es un resultado honesto: con
> potencia, mis tres hipótesis preregistradas **no** alcanzan significancia tras la corrección de Holm. Pero eso
> no es un fracaso, es el hallazgo. El efecto de normalizar es real y grande en promedio —más de ocho puntos de
> acierto—; lo que impide que el test lo declare significativo es que es **muy heterogéneo** entre cámaras: ayuda
> muchísimo donde hay brecha y estorba un poco donde no la hay. Esa heterogeneidad, que es falsable y la dejé
> preinscrita, refina mi pregunta hacia la normalización según la fuente, que es la etapa 3 de mi tesis.

### Lámina 2 — ¿En qué etapa estamos y qué cambia? (≈1 min) · *Plan + rigor*

> Para ubicarnos: en la E1 presenté problema e hipótesis; en la E2, la prueba de concepto, que mostró que todo
> corre pero con una sola semilla, sin potencia. Hoy es la E3: la corrida completa con las 10 semillas, y ahora
> sí con potencia. Dos cosas clave. Qué cambia respecto del PoC: pasé de 1 a 10 semillas, de verificar código a
> poder concluir. Y, para la credibilidad: las hipótesis, la unidad de análisis, las pruebas y Holm los
> **preinscribí en la E1, antes de ver estos datos**. No ajusté nada después. Por eso el resultado, salga como
> salga, es creíble.

### Lámina 3 — Recordatorio de H1–H3 (≈1 min) · *Hipótesis falsables*

> Las tres hipótesis. **H1**: con un mensaje mediano (β = 0.1), recomprimir la foto a JPEG Q85 aumenta el
> acierto frente a no hacer nada; Wilcoxon. **H2**: esa ganancia no es específica de la cámara fuente —la tabla
> de compresión de la Kodak y una estándar dan lo mismo—; TOST, prueba de equivalencia. **H3**: la ganancia
> crece con el tamaño del mensaje; tendencia de Page. La unidad de análisis es **la cámara, no la foto**:
> promedio cada cámara sobre las 10 semillas y comparo las 9 no vistas, corrigiendo por 3 pruebas con Holm.

### Lámina 4 — La corrida confirmatoria (≈45 s) · *Código + viabilidad*

> El mismo pipeline del PoC, pero completo: 10 semillas nuevas (100–109, distintas del piloto para no
> contaminar), 3 tamaños de mensaje, 6 formas de tratar la foto, 9 cámaras más el control. **1.800
> evaluaciones**. Costó **630 segundos, unos 10 minutos** en mi equipo (≈ 3 h en Colab gratis); como es una sola
> vez, es viable. El notebook queda reproducible: clona el repo, baja el dataset público y carga el CSV ya
> generado, para que quien evalúe no espere las 3 horas.

### Lámina 5 — Resultado confirmatorio H1–H3 (≈1.5 min) · *Validación estadística*

> Y acá el resultado, tal cual salió. **Ninguna de las tres hipótesis, con Holm, llega a significancia.**
> - **H1**: recomprimir a Q85 da una mejora **media de +8 pp**, con un **IC95 que no incluye el cero** [+1.0,
>   +17.9] y un tamaño de efecto **grande (r = 0.56)**; pero el Wilcoxon da **p = 0.082**, que con Holm queda en
>   0.246.
> - **H2**: la equivalencia, **no concluyente** (p = 0.474).
> - **H3**: Page da **p = 0.099**, no significativa, y además la ganancia **no es monótona**: sube con mensaje
>   mediano y baja con mensaje grande (β = 0.4), porque ahí "no hacer nada" ya acierta casi todo → efecto techo.
>
> Entonces, ¿por qué no es un fracaso? Porque la **señal de H1 existe y es grande en promedio**; lo que la
> esconde es que el efecto es heterogéneo. Eso lo muestro ahora.

### Lámina 6 — ⭐ El porqué: la heterogeneidad (≈1.5 min, LA LÁMINA CLAVE) · *Interpretación*

*Deja que el gráfico hable: señala el contraste verde/naranjo.*

> Esta lámina explica todo. Cada barra es una cámara: verde si recomprimir a Q85 le sube el acierto, naranjo si
> se lo baja. Mire el contraste: donde la cámara tenía brecha, la ganancia es **enorme** —Canon **+41 pp**,
> Pentax +16, Agfa DC-733s +16—; pero donde ya andaba bien, las dos Nikon, normalizar les **quita 2–3 pp**.
> **6 de 9 mejoran, 3 empeoran.** El Wilcoxon trabaja con las 9 cámaras y, con 3 que van en contra, no llega a
> p < 0.05, aunque el promedio suba clarísimo. Y esa es la conclusión valiosa: **normalizar a todas por igual
> no es la respuesta; hay que normalizar según la cámara.** Eso conecta directo con la etapa 3 de mi tesis.

### Lámina 7 — Exploratorio con más potencia (≈1 min) · *Robustez del análisis*

> El análisis preregistrado es deliberadamente exigente: resume cada cámara en un número y compara 9. Pero mis
> análisis exploratorios, con más potencia, cuentan una historia coherente. **Friedman** confirma que las 6
> formas de tratar la foto difieren (p = 0.011). **CORAL** es la única condición que vence a "no hacer nada"
> **incluso tras Holm** (p = 0.010), porque ayuda de forma más pareja. Y el **modelo mixto**, que usa las 540
> observaciones con la cámara como efecto aleatorio, deja a "no hacer nada" **6 pp por debajo de CORAL**
> (p < 0.001). O sea: cuando uso toda la información, la ventaja de normalizar se confirma. El JPEG da el mayor
> acierto medio, pero CORAL es el más estable y el que pasa el test exigente.

### Lámina 8 — Brecha vs ganancia: la pista para E4 (≈1 min) · *Conexión con la tesis*

> Esta figura es la pista para la E4 y el puente con mi tesis. Cada punto es una cámara: en horizontal, cuánto
> pierde sin normalizar (su brecha); en vertical, cuánto gana al recomprimir. **Suben juntos, ρ = 0.97**: las
> cámaras con más brecha son las que más ganan, y las que casi no tienen brecha (Nikon) pierden un poco. Debo
> ser honesto: brecha y ganancia **comparten el término "sin normalizar"**, así que parte de esa correlación es
> acoplamiento matemático; por eso lo reporto como exploratorio. Pero la idea es sólida y es la etapa 3 de mi
> tesis: si pudiera estimar qué cámaras tienen brecha, normalizaría **solo esas**, no parejo a todas.

### Lámina 9 — Conclusión y plan E4 (≈45 s) · *Plan de trabajo*

> Qué concluyo. Uno: la brecha por cambiar de cámara es real, grande y muy desigual (control Kodak 99 % vs. no
> vistas 84 %). Dos: normalizar ayuda en promedio (+8 pp), pero no parejo, y por eso las hipótesis simples, tal
> como las escribí, no se confirman con el test exigente. Tres: la ganancia se concentra donde hay brecha. ¿Qué
> viene en la E4? Lo que este resultado me pide: **normalización según la fuente**, decidir cámara por cámara;
> robustez con un segundo detector; el caso en que recomprimir también daña el mensaje; y la sensibilidad al
> tamaño de entrenamiento y a la calidad. Las hipótesis no se abandonan: se **refinan**. El dato dice
> "normaliza, pero según la cámara".

### Lámina 10 — Anexo (solo si preguntan) · *Respaldo*

> Dejo la salida literal del notebook para seguir la ejecución: la brecha, las tres hipótesis con sus efectos e
> intervalos, los p corregidos por Holm, y abajo el exploratorio (Friedman, CORAL vs. ninguna, ρ brecha-ganancia).

### Cierre (≈20 s)

> En resumen: corrí el experimento con potencia y reporto honestamente que el test preregistrado no confirma
> H1–H3; pero el porqué —la heterogeneidad entre cámaras— es el verdadero resultado y marca el camino de la E4.
> Gracias, quedo atento a preguntas.

---

## Preguntas probables y respuestas cortas

| Pregunta | Respuesta |
|---|---|
| Si nada dio significativo, ¿fracasó el proyecto? | No. H1 tiene un efecto medio grande (+8 pp) con IC que excluye el cero y r = 0.56. Lo que impide la significancia es la **heterogeneidad**, y eso es en sí un hallazgo: motiva normalizar según la fuente. |
| ¿No estás justificando un resultado nulo a posteriori? | No: H1–H3, el test y Holm se **preinscribieron en la E1**. La heterogeneidad y el Spearman brecha-ganancia también estaban como análisis exploratorios declarados. |
| ¿Por qué el Wilcoxon no alcanza si el promedio sube tanto? | Porque trabaja sobre 9 cámaras y 3 van en contra (las Nikon). Es un test por **rangos**, robusto pero exigente con n = 9; no se deja arrastrar por un promedio que unos pocos casos empujan. |
| ¿Entonces CORAL es mejor que JPEG? | En acierto **medio**, JPEG Q75/Q85 son algo más altos (~93 %). Pero CORAL es **más pareja** entre cámaras, y por eso es la única que vence a "no hacer nada" en el test por cámara (Holm p = 0.010). Lo discuto en E4. |
| ¿Por qué H3 no es monótona? | Efecto techo: con β = 0.4 el mensaje es grande y "sin hacer nada" ya acierta ~93 %, así que queda poco margen para ganar. La ganancia es máxima con mensaje mediano. |
| ¿El ρ = 0.97 no está inflado? | Sí, en parte: brecha y ganancia comparten BACC(ninguna), hay acoplamiento matemático y efecto techo. Por eso es **exploratorio**; lo confirmo en E4 con un estimador de la brecha independiente del término compartido. |
| ¿10 semillas alcanzan para n = 9? | Las semillas dan **potencia dentro de cada cámara** (estabilizan su BACC); la n del test confirmatorio es el número de cámaras (9), fijado por diseño. El modelo mixto usa las 540 observaciones para más potencia. |
| ¿Cómo sé que no hiciste trampa con las semillas? | Las confirmatorias son 100–109, **distintas** de las del piloto (0–2). El piloto no se reusa para concluir. |
| ¿El notebook corre desde otra cuenta? | Sí: clona el repo, descarga el dataset público y **carga el CSV ya generado** (para no esperar ~3 h en Colab). El código que produjo el CSV queda a la vista en la celda. |

## Checklist antes de las 11:25

- [ ] Notebook `02_experimentos_hipotesis.ipynb` ejecutado y abierto (o listo para "Run All" en Colab).
- [ ] Deck/PDF E3 a la vista; ensayar el tránsito **lámina 5 → 6** (el resultado y su porqué).
- [ ] Tener clara la frase honesta: "no es significativo, y el porqué es el resultado".
- [ ] Repo y CSV pusheados a GitHub (con tu token).
- [ ] Probar compartir pantalla; tener la figura de heterogeneidad (lámina 6) a mano.
