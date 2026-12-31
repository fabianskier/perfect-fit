# 6. Embeddings

[English](../en/06-embeddings.md) · **Español**

> **Problema:** el cliente y el manual dicen lo mismo con otras palabras.\
> **Concepto:** *embeddings*, convertir los textos en números para comparar lo que quieren decir.

La primera mitad se lee sin saber programar. El código viene después.

## El jean

> **Cliente:** ¿Cuánto me cobran por **acortar un jean**?
>
> **Ficha 8, "Arreglos":** El **ruedo de los pantalones** es gratis...

Hablan de lo mismo, pero no comparten ninguna palabra. Cortar los finales tampoco ayuda: "jean" y "pantalón" no se parecen en nada.

## La idea: un mapa

En un mapa, cada ciudad tiene sus coordenadas. Con esos números podemos saber qué ciudades están cerca, sin mirar el mapa.

Un ***embedding*** hace algo así con los textos. Un modelo lee un texto y devuelve una lista de números, que es su lugar en el mapa. El modelo
aprendió, leyendo muchísimos textos, a poner cerca los que hablan de lo mismo.

Un mapa común usa 2 números. El modelo que usamos, `embeddinggemma`, usa 768. Es gratuito y corre en tu computadora.

Para buscar, ubicamos en el mapa las 30 fichas y la pregunta, y traemos las tres fichas más cercanas. Con el jean pasó esto. Un número más alto
significa más cerca:

| Ficha | Cercanía |
|---|---|
| **8. Arreglos**, la correcta | **0,478** |
| 19. Prendas personalizadas | 0,273 |
| 2. Cambio de talle o modelo | 0,269 |

## ¿Funciona?

Las mismas 12 preguntas:

| Buscador | Primera | Top 3 |
|---|---|---|
| El vago | 0 de 12 | 1 de 12 |
| Palabras exactas, las raras valen más | 4 de 12 | 7 de 12 |
| Con raíces, las raras valen más | 5 de 12 | 8 de 12 |
| Embeddings | **10 de 12** | **11 de 12** |

Es la mejora más grande hasta ahora. Igual, son solo 12 preguntas: con otras, la nota puede cambiar.

Así les fue a nuestros cuatro clientes:

| Cliente | Ficha correcta | Con raíces | Embeddings |
|---|---|---|---|
| Camisa | 4 | Cuarta | Quinta |
| Pantalón | 2 | Primera | Primera |
| Lencería | 5 | No vino | **Segunda** |
| Calzado | 6 | Primera | Primera |

La lencería por fin aparece: para el modelo, "lencería" y "ropa interior" están cerca.

## Lo que sigue fallando

**La camisa en oferta empeoró.** El cliente pregunta: *"Compré una camisa **en oferta** hace 3 días y me quedó grande. ¿La puedo cambiar?"* Gana
la regla general de los cambios. Casi toda la pregunta habla de cambiar una prenda, y "en oferta" es solo un detalle. Pero ese detalle cambia la
respuesta: los productos en oferta no se cambian.

**Siempre hay una ficha más cercana.** Preguntamos *"¿Venden bicicletas?"*. El manual no dice nada de bicicletas, pero el buscador trajo tres
fichas igual: reclamos, ropa interior y horario. Que una ficha sea la más cercana no quiere decir que tenga la respuesta.

---

## El código

Primero instalá [Ollama](https://ollama.com/download), un programa gratuito para usar modelos en tu computadora, y dejalo abierto. Después
descargá el modelo. Pesa unos 620 MB y se descarga una sola vez:

```bash
ollama pull embeddinggemma
```

En la carpeta del proyecto, escribí:

```bash
uv run python -m perfect_fit.embeddings
```

Vas a ver las 12 preguntas y el resultado.

Todo está en [`embeddings.py`](../../src/perfect_fit/embeddings.py). Tiene tres partes.

**1. Ubicar un texto en el mapa.** Entra un texto y salen 768 números:

```python
@cache
def embed(text: str) -> Vector:
    return ollama.embed(model="embeddinggemma", input=text, truncate=False).embeddings[0]
```

- `@cache` guarda lo que ya se calculó. Así, cada ficha pasa por el modelo una sola vez, y no una vez por pregunta.
- `truncate=False` hace que el programa avise con un error si el texto es demasiado largo, en vez de cortarlo en silencio.

**2. Medir la cercanía.** Multiplica los números de a pares y suma todo:

```python
def closeness(one: Vector, other: Vector) -> float:
    return sum(a * b for a, b in zip(one, other, strict=True))
```

Sigamos un ejemplo con un mapa de 2 números:

1. Un texto está en `[0.6, 0.8]` y otro en `[0.8, 0.6]`.
2. Multiplicamos de a pares: 0,6 × 0,8 = 0,48 y 0,8 × 0,6 = 0,48.
3. Sumamos: 0,96. Están cerca.

Esta medida se llama **similitud del coseno**.

**3. Buscar.** Mide la cercanía de la pregunta con cada ficha y trae las tres mejores, con `best_three`, del capítulo 4:

```python
def by_meaning(question: str, cards: list[Card], embed: Callable[[str], Vector] = embed) -> list[Card]:
    asked = embed(f"task: search result | query: {question}")
    points = [closeness(asked, embed(f"title: {card.title} | text: {card.text}")) for card in cards]
    return best_three(points, cards)
```

`task: search result...` y `title: ...` son el formato que pide
[la documentación del modelo](https://ai.google.dev/gemma/docs/embeddinggemma/model_card): uno para las preguntas y otro para los documentos.

## Tu turno

Este comando mide la cercanía entre dos textos:

```bash
uv run python -c "from perfect_fit.embeddings import closeness, embed; print(closeness(embed('lencería'), embed('ropa interior')))"
```

Probá también `lencería` con `lingerie`, que es la misma palabra en inglés, y `lencería` con `horario`. ¿Qué te llama la atención?

<details>
<summary>Ver la respuesta</summary>

A nosotros nos dio esto:

| Textos | Cercanía |
|---|---|
| lencería, lingerie | 0,788 |
| lencería, ropa interior | 0,678 |
| lencería, horario | 0,502 |

- **Funciona entre idiomas.** El par más cercano tiene una palabra en español y otra en inglés. El modelo se entrenó con textos en más de 100
  idiomas, y todos están en el mismo mapa.
- **El número solo no dice mucho.** "Lencería" y "horario" no tienen nada que ver, y dan 0,502. Eso no quiere decir que se parezcan un 50 %. El
  número sirve para comparar: "ropa interior" está más cerca de "lencería" que "horario".

</details>

## En una frase

Un *embedding* convierte un texto en números, y los textos que hablan de lo mismo quedan cerca aunque usen otras palabras.

## Lo que falta resolver

Ya tenemos un buscador que casi siempre trae la ficha correcta entre las tres primeras. Pero el cliente no quiere tres fichas: quiere una
respuesta. Alguien tiene que leerlas y contestar. Ese es el próximo capítulo.
