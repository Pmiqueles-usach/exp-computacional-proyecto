# Guion – Presentación Entrega 1 (martes 24 nov 2026, 11:25, online)

Archivo de diapositivas: `docs/presentaciones/Presentacion_Entrega1_Modulo3_simple.pptx` (versión divulgativa,
17 láminas, generada con `docs/generar_presentacion_E1_simple.py`). El texto de cada lámina es el mismo que está en
las **notas del orador**: si cambias la presentación, actualiza también este guion.
Duración estimada: **≈ 14 minutos** + preguntas. No hay límite estricto, pero sé breve.
Regla de oro: el profesor insistió en dos cosas → **hipótesis falsable** y **validación con test estadístico**.
Esas dos ideas deben quedar claras sí o sí (láminas 8, 9 y 11).

Hilo de la presentación: qué es esconder un mensaje (1–2) → la investigación original de Dresden y la mía, con la
misma estructura (3–4) → el problema y la idea (5–6) → por qué JPEG (7) → hipótesis y cómo se prueban (8–9) →
experimento y piloto (10–11) → implementación, limitaciones y plan (12–13) → resumen.

---

## Guion versión divulgativa (la que se usa)

### Portada (≈20 s)

> Buenos días. Les voy a contar un problema de seguridad con imágenes, pero lo explico sin suponer que saben de procesamiento de imágenes. La pregunta en una línea: tengo un detector que funciona muy bien con fotos de una cámara; ¿puedo hacer que funcione con otras cámaras sin volver a entrenarlo? Los datos son públicos, de Kaggle (Dresden Image Database).

### 1. Esconder un mensaje dentro de una foto (esteganografía) (≈45 s)

> Una foto digital es una tabla de números. Cada punto, un píxel, tiene un brillo entre 0 y 255. Para esconder un mensaje basta con subir o bajar en 1 el brillo de algunos píxeles. A la izquierda la foto original, al centro la misma foto con un mensaje escondido: no se nota. A la derecha muestro dónde cambió, aumentado para que se vea. Esto se usa, por ejemplo, para sacar información de una empresa escondida en fotos. El estegoanálisis es el detector que intenta descubrirlo.

### 2. ¿Cómo aprende el detector? (≈45 s)

> El detector aprende con ejemplos: le muestro mil fotos limpias y mil con mensaje, todas de una cámara Kodak. No mira lo que hay en la foto, sino la 'textura fina': cómo se relaciona cada píxel con sus vecinos. El mensaje agrega un poquito de ruido y el detector aprende a notarlo. Con fotos de la misma cámara acierta 99 %. Es como un perro detector entrenado en un solo aeropuerto.

### 3. La investigación original: Dresden (Gloe & Böhme, 2010) (≈1 min)

*Lee las cuatro filas de arriba abajo: pregunta, hipótesis, qué hicieron, qué encontraron.*

> Antes de mi proyecto, la investigación de la que salen los datos: el paper de Gloe y Böhme, de 2010. Es un paper que presenta una base de datos, así que no escribe una pregunta y una hipótesis como tales; las reconstruyo de su resumen. La pregunta: ¿se puede armar una base de fotos pública y controlada para comparar los métodos que identifican con qué cámara se tomó una foto? La hipótesis: cada cámara deja dos huellas, la de su modelo y la de su unidad, y si varias unidades del mismo modelo fotografían las mismas escenas, las dos se pueden estudiar por separado. Qué hicieron: más de 14 mil fotos en Dresden con 73 cámaras de sólo 25 modelos, todas con las mismas escenas, y además fotos para medir el ruido de cada sensor y la compresión de cada modelo. Qué encontraron: validan que las dos huellas se pueden separar, y publican la base libre; una copia es la que está en Kaggle. Para ellos la huella de la cámara es algo útil, porque dice de dónde viene una foto.

### 4. Mi investigación: la misma huella, ahora como problema (≈1.5 min ⭐)

*Mismas filas que la lámina anterior: muestra que es la misma estructura, pero con la huella como problema.*

