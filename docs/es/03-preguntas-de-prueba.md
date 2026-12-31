# 3. Preguntas de prueba

[English](../en/03-test-questions.md) · **Español**

> **Problema:** ¿cómo sabemos si el buscador encuentra la ficha correcta?\
> **Concepto:** preguntas de prueba, y mirar si la ficha correcta vino entre las tres primeras.

La primera mitad se lee sin saber programar. El código viene después.

## El empleado nuevo

La tienda contrata a alguien para atender el fichero. Un cliente pregunta y esa persona trae las fichas que hablan del tema. ¿Cómo sabemos si
trabaja bien?

Le hacemos preguntas **cuya ficha correcta ya conocemos**:

> **Pregunta:** Vino el repartidor y yo no estaba, ¿y ahora?\
> **Ficha correcta:** la 22, "Nadie recibe el pedido"

Si trae la 22, acertó. Con un buscador hacemos lo mismo.

## Doce preguntas

Escribimos 12. Las primeras son de nuestros cuatro clientes:

| Cliente | Ficha correcta |
|---|---|
| **Camisa** en oferta, le quedó grande | 4. Productos en oferta |
| **Pantalón**, hace 20 días, le quedó chico | 2. Cambio de talle o modelo |
| **Lencería**, no le gustó | 5. Ropa interior y trajes de baño |
| **Calzado**, se despegó la suela | 6. Fallas de fábrica |

Las otras ocho no son todas igual de difíciles:

- **Dos usan las palabras del manual.** *"¿La tarjeta de regalo vence?"*
- **Cuatro usan otras palabras.** El cliente dice "secarropas" y el manual dice "secadora".
- **Dos tienen una ficha parecida que confunde.** *"Ya cambié la camisa una vez y la nueva tampoco me queda. ¿La puedo cambiar de nuevo?"* La
  ficha 2 habla de cambios, pero la correcta es la 17, "Segundo cambio".

Las escribimos **antes** de construir el buscador. Si las escribiéramos después, sería fácil elegir, sin darnos cuenta, las que ya le salen bien.

## Primera, o entre las tres primeras

El buscador va a traer tres fichas, de la que le parece mejor a la peor. Miramos dos cosas:

- **Primera:** ¿la correcta vino en primer lugar?
- **Top 3:** ¿vino en alguno de los tres lugares?

La más importante es el **top 3**. La IA va a leer las tres fichas. Si la correcta está ahí, puede contestar bien. Si no vino, no tiene de dónde
sacar la respuesta.

¿Por qué no traer diez? Porque nos acercamos otra vez a darle el manual entero, y en el capítulo 2 vimos que así qwen se confundió.

## El buscador vago

Todavía no tenemos buscador, así que probamos las preguntas con uno tramposo. No lee la pregunta: **siempre trae las fichas 1, 2 y 3**.

| Cliente | Ficha correcta | ¿Vino? |
|---|---|---|
| Camisa | 4 | No |
| Pantalón | 2 | Sí, en segundo lugar |
| Lencería | 5 | No |
| Calzado | 6 | No |

Con las 12 preguntas: **primera, 0 de 12. Top 3, 1 de 12.**

Acertó una de casualidad. Con una sola pregunta, la del pantalón, habríamos creído que funciona. **Un acierto suelto no demuestra nada.**

Y ya tenemos una nota para comparar: un buscador de verdad tiene que sacar mucho más que 1 de 12.

*Doce preguntas son pocas. Alcanzan para ver diferencias grandes, no para prometer cómo le va a ir con cualquier cliente.*

---

## El código

En la carpeta del proyecto, escribí:

```bash
uv run python -m perfect_fit.questions
```

Vas a ver una línea por pregunta. Estas son dos de ellas, y el resultado del final:

```text
2  card 2   Compré un pantalón hace 20 días y me quedó chico. Está sin uso, con la etiqueta y la factura. ¿Lo puedo cambiar?
-  card 12  ¿Puedo pagar con transferencia?

First: 0 of 12
In the top 3: 1 of 12
```

El número de la izquierda es el lugar en que vino la ficha correcta. El guion quiere decir que no vino.

Todo está en [`questions.py`](../../src/perfect_fit/questions.py). Tiene tres partes.

**1. Las preguntas.** Están escritas a mano en [`questions.toml`](../../data/questions.toml), con el número de su ficha correcta:

```toml
[[questions]]
text = "Vino el repartidor y yo no estaba, ¿y ahora?"
card = 22
```

**2. El buscador vago.** Recibe la pregunta y las fichas que valen hoy, y devuelve las tres primeras:

```python
def always_the_same(question: str, cards: list[Card]) -> list[Card]:
    return cards[:3]
```

**3. El lugar de la ficha correcta:**

```python
def find_position(question: Question, found: list[Card]) -> int | None:
    for position, card in enumerate(found, start=1):
        if card.number == question.card:
            return position
    return None
```

Sigamos al cliente del pantalón. Su ficha correcta es la 2:

1. El buscador trae las fichas 1, 2 y 3.
2. En el lugar 1 está la ficha 1. No es.
3. En el lugar 2 está la ficha 2. Es esa: devuelve `2`.

Con la lencería mira las tres, no encuentra la 5 y devuelve `None`, "nada".

Al final, el programa cuenta cuántas vinieron primeras y cuántas vinieron en algún lugar.

## Tu turno

En `questions.py`, hacé que el buscador vago traiga las **últimas** tres fichas. Cambiá `cards[:3]` por:

```python
return cards[-3:]
```

Corré el programa otra vez. ¿Saca mejor nota? ¿Es mejor buscador?

<details>
<summary>Ver la respuesta</summary>

`First: 0 of 12` y `In the top 3: 2 of 12`. Ahora trae siempre las fichas 28, 29 y 30, y acierta la del secarropas y la de las botas. La del
pantalón ya no.

Sacó el doble, pero no es mejor: sigue sin leer la pregunta. Con tan pocas preguntas, pasar de 1 a 2 puede ser suerte.

Volvé a poner `cards[:3]` antes de seguir.

</details>

## En una frase

Antes de construir el buscador, escribimos preguntas cuya ficha correcta conocemos, y contamos cuántas veces la trae entre las tres primeras.

## Lo que falta resolver

Tenemos cómo medir, pero el buscador ni siquiera lee la pregunta. ¿Cómo encuentra un programa la ficha que habla del tema? Ese es el próximo
capítulo.
