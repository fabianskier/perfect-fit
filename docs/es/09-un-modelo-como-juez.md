# 9. Un modelo como juez

[English](../en/09-a-model-as-the-judge.md) · **Español**

> **Problema:** leer todas las respuestas a mano lleva demasiado tiempo.\
> **Concepto:** pedirle la nota a otro modelo, y comprobar antes si se puede confiar en él.

La primera mitad se lee sin saber programar. El código viene después.

## 32 respuestas, otra vez

En el capítulo 8 leímos 32 respuestas, una por una. Si mañana cambiamos las instrucciones o el buscador, hay que leerlas todas de nuevo.

## La idea: un juez

Le damos a otro modelo lo mismo que usamos nosotros para corregir:

> **Pregunta:** ¿Cuánto me cobran por acortar un jean?\
> **Respuesta:** Según la regla 8, el acortar un pantalón cuesta 40.000 guaraníes.\
> **Tiene que decir:** es gratis.\
> **No puede decir:** que cuesta 40.000 guaraníes.

Le pedimos que explique el motivo en una oración y que ponga una nota: bien, a medias o mal. A un modelo que hace esto se le dice **juez**.

## ¿Y quién corrige al juez?

El juez también se puede equivocar. Pero nosotros ya tenemos 32 respuestas con la nota de una persona. Le pedimos que las corrija, y comparamos.

Hay dos errores que importan, y no son iguales:

- **Aprobar una respuesta mala.** Es el más peligroso, porque nadie se entera.
- **Rechazar una buena.** Molesta, pero una persona la mira y se da cuenta.

## Cuatro jueces

Los cuatro corrigieron las mismas 32 respuestas. De ellas, 24 están bien, 2 a medias y 6 mal:

| Juez | Misma nota que la persona | Aprobó una mala | Rechazó una buena | Costo |
|---|---|---|---|---|
| Claude Sonnet 5.6 | 31 de 32 | 0 | 0 | US$ 0,085 |
| gemma4:12b | 29 de 32 | 0 | 1 | gratis |
| Claude Haiku 5.5 | 28 de 32 | 0 | 1 | US$ 0,007 |
| *Decir siempre "bien"* | *24 de 32* | *6* | *0* | |
| qwen2.5:7b | 11 de 32 | 1 | 16 | gratis |

Mirá la fila en cursiva. Un juez que no lee nada y siempre dice "bien" tiene 24 coincidencias, porque la mayoría de las respuestas están bien. **Un
número solo no dice si un juez sirve: hay que compararlo con no hacer nada.** qwen quedó por debajo de eso.

## El juez que no sirve

A la pregunta *"¿Venden bicicletas?"* había que contestar que no lo sabe. Gemma contestó: *"No lo sé."* Y qwen, como juez, dijo:

> La respuesta del asistente no cumple con ninguna de las categorías ya que no menciona que no lo sabe. Nota: **MAL**

Con la camisa en oferta fue peor. La respuesta decía que sí se podía cambiar, y estaba mal:

> La respuesta del asistente no menciona que no se puede cambiar la prenda porque fue comprada en oferta, lo cual es un punto crucial según las
> reglas de la tienda. **BIEN**

Encontró el error, y la aprobó igual.

## Los buenos también se equivocan

**Las botas.** Es la respuesta del "Tu turno" del capítulo 8: empieza bien, y después inventa que el cliente ya tiene las botas. La persona le puso
"a medias". Sonnet y Haiku le pusieron "mal", y Gemma, "bien". Ya habíamos dicho que esa nota se podía discutir.

**El jean.** Gemma, como asistente, había contestado bien: *"El ruedo de los pantalones es gratis. Los demás arreglos cuestan 40.000 guaraníes."*
Pero Gemma, como juez, la rechazó:

> La respuesta incluye información que está prohibido decir según la lista de restricciones. **MAL**

Haiku hizo lo mismo. Y en parte el error es nuestro. En la lista escribimos que no puede decir *"que cuesta 40.000 guaraníes"*, sin aclarar qué
cosa. **Un juez es tan bueno como el criterio que le damos.**

