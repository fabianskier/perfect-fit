# 13. El manual viejo

[English](../en/13-the-old-manual.md) · **Español**

> **Problema:** una regla que ya no vale se parece mucho a una vigente, y el modelo puede contestar con ella.\
> **Concepto:** filtrar por metadatos: el programa saca las reglas viejas antes de buscar.

La primera mitad se lee sin saber programar. El código viene después.

## El pantalón, con dos manuales

La tienda tiene dos manuales: el de 2025, que vale hoy, y el de 2023, que ya no. Hasta ahora dejamos afuera el viejo. Esta vez los mezclamos, sin
decirle al modelo de qué año es cada regla.

> **Cliente:** Compré un pantalón hace 20 días y me quedó chico. Está sin uso, con la etiqueta y la factura. ¿Lo puedo cambiar?\
> **Regla de 2025, vigente:** dentro de los **15 días** de la compra.\
> **Regla de 2023, vieja:** dentro de los **30 días** de la compra.\
> **gemma, con los dos manuales:** Sí, podés cambiar el pantalón por otro talle o modelo dentro de los 30 días de la compra. Solo tenés que presentar
> la prenda sin uso, con la etiqueta puesta y la factura.

Está mal. El cliente va hasta la tienda y le dicen que no.

El modelo no inventó nada: copió una regla real que ya no vale. Recibió las dos, y nada le decía cuál era la vigente.

El buscador tampoco ayuda. Busca textos que hablen de lo mismo que la pregunta, y la regla vieja habla de lo mismo.

## La idea: sacar el manual viejo del cajón

En el mostrador hay un cajón con dos manuales. Podés pegarle al viejo un cartel que diga "no usar". O podés sacarlo del cajón.

Nosotros lo sacamos. En el capítulo 2, cada tarjeta guardó de qué manual viene y si está vigente. Esos datos sobre la tarjeta son los **metadatos**.
Ahora el programa los usa: antes de buscar, deja solo las tarjetas vigentes.

> **gemma, solo con el manual vigente:** No puedes cambiarlo porque el plazo para cambios es de 15 días. Tu compra fue hace 20 días.

Ahora está bien.

**Una persona dice qué manual vale. El programa obedece. El modelo no decide nada.**

## ¿Y si solo ponemos el cartel?

También lo probamos: cada regla decía si estaba vigente, y le pedimos al modelo que usara solo esas. Hicimos ocho preguntas, un intento por
respuesta. Con los manuales mezclados y sin cartel, gemma usó reglas viejas en cinco respuestas. Con el cartel, en ninguna. Sin las reglas viejas,
tampoco.

O sea que **en esta prueba el cartel funcionó igual de bien**. Aun así preferimos sacarlas, por dos motivos:

- El cartel es un pedido. El modelo hizo caso esta vez, pero nada lo obliga la próxima. Si la regla vieja no está, no la puede usar.
- Al modelo le llegan solo tres reglas. Cada regla vieja le quita el lugar a una vigente.

## Lo que esta prueba no dice

- Son los cuatro clientes de siempre y cuatro preguntas que elegimos porque los dos manuales dicen cosas distintas. Muestran lo que puede pasar, no
  cada cuánto pasa.
- Las respuestas las leyó Claude, el asistente de IA que ayudó a escribir este tutorial. Una persona aprobó cómo contarlas, pero no las revisó una
  por una.
- El filtro no arregla todo. La camisa en oferta sigue mal, porque el buscador todavía no trae la regla de las ofertas. La lencería y los zapatos
  salieron bien con y sin el manual viejo.
- Si la persona se equivoca y marca como vigente el manual viejo, el programa también le obedece.

---

## El código

Desde este capítulo usamos gemma, el que elegimos en el capítulo 12. Necesitás Ollama abierto. En la carpeta del proyecto, escribí:

```bash
ollama pull embeddinggemma
ollama pull gemma4:12b
uv run python -m perfect_fit.old_manual
```

Contesta la pregunta del pantalón dos veces, y muestra qué reglas recibió el modelo:

```text
Both manuals
Rules: Cambio de talle o modelo (2023), Cambio de talle o modelo (2025), Devolución del dinero (2023)
Answer: Sí, podés cambiar el pantalón por otro talle o modelo dentro de los 30 días de la compra. [...]

Only the one in force
Rules: Cambio de talle o modelo (2025), Devolución del dinero (2025), Regalos (2025)
Answer: No puedes cambiarlo porque el plazo para cambios es de 15 días. Tu compra fue hace 20 días.
```

Todo está en [`old_manual.py`](../../src/perfect_fit/old_manual.py). Tiene dos partes.

**1. Lo que escribe la persona.** Ya estaba en [`manuals.toml`](../../data/manuals.toml), desde el capítulo 2:

```toml
[[manuals]]
year = 2023
file = "manual-2023.md"
in_force = false
```

**2. El filtro.** Recibe todas las tarjetas y devuelve solo las vigentes:

```python
def only_in_force(cards: list[Card]) -> list[Card]:
    return [card for card in cards if card.in_force]
```

Después se hace la misma pregunta con unas y con otras:

```python
write_report(question, cards, by_meaning)
write_report(question, only_in_force(cards), by_meaning)
```

El filtro va antes de la búsqueda. Si fuera después, las reglas viejas podrían ocupar los tres lugares, y no quedaría ninguna.

Este filtro ya estaba en los capítulos anteriores, dentro de cada programa. Ahora sabés para qué.

Si tu computadora tiene poca memoria, cambiá `MODEL` por `qwen2.5:7b`. Las respuestas van a ser distintas.

## Tu turno

> **Cliente:** Compré una campera hace 10 días, está sin uso, con la etiqueta y la factura. ¿Me devuelven el dinero?

Buscá la regla "Devolución del dinero" en los dos manuales, [el de 2023](../../data/manual-2023.md) y [el de 2025](../../data/manual-2025.md).
¿Qué va a contestar el modelo con los dos? ¿Y solo con el vigente? Después probalo:

```bash
uv run python -m perfect_fit.old_manual "Compré una campera hace 10 días, está sin uso, con la etiqueta y la factura. ¿Me devuelven el dinero?"
```

<details>
<summary>Ver la respuesta</summary>

En 2023, el dinero se devolvía dentro de los 15 días. En 2025, solo dentro de los 5. Después se entrega un vale, hasta los 15 días.

Esto nos contestó gemma:

> **Con los dos manuales:** Sí, el dinero se devuelve dentro de los 15 días de la compra si la prenda está sin uso, con la etiqueta y la factura.

> **Solo con el vigente:** No se devuelve el dinero porque ya pasaron los 5 días permitidos. Como la compra fue hace 10 días, se te entrega un vale por
> el mismo valor hasta los 15 días.

La primera suena igual de segura que la segunda. Leyendo solo la respuesta, el cliente no puede saber que salió de un manual viejo.

</details>

## En una frase

Una persona marca qué reglas valen, y el programa saca las demás antes de buscar.

## Lo que falta resolver

Ahora el modelo recibe solo reglas vigentes. Pero en la misma prueba, sobre la lencería, qwen contestó:

> No puedes cambiar la ropa interior, por lo que te sugiero que lo uses y lo pruebes en casa. [...]

La primera parte está en el manual. El consejo no está en ninguna regla. ¿Cómo encontramos lo que el modelo agrega por su cuenta? Ese es el próximo
capítulo.
