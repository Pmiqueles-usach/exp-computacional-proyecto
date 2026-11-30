# Guion — Sección A (algoritmos en simple) · versión plantilla USACH

Láminas nuevas insertadas entre la lámina 2 (¿Cómo aprende el detector?) y la 3 (Dresden).
Duración sugerida: ~4–5 min en total (≈1 min por lámina). Si falta tiempo: mostrar sólo A1 y A4.

## Lámina 4 · Separador: Sección A

Antes de entrar a mi investigación, un paréntesis corto para que todos manejemos los mismos nombres. En esteganografía hay una carrera entre quien esconde y quien detecta. Voy a mostrar los algoritmos más conocidos de cada lado, en simple: primero cómo se esconde (LSB, ±1, HILL, S-UNIWARD) y luego cómo se detecta (χ², SPAM, SRM y redes neuronales).

## Lámina 5 · A1. Lo más simple: LSB, cambiar el último bit

El método más antiguo es LSB: cada brillo es un número en binario, y el último bit casi no importa visualmente. Se reemplaza por un bit del mensaje: 154 termina en 0; si quiero esconder un 1, queda 155. El problema es que el reemplazo es asimétrico: un par sólo puede subir y un impar sólo puede bajar. Entonces los pares de valores vecinos se emparejan y el histograma queda con escalones, que es lo que ven a la derecha: el histograma de una foto real de mi base y el que se espera después de LSB, con los pares parejos. La prueba chi-cuadrado y el análisis RS detectan eso casi siempre. La mejora simple es LSB matching, o ±1: si el bit no coincide, sumo o resto 1 al azar. Lleva el mismo mensaje pero ya no deja escalones. Es el que uso en mi proyecto, y por eso necesito un detector más fino, SPAM.

## Lámina 6 · A2. Esconder donde no se nota: HILL y S-UNIWARD

La generación moderna es la esteganografía adaptativa. La idea: no todos los píxeles son iguales. En la figura, a la izquierda una foto real; al lado, el mapa de costo de HILL: oscuro es barato, donde hay textura. Las dos imágenes de la derecha tienen exactamente el mismo número de cambios: con ±1 al azar los cambios están en todas partes, incluso en zonas lisas donde son fáciles de notar; con HILL quedan concentrados en las texturas. Para elegir qué píxeles cambiar se usa un código, STC, que lleva el mensaje minimizando el costo total. HILL y S-UNIWARD son de 2014 y difieren sólo en cómo calculan el costo: HILL con un filtro de bordes simple, S-UNIWARD con filtros wavelet en tres direcciones. Antes vinieron HUGO y WOW con la misma filosofía.

## Lámina 7 · A3. Comparación en simple: ¿qué tan difícil es detectarlos?

Esta tabla resume los algoritmos de inserción en orden histórico. LSB reemplazo es muy fácil de detectar. ±1 ya necesita un detector de textura como SPAM, que es mi caso. HUGO y WOW fueron los primeros adaptativos, y S-UNIWARD y HILL, de 2014, son hoy los de referencia: para detectarlos se necesitan detectores muy ricos, como SRM, o redes neuronales. En los estudios, HILL suele ser un poco más difícil de detectar que S-UNIWARD porque agrupa los cambios en zonas texturadas. Todos cambian a lo más 1 el brillo: lo que cambia es dónde. Yo uso ±1 a propósito, porque quiero aislar el efecto de la cámara con un caso simple; los adaptativos quedan como extensión.

## Lámina 8 · A4. Los detectores: de contar pares a redes neuronales

Del lado del detector también hubo una evolución. χ² y RS, alrededor del 2000, cuentan pares en el histograma: funcionan sólo contra LSB reemplazo. SPAM, de 2010, mide cómo cambia el brillo de un píxel a su vecino en 8 direcciones, en 686 números: es el que uso, y funciona bien contra ±1. SRM, de 2012, usa decenas de filtros y unas 34 mil medidas, y decide con un ensamble de clasificadores lineales simples; es el estándar contra HILL y S-UNIWARD. Desde 2016 las redes neuronales, como SRNet, aprenden los filtros solas y son las más precisas, pero necesitan muchas fotos y GPU. Lo importante: todos aprenden la textura fina, y por eso todos sufren cuando cambia la cámara. Ese es el problema que ataco.
