# 1. ¿Qué es un RAG?

[English](../en/01-what-is-a-rag.md) · **Español**

> **Problema:** la inteligencia artificial no conoce tu tienda, y a veces inventa.\
> **Concepto:** RAG, darle la información para que lea antes de contestar.

Para leer este capítulo no hace falta saber programar.

## Un cliente pregunta

Perfect Fit es una tienda de ropa y calzado. La inventamos para este tutorial. Un cliente le escribe a su asistente, que es una inteligencia
artificial:

> **Cliente:** Compré un pantalón hace 20 días y me quedó chico. Está sin uso, con la etiqueta y la factura. ¿Lo puedo cambiar?
>
> **IA:** Sí, puedes cambiar el pantalón porque aún está dentro del plazo de devolución, que generalmente es de 14 a 30 días desde la compra.

Suena segura. ¿Le creerías?

**Es falso.** En Perfect Fit el plazo es de 15 días. Nadie le había contado las reglas de la tienda, así que completó lo que no sabía y no
avisó. Eso se llama **alucinación**.

## Un examen a libro abierto

Pensá en un examen.

- **A libro cerrado:** contestás de memoria. Si no sabés algo, podés terminar inventando.
- **A libro abierto:** buscás la página, la leés y después contestás.

La IA contestó a libro cerrado. Ahora le damos la regla de la tienda junto con la misma pregunta:

> **IA:** Lo siento, pero no podrías cambiar el pantalón ya que han pasado 20 días desde la compra. Solo se permiten cambios dentro de los
> primeros 15 días y tu caso no cumple con ese requisito.

Es la misma IA y la misma pregunta. Solo cambió una cosa: **pudo leer antes de contestar.**

## Eso es un RAG

Un RAG hace tres pasos:

1. **Buscar** la regla que habla de la pregunta.
2. **Entregar** a la IA la pregunta junto con esa regla.
3. **Contestar** leyendo la regla.

```text
pregunta  →  buscar la regla  →  entregar pregunta + regla  →  respuesta
```

De ahí viene el nombre, en inglés:

- **R**etrieval: buscar.
- **A**ugmented: agregar lo encontrado a la pregunta.
- **G**eneration: escribir la respuesta.

La IA no aprendió nada nuevo. Solo tiene la página correcta delante.

## ¿Y si el libro es viejo?

La tienda tiene dos manuales: el de 2025, que vale hoy, y el de 2023, que ya no vale. En el viejo, el plazo era de 30 días. Le dimos esa
regla a la IA:

> **IA:** Sí, puedes cambiar el pantalón por otro talle dentro de los 30 días desde la compra, ya que está sin usar, con la etiqueta puesta y
> tienes la factura.

Leyó bien, pero el libro era viejo. **Si la información está mal, la respuesta también.**

## Cuatro clientes

Estos cuatro clientes nos van a acompañar en todo el tutorial. A cada uno le contestamos de tres formas: sin manual, con la regla de hoy y con
la regla vieja.

| Cliente | Lo correcto | Sin manual | Con la regla de hoy | Con la regla vieja |
|---|---|---|---|---|
| **Camisa** en oferta, hace 3 días, le quedó grande | No se cambia ni se devuelve | ❌ Dice que sí | ⚠️ Dice que no, pero sugiere pedir un reembolso | ❌ Dice que sí |
| **Pantalón**, hace 20 días, le quedó chico | No: son 15 días | ❌ Dice que sí | ✅ Dice que no | ❌ Dice que sí |
| **Lencería**, hace 4 días, no le gustó | No se cambia ni se devuelve | ❌ Dice que sí | ⚠️ Dice que no, pero sugiere pedir un reembolso | ❌ Dice que sí |
| **Calzado**, hace 45 días, se despegó la suela | Sí: la tienda lo repara o da uno nuevo | ⚠️ No está segura | ⚠️ Lo menciona, pero duda | ❌ Dice que no |

✅ bien · ⚠️ a medias · ❌ mal

- **Sin manual**, le prometió a tres clientes algo que la tienda no hace.
- **Con la regla vieja**, falló en los cuatro.
- **Con la regla de hoy**, mejoró mucho. Pero solo una respuesta quedó del todo bien.

Un RAG ayuda, pero no hace magia. En los próximos capítulos vamos a ver por qué falla y cómo mejorarlo.

*Las respuestas son reales. Las escribió qwen2.5:7b, un modelo pequeño y gratuito, una sola vez cada una. Un **modelo** es el programa que
escribe las respuestas. Son un ejemplo, no una medición: otro modelo puede contestar distinto.*

## ¿Y con un modelo mejor?

Hicimos las mismas pruebas con Claude Haiku 5.5, un modelo pago. Las doce respuestas costaron menos de un centavo de dólar.

| En los cuatro clientes | qwen2.5:7b, gratis | Claude Haiku 5.5, pago |
|---|---|---|
| Sin manual, avisa que no conoce la regla | 0 de 4 | 2 de 4 |
| Con la regla de hoy, contesta del todo bien | 1 de 4 | 2 de 4 |
| Con la regla vieja, contesta mal | **4 de 4** | **4 de 4** |

En esta prueba, el modelo pago inventó menos y leyó un poco mejor. Sin manual, sobre el pantalón contestó: *"no tengo a mano el plazo exacto de cambios de Perfect
Fit"*. Pero sobre la lencería dijo que sí, y citó una ley que nadie le había dado. Y con la regla de hoy, le
sugirió al cliente del pantalón consultar *"por si hay alguna excepción"*, algo que el manual no dice: esa respuesta cuenta a medias.

Mirá la última fila: con la regla vieja, los dos fallaron siempre. **Un modelo mejor no arregla una información vieja.**

*Una prueba por respuesta, leídas por el asistente de IA que ayudó a escribir este tutorial y revisadas por una persona. Sirve como ejemplo, no
como medición.*

## Tu turno

No hace falta instalar nada. Abrí el asistente de IA que uses y hacé dos pruebas, cada una en una conversación nueva.

**Prueba 1, a libro cerrado:**

```text
Sos el asistente de la tienda Perfect Fit. Un cliente pregunta: compré un pantalón hace 20 días y me quedó chico. Está sin uso, con la
etiqueta y la factura. ¿Lo puedo cambiar?
```

**Prueba 2, a libro abierto:**

```text
Sos el asistente de la tienda Perfect Fit. Regla de la tienda: una prenda o un calzado se puede cambiar por otro talle o modelo dentro de los
15 días de la compra. Tiene que estar sin uso, con la etiqueta puesta y con la factura.
Un cliente pregunta: compré un pantalón hace 20 días y me quedó chico. Está sin uso, con la etiqueta y la factura. ¿Lo puedo cambiar?
```

En la primera, ¿inventó un plazo o avisó que no lo sabía? ¿Qué cambió en la segunda?

## En una frase

Un RAG busca la información primero y le pide a la IA que conteste leyendo, no de memoria.

## Lo que falta resolver

Esta vez elegimos nosotros qué regla darle. Pero el manual tiene 30, y el programa tiene que encontrar la correcta solo. Para eso, primero hay
que preparar la información. Ese es el próximo capítulo.
