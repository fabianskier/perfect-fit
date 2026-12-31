# perfect-fit

[English](README.md) · **Español**

Un tutorial paso a paso, en palabras simples, para entender y construir un RAG. El ejemplo es un
asistente de atención al cliente para Perfect Fit, una tienda de ropa y calzado.

> La tienda y sus manuales son ficticios. Los escribimos para este tutorial, para que ningún modelo de IA los conociera de antes.
> Podés leerlos acá: [2025, el vigente](data/manual-2025.md), y [2023, el viejo](data/manual-2023.md).

[![Mirá el video de un minuto: un chat donde la IA inventa una respuesta, y los pasos que no hizo](docs/images/video-es.jpg)](docs/videos/perfect-fit-es.mp4)

**[Mirá el video](docs/videos/perfect-fit-es.mp4)**: dura un minuto, con voz y subtítulos. La pantalla es una recreación. Las respuestas son reales.

## Capítulos

### Parte 1: un RAG que funciona

1. [¿Qué es un RAG?](docs/es/01-que-es-un-rag.md)
2. [Preparar la información](docs/es/02-preparar-la-informacion.md)
3. [Preguntas de prueba](docs/es/03-preguntas-de-prueba.md)
4. [Buscar por palabras](docs/es/04-buscar-por-palabras.md)
5. [La raíz de las palabras](docs/es/05-la-raiz-de-las-palabras.md)
6. [Embeddings](docs/es/06-embeddings.md)
7. [Contestar](docs/es/07-contestar.md)

### Parte 2: medir

8. [¿Qué es una buena respuesta?](docs/es/08-que-es-una-buena-respuesta.md)
9. [Un modelo como juez](docs/es/09-un-modelo-como-juez.md)
10. [Salida estructurada](docs/es/10-salida-estructurada.md)
11. [Trazas](docs/es/11-trazas.md)
12. [Comparar modelos](docs/es/12-comparar-modelos.md)

### Parte 3: reglas viejas y consejos inventados

13. [El manual viejo](docs/es/13-el-manual-viejo.md)
14. [¿Qué regla lo dice?](docs/es/14-que-regla-lo-dice.md)

Uno de nuestros cuatro clientes, el de la camisa en oferta, sigue recibiendo una respuesta equivocada. Los capítulos explican por qué.

## Qué necesitás

- **Para leer:** nada. La primera mitad de cada capítulo se lee sin saber programar.
- **Para correr el código:** [uv](https://docs.astral.sh/uv/getting-started/installation/) y, desde el capítulo 6,
  [Ollama](https://ollama.com/download). Los dos son gratis, y cada capítulo dice qué instalar.
- **Para los capítulos 13 y 14:** el modelo `gemma4:12b` pesa 7,7 GB, y conviene tener más de 16 GB de memoria. Con menos, igual se pueden leer.

Algunos capítulos muestran resultados de modelos Claude, que son pagos. No los necesitás.

## Cómo se hizo

Un asistente de IA, Claude, ayudó a escribir los textos y el código, y una persona los revisó. Las respuestas de los modelos son reales. La mayoría
sale de un solo intento: son ejemplos, no mediciones.

## Licencia

El código está bajo la [licencia MIT](LICENSE).
