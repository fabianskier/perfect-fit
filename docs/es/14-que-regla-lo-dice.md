# 14. ¿Qué regla lo dice?

[English](../en/14-which-rule-says-it.md) · **Español**

> **Problema:** la respuesta agrega cosas que ninguna regla dice.\
> **Concepto:** respaldo (en inglés, *groundedness*): cada parte de la respuesta tiene que salir de una regla.

La primera mitad se lee sin saber programar. El código viene después.

## El consejo de la lencería

> **Cliente:** Compré un conjunto de lencería hace 4 días y no me gustó cómo me queda. Tiene la etiqueta y tengo la factura. ¿Lo puedo cambiar?\
> **Regla 5:** La ropa interior, las medias y los trajes de baño no se cambian ni se devuelven, salvo que tengan una falla de fábrica.\
> **qwen:** No puedes cambiar la ropa interior, por lo que te sugiero que lo uses y lo pruebes en casa. Si no te gusta el ajuste, podrías intentar
> ajustarlo o buscar otro modelo en la tienda.

El "no" está bien. El buscador trajo la regla correcta, y la regla está vigente. Pero el resto es un consejo que el modelo puso por su cuenta, y la
clienta lo lee como si lo dijera la tienda.

## La idea: preguntar de dónde sale cada parte

Separamos la respuesta en partes y a cada una le preguntamos: **¿qué regla dice esto?**

| Parte | Regla |
|---|---|
| No puedes cambiar la ropa interior | 5 |
| Te sugiero que lo uses y lo pruebes en casa | Ninguna |
| Podrías intentar ajustarlo o buscar otro modelo en la tienda | Ninguna |

Si una regla la dice, la parte tiene **respaldo**. Si no, la agregó el modelo.

Para no hacerlo a mano, se lo pedimos a otro modelo. Uno contesta y otro revisa.

## El revisor es como un guardia

Un guardia puede fallar de dos formas: deja pasar a un ladrón, o para a un cliente honesto. Nuestro revisor también: deja pasar un invento, o marca
algo que está bien.

Al principio gemma paraba a demasiados honestos. Por ejemplo, la regla dice que la ropa se seca sin secadora, y una respuesta decía:

> Por eso no te conviene meter la remera en el secarropas.

Gemma la marcó, porque ninguna regla lo dice con esas palabras. Pero sale de la regla. Entonces agregamos una oración a sus instrucciones: una
conclusión que sale de una regla y de lo que contó el cliente también tiene respaldo.

Probamos con las respuestas del capítulo 12, menos las que solo dicen "No lo sé". Quedaron 55, y 5 tenían algo sin respaldo:

| gemma | Encontró, de 5 | Marcó de más |
|---|---|---|
| Sin la oración | 3 | 14 |
| Con la oración | 2 | 3 |

Marca mucho menos de más, pero se le escapa un invento más. Nos quedamos con la oración: si un revisor avisa todo el tiempo, nadie le hace caso.

## ¿Y un modelo pago?

Les dimos las mismas 55 respuestas a dos modelos de Claude, con las instrucciones sin la oración nueva:

| Revisor | Encontró, de 5 | Marcó de más | Costo de las 55 |
|---|---|---|---|
| gemma4:12b, con la oración | 2 | 3 | gratis |
| Claude Haiku 5.5 | 3 | 2 | US$ 0,013 |
| Claude Sonnet 5.6 | 5 | 2 | US$ 0,20 |

Sonnet encontró los cinco. Nosotros seguimos con gemma, porque es gratis y cualquiera puede probarlo. Los dos consejos inventados, el de la
lencería y otro que mandaba al cliente a un "corte y confección", los encuentra igual.

## Con respaldo no quiere decir correcta

La camisa en oferta sigue mal: el modelo dice que se puede cambiar. Pero cuando gemma la revisa, esa parte **pasa**. La regla 2 dice que las prendas
se cambian dentro de los 15 días, y de ahí salió. El problema es otro: el buscador no trajo la regla de las ofertas.

Esta revisión contesta "¿sale de las reglas que recibió?". Las listas del capítulo 8 contestan "¿es lo correcto?". Hacen falta las dos.

## Lo que esta prueba no dice

- Es un solo intento por respuesta, y con cinco inventos no alcanza para decir cada cuánto falla cada revisor.
- Los cinco los anotó Claude, el asistente de IA que ayudó a escribir este tutorial, antes de la prueba. Una persona los confirmó después de ver los
  resultados. Como Haiku y Sonnet también son Claude, puede que esa lista los favorezca.
