# Guion – Presentación Entrega 4 / Prototipo final (martes 15 dic 2026, 11:25, online)

**Entregable que se presenta:** el notebook `notebooks/03_prototipo_final.ipynb`, ejecutado con "Run All".
Repo público: <https://github.com/Pmiqueles-usach/exp-computacional-proyecto>. El notebook carga los CSV ya
generados (corrida confirmatoria, distancias, logreg, n_train), así que "Run All" reproduce todo al instante.

**Duración estimada:** ≈ 9–10 min + preguntas.
**Deck de apoyo:** `Presentacion_Entrega4_Modulo3_USACH.pptx` (11 láminas) / `.pdf`.
**Reporte final:** `docs/Reporte_Final.md` (resumen completo del proyecto E1–E4).

**El titular:** la E3 mostró que normalizar parejo ayuda en promedio pero estorba a las cámaras sin brecha.
La E4 trae el **prototipo que resuelve eso**: *normalización según la fuente*, una regla que decide cámara
por cámara **sin reentrenar y sin etiquetas**, usando la distancia de las características SPAM a la fuente.
Alcanza casi el **oráculo** (93,3% vs 93,4%) y, sobre todo, es **segura**: no daña las cámaras bien
emparejadas. Más la robustez: 2.º detector, dosis-respuesta en Q y sensibilidad a n_train.

**Antes de empezar:** ten el notebook 03 ejecutado abierto. Las láminas clave son la **5** (señal valida la
ganancia) y la **6** (resultado: casi el oráculo). Ensaya el tránsito 6 → 7 (de "funciona" a "es seguro").

**Hilo:** de dónde venimos (problema de E3) → cómo funciona el prototipo (señal + umbral) → la señal predice
la ganancia (validación) → resultado: casi el oráculo → por qué importa: es seguro → robustez 1 (2.º
detector) → robustez 2 (dosis-respuesta + n_train) → síntesis y límites honestos → anexo.

---

### Portada (≈45 s)

> Última entrega. En la E3 encontré que normalizar todas las cámaras por igual sube el acierto en promedio
> pero es heterogéneo: ayuda donde hay brecha y estorba donde no la hay. Hoy traigo el prototipo final que
> resuelve eso: normalización según la fuente, una regla que decide cámara por cámara si conviene normalizar,
> sin reentrenar y, sobre todo, sin mirar las etiquetas de prueba. Y lo acompaño de las comprobaciones de
> robustez que prometí: un segundo detector, la dosis-respuesta en la compresión y la sensibilidad al tamaño
> de entrenamiento.

### Lámina 2 — De dónde venimos (≈45 s) · *Hilo con E3*

> Para ubicarnos: las entregas 1 a 3 están listas. La 3 dejó un hallazgo y un problema: normalizar parejo sube
> el acierto en promedio (+8 pp) pero estorba a las cámaras que ya andaban bien, las Nikon, que pierden 2–3 pp.
> La pregunta de hoy es clara: cómo normalizar solo las cámaras que lo necesitan. La idea del prototipo es
> decidir cámara por cámara con una señal que no mira las etiquetas: cuán ajena es cada cámara respecto de la
> Kodak de entrenamiento. Es la etapa 3 de mi tesis llevada al detector clásico.

### Lámina 3 — Cómo funciona (≈1 min) · *Método del prototipo*

> El prototipo tiene tres pasos. **Uno, la señal:** para cada cámara mido la distancia entre sus
> características SPAM y las de la fuente Kodak, sobre el lote de prueba **sin etiquetas**; eso mide cuán ajena
> es la cámara (la inserción ±1 apenas mueve la distribución, así que la señal es de las portadoras). **Dos, el
> umbral:** lo calibro con el **control Kodak** —otra unidad de la misma marca, el nivel "sin brecha"—; una
> cámara se normaliza solo si es bastante más ajena que un simple cambio de aparato. **Tres, la decisión:** si
> supera el umbral, normalizo (JPEG Q85); si no, dejo la imagen intacta. Nunca reentreno ni uso etiquetas de
> prueba. Todo se calibra en la fuente.

### Lámina 4 — La señal funciona (≈1 min) · *Validación de la señal*

*Señala que el eje vertical es la verificación, no un dato que el prototipo use.*

