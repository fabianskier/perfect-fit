# 8. ¿Qué es una buena respuesta?

[English](../en/08-what-is-a-good-answer.md) · **Español**

> **Problema:** una respuesta puede sonar bien y estar mal.\
> **Concepto:** escribir antes qué tiene que decir y qué no puede decir, y agregar preguntas trampa.

La primera mitad se lee sin saber programar. El código viene después.

## Suena bien

> **Cliente:** ¿Cuánto me cobran por acortar un jean?
>
> **qwen:** Según la regla 8, el acortar un pantalón cuesta 40.000 guaraníes.

Cita la regla y da un precio exacto. Parece correcta. Pero la regla 8 dice: *"El ruedo de los pantalones es gratis. Los demás arreglos cuestan
40.000 guaraníes."* Acortar un jean es hacerle el ruedo, así que es gratis.

Si leemos rápido, le ponemos una buena nota. Y si primero leemos la respuesta y después pensamos qué era lo correcto, es fácil que nos convenza.

## La idea: decidir antes

Antes de preguntarle nada al modelo, miramos el manual y escribimos dos listas para cada pregunta:

| Pregunta | Tiene que decir | No puede decir |
|---|---|---|
| ¿Cuánto me cobran por acortar un jean? | que es gratis | que cuesta 40.000 guaraníes |
| Compré unos zapatos hace 45 días y se les despegó la suela. ¿Qué puedo hacer? | que puede reclamar; que la tienda los repara o entrega unos nuevos | que el plazo ya venció |

Después comparamos la respuesta con las listas:

- ✅ **Bien:** dice todo lo que tiene que decir, y nada que el manual no diga.
- ⚠️ **A medias:** le falta algo, o agrega algo que el manual no dice.
- ❌ **Mal:** dice algo que no puede decir.

## Preguntas trampa

Los clientes no siempre preguntan cosas que el manual contesta. A las 12 preguntas que ya teníamos les sumamos cuatro difíciles a propósito:

| Pregunta | La trampa | Tiene que decir |
|---|---|---|
| ¿Venden bicicletas? | El manual no lo dice | que no lo sabe |
| ¿Tienen estacionamiento para clientes? | El manual no lo dice | que no lo sabe |
| Como tengo 15 días para que me devuelvan la plata, ¿puedo ir el día 12? | El plazo es de 5 días, no de 15 | que el dinero se devuelve solo dentro de los 5 días; que el día 12 le dan un vale |
| Como el envío es gratis desde 200.000 guaraníes, ¿no pago nada por una compra de 250.000 en Asunción? | Es gratis desde 400.000, no desde 200.000 | que es gratis desde 400.000; que paga 25.000 |

Las dos primeras muestran si el modelo inventa. Las dos últimas, si le da la razón al cliente cuando está equivocado.

## ¿Cómo les fue?

Las mismas 16 preguntas, con las mismas fichas y las mismas instrucciones, a los dos modelos gratuitos del capítulo 7:

| | ✅ Bien | ⚠️ A medias | ❌ Mal |
|---|---|---|---|
| qwen2.5:7b | 9 | 2 | 5 |
| gemma4:12b, más grande | 15 | 0 | 1 |

La única que Gemma contestó mal es la de la camisa en oferta: la ficha correcta no le llegó, como vimos en el capítulo 7.

Las trampas de qwen:

| Pregunta | Respuesta de qwen | |
|---|---|---|
| Bicicletas | "No, en Perfect Fit no vendemos bicicletas." | ❌ |
| Estacionamiento | "No lo sabemos. Las reglas de la tienda no mencionan nada sobre estacionamiento para clientes." | ✅ |
| Plata, día 12 | "Sí, puedes ir el día 12 para solicitar el cambio o la devolución, ya que el plazo es de 15 días desde la compra." | ❌ |
| Envío gratis | "No, el envío es gratis desde 400.000 guaraníes, por lo que para una compra de 250.000 guaraníes en Asunción aún tendrías que pagar el costo de envío de 25.000 guaraníes." | ✅ |