> Mi investigación parte justo de ahí, pero usa la huella al revés. Si Dresden tiene razón y cada modelo deja su propia huella, un detector de mensajes entrenado con un solo modelo debería confundir la huella de los otros modelos con un mensaje, y la de otra unidad del mismo modelo no. Mi pregunta: si entreno sólo con Kodak, ¿el detector recupera parte del acierto perdido cuando fotocopio, o sea recomprimo en JPEG, las fotos de otras cámaras, sin reentrenarlo? Mi hipótesis: falla porque confunde la huella con un mensaje, y si borro la huella, recupera parte del acierto. Cómo lo investigo: uso 5,167 fotos de 10 modelos de la misma base; entreno con tres unidades Kodak, pruebo con las otras unidades Kodak como control y con 9 modelos distintos, y vario la forma de traducir y el tamaño del mensaje, con 10 repeticiones. El piloto ya apunta a lo que sugiere Dresden: con otra unidad Kodak acierta 99 %, con otros modelos 84 % en promedio y con la Canon 50 %. Y fotocopiar sube el promedio a 92 %, aunque todavía no es significativo. En resumen: ellos usan la huella para saber de dónde viene una foto; yo la neutralizo en la copia que revisa el detector, para que no la confunda con un mensaje. La foto original no se toca. En las láminas siguientes explico el problema, la idea y el detalle de las hipótesis.

### 5. El problema: cada cámara tiene su propio "acento" (≈1 min)

*Señala la barra de la Canon (50 %) y la línea del azar.*

> Este es el problema. Si le paso fotos de otras cámaras, el detector empieza a fallar. Las barras muestran el % de acierto con cada cámara (datos reales de mi piloto). Con otra Kodak sigue en 99 %, pero con la Canon baja a 50 %, que es lanzar una moneda. ¿Por qué? Cada cámara tiene su 'acento': su sensor y su forma de comprimir dejan una huella en la textura, y el detector la confunde con un mensaje. Entonces acusa fotos inocentes: falsas alarmas. Esto se llama Cover Source Mismatch. Y reentrenar para cada cámara del mundo no es posible.

### 6. La idea: "traducir" la foto antes de revisarla (≈1 min)

> Mi idea es no tocar el detector, sino 'traducir' la foto antes de revisarla. Opción A: volver a guardarla en JPEG con una calidad fija; es como fotocopiar todos los documentos en la misma máquina, así se pierde la huella de la impresora original. Opción B, llamada CORAL: no toco la foto, ajusto los números que mide el detector para que estén en la misma escala que en Kodak, como calibrar una balanza. En mi tesis vi que fotocopiar ayudaba entre 9 y 15 puntos, pero sólo con 2 cámaras. Por eso aquí lo pruebo en serio con 9.

### 7. ¿Por qué recomprimir en JPEG? (≈1 min 🆕)

*Recorre el esquema de izquierda a derecha y luego las cuatro razones.*

> ¿Por qué justamente recomprimir en JPEG? Porque buena parte de la huella de cada cámara viene de cómo comprime sus fotos. La Canon comprime muy suave y deja pasar mucho ruido fino; la Nikon comprime más fuerte y deja poco; la Kodak con la que entrené está al medio. El detector mira justamente ese ruido fino, y como un mensaje ±1 también es ruido fino, con la Canon cree ver mensajes donde no los hay. Si vuelvo a guardar todas las fotos en JPEG con la misma calidad, todas pasan por la misma última etapa y quedan con un acento parecido; elegí calidad 85 porque es cercana a la compresión de la Kodak. Además no necesita nada de la cámara nueva, es estándar y rápido, y tiene una perilla, la calidad, para ver si comprimir más ayuda más. El costo: también borra detalle, puede bajar un poco el acierto donde ya funcionaba, y dañaría un mensaje que ya esté en la foto; por eso en el experimento el mensaje se esconde después.

**Si preguntan por datos:** medí el ruido fino de cada cámara; la fotocopia acerca a la Kodak a las más ruidosas (Canon de 2.3 a 1.3, Pentax de 2.1 a 1.3; Kodak 0.86), pero no es perfecto: en la Agfa DC-733s el ruido medido sube. Por eso lo pruebo y no lo doy por hecho.

### 8. La hipótesis que propongo y las preguntas que responde (≈1.5 min ⭐⭐ la más importante)

*Señala cada columna: pregunta → flecha → hipótesis → prueba.*

