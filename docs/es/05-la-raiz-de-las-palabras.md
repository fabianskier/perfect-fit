# 5. La raíz de las palabras

[English](../en/05-word-stems.md) · **Español**

> **Problema:** para el programa, "llegó" y "llega" son dos palabras distintas.\
> **Concepto:** *stemming*, comparar la raíz de las palabras.

La primera mitad se lee sin saber programar. El código viene después.

## El paquete que no llegó

> **Cliente:** Hace tres semanas que espero mi compra y no **llegó** nada.
>
> **Ficha 23, "Paquete perdido":** Si el pedido no **llega** en 10 días hábiles, se considera perdido...

Hablan de lo mismo. Pero el buscador del capítulo 4 compara palabras exactas, y "llegó" no es igual a "llega". La ficha correcta quedó en el
lugar 24, de 30.

## La idea: cortar el final

Le cortamos el final a cada palabra, en la pregunta y en las fichas, y comparamos lo que queda:

| Palabras | Queda |
|---|---|
| llegó, llega | lleg |
| camisa, camisas | camis |
| pagar, paga, pago | pag |

Lo que queda se llama **raíz**. En inglés es *stem*, y cortar así se llama ***stemming***.

No hace falta escribir las reglas a mano. Usamos [Snowball](https://snowballstem.org/), una biblioteca gratuita que ya las trae para el español
y otros idiomas.

## ¿Funciona?

Las mismas 12 preguntas:

| Buscador | Primera | Top 3 |
|---|---|---|
| El vago | 0 de 12 | 1 de 12 |
| Palabras exactas, las raras valen más | 4 de 12 | 7 de 12 |
| Con raíces, las raras valen más | 5 de 12 | 8 de 12 |

El paquete perdido pasó del lugar 24 al tercero.

Así les fue a nuestros cuatro clientes:

| Cliente | Ficha correcta | Palabras exactas | Con raíces |
|---|---|---|---|
| Camisa | 4 | Cuarta | Cuarta |
| Pantalón | 2 | Primera | Primera |
| Lencería | 5 | No vino | No vino |
| Calzado | 6 | Segunda | **Primera** |

El calzado mejoró porque el cliente dice "se **despegó** la suela" y la ficha dice "una suela **despegada**".

## Lo que se rompe

Cortar palabras también crea coincidencias que confunden.

**"Camisa" y "camisas".** Un cliente dice: *"Ya cambié la camisa una vez y la nueva tampoco me queda. ¿La puedo cambiar de nuevo?"* Ahora "camisa"
coincide con "camisas", que está en la guía de talles. Esa ficha se pone primera, y la correcta baja del segundo lugar al tercero.

**"Hace" y "hacen".** El cliente de la camisa en oferta dice "**hace** 3 días". La ficha de los reclamos dice "los reclamos se **hacen** en la
tienda". Las dos quedan en "hac", y los reclamos pasan al primer lugar.

**"Casa" y "caso".** Las dos quedan en "cas", aunque no tienen nada que ver.

En total ganamos una pregunta en el top 3. Con 12 preguntas, eso puede ser suerte. **Un cambio que mejora una pregunta puede empeorar otra. Por eso
las probamos todas cada vez.**

---

## El código

En la carpeta del proyecto, escribí:

```bash
uv run python -m perfect_fit.stems
```

La primera vez, `uv` instala Snowball solo. Vas a ver las 12 preguntas y el resultado.

Todo está en [`stems.py`](../../src/perfect_fit/stems.py). Tiene dos partes.

**1. Cortar las palabras:**

```python
SPANISH = snowballstemmer.stemmer("spanish")


def split_stems(text: str) -> set[str]:
    return {SPANISH.stemWord(word) for word in split_words(text)}
```

Sigamos "no **llegó** nada":

1. `split_words`, del capítulo 4, separa las palabras: `no`, `llegó`, `nada`.
2. `stemWord` le corta el final a cada una. `llegó` queda en `lleg`.

**2. Buscar.** Es el buscador del capítulo 4, pero le decimos que separe las palabras con `split_stems`:

```python
def by_stems(question: str, cards: list[Card]) -> list[Card]:
    return rare_words(question, cards, split_stems)
```

La pregunta y las fichas se cortan de la misma forma. Si cortáramos solo la pregunta, `lleg` nunca sería igual a `llega`.

## Tu turno

Este comando muestra la raíz de dos palabras. Si aparece una sola, para el buscador son la misma:

```bash
uv run python -c "from perfect_fit.stems import split_stems; print(split_stems('camisa camisas'))"
```

Probalo también con `casa caso` y con `jean pantalón`. ¿Cuáles junta? ¿Está bien?

<details>
<summary>Ver la respuesta</summary>

- `camisa camisas` da una sola raíz, `camis`. Está bien: son la misma palabra.
- `casa caso` da una sola, `cas`. Está mal: son cosas distintas.
- `jean pantalón` da dos, `jean` y `pantalon`. Un jean es un pantalón, pero las palabras no se parecen, así que cortarlas no ayuda.

El programa mira cómo se escriben las palabras, no lo que quieren decir.

</details>

## En una frase

El *stemming* corta el final de las palabras para que "llegó" y "llega" coincidan, y a veces junta palabras que no tienen nada que ver.

## Lo que falta resolver

"Lencería" y "ropa interior" quieren decir casi lo mismo, pero no tienen ni una raíz en común. Necesitamos un buscador que compare lo que las
palabras quieren decir. Ese es el próximo capítulo.