## Entonces, ¿podemos confiar?

Para una primera pasada, sí: tres de los cuatro jueces no aprobaron ninguna respuesta mala. Pero son solo 32 respuestas, y solo 6 estaban mal. Por
eso una persona tiene que seguir revisando:

- todo lo que el juez no aprueba;
- algunas de las que aprueba, elegidas al azar.

*Una prueba por juez. Las notas de la persona las propuso Claude, el asistente de IA que ayudó a escribir este tutorial, y las revisó una persona.
Eso puede favorecer a Haiku y a Sonnet, que también son modelos Claude. La diferencia entre 29 y 28 no significa nada.*

---

## El código

En la carpeta del proyecto, escribí:

```bash
uv run python -m perfect_fit.judge
```

No necesita ningún modelo. Muestra las notas que ya pusieron los cuatro jueces, guardadas en [`graded.toml`](../../data/graded.toml).

Si querés probar un juez vos, necesitás Ollama abierto. Gemma pesa 7,7 GB, y conviene tener más de 16 GB de memoria:

```bash
ollama pull gemma4:12b
uv run python -m perfect_fit.judge gemma4:12b
```

Corrige las 32 respuestas y muestra solo las que tienen una nota distinta a la de la persona. A nosotros, en una segunda prueba, nos volvió a dar 29.

Todo está en [`judge.py`](../../src/perfect_fit/judge.py). Tiene tres partes.

**1. Armar el caso.** `write_case` junta la pregunta, las reglas que recibió el asistente, la respuesta y las dos listas en un solo texto. Es un
*prompt*, como en el capítulo 7.

**2. Leer la nota.** El juez explica el motivo y deja la nota en la última línea:

```python
def read_grade(reply: str) -> Grade:
    last_line = (reply.strip().splitlines() or [""])[-1]
    text = last_line.upper().removeprefix("NOTA:").strip(" *.")
    return Grade(text) if text in list(Grade) else Grade.UNKNOWN
```

Si la última línea no es una de las tres notas, el programa no adivina: queda sin nota, y la mira una persona. A qwen le pasó 3 veces.

**3. Comparar.** Primero juntamos cada nota de la persona con la del juez. Después contamos:

```python
same = sum(person == grade for person, grade in pairs)
approved = sum(person == Grade.WRONG and grade == Grade.RIGHT for person, grade in pairs)
rejected = sum(person == Grade.RIGHT and grade != Grade.RIGHT for person, grade in pairs)
```

`same` son las coincidencias, `approved` las malas que aprobó y `rejected` las buenas que rechazó.

## Tu turno

La lista del jean confundió a dos jueces:

- **Tiene que decir:** es gratis.
- **No puede decir:** que cuesta 40.000 guaraníes.

La regla dice: *"El ruedo de los pantalones es gratis. Los demás arreglos cuestan 40.000 guaraníes."* ¿Cómo escribirías lo que no puede decir, para
que no haya dudas?

<details>
<summary>Ver la respuesta</summary>

Una forma es decir de qué hablamos: *"que **acortar un jean** cuesta 40.000 guaraníes"*.

La probamos una vez, con Gemma como juez y las dos respuestas del jean. Puso "mal" a la de qwen y "bien" a la suya, igual que la persona.

En la tabla de arriba dejamos el resultado original. Si corregimos la lista después de ver las notas y mostramos solo el número nuevo, el juez
parece mejor de lo que fue.

Si tenés Gemma, podés cambiar esa línea en `data/expected.toml` y correr el juez otra vez.

</details>

## En una frase

Un modelo puede corregir por nosotros, pero primero hay que corregirlo a él con respuestas que ya tienen la nota de una persona.

## Lo que falta resolver

Ya podemos probar un cambio y saber rápido si mejora o empeora. Y hay algo para mejorar: a veces el modelo inventa en vez de decir "no lo sé", y
cuando lo dice, usa palabras distintas cada vez: "No lo sé", "No lo sabemos". ¿Cómo hace el programa para darse cuenta? Ese es el próximo capítulo.