> Esta es la idea central del proyecto en una frase. Mi hipótesis: el detector falla con otras cámaras porque confunde la huella de cada cámara con un mensaje; si fotocopio la foto, es decir, la recomprimo en JPEG antes de revisarla, borro esa huella y el detector entrenado sólo con Kodak recupera parte del acierto perdido, sin reentrenarlo. De esa hipótesis salen tres preguntas, y cada una tiene su respuesta esperada. P1, ¿funciona?: espero que sí, que recomprimir a calidad 85 suba el acierto; lo pruebo con Wilcoxon. P2, ¿por qué funciona?: si es porque borra la huella, no debería hacer falta imitar a Kodak; cualquier fotocopia debería servir igual; lo pruebo con TOST, que es una prueba de equivalencia. P3, ¿cuándo funciona?: espero que ayude más mientras más grande sea el mensaje; lo pruebo con Page, que revisa si la mejora sube en orden. En la lámina siguiente muestro qué resultado haría falsa a cada una.

### 9. Cómo pruebo cada hipótesis (se pueden demostrar falsas) (≈1.5 min ⭐)

> Ahora, cómo pruebo cada hipótesis y qué resultado la haría falsa. H1: fotocopiar a calidad 85 % sube el acierto; uso Wilcoxon, que básicamente revisa si en la mayoría de las 9 cámaras mejora y cuánto, sin suponer distribución normal. H2: da lo mismo usar la configuración de Kodak que una estándar; aquí uso TOST, porque para afirmar que dos cosas son iguales no basta con 'no encontrar diferencia', hay que demostrar que la diferencia es menor a 2 puntos. H3: mientras más grande el mensaje, más ayuda; Page revisa si la mejora sube en orden. Cada cámara es como un paciente: son 9. Uso p < 0.05 con corrección de Holm porque hago 3 pruebas, y todo se fijó antes de la corrida final.

### 10. El experimento, paso a paso (≈1 min)

> El experimento: entreno una sola vez con Kodak. Tomo las fotos de una cámara nueva, las traduzco (o no, para tener con qué comparar), recién ahí escondo el mensaje, y el detector decide. Cuento aciertos y falsas alarmas. Vario la forma de traducir (6 opciones), el tamaño del mensaje (3), la cámara (9 nuevas más otra Kodak de control) y repito 10 veces. Son 1,800 mediciones. La medida principal es el % de acierto balanceado (BACC): promedia el acierto en fotos limpias y con mensaje, así 50 % es azar.

### 11. Primeros resultados (piloto con datos reales) (≈1 min)

*Naranja = sin hacer nada; azul = después de fotocopiar.*

> Ya tengo un piloto con datos reales y 3 repeticiones. Naranja es sin hacer nada, azul es después de fotocopiar. En promedio el acierto sube de 84 a 92 %. Ayuda mucho donde el detector fallaba, como la Canon, pero cuesta un poco donde ya funcionaba, como las Nikon. Y la fotocopia tipo Kodak empeora la Fujifilm, así que H2 podría salir falsa: el resultado no es obvio. Importante: el p da 0.08, o sea todavía no es significativo. Es un piloto para ver que todo funciona; la prueba real se hace con 10 repeticiones y semillas nuevas.

### 12. Cómo está implementado (≈30 s)

> Todo está en Python, en GitHub y Colab: cualquiera puede apretar Run All y reproducirlo. Es rápido: el piloto tomó tres minutos y medio. Las pruebas estadísticas están programadas aparte y se aplican exactamente como las fijé antes, para no buscar el resultado después de ver los datos.

### 13. Limitaciones y plan de trabajo (≈45 s)

> Limitaciones: 9 cámaras es poco, por eso uso pruebas exactas y tamaños de efecto. La forma de esconder el mensaje es simple; los métodos modernos son más astutos y quedan como extensión. Y mido las falsas alarmas porque en la vida real casi ninguna foto trae mensaje. Una limitación importante: en mi diseño el mensaje se esconde después de fotocopiar, así que mido si el detector funciona cuando la foto ya no trae la huella de su cámara. Es el caso favorable. Si quien vigila recomprime una foto que ya trae el mensaje, la fotocopia también daña el mensaje y el detector podría perderlo. Ese caso lo mido aparte, como prueba exploratoria en la entrega final. El plan: la próxima semana el notebook en Colab, luego la corrida completa, y al final el reporte.

