# 10. Salida estructurada

[English](../en/10-structured-output.md) · **Español**

> **Problema:** el modelo dice "no lo sé" de muchas formas, y un programa no se da cuenta.\
> **Concepto:** pedirle también un dato con una forma fija, que el programa pueda leer.

La primera mitad se lee sin saber programar. El código viene después.

## Dos formas de decir lo mismo

El manual no habla de estacionamiento ni de uniformes. Cuando preguntamos por eso, qwen contestó:

> No lo sabemos. Las reglas de la tienda no mencionan nada sobre estacionamiento para clientes.

> No lo especifican en las reglas de la tienda, así que no lo sabemos.

Una persona entiende que las dos quieren decir "no lo sé". Pero imaginá que, en esos casos, la tienda quiere pasarle la pregunta a un vendedor.
¿Cómo se da cuenta el programa? Buscar la frase "no lo sé" no sirve: ninguna de las dos la tiene.

## La idea: una marca

Le pedimos al modelo dos cosas en vez de una:

- el texto para el cliente;
- una marca, sí o no: ¿las reglas contestan la pregunta?

| El cliente pregunta | El manual | La marca |
|---|---|---|
| ¿Puedo pagar con transferencia? | Se acepta transferencia | sí |
| ¿Venden bicicletas? | No dice nada | no |

Ahora el programa no tiene que entender el texto. Solo mira la marca. A esto se le dice **salida estructurada**: la respuesta llega siempre con la
misma forma, como un formulario.

Y hay otra ventaja. A la pregunta *"¿Puedo entrar a la tienda con mi perro?"*, qwen contestó:

> Lo siento, pero no se permite el ingreso de animales a la tienda.

Es un invento, porque el manual no dice nada de animales. Pero puso bien la marca: no. Entonces el programa descarta ese texto, y el cliente lee
siempre la misma frase: *"No lo sé. Consultá con un vendedor de la tienda."*

## "No" no es lo mismo que "no sé"

El modelo elige la marca, y se puede equivocar. A la pregunta *"Compré un bikini y no me gustó cómo me queda, ¿me lo cambian?"*, qwen contestó que
no se podía, y eso es cierto. Pero en la marca puso que las reglas no contestaban.

Mezcló dos cosas:

- **La respuesta es "no".** El manual dice que los trajes de baño no se cambian. La marca tiene que ser sí.
- **No hay respuesta.** El manual no habla del tema. La marca tiene que ser no.

La forma se la podemos exigir. El significado se lo tenemos que explicar.

## Un cambio por vez

Agregamos las explicaciones de a una, y después de cada cambio contamos cuántas marcas estaban bien. Usamos 19 preguntas:

| Qué cambiamos | qwen2.5:7b | gemma4:12b |
|---|---|---|
| Solo pedimos la marca | 13 | 17 |
| Explicamos qué significa | 16 | 19 |
| La marca va antes del texto | 16 | 19 |
| Aclaramos que "no se puede" también es contestar | 18 | 19 |

Mirá la tercera fila: ese cambio no movió ningún número. Si lo hubiéramos hecho junto con el anterior, parecería que los dos ayudaron. **Si cambiás
dos cosas a la vez, no sabés cuál sirvió.**

La última explicación la escribimos después de ver los errores de qwen. ¿Servirá solo para esas preguntas? Lo probamos con 23 preguntas nuevas: sin
esa explicación, qwen puso bien 14 marcas; con ella, 22. Gemma puso bien las 23 en los dos casos.

## Nuestros cuatro clientes

Con qwen y todas las explicaciones:

| Cliente | La marca | Lo que lee el cliente |
|---|---|---|
| La camisa en oferta | sí | Que la puede cambiar. **Está mal** |
| El pantalón, después de 20 días | no | *"No lo sé."* El manual sí contesta: ya no se puede |
| La lencería | sí | Que no se puede cambiar, y agrega consejos que el manual no da. Está a medias |
| Los zapatos | sí | Que los puede reclamar. Está bien |

La del pantalón es la única marca que le quedó mal a qwen en las 19 preguntas. Molesta, pero el cliente termina hablando con un vendedor.