> Valido que la señal sirve. Cada punto es una cámara: en horizontal, la distancia a la fuente, la señal que sí
> puedo calcular sin etiquetas; en vertical, cuánto gana de verdad al normalizar, que es lo que no sabría en la
> práctica. **Suben juntas**: a más distancia, más ganancia (correlación fuerte). La línea vertical es el
> umbral. A su derecha, en verde, las cámaras que ganan, y el prototipo las normaliza; a su izquierda, en
> naranjo, las que no ganan o pierden (las Nikon), y las deja intactas. Lo clave: la decisión se toma **solo
> con el eje horizontal**; el vertical es la verificación de que acertó.

### Lámina 5 — Resultado: casi el oráculo (≈1.5 min ⭐) · *Resultado principal*

> El resultado. Las barras son el acierto medio de las 9 cámaras bajo cada política. Nunca normalizar se queda
> abajo (84,3%). Siempre Q85 sube harto (92,7%). El **prototipo adaptativo llega a 93,3%**, prácticamente
> pegado al **oráculo (93,4%)**, que es la política imposible que ya sabe la respuesta correcta por cámara
> porque usa las etiquetas. Que una regla **sin etiquetas** casi alcance ese techo es el resultado. Normaliza 5
> de 9 cámaras —las de brecha— y acierta la decisión en 8 de 9. Pero ojo: no gana por subir el promedio, gana
> por ser **seguro**, y eso lo muestro ahora.

### Lámina 6 — Por qué importa: es seguro (≈1.5 min ⭐⭐) · *Interpretación*

*Esta es la justificación de valor; no la saltes aunque el promedio suba poco.*

> Por qué el prototipo importa aunque el promedio suba poco. Cada barra es cuántos puntos **recupera** frente a
> normalizar todas por igual. Mire las **Nikon**: el prototipo no las normaliza y recupera los **+3,2 y +2,6
> pp** que la normalización uniforme les habría quitado. En las cámaras de brecha toma la misma decisión que
> normalizar parejo, así que no pierde su ganancia (recupera 0). Tiene un solo desacierto menor —la Agfa DC-504,
> −0,7 pp—. O sea: normalizar parejo es **arriesgado**; el prototipo es **casi dominante**, hace lo mejor cámara
> por cámara. El valor no es la décima de promedio: es **no arruinar lo que ya funcionaba**.

### Lámina 7 — Robustez 1: segundo detector (≈1 min) · *Robustez*

> Primera comprobación de robustez. Cambié el ensemble FLD por una **regresión logística** sin tocar nada más.
> El patrón se repite: sin hacer nada el acierto queda bajo (84% FLD, 83% logreg), y normalizar lo sube (Q85:
> 93% y 90%); CORAL da 90% con los dos. Con logreg, Friedman sigue significativo (p = 0,018) y CORAL vuelve a
> vencer a no hacer nada tras Holm (p = 0,010). Conclusión: la brecha **no es un artefacto del clasificador**,
> es el Cover Source Mismatch, y la normalización lo mitiga con cualquiera de los dos.

### Lámina 8 — Robustez 2: dosis-respuesta y n_train (≈1 min) · *Robustez*

> Segunda y tercera comprobación, en dos paneles. **Izquierda, dosis-respuesta:** comprimir más fuerte (bajar
> la calidad JPEG de Q95 a Q75) ayuda más, con una tendencia ordenada significativa (Page p = 0,021); eso apoya
> el mecanismo, porque más compresión borra mejor la huella de la cámara. **Derecha, sensibilidad a n_train:**
> la brecha y la ganancia por normalizar se mantienen al pasar de 250 a 1.000 imágenes de entrenamiento, así
> que no es un efecto de entrenar de más o de menos.

### Lámina 9 — Síntesis y límites honestos (≈1 min) · *Cierre del proyecto*

> Para cerrar el proyecto. **Qué logré:** medí la brecha en 9 cámaras, no en un par; mostré que normalizar sin
> reentrenar ayuda pero no parejo; construí un prototipo que decide por cámara **sin etiquetas** y casi alcanza
> el oráculo sin dañar las cámaras bien emparejadas; y verifiqué robustez con un 2.º detector, dosis-respuesta y
> n_train. **Límites honestos**, que también son parte del trabajo: a payload bajo (β = 0,05) CORAL le gana al
> JPEG, así que un prototipo completo adaptaría el **tipo** de normalización, no solo la decisión; la inserción
> ±1 es no adaptativa y falta el caso en que recomprimir dañe el mensaje; y el umbral usa una holgura fija que
> conviene calibrar por validación. Todo esto alimenta la etapa 3 de mi tesis.