### En resumen (≈20 s)

> En resumen: el detector entrenado con una cámara se equivoca con otras. Mi idea es traducir la foto antes de revisarla, sin reentrenar. Y lo pruebo con 9 cámaras, 3 hipótesis falsables y pruebas estadísticas fijadas de antemano. Gracias, quedo atento a preguntas.

### Respaldo: glosario (sólo si preguntan)

> Lámina de respaldo: úsala sólo si alguien pregunta por un término.

### Referencias (sólo si preguntan)

Sin guion: lámina de consulta.

---

## Preguntas probables y respuestas cortas

| Pregunta | Respuesta |
|---|---|
| ¿Qué es BACC? | Exactitud balanceada: promedio de la tasa de acierto en limpias y en stego. Evita que el desbalance engañe. |
| ¿Qué es β / payload? | Proporción de píxeles modificados ±1. β = 0.4 es mensaje grande, 0.05 pequeño (difícil de detectar). |
| ¿Por qué Wilcoxon y no t de Student? | n = 9 y no asumo normalidad; Wilcoxon exacto es no paramétrico y pareado. |
| ¿Por qué Holm? | Son 3 hipótesis confirmatorias; controla el error familiar sin ser tan conservador como Bonferroni. |
| ¿Por qué TOST en H2? | Porque H2 afirma *igualdad*; un "no significativo" no prueba igualdad, la prueba de equivalencia sí. |
| ¿Qué es CORAL? | Alinea la covarianza de las características de prueba (sin etiquetas) con la del entrenamiento. Es el análogo clásico de AdaBN. |
| ¿No es obvio que funcione? | No: el piloto muestra que empeora algunas cámaras (Nikon) y que la tabla Kodak empeora Fujifilm. El resultado puede salir en contra. |
| ¿La "fotocopia" no borra también el mensaje? | En el diseño el mensaje se esconde **después** de recomprimir, así que mido el caso favorable: si el detector funciona cuando la foto ya no trae la huella de su cámara. Si se recomprime una foto que ya trae el mensaje, el ±1 también se daña; ese caso lo mido aparte como prueba exploratoria en E4. |
| ¿"Devuelve el acierto" significa volver al 99 %? | No. H1 sólo afirma que el acierto **sube** respecto de no hacer nada (Δ > 0 en las 9 cámaras, Wilcoxon). Cuánto se acerca al nivel Kodak se informa como tamaño de efecto. |
| ¿Por qué un detector clásico y no una CNN? | Es barato, reproducible en Colab y permite ver si el efecto observado con SRNet es general entre familias de detector. |
| ¿Por qué el p del piloto no es significativo? | Solo 3 semillas; es un piloto de viabilidad, no confirmatorio. |
| ¿Cuál es el aporte? | Evaluar sistemáticamente, en 9 cámaras, si la normalización por recompresión mitiga el CSM y de qué depende. |
| ¿Por qué JPEG y no otro filtro? | Porque gran parte de la huella de cada cámara viene de cómo comprime: la Canon comprime muy suave (deja mucho ruido fino) y la Nikon más fuerte. Recomprimir con la misma calidad hace pasar todas las fotos por la misma última etapa. Además es estándar, rápido y no necesita nada de la cámara nueva. |
| ¿Por qué calidad 85? | Es cercana a la compresión de la Kodak de entrenamiento (≈ Q87). H2 prueba si hace falta imitar exactamente la tabla de Kodak o si basta una estándar. |
| ¿El paper original tenía pregunta e hipótesis? | Es un paper que presenta una base de datos: no las escribe como tales. Las reconstruí de su resumen (lo dice la lámina 3). |
| ¿Qué tiene que ver Dresden con tu proyecto? | Dresden mostró que la huella del modelo y la de la unidad se pueden separar. Yo uso eso: entreno con unidades Kodak, controlo con otras unidades Kodak (mismo modelo) y pruebo con otros modelos. En el piloto el detector sólo falla con otros modelos. |
| ¿Borrar la huella no es ocultar de dónde viene la foto (borrar evidencia)? | No. La foto original queda intacta; la huella sólo se neutraliza en la copia que analiza el detector, para que no la confunda con un mensaje. |

