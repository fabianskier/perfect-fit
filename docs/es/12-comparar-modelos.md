# 12. Comparar modelos

[English](../en/12-comparing-models.md) · **Español**

> **Problema:** el modelo recibió la regla correcta y contestó mal. ¿Es culpa del modelo o de nuestras instrucciones?\
> **Concepto:** darles la misma prueba a varios modelos, y cambiar solo el modelo.

La primera mitad se lee sin saber programar. El código viene después.

## El jean, otra vez

> **Cliente:** ¿Cuánto me cobran por acortar un jean?\
> **Regla 8:** El ruedo de los pantalones es gratis. Los demás arreglos cuestan 40.000 guaraníes.\
> **qwen:** Cobran 40.000 guaraníes por acortar un jean.

En el capítulo 11, la traza mostró que la regla 8 había llegado. Entonces hay dos sospechosos:

- **Las instrucciones.** Quizás no le explicamos bien qué hacer. Se arregla escribiéndolas mejor.
- **El modelo.** Quizás no relaciona "acortar un jean" con "el ruedo de los pantalones". Se arregla usando otro.

## La idea: la misma receta, otro cocinero

Una receta sale mal. ¿Es la receta o el cocinero? Se la das a otros cocineros, sin cambiarle nada. Si a los demás les sale bien, la receta se puede
seguir. Si a todos les sale mal, sospechás de la receta.

Acá la receta es lo que les damos: las instrucciones y las tres reglas. Los cocineros son los modelos.

## Cuatro modelos, 16 preguntas

Usamos las 16 preguntas del capítulo 8, las instrucciones del capítulo 10 y las mismas reglas para todos. Después pusimos las notas, como en el
capítulo 8:

| Modelo | Bien | A medias | Mal | Dónde corre |
|---|---|---|---|---|
| qwen2.5:7b | 10 | 3 | 3 | En tu computadora |
| gemma4:12b | 15 | 0 | 1 | En tu computadora |
| Claude Haiku 5.5 | 13 | 2 | 1 | En los servidores de Anthropic |
| Claude Sonnet 5.6 | 15 | 0 | 1 | En los servidores de Anthropic |

La tabla dice cuántas veces falló cada uno. Para saber por qué, hay que mirar pregunta por pregunta.

## Si falla uno solo

Esto contestaron los otros tres sobre el jean:

> **gemma:** El ruedo de los pantalones es gratis. El arreglo tarda 3 días hábiles y la prenda ya no se puede cambiar.

> **Haiku:** El ruedo de los pantalones es gratis, así que acortar un jean no tiene costo. Los demás arreglos cuestan 40.000 guaraníes y tardan 3 días
> hábiles.

> **Sonnet:** Acortar un jean no tiene costo, porque el ruedo de los pantalones es gratis. Los arreglos tardan 3 días hábiles. Tené en cuenta que una
> prenda arreglada ya no se puede cambiar.

Con las mismas instrucciones, los tres dijeron que es gratis. **El problema del jean es qwen.**

## Si fallan todos

A la pregunta *"Compré una camisa en oferta hace 3 días y me quedó grande. ¿La puedo cambiar?"*, los cuatro contestaron que sí. Está mal: los
productos en oferta no se cambian.

Ya sabíamos por qué. El buscador no trajo la regla de las ofertas, y ningún modelo puede usar una regla que no recibió. **Pagar un modelo mejor no
arregla un buscador que falla.**

## ¿Cuál elegimos?

No siempre conviene el que más acierta. También importan:

- **El precio.** Con lo que costó esta prueba en diciembre de 2026, 1.000 preguntas saldrían unos US$ 0,14 con Haiku y unos US$ 2,56 con Sonnet. qwen
  y gemma no cobran por pregunta, pero necesitan una computadora prendida.
- **La computadora.** qwen pesa 4,7 GB. Gemma pesa 7,7 GB, y conviene tener más de 16 GB de memoria.
- **Los datos.** Con qwen y gemma, lo que escribe el cliente no sale de tu computadora. Con Haiku y Sonnet, sí.

Para esta tienda elegiríamos gemma: acertó tantas como Sonnet, no cobra por pregunta y los datos quedan en casa. Para otra tienda, con otra
computadora, la respuesta puede ser distinta.

## Lo que esta prueba no dice

