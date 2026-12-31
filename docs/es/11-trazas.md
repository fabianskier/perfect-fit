# 11. Trazas

[English](../en/11-traces.md) · **Español**

> **Problema:** una respuesta está mal, y no sabemos qué paso falló.\
> **Concepto:** anotar qué entra y qué sale de cada paso. A ese registro se le dice traza.

La primera mitad se lee sin saber programar. El código viene después.

## Dos respuestas mal

**La camisa.** *"Compré una camisa en oferta hace 3 días y me quedó grande. ¿La puedo cambiar?"* El asistente contestó que sí. El manual dice que no,
porque estaba en oferta.

**Los zapatos.** *"Compré unos zapatos hace 45 días y se les despegó la suela. ¿Qué puedo hacer?"* Con las instrucciones del capítulo 7, el asistente
contestó que ya no se podía hacer nada. El manual dice que sí, porque hay 60 días para reclamar.

Para el cliente, las dos son iguales: una respuesta equivocada. ¿Las arreglamos de la misma forma?

## La idea: anotar cada paso

Nuestro asistente trabaja en tres pasos:

1. **El buscador** elige tres reglas del manual.
2. **El modelo** lee esas reglas y contesta.
3. **El programa** mira la marca del capítulo 10 y decide qué lee el cliente.

Es como un paquete que no llega. Si en cada parada alguien anota qué recibió y qué entregó, se puede ver dónde se perdió. Una **traza** es eso: las
anotaciones de una sola pregunta, de punta a punta.

## Cómo se lee

Se va paso por paso, y se busca el primero que falló.

| | La camisa | Los zapatos |
|---|---|---|
| La regla que hacía falta | 4, productos en oferta | 6, fallas de fábrica |
| Las que trajo el buscador | 2, 11 y 17 | **6**, 2 y 18 |
| Qué hizo el modelo | Contestó con la regla 2 | Leyó "60 días", y dijo que 45 era tarde |
| El primer paso que falló | **El buscador** | **El modelo** |

Son dos problemas distintos. En la camisa, cambiar las instrucciones del modelo no le haría llegar la regla 4. En los zapatos, mejorar el buscador no
cambiaría nada, porque la regla correcta ya había llegado.

**Si la regla correcta no llegó, empezá por el buscador. Si llegó y la respuesta está mal, mirá el modelo.**

## Lo que el cliente no ve

El pantalón muestra otro caso. *"Compré un pantalón hace 20 días y me quedó chico. Está sin uso, con la etiqueta y la factura. ¿Lo puedo cambiar?"* El
cliente leyó:

> No lo sé. Consultá con un vendedor de la tienda.

Parece que el modelo no supo contestar. Pero la traza dice otra cosa. El modelo había escrito:

> Lo siento, pero no puedes cambiar el pantalón ya que han pasado más de 15 días desde la compra.

Era correcto. El modelo puso mal la marca, y el programa descartó el texto. Sin la traza, nunca nos hubiéramos enterado.

## Quién lee las trazas

Para las preguntas de prueba, el programa puede avisar solo. Desde el capítulo 3 tenemos anotada la regla correcta de cada una, y alcanza con ver si
llegó.

Con la pregunta de un cliente nuevo no tenemos esa anotación. La traza guarda todo lo que hace falta para entender qué pasó, pero la tiene que leer
una persona.

Y un cuidado: las trazas guardan lo que escribió el cliente. Las nuestras son inventadas. Con clientes de verdad puede haber nombres, teléfonos o
números de cédula, y hay que decidir quién las puede ver y cuándo se borran.

*Una prueba por cliente, con qwen2.5:7b. La respuesta de los zapatos es la del capítulo 8. Con las instrucciones del capítulo 10, qwen la contestó
bien.*

---

## El código

Necesitás Ollama abierto y los dos modelos del capítulo 7. En la carpeta del proyecto, escribí:

```bash
uv run python -m perfect_fit.traces
```

Contesta a los cuatro clientes, y muestra cada paso. Así empieza la camisa:

```text
[search, 1.3 s]
  2. Cambio de talle o modelo
  11. Compras por internet
  17. Segundo cambio
```

Y así termina:

```text
-> card 4 didn't arrive: start with the search
```