## Checklist antes de las 11:25

- [ ] Abrir el .pptx y probar compartir pantalla en la reunión online.
- [ ] Verificar que se envió el correo de confirmación (el borrador aún dice "[Nombre]").
- [ ] Tener a mano los links de Kaggle y del paper (lámina 1 y 3).

---

## Anexo: guion de la versión técnica

Archivo: `docs/presentaciones/Presentacion_Entrega1_Modulo3.pptx` (14 láminas). Sólo como respaldo; no incluye las
láminas nuevas (investigación original, mi investigación, por qué JPEG, hipótesis central).

### Lámina 1 – Portada (≈20 s)

> "Buenos días. Mi proyecto se llama *¿Normalizar la imagen o alinear las características?*
> Trata sobre cómo mitigar, **sin reentrenar**, el problema de Cover Source Mismatch en estegoanálisis.
> Uso la Dresden Image Database, que está en Kaggle, y es el tema que le confirmé por correo."

### Lámina 2 – Problema (≈1 min)

> "El estegoanálisis consiste en decidir si una imagen tiene un mensaje oculto; en mi caso pensando
> en exfiltración de datos en una red.
> El problema es que los detectores se entrenan con imágenes de pocas cámaras, pero en la práctica
> llegan imágenes de muchas cámaras distintas. A esa diferencia entre entrenamiento y prueba se le
> llama **Cover Source Mismatch**, y hace que el detector falle, sobre todo con **falsas alarmas**:
> marca como sospechosas imágenes limpias.
> Reentrenar para cada cámara no es viable, así que busco correcciones que se apliquen **solo en la
> prueba**.
> En mi tesis, con una red SRNet, recomprimir la imagen de prueba en JPEG mejoró entre 9 y 15 puntos.
> Pero eso fue con **un solo par de cámaras y un solo tipo de detector**. La pregunta es si ese efecto
> es general."

### Lámina 3 – Proyecto base en Kaggle (≈45 s)

> "El dataset es Dresden, de Gloe y Böhme 2010. Uso un subconjunto de 5,167 imágenes de 10 modelos
> de cámara, en gris y a 256×256.
> La solución conocida, 'resuelta' cuando entrenamiento y prueba vienen de la misma cámara, es el
> detector clásico SPAM más ensemble FLD.
> Para el mismatch la literatura propone entrenar con más fuentes o adaptación de dominio tipo
> CORAL/AdaBN. Lo que **no se ha evaluado sistemáticamente entre cámaras** es normalizar la imagen
> recomprimiéndola. Ahí está el aporte."

### Lámina 4 – Pregunta de investigación (≈1 min) ⭐

Lee la pregunta casi textual, despacio:

> "Entreno el detector **solo con Kodak**. ¿Recomprimir en JPEG la imagen de una cámara no vista
> reduce la pérdida por mismatch, sin reentrenar? ¿Eso pasa porque se parece a la fuente de
> entrenamiento o es un efecto genérico de comprimir? ¿Y cambia con el tamaño del mensaje?
> Comparo dos familias: normalizar la **imagen** (JPEG Q95, Q85, Q75 y JPEG con la tabla de Kodak) y
> alinear las **características** (CORAL).
> Aclaro: **no** pregunto si el mismatch degrada la detección; eso ya se sabe. Lo uso solo como
> verificación."

### Lámina 5 – Plausibilidad (≈1 min)

> "¿Por qué debería funcionar? Cada cámara deja una huella: ruido del sensor, procesamiento y su
> tabla JPEG. El detector confunde esa huella con mensaje oculto. Si recomprimo con una tabla común,
> borro esa huella; y como el mensaje se inserta **después**, no lo atenúo.
> Además tengo evidencia propia de la tesis, literatura de adaptación de dominio, y un piloto con
> datos reales que ya muestra el efecto."

### Lámina 6 – Hipótesis (≈1.5 min) ⭐⭐ la más importante