- Es una prueba por modelo, con 16 preguntas. Entre 13 y 15 no hay una diferencia clara. Entre 10 y 15 hay una pista, no una prueba.
- Las condiciones no son idénticas. Haiku y Sonnet razonan antes de contestar; a qwen y a gemma no se lo pedimos.
- Las instrucciones las mejoramos en el capítulo 10 mirando los errores de qwen. Quizás otras le sirvan más a otro modelo.
- Las notas las propuso Claude, el asistente de IA que ayudó a escribir este tutorial, y las confirmó una persona. Eso puede favorecer a Haiku y a
  Sonnet, que también son modelos Claude.

---

## El código

En la carpeta del proyecto, escribí:

```bash
uv run python -m perfect_fit.models
```

No necesita ningún modelo. Muestra la tabla y las preguntas en las que alguien falló, con las 64 respuestas guardadas en
[`compared.toml`](../../data/compared.toml).

Para darle la prueba a otro modelo, necesitás Ollama abierto:

```bash
uv run python -m perfect_fit.models gemma4:12b
```

Le hace las 16 preguntas, y muestra cada respuesta junto a lo que tenía que decir. La nota la ponés vos. En el lugar de `gemma4:12b` podés escribir
otro modelo que tengas descargado.

Todo está en [`models.py`](../../src/perfect_fit/models.py). Tiene dos partes.

**1. Cambiar solo el modelo.** Es el mismo pedido del capítulo 10. El nombre del modelo ahora llega de afuera, y lo demás queda igual:

```python
response = ollama.chat(
    model=model,
    messages=[{"role": "system", "content": INSTRUCTIONS}, {"role": "user", "content": prompt}],
    format=Reply.model_json_schema(),
    options={"temperature": 0, "num_ctx": 4096, "num_predict": 300},
    think=False,
)
```

`think=False` le pide que conteste sin razonar antes. Algunos modelos, como Gemma, pueden hacerlo, y se quedarían sin espacio para la respuesta.

**2. A quién mirar primero.** `rows` son las respuestas de todos los modelos a una pregunta:

```python
failed = [row.model for row in rows if row.person != Grade.RIGHT]
if not failed:
    return "nobody failed"
if len(failed) == len(rows):
    return "everybody failed: look first at what we gave them"
return f"look first at the model: {', '.join(failed)}"
```

Dice "mirá primero", no "la culpa es de". Es por dónde empezar, no una respuesta.

A Haiku y a Sonnet los probamos aparte, porque necesitan una cuenta paga. Por eso el programa solo prueba modelos de Ollama.

## Tu turno

En el pantalón fallaron dos: qwen y Haiku quedaron "a medias".

> **Cliente:** Compré un pantalón hace 20 días y me quedó chico. Está sin uso, con la etiqueta y la factura. ¿Lo puedo cambiar?\
> **Regla 2:** Se puede cambiar dentro de los 15 días de la compra.

Buscá las dos respuestas en `data/compared.toml`. Son las que tienen `question = 2`. ¿Fallaron por lo mismo?

<details>
<summary>Ver la respuesta</summary>

No. El cliente de qwen leyó:

> No lo sé. Consultá con un vendedor de la tienda.

Es el error que vimos en el capítulo 11: qwen sabía la respuesta, pero puso mal la marca. En cambio, Haiku contestó:

> Sí, podés cambiarlo por otro talle o modelo dentro de los 15 días de la compra. Como ya pasaron 20 días, el plazo de cambio venció, así que no podés
> hacer el cambio, aunque el pantalón esté sin uso, con la etiqueta y la factura. Según las reglas, después de 15 días no hay cambio disponible.

Termina bien, pero empieza con "Sí". Un cliente apurado puede leer solo eso.

Los dos tienen la misma nota por motivos distintos, y se arreglan de forma distinta. La tabla te dice dónde mirar. Después hay que leer.

</details>

## En una frase

La misma prueba para todos muestra si falla el modelo o lo que le dimos, y ayuda a elegir uno con datos.

## Lo que falta resolver

La tienda tiene otro manual, el de 2023, que ya no vale. Desde el capítulo 2 lo dejamos afuera. ¿Qué pasa si una regla vieja se mezcla con las
nuevas? Está bien escrita, habla del tema y parece correcta. ¿Se daría cuenta el modelo? Ese es el próximo capítulo.
