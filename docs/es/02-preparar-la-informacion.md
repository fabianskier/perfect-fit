# 2. Preparar la información

[English](../en/02-preparing-the-information.md) · **Español**

> **Problema:** el manual tiene 30 reglas y el cliente necesita una.\
> **Concepto:** *chunks*, cortar la información en fichas que se entienden solas.

La primera mitad se lee sin saber programar. El código viene después.

## ¿Y si le damos el manual entero?

Parece lo más fácil. Lo probamos con nuestros cuatro clientes: les dimos a los dos modelos las 30 reglas juntas, en lugar de una sola.

La clienta de la lencería preguntó si podía cambiar un conjunto que compró hace 4 días. qwen, el modelo gratuito, contestó:

> **IA:** Sí, puedes cambiar el conjunto de lencería porque aún está dentro del plazo de 15 días desde la compra...

**Es falso.** La regla 5 dice que la ropa interior no se cambia. La respuesta estaba en el manual, pero la IA usó la regla general de los 15
días y pasó por alto la excepción. En el capítulo 1, con esa sola regla delante, había contestado bien que no se cambia.

| Respuestas del todo bien, de 4 | Con una regla | Con el manual entero |
|---|---|---|
| qwen2.5:7b, gratis | 1 | 1, y una quedó del todo mal |
| Claude Haiku 5.5, pago | 2 | 3 |

Al modelo pago le fue bien con todo el manual. **Con un buen modelo y poca información, quizás no necesites un RAG.**

Además, leer cuesta. Los modelos pagos cobran por cada pedacito de texto que leen, llamado **token**. Con una regla, qwen leyó unos 140. Con el
manual entero, unos 1.600. Con miles de páginas sería caro, y quizás ni entren.

*Una prueba por respuesta. Sirve como ejemplo, no como medición.*

## La idea: un fichero de biblioteca

En lugar del libro entero, le damos la ficha que habla del tema. En inglés, cada ficha se llama *chunk*, "pedazo".

¿Dónde cortamos? Probemos cortar cada 200 letras. La regla de la lencería queda partida en dos:

> **Pedazo 5:** ...La ropa interior, las medias y los traje
>
> **Pedazo 6:** s de baño no se cambian ni se devuelven, salvo que tengan una falla de fábrica...

El primero no dice qué pasa con la ropa interior. El segundo ya no la menciona. Ninguno alcanza para contestar. Cortando así se parten 21 de
las 30 reglas.

Ahora cortemos por regla:

> **5. Ropa interior y trajes de baño.** La ropa interior, las medias y los trajes de baño no se cambian ni se devuelven, salvo que tengan una
> falla de fábrica.

Se entiende sola. **Conviene cortar donde cambia la idea, no donde se acaba el espacio.**

## Una etiqueta para cada ficha

La regla 2 está en los dos manuales, y los textos son casi iguales:

| Ficha | Qué dice | ¿Vale hoy? |
|---|---|---|
| Manual 2023, regla 2 | Se puede cambiar dentro de los **30 días** | No |
| Manual 2025, regla 2 | Se puede cambiar dentro de los **15 días** | Sí |

Leyéndolas no se sabe cuál vale. Por eso cada ficha lleva una etiqueta: de qué manual viene, su número, su título y si vale hoy. Esos datos se
llaman **metadatos**.

Quién decide si un manual vale es una persona. Nunca la IA.

## ¿Tiene que ser un PDF?

No. Un RAG necesita **texto**, y no importa de dónde salga: un PDF, una página web, un Word o una base de datos. Nuestro manual ya es texto, así
que nos ahorramos ese paso.

---

## El código

Hace falta [uv](https://docs.astral.sh/uv/getting-started/installation/), un programa que instala Python y todo lo demás. Descargá este
proyecto, abrí una terminal en su carpeta y escribí:

```bash
uv run python -m perfect_fit.cards
```

Vas a ver `38 cards: 30 in force and 8 old`, es decir, 38 fichas: 30 que valen y 8 viejas. Después aparece la lista.

Todo está en [`cards.py`](../../src/perfect_fit/cards.py). Tiene tres partes.

**1. La ficha:**

```python
class Card:
    manual: int
    number: int
    title: str
    text: str
    in_force: bool
```

`in_force` quiere decir "vale hoy".

**2. Quién decide si vale.** Está escrito a mano en [`manuals.toml`](../../data/manuals.toml):

```toml
[[manuals]]
year = 2023
file = "manual-2023.md"
in_force = false
```

**3. El corte.** En el manual, cada regla empieza con `## `:

```python
for rule in manual.split("\n## ")[1:]:
    heading, _, body = rule.partition("\n")
    number, _, title = heading.partition(". ")
    text = " ".join(body.split())
```

Sigamos la regla de la lencería:

1. `split` pasa la tijera antes de cada título. El `[1:]` descarta la introducción, que no es una regla.
2. El primer `partition` separa la primera línea, `5. Ropa interior y trajes de baño`, del resto.
3. El segundo separa el número, `5`, del título.
4. La última línea junta los renglones de la regla en un solo texto.

Así queda la ficha:

```python
Card(
    manual=2025,
    number=5,
    title="Ropa interior y trajes de baño",
    text="La ropa interior, las medias y los trajes de baño no se cambian ni se devuelven, salvo que tengan una falla de fábrica.",
    in_force=True,
)
```

## Tu turno

Agregá una regla al final de `data/manual-2025.md`:

```text

## 31. Estacionamiento
Los clientes pueden estacionar gratis durante una hora.
```

Corré el programa otra vez. ¿Cuántas fichas hay ahora? ¿Cuántas valen?

<details>
<summary>Ver la respuesta</summary>

`39 cards: 31 in force and 8 old`. La ficha nueva vale porque está en el manual de 2025. No hubo que tocar el código.

Borrá la regla antes de seguir, para que los próximos capítulos te den los mismos resultados.

</details>

## En una frase

Antes de buscar, cortamos la información en fichas que se entienden solas, y anotamos en cada una de dónde viene y si vale hoy.

## Lo que falta resolver

Tenemos 38 fichas, pero todavía elegimos a mano cuál darle a la IA. Vamos a construir un buscador. Y antes de construirlo hay que contestar otra
pregunta: ¿cómo vamos a saber si encuentra la ficha correcta? Ese es el próximo capítulo.