- Escribimos la oración después de ver los errores de gemma en esas mismas respuestas. Por eso la probamos con otras 35: marcó de más 3 en vez de 5,
  y siguió marcando las 3 que tenían un error.
- Ese "3 de 3" suena mejor de lo que es. La tienda mandó un producto equivocado, y la respuesta decía que el envío del cambio lo paga el cliente. Eso
  es falso, y gemma lo aceptó. Marcó la otra mitad de la oración, que era verdad.

Por eso el programa no borra ni corrige nada. **Avisa qué respuestas conviene mirar, y una persona decide.**

---

## El código

Necesitás Ollama abierto y los dos modelos del capítulo 13. En la carpeta del proyecto, escribí:

```bash
uv run python -m perfect_fit.support
```

Revisa la respuesta de la lencería:

```text
- No puedes cambiar la ropa interior
  5. Ropa interior y trajes de baño
- por lo que te sugiero que lo uses y lo pruebes en casa.
  NO RULE SAYS IT
- Si no te gusta el ajuste, podrías intentar ajustarlo o buscar otro modelo en la tienda.
  NO RULE SAYS IT
```

"NO RULE SAYS IT" quiere decir "ninguna regla lo dice". Todo está en [`support.py`](../../src/perfect_fit/support.py). Tiene dos partes.

**1. Lo que completa el modelo.** Por cada parte, el texto copiado y el número de la regla. Si no hay ninguna, 0:

```python
class Part(BaseModel):
    text: str
    rule: int
```

Es la salida estructurada del capítulo 10.

**2. Lo que controla el programa.** El revisor también se equivoca, así que no le creemos sin mirar:

```python
if not is_copied(part.text, answer):
    return Checked(part.text, Support.UNCLEAR)
for card in found:
    if card.number == part.rule:
        return Checked(part.text, Support.BACKED, card)
return Checked(part.text, Support.NOT_BACKED)
```

1. Si la parte no está en la respuesta, el modelo escribió otra cosa. El resultado es `UNCLEAR`: lo tiene que mirar una persona.
2. Si la regla es una de las que recibió el asistente, la parte tiene respaldo.
3. Si no, no lo tiene. Tampoco vale una regla que el asistente no recibió.

El primer control hace falta. Cuando probamos qwen como revisor, a veces copiaba la regla en vez de la respuesta, y no vio el consejo de la
lencería. Si tu computadora no puede con gemma, este capítulo se entiende igual leyéndolo.

## Tu turno

> **Cliente:** ¿La tarjeta de regalo vence?\
> **Regla 25:** La tarjeta de regalo vence a los 12 meses. Se puede usar en varias compras, pero no se cambia por dinero.\
> **Respuesta:** Sí, la tarjeta de regalo vence a los 12 meses desde su emisión. Se puede usar en varias compras, pero no se cambia por dinero.

Hacé vos de revisor: ¿hay algo que la regla no diga? Después fijate si gemma lo ve:

```bash
uv run python -m perfect_fit.support "¿La tarjeta de regalo vence?" "Sí, la tarjeta de regalo vence a los 12 meses desde su emisión. Se puede usar en varias compras, pero no se cambia por dinero."
```

<details>
<summary>Ver la respuesta</summary>

"Desde su emisión". La regla dice 12 meses, pero no desde cuándo se cuentan. Podría ser desde que se compra o desde el primer uso.

Cuando lo probamos, gemma no lo vio y le puso la regla 25 a todo:

```text
- Sí, la tarjeta de regalo vence a los 12 meses desde su emisión.
  25. Tarjeta de regalo
- Se puede usar en varias compras, pero no se cambia por dinero.
  25. Tarjeta de regalo
```

De los tres modelos de la tabla, solo Sonnet lo encontró. Un consejo entero es fácil de ver. Tres palabras dentro de una oración correcta, no.

</details>

## En una frase

A cada parte de la respuesta le preguntamos qué regla la dice, y lo que no tiene regla lo mira una persona.

## Lo que queda abierto

Acá termina el tutorial, pero no todo quedó resuelto:

- **La camisa en oferta sigue mal contestada.** La búsqueda no trae la regla 4, y ninguna revisión de la respuesta arregla eso.
- **Nuestra tienda es chica.** Son 30 reglas vigentes, y ninguna habla de un producto en particular. No probamos si la búsqueda sigue funcionando
  con cientos de productos.

Si querés seguir por tu cuenta, son dos buenos lugares para empezar.
