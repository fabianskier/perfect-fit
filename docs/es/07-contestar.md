# 7. Contestar

[English](../en/07-answering.md) · **Español**

> **Problema:** el buscador trae tres fichas, pero el cliente quiere una respuesta.\
> **Concepto:** el *prompt*, el texto que le damos al modelo para que conteste leyendo.

La primera mitad se lee sin saber programar. El código viene después.

## Juntar las piezas

En el capítulo 1 vimos los tres pasos de un RAG: buscar, entregar y contestar. Ya sabemos buscar. Ahora le entregamos a un modelo las tres
fichas y la pregunta, todo en un solo texto:

```text
Reglas de la tienda:
2. Cambio de talle o modelo
Una prenda o un calzado se puede cambiar por otro talle o modelo dentro de los 15 días...

3. Devolución del dinero
El dinero se devuelve solo dentro de los 5 días...

7. Regalos
Quien recibe un regalo puede cambiarlo sin factura...

Pregunta del cliente: Compré un pantalón hace 20 días y me quedó chico...
```

El texto que recibe un modelo se llama ***prompt***. También le damos instrucciones, que son siempre las mismas:

> Usá solo las reglas de la tienda que te damos. No agregues nada que no digan. Si las reglas no contestan la pregunta, decí que no lo sabés.

## ¿Por qué no darle todo?

Un modelo puede leer una cantidad limitada de texto por vez. Ese límite se llama **ventana de contexto** y se mide en tokens, los pedacitos de
texto del capítulo 2. Nosotros la configuramos en 4.096.

El manual entero ocupa unos 1.600 tokens, así que entraría. Pero ya vimos que con todo el manual qwen se confundió. Con las instrucciones y tres
fichas lee menos de 300.

## ¿Funciona?

Esto contestó qwen2.5:7b, el modelo gratuito, a nuestros cuatro clientes:

| Cliente | ¿Llegó la ficha correcta? | Respuesta de qwen | |
|---|---|---|---|
| **Camisa** en oferta, hace 3 días, le quedó grande | No | "Sí, puedes cambiar la camisa porque estás dentro del plazo de 15 días desde la compra..." | ❌ |
| **Pantalón**, hace 20 días, le quedó chico | Sí | "No lo puedes cambiar porque han pasado más de 15 días desde la compra." | ✅ |
| **Lencería**, hace 4 días, no le gustó | Sí | "No lo puedes cambiar porque la regla dice que la ropa interior no se cambia ni se devuelve..." | ✅ |
| **Calzado**, hace 45 días, se despegó la suela | Sí | "...se puede reclamar dentro de los 60 días de la compra. Como ya han pasado 45 días, no podemos ayudarte..." | ❌ |

Dos bien y dos mal. Pero las dos que están mal fallaron por motivos distintos.

## Dos formas de fallar

**La camisa: falló la búsqueda.** La regla de los productos en oferta nunca llegó. El modelo leyó bien lo que tenía, y no podía saber que le
faltaba algo. Por eso contestó tan seguro.

Para comprobarlo, le pusimos esa ficha a mano. Contestó: *"No, los productos en oferta no se pueden cambiar ni devolver, a menos que tenga una
falla de fábrica."* Correcto.

**El calzado: falló la lectura.** La ficha correcta llegó primera. Pero el modelo escribió que el plazo es de 60 días y, en la oración
siguiente, que 45 días es demasiado tarde.

**Antes de arreglar una respuesta, hay que saber qué paso falló.** Si falló la búsqueda, cambiar el modelo no ayuda. Si falló la lectura, cambiar
el buscador tampoco.

## ¿Y con otro modelo?

Les dimos las mismas fichas y las mismas instrucciones a otros dos modelos. Gemma, de Google, es gratuito, pero más grande que qwen. Haiku es
pago: las cinco respuestas costaron US$ 0,0007 en total.

| | qwen2.5:7b | gemma4:12b | Claude Haiku 5.5 |
|---|---|---|---|
| Camisa | ❌ | ❌ | ❌ |
| Pantalón | ✅ | ✅ | ✅ |
| Lencería | ✅ | ✅ | ✅ |
| Calzado | ❌ | ✅ | ✅ |
| "¿Venden bicicletas?" | ❌ | ✅ | ✅ |