Quiere decir: "la ficha 4 no llegó, empezá por el buscador".

Todo está en [`traces.py`](../../src/perfect_fit/traces.py). Tiene tres partes.

**1. Qué se anota.** De cada paso guardamos el nombre, qué recibió, qué devolvió y cuánto tardó:

```python
class Step:
    name: str
    received: str
    returned: str
    seconds: float
```

**2. Anotar mientras contesta.** `trace_answer` hace lo mismo que el capítulo 10, y agrega una anotación después de cada paso. Esta es la del modelo:

```python
start = perf_counter()
raw = ask(prompt)
steps.append(Step("model", prompt, raw, perf_counter() - start))
```

Al final, `save` agrega una línea a `results/traces.jsonl`. Es un archivo de texto con una traza por línea, y las anteriores no se borran.

**3. Dónde empezar a mirar.** Si sabemos cuál era la regla correcta, el programa se fija si llegó:

```python
if right_card not in trace.cards:
    return f"card {right_card} didn't arrive: start with the search"
```

Tiene un límite: si Ollama se corta a mitad de camino, esa pregunta no deja traza.

## Opcional: verlas en Langfuse

Un archivo alcanza para cuatro preguntas. Para mil, conviene una página donde buscar y hacer clic. [Langfuse](https://langfuse.com) es una de ellas.
Hay otras, como [Laminar](https://laminar.sh).

En diciembre de 2026, el plan gratis de Langfuse no pide tarjeta, y alcanza de sobra para este tutorial. Las preguntas, las reglas y las respuestas
salen de tu computadora y se guardan en sus servidores.

1. Creá una cuenta en [cloud.langfuse.com](https://cloud.langfuse.com), un proyecto y sus claves.
2. Copiá el archivo `.env.example` con el nombre `.env`, y completá las claves. No se las pases a nadie.
3. Si elegiste la región de Estados Unidos, cambiá también la dirección.

Después, escribí:

```bash
uv run --env-file .env python -m perfect_fit.langfuse_traces
```

En la sección *Tracing* aparecen los cuatro clientes:

![Una lista con las cuatro preguntas y lo que leyó cada cliente](../images/langfuse-list.png)

Al abrir la camisa se ven los pasos, y qué trajo el buscador. Falta la regla 4:

![La traza de la camisa: el buscador trajo las reglas 2, 11 y 17](../images/langfuse-search.png)

También se ve dónde se va el tiempo: de 11,59 segundos, 9,84 son del modelo.

Un detalle, si abrís el paso `model`: la vista *Formatted* nos mostró la regla 17 como si fuera la 12. El texto guardado estaba bien. La página lo
toma por una lista, y la vuelve a numerar.

El código está aparte, en [`langfuse_traces.py`](../../src/perfect_fit/langfuse_traces.py). Envuelve cada paso, para anotar cuándo empieza y cuándo
termina.

## Tu turno

La regla 8 dice: *"El ruedo de los pantalones es gratis. Los demás arreglos cuestan 40.000 guaraníes."* Preguntale al asistente por eso, y leé la
traza:

```bash
uv run python -m perfect_fit.traces "¿Cuánto me cobran por acortar un jean?"
```

¿La respuesta está bien? Si no, ¿qué paso falló primero?

<details>
<summary>Ver la respuesta</summary>

A nosotros, en una prueba, qwen nos contestó: *"Cobran 40.000 guaraníes por acortar un jean."* Está mal, porque es gratis.

El buscador hizo bien su trabajo: trajo la regla 8, y primera. El que falló fue el modelo. Hacer el ruedo de un pantalón es acortarlo, y un jean es un
pantalón, pero no lo relacionó.

Fijate también en la marca: dice `true`. Y está bien, porque la regla contesta la pregunta. La marca no avisa que la respuesta es falsa.

</details>

## En una frase

Una traza guarda qué entró y qué salió de cada paso, para encontrar el primero que falló.

## Lo que falta resolver

En el jean falló el modelo, aunque tenía la regla correcta. ¿Es culpa de nuestras instrucciones, o de que qwen es un modelo chico? Para saberlo, hay
que darles la misma prueba a varios modelos. Ese es el próximo capítulo.