La camisa es peor. El buscador no encontró la regla de las ofertas, y el modelo contestó con otra. **La marca dice si el modelo cree que las reglas
contestan. No dice si la respuesta es correcta.** Para eso siguen haciendo falta los capítulos 8 y 9.

*Una prueba por pregunta y por versión. Un programa contó las marcas; de los textos, solo tienen nota los de los cuatro clientes, propuesta por Claude
y revisada por una persona. De las preguntas nuevas dejamos 2 afuera, porque el buscador no trajo una regla que hacía falta.*

---

## El código

Necesitás Ollama abierto y los dos modelos del capítulo 7. En la carpeta del proyecto, escribí:

```bash
uv run python -m perfect_fit.structured
```

Contesta tres ejemplos: la transferencia, las bicicletas y el bikini. También le podés hacer tu propia pregunta:

```bash
uv run python -m perfect_fit.structured "¿Tienen wifi?"
```

Todo está en [`structured.py`](../../src/perfect_fit/structured.py). Tiene tres partes.

**1. La forma.** Son dos campos: la marca, que es verdadero o falso, y el texto.

```python
class Reply(BaseModel):
    rules_answer_it: bool
    answer: str
```

`BaseModel` es de Pydantic, una librería que comprueba que los datos tengan la forma que esperamos.

**2. El pedido.** Las instrucciones son las del capítulo 7, pero en lugar de "decí que no lo sabés" explican la marca:

> En `rules_answer_it` poné true si las reglas contestan la pregunta, y false si no la contestan. Si las reglas dicen que algo no se puede, también
> contestan: poné true.

Y a Ollama le pasamos la forma, en `format`:

```python
response = ollama.chat(
    model=MODEL,
    messages=[{"role": "system", "content": INSTRUCTIONS}, {"role": "user", "content": prompt}],
    format=Reply.model_json_schema(),
    options={"temperature": 0, "num_ctx": 4096, "num_predict": 300},
)
```

`num_predict` es un tope de largo. Lo agregamos porque, en las pruebas, algunas respuestas no terminaban nunca. Una de Gemma se llenó de espacios en
blanco.

**3. La decisión.** Una respuesta puede llegar cortada por ese tope. Por eso hay tres casos, no dos:

```python
try:
    reply = Reply.model_validate_json(raw)
except ValidationError:
    return Result(Outcome.BROKEN, DONT_KNOW)
if not reply.rules_answer_it:
    return Result(Outcome.NOT_IN_RULES, DONT_KNOW)
```

Si la respuesta no se puede leer, o si la marca es `false`, el cliente lee la frase fija. Solo en el tercer caso lee el texto del modelo.

El programa todavía no le pasa la pregunta a nadie. Pero ahora sabe cuándo hacerlo.

## Tu turno

Un cliente hace dos preguntas juntas: *"¿Puedo pagar con transferencia? ¿Y tienen estacionamiento?"*

El manual contesta la primera, pero no la segunda. ¿Qué marca tendría que poner el modelo? Pensalo, y después probalo.

<details>
<summary>Ver la respuesta</summary>

Ninguna de las dos está bien. Con "sí", el programa no se entera de que falta una respuesta. Con "no", descarta una que era correcta.

Lo probamos una vez. qwen puso que sí, y contestó:

> Sí, se puede pagar con transferencia. No se menciona nada sobre estacionamiento, por lo que no se ofrece servicio de estacionamiento.

Lo segundo es un invento: que el manual no lo mencione no quiere decir que no haya.

El problema es nuestro formulario, que tiene una sola marca para toda la pregunta. Una solución sería separar las preguntas y poner una marca en cada
una. No la probamos.

</details>

## En una frase

La salida estructurada le da al programa un dato que puede leer sin adivinar, pero ese dato lo sigue eligiendo el modelo.

## Lo que falta resolver

La camisa sigue mal, y sabemos por qué: revisamos a mano qué reglas trajo el buscador. ¿Y si hay cien respuestas mal? Necesitamos que el programa
anote cada paso, para ver en cuál falló. Ese es el próximo capítulo.