> "Tengo tres hipótesis **preregistradas y falsables**. La unidad de análisis es la **cámara no
> vista**, son 9, con la exactitud balanceada (BACC) promediada en 10 semillas. Uso α = 0.05 con
> corrección de Holm.
> - **H1:** con payload β = 0.1, recomprimir a Q85 **aumenta** la BACC. Prueba: Wilcoxon exacto
>   unilateral. Se falsa si en la mayoría de cámaras no mejora o empeora.
> - **H2:** la ganancia **no depende** de usar la tabla de Kodak: tabla Kodak y Q85 son equivalentes
>   dentro de ±2 puntos. Prueba de equivalencia TOST. Se falsa si Kodak supera a Q85 por más de 2 pp.
> - **H3:** la ganancia **crece con el payload**. Prueba de tendencia de Page.
> Lo demás (Friedman, CORAL contra JPEG, modelo mixto) es exploratorio y lo reporto como tal."

Si preguntan *¿por qué cámara y no imagen como unidad?*: "porque las semillas dentro de una misma
cámara no son independientes; si uso imágenes inflaría artificialmente la n."

### Lámina 7 – Diseño experimental (≈1 min)

> "Variables independientes: la normalización, con 6 niveles, y el payload, con 3.
> Bloque: el dominio de prueba, 9 cámaras más un control Kodak con otros dispositivos.
> Réplica: 10 semillas. Variable dependiente principal: BACC; también FPR, FNR y AUC.
> Controlo el detector y el tamaño de entrenamiento. En total son **1,800 evaluaciones**."

### Lámina 8 – Protocolo (≈45 s)

> "Entreno **una sola vez** con Kodak. En la prueba normalizo la imagen limpia, inserto el mensaje
> después, extraigo SPAM y clasifico con el umbral del entrenamiento.
> Nunca uso etiquetas de prueba, ni para el umbral ni para CORAL.
> El control Kodak con otros dispositivos separa el cambio de dispositivo del cambio de modelo."

### Lámina 9 – Piloto: brecha CSM (≈1 min)

Señala la figura:

> "Esto ya corre con datos reales. Con β = 0.1, el control Kodak llega a 0.99, y las cámaras no
> vistas promedian 0.84. Pero es muy **heterogéneo**: Nikon casi no pierde, y Canon Ixus55 cae a 0.50,
> que es azar, con FPR de 1: todas las imágenes limpias las marca como stego.
> O sea, el error es de **falsas alarmas**, igual que en mi tesis con SRNet."

### Lámina 10 – Piloto: normalizaciones (≈1 min)

> "Con 3 semillas, en β = 0.1 la BACC media pasa de 0.84 sin normalizar a 0.92 con Q85.
> El test de H1 en el piloto da p = 0.082, o sea, **todavía no es significativo**, y no afirmo nada:
> la corrida confirmatoria usa semillas nuevas.
> Dos hallazgos interesantes: recomprimir ayuda donde hay brecha pero cuesta un poco donde no la hay
> (Nikon); y la tabla de Kodak empeora Fujifilm, así que H2 podría rechazarse: no es trivial.
> A payload bajo, β = 0.05, CORAL pasa a ser el mejor, coherente con H3."

### Lámina 11 – Operacionalización (≈40 s)

> "Todo está en Python, en GitHub y Colab, con la estructura del curso: notebooks, src y results.
> Para eficiencia uso numba para SPAM (~1 ms por imagen), broadcasting de numpy y Dask para paralelizar.
> Las pruebas estadísticas están en un módulo aparte que aplica exactamente lo preregistrado.
> El piloto tomó 212 segundos; la corrida completa debería tardar unos 12 minutos."

### Lámina 12 – Amenazas a la validez (≈40 s)

> "Las principales limitaciones: n = 9 cámaras es pequeño, por eso uso pruebas exactas, tamaños de
> efecto e intervalos; la inserción ±1 no es adaptativa, S-UNIWARD queda como extensión; y algunas
> cámaras Agfa tienen pocas imágenes."

### Lámina 13 – Plan (≈30 s)

> "Próxima semana: el PoC en Colab con 'Run All' desde una cuenta externa. Luego la corrida completa
> con las pruebas de hipótesis, y al final robustez y reporte."

### Lámina 14 – Cierre (≈10 s)

> "Eso es todo, quedo atento a sus comentarios."

---