### Lámina 10 — Anexo (solo si preguntan) · *Respaldo*

> Dejo la salida literal del notebook: arriba el prototipo con las políticas y el oráculo, abajo la robustez
> (los dos detectores, la dosis-respuesta y el n_train). Todo reproducible cargando los CSV ya generados.

### Cierre (≈20 s)

> Con esto cierro el proyecto: partí de una brecha heterogénea entre cámaras y llego a una regla que normaliza
> solo donde conviene, sin reentrenar y sin etiquetas. Gracias, quedo atento a preguntas.

---

## Preguntas probables y respuestas cortas

| Pregunta | Respuesta |
|---|---|
| Si el promedio sube solo +0,6 pp vs. siempre-Q85, ¿para qué el prototipo? | Porque "siempre normalizar" **daña** las cámaras sin brecha (Nikon −3 pp). El prototipo las deja intactas: es **seguro** (casi dominante por cámara), no solo un pelín mejor en media. En despliegue, no sabes si tu cámara es "Nikon" o "Canon": el prototipo lo decide bien sin etiquetas. |
| ¿Cómo calibras el umbral sin etiquetas? | Con el **control Kodak** (otra unidad, misma marca = sin brecha): es el nivel de distancia de un cambio de aparato. Normalizo solo lo que es claramente más ajeno. La holgura (×1,8) es el único hiperparámetro; hay un **plateau** amplio de umbrales con el mismo resultado. |
| ¿No usas las etiquetas al medir la distancia? | No. La distancia se calcula sobre el lote de prueba **mezclado y sin etiquetas**; como el ±1 apenas mueve la distribución, mide la estadística de las portadoras de esa cámara. Las etiquetas solo aparecen en el **oráculo**, que es la cota superior de comparación. |
| ¿Por qué la señal (distancia) predice la ganancia? | Porque la brecha nace de que las portadoras de la cámara nueva tienen estadísticas SPAM distintas de la fuente, y el detector las confunde con stego. Esa "lejanía" es justo lo que mide la distancia, y es lo que la recompresión reduce. Correlación distancia–brecha ρ ≈ 0,85. |
| ¿Y a payload bajo (β = 0,05)? | Ahí **CORAL supera al JPEG** (84% vs 79%). Lo reporto como límite: un prototipo completo elegiría también el **tipo** de normalización (JPEG vs CORAL) según la cámara y el payload, no solo si normalizar. Queda para la tesis. |
| ¿El 2.º detector da lo mismo? | El **patrón** sí (brecha + ganancia + CORAL vence a ninguna, Friedman p = 0,018). El nivel absoluto baja un poco (logreg es más simple). Lo importante: el fenómeno no es del clasificador, es del problema. |
| ¿Por qué más compresión ayuda más? | Recomprimir con una tabla fija reemplaza la huella de cuantización propia de cada cámara por una común y suaviza el ruido de alta frecuencia; cuanto más fuerte, más se uniforma la fuente. Por eso Q75 > Q85 > Q95 (dosis-respuesta, Page p = 0,021). |
| ¿Es reproducible? | Sí: el notebook carga los CSV ya generados (corrida, distancias, logreg, n_train) para no re-correr las horas de cómputo; el código que los produjo está en `src/` y en los scripts. |

## Checklist antes de las 11:25

- [ ] Notebook `03_prototipo_final.ipynb` ejecutado y abierto (Run All, 0 errores).
- [ ] Deck/PDF E4 a la vista; ensayar el tránsito **lámina 5 → 6** (de "funciona" a "es seguro").
- [ ] Tener clara la frase de valor: "no es +0,6 de promedio, es no arruinar las cámaras que ya funcionaban".
- [ ] Repo con todo pusheado (con tu token) y token revocado después.
- [ ] Reporte final (`docs/Reporte_Final.md`) entregado/enlazado donde lo pida el curso.