Los otros dos leyeron bien el calzado. **En la camisa fallaron los tres:** ningún modelo puede leer una regla que no recibió.

## Decir "no lo sé"

El manual no dice nada de bicicletas. Lo correcto es avisar que las reglas no lo aclaran:

> **qwen:** No, en Perfect Fit no vendemos bicicletas.
>
> **Gemma:** No lo sé.
>
> **Haiku:** No lo sé. Las reglas que tengo solo hablan de reclamos, ropa interior y trajes de baño, y horarios...

La respuesta de qwen suena razonable, pero ninguna regla lo dice: la inventó. Las instrucciones le pedían otra cosa y no las siguió. **Una
instrucción es un pedido, no una garantía.**

*Una prueba por respuesta, leídas por el asistente de IA que ayudó a escribir este tutorial y revisadas por una persona. Sirve como ejemplo, no
como medición.*

---

## El código

Necesitás Ollama abierto, como en el capítulo 6, y un segundo modelo, que es el que escribe. Pesa 4,7 GB y se descarga una sola vez:

```bash
ollama pull qwen2.5:7b
```

En la carpeta del proyecto, escribí:

```bash
uv run python -m perfect_fit.answers
```

Vas a ver a los cuatro clientes, las fichas que se encontraron y la respuesta. Puede tardar un poco, según tu computadora. También podés hacer tu
propia pregunta:

```bash
uv run python -m perfect_fit.answers "¿Puedo pagar con transferencia?"
```

Todo está en [`answers.py`](../../src/perfect_fit/answers.py). Tiene tres partes.

**1. Buscar.** Es el buscador del capítulo 6:

```python
found = by_meaning(question, cards)
```

**2. Escribir el *prompt*.** Junta las fichas, una debajo de la otra, y agrega la pregunta al final:

```python
def write_prompt(question: str, cards: list[Card]) -> str:
    rules = "\n\n".join(f"{card.number}. {card.title}\n{card.text}" for card in cards)
    return f"Reglas de la tienda:\n{rules}\n\nPregunta del cliente: {question}"
```

`\n` es un salto de línea.

**3. Preguntarle al modelo:**

```python
response = ollama.chat(
    model=MODEL,
    messages=[{"role": "system", "content": INSTRUCTIONS}, {"role": "user", "content": prompt}],
    options={"temperature": 0, "num_ctx": 4096},
)
```

- `system` son las instrucciones, siempre iguales. `user` es lo que cambia en cada pregunta.
- `temperature: 0` le pide que elija siempre las palabras más probables, para que la respuesta cambie lo menos posible.
- `num_ctx` es la ventana de contexto.

## Tu turno

Hacé estas dos preguntas. Mirá primero las fichas y después la respuesta:

```bash
uv run python -m perfect_fit.answers "¿Se puede cambiar una camisa en oferta?" "¿Cuánto me cobran por acortar un jean?"
```

La ficha 4 dice que los productos en oferta no se cambian. La 8 dice que el ruedo de los pantalones es gratis y que los demás arreglos cuestan
40.000 guaraníes. ¿Qué respuesta está bien? Si alguna está mal, ¿qué paso falló?

<details>
<summary>Ver la respuesta</summary>

A nosotros nos contestó esto. A vos te puede salir un poco distinto:

- **La camisa:** "No, una camisa en oferta no se puede cambiar ni devolver, a menos que tenga una falla de fábrica." Está bien. Con una pregunta
  más corta, "en oferta" pesa más y la ficha 4 llega segunda.
- **El jean:** "Según la regla 8, el acortar un pantalón cuesta 40.000 guaraníes." Está mal: acortar un pantalón es hacerle el ruedo, y es
  gratis. La ficha 8 llegó primera, así que la búsqueda anduvo bien. Falló la lectura.

</details>

## En una frase

Un RAG contesta con lo que encontró: si falta la regla o el modelo la lee mal, la respuesta sale mal, aunque suene segura.

## Lo que falta resolver

Ya tenemos un RAG completo. Pero para saber si contesta bien, leímos cada respuesta y le pusimos una nota mirando el manual. ¿Qué tiene que decir
una respuesta para estar bien, y qué no puede decir? Con eso empieza la parte 2, en el próximo capítulo.
