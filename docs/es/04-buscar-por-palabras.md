# 4. Buscar por palabras

[English](../en/04-search-by-words.md) · **Español**

> **Problema:** el programa tiene que encontrar la ficha que habla del tema.\
> **Concepto:** búsqueda por palabras, donde las palabras raras valen más.

La primera mitad se lee sin saber programar. El código viene después.

## Contar palabras

Un cliente pregunta: *"¿Puedo pagar con transferencia?"*

El programa no entiende la pregunta, pero puede comparar palabras. Cuenta cuántas comparte con cada ficha y trae las tres que comparten más:

| Ficha | Palabras en común | Total |
|---|---|---|
| **12. Formas de pago** | pagar, con, transferencia | **3** |
| 2. Cambio de talle o modelo | con | 1 |

Gana la 12, y es la correcta.

## La camisa

Ahora pregunta el cliente de la camisa: *"Compré una camisa en oferta hace 3 días y me quedó grande. ¿La puedo cambiar?"*

| Ficha | Palabras en común | Total |
|---|---|---|
| 2. Cambio de talle o modelo | cambiar, días, la, una, y | **5** |
| **4. Productos en oferta**, la correcta | oferta, en, una | 3 |

Gana la equivocada. La correcta queda séptima.

Para una persona, "oferta" es la palabra clave. Para el programa vale lo mismo que "y".

## La idea: las palabras raras valen más

Si una palabra está en casi todas las fichas, no ayuda a elegir. Si está en pocas, es una buena pista.

Entonces cada palabra vale **1 punto repartido entre las fichas que la tienen**:

| Palabra | Está en | Vale |
|---|---|---|
| la | 20 fichas | 1 ÷ 20 = 0,05 |
| y | 13 fichas | 1 ÷ 13 = 0,08 |
| oferta | 3 fichas | 1 ÷ 3 = 0,33 |
| transferencia | 1 ficha | 1 ÷ 1 = 1 |

Nadie escribió una lista de palabras importantes. Sale de contar.

## ¿Funciona?

Usamos las 12 preguntas del capítulo 3:

| Buscador | Primera | Top 3 |
|---|---|---|
| El vago | 0 de 12 | 1 de 12 |
| Contar palabras | 3 de 12 | 6 de 12 |
| Las raras valen más | 4 de 12 | 7 de 12 |

Los dos son mucho mejores que el vago. Entre ellos hay una sola pregunta de diferencia, y eso puede ser suerte.

Así les fue a nuestros cuatro clientes con el último buscador:

| Cliente | Ficha correcta | ¿Vino? |
|---|---|---|
| Camisa | 4 | No, quedó cuarta |
| Pantalón | 2 | Sí, primera |
| Lencería | 5 | No |
| Calzado | 6 | Sí, segunda |

## Por qué falla

**Un número engaña.** El cliente de la camisa dijo "hace **3** días". La ficha de los arreglos dice que "tardan **3** días hábiles". El 3 está
en solo dos fichas, así que vale mucho, pero habla de otra cosa.

**La misma idea, con otras palabras.** El cliente dice "lencería" y la ficha dice "ropa interior". Otro pregunta cuánto cuesta "acortar un jean"
y la ficha dice "el ruedo de los pantalones": no comparten ninguna palabra.

**Y a veces acierta por suerte.** *"Vino el repartidor y yo no estaba, ¿y ahora?"* trae la ficha correcta en segundo lugar, pero solo comparten
"el", "no" e "y".

El programa compara palabras. No sabe lo que quieren decir.

---

## El código

En la carpeta del proyecto, escribí:

```bash
uv run python -m perfect_fit.words
```

Vas a ver las 12 preguntas dos veces: primero contando palabras y después con las raras valiendo más.

Todo está en [`words.py`](../../src/perfect_fit/words.py). Tiene tres partes.

**1. Separar las palabras,** en minúsculas y sin signos:

```python
def split_words(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.lower()))
```

`\w+` quiere decir "letras o números seguidos". `set` es un conjunto: si una palabra se repite, queda una sola vez.

**2. Contar.** `asked` son las palabras de la pregunta, y `&` deja solo las que están en los dos lados:

```python
len(asked & card_words(card))
```

**3. Darle un valor a cada palabra:**

```python
value = {word: 1 / max(1, sum(word in card for card in words)) for word in asked}
```

Sigamos "oferta":

1. `sum(...)` cuenta en cuántas fichas está: 3.
2. `1 / 3` da 0,33. Eso vale.
3. `max(1, ...)` evita dividir por cero cuando la palabra no está en ninguna ficha, como "camisa" en singular.

Los puntos de una ficha son la suma de lo que valen las palabras que comparte con la pregunta. El programa trae las tres con más puntos. Una
ficha que no comparte ninguna palabra nunca viene.

## Tu turno

En `data/questions.toml`, buscá la pregunta del secarropas y cambiala por la palabra que usa el manual:

```toml
text = "¿Puedo meter la remera en la secadora?"
```

Corré el programa otra vez. ¿Qué pasa con esa pregunta?

<details>
<summary>Ver la respuesta</summary>

Contando palabras, la ficha sigue sin venir. Con las raras valiendo más, viene primera: "secadora" está en una sola ficha, así que vale 1 punto
entero. La nota pasa de 7 a 8 de 12 en el top 3, y de 4 a 5 en primer lugar.

El buscador es el mismo: lo que cambió fue la pregunta. En la vida real no podemos pedirle al cliente que use las palabras del manual.

Volvé a poner `en el secarropas` antes de seguir.

</details>

## En una frase

Buscar por palabras es sumar puntos por cada palabra que comparten la pregunta y la ficha, y las raras valen más.

## Lo que falta resolver

Para el programa, "camisa" y "camisas" son dos palabras distintas, como si no tuvieran nada que ver. ¿Podemos hacer que las reconozca como la
misma? Ese es el próximo capítulo.
