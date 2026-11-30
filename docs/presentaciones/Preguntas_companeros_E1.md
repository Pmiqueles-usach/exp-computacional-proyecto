# Preguntas para los compañeros – Entrega 1 (martes 24 nov 2026)

Una pregunta por compañero, con una alternativa por si alguien la hace antes. Todas apuntan a lo que
pide el profesor: hipótesis falsable y validación con una prueba estadística.

---

## Alejandro: ¿el detector reconoce "texto de IA" o el estilo de cada modelo?

**Pregunta:**
> "Cuando dejas fuera una familia, el detector entrena con 3,200 textos de IA en vez de 4,000, y la
> proporción entre humanos e IA también cambia. ¿Cómo separas la caída de F1 que viene de *no haber
> visto al generador* de la que viene de *tener menos datos y otro balance de clases*? Por ejemplo,
> ¿agregas un control que quite 800 textos al azar de todas las familias?"

**Por qué es buena:** su hipótesis atribuye la caída de F1 a que el generador no estuvo en el
entrenamiento. Pero entre las dos condiciones también cambian el tamaño del entrenamiento y la
proporción de clases. Sin ese control no se puede saber cuál de las dos cosas causa la caída.

**Alternativa:** "Las 10 semillas salen del mismo dataset. ¿El Wilcoxon sobre semillas permite
concluir algo sobre *generadores* en general, o solo sobre esta muestra? Además, como los dos
conjuntos de prueba usan los mismos 200 textos humanos, ¿la caída de F1 viene solo del *recall* en
la IA?"

---

## Jonathan: dataset de intrusos CICIDS2017, ¿está desactualizado frente a ataques nuevos?

**Pregunta:**
> "¿Qué número concreto te diría que CICIDS2017 *no* está desactualizado? Si entrenas con 2017 y
> pruebas con ataques nuevos, ¿qué métrica, contra qué dataset más reciente y qué caída mínima
> tendrías que observar para aceptar tu hipótesis?"

**Por qué es buena:** el profesor le insistió en que la hipótesis fuera falsable y en usar el
procedimiento de evaluación del paper original. Hoy "desactualizado" no tiene una medida asociada.

**Alternativa:** "Si los ataques nuevos los generas tú con herramientas actuales, ¿cómo evitas que
la diferencia se deba a tu red de prueba y no a la antigüedad del dataset?" Es el mismo problema de
mi proyecto: un cambio de fuente.

---

## Joel: solución de machine learning validada con una prueba estadística

En el resumen de la reunión solo aparece que debe validar su modelo con una prueba estadística, no
cuál es su tema. La pregunta es general; ajustarla al escucharlo:

> "¿Contra qué *baseline* compararás tu modelo, y qué cuenta como una repetición independiente para
> la prueba estadística: semillas, *folds* o subconjuntos de datos distintos?"

**Por qué es buena:** obliga a definir con qué se compara y cuál es la unidad de análisis. Sin eso,
un p-valor no dice nada.

---

**Ojo con el horario:** según el resumen de la reunión del 19/11, Jonathan presenta a las 11:25,
la misma hora de mi presentación. Revisar el orden.