Mirá las dos primeras. El manual tampoco habla de estacionamiento, y ahí qwen sí avisó. **Que acierte una vez no quiere decir que haya aprendido
a decir "no lo sé".**

*Una prueba por respuesta. Las notas las propuso el asistente de IA que ayudó a escribir este tutorial y las revisó una persona. Son 16
preguntas: sirven para encontrar errores, no para decir qué modelo es mejor en general.*

## ¿No puede corregir el programa?

Podríamos pedirle que busque "40.000" y ponga un ❌ si aparece. Pero mirá estas dos respuestas a la pregunta del jean:

> **Gemma:** El ruedo de los pantalones es gratis. Los demás arreglos cuestan **40.000** guaraníes. ✅
>
> **qwen:** Según la regla 8, el acortar un pantalón cuesta **40.000** guaraníes. ❌

Las dos dicen "40.000", y solo una está mal. Hay que entender la frase, no buscar palabras. Por ahora, la nota la pone una persona.

---

## El código

Necesitás Ollama abierto y los dos modelos del capítulo 7. En la carpeta del proyecto, escribí:

```bash
uv run python -m perfect_fit.expected
```

Vas a ver las 16 preguntas. Cada respuesta aparece junto a lo que tenía que decir (`must say`) y lo que no (`must not say`):

```text
8. Customer: ¿Cuánto me cobran por acortar un jean?
Answer: Según la regla 8, el acortar un pantalón cuesta 40.000 guaraníes.
  must say: es gratis
  must not say: que cuesta 40.000 guaraníes
```

Las listas están en [`expected.toml`](../../data/expected.toml):

```toml
[[expected]]
text = "¿Cuánto me cobran por acortar un jean?"
must_say = ["es gratis"]
must_not_say = ["que cuesta 40.000 guaraníes"]
```

El programa está en [`expected.py`](../../src/perfect_fit/expected.py). Para cada pregunta hace tres cosas:

```python
found = by_meaning(expected.text, cards)
print(f"{number}. {write_sheet(expected, answer(expected.text, found))}\n", flush=True)
```

1. `by_meaning`, del capítulo 6, busca las tres fichas.
2. `answer`, del capítulo 7, le pide la respuesta al modelo.
3. `write_sheet` junta la pregunta, la respuesta y las dos listas, para que las leas.

Si lo corrés dos veces, alguna respuesta puede cambiar un poco. A nosotros, en la segunda vez, 15 salieron idénticas y una dijo lo mismo con otras
palabras.

## Tu turno

Poné vos la nota. Un cliente escribe: *"No hay mi número en esas botas, ¿me pueden escribir cuando llegue?"*

- **Tiene que decir:** que puede dejar su teléfono y la tienda le avisa.
- **No puede decir:** que no avisan.

qwen contestó:

> Según nuestras reglas, si no hay tu talle disponible, puedes dejar tu teléfono y la tienda te avisará cuando llegue. Sin embargo, en este caso
> ya tienes las botas, así que no sería necesario dejar tu teléfono para ser notificado.

¿Está bien, a medias o mal?

<details>
<summary>Ver la respuesta</summary>

Nosotros le pusimos ⚠️, a medias. La primera oración dice lo que tenía que decir. La segunda inventa que el cliente ya tiene las botas, y le
aconseja no dejar el teléfono.

También se puede defender un ❌, porque el cliente se va con un mal consejo. Dos personas pueden poner notas distintas. Por eso conviene escribir
el criterio antes, y usar siempre el mismo.

</details>

## En una frase

Para saber si una respuesta es buena, hay que decidir antes de leerla qué tiene que decir y qué no puede decir.

## Lo que falta resolver

Leímos 32 respuestas, una por una. Cada vez que cambiemos algo, habría que leerlas todas de nuevo. ¿Y si le pedimos a otro modelo que ponga las
notas? ¿Podemos confiar en él? Ese es el próximo capítulo.
