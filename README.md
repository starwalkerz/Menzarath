# menzarath

**Version:** 0.1.0  
**Status:** Research and verification kernel  
**License:** MIT  
**Python:** 3.10+

A minimal, modality-neutral kernel for measuring structural organisation and
selecting economical expressions under explicit preservation constraints.

`menzarath` is designed to be called by external language models, multimodal
systems, robotics software, and other applications. It does not implement
perception or model inference.

## Purpose

The project explores two complementary operations:

1. **Structural analysis:** measure the organisation of an observed construct.
2. **Constrained construction:** select a smaller candidate expression when
   an external evaluator indicates that the candidate preserves the required
   properties.

The same structural primitives can represent observations originating from
written language, spoken language, images, or movement.

The core does not need to know whether a node represents a word, phrase,
speech event, visual region, movement segment, or another kind of constituent.
That interpretation belongs to the calling system.

## Design principles

- Python standard library only at runtime.
- No network access or hidden state.
- No mandatory dependency on machine-learning frameworks.
- No perception, transcription, image recognition, or motion inference.
- Explicit structural representation and measurement units.
- Separate observation from proposed expression.
- Explicit preservation scores supplied by the caller.
- Deterministic JSON output.
- Small composable operations suitable for Unix-style pipelines.

The project is an independent implementation. Voxaboxen is an architectural
inspiration for thinking about segmented and overlapping observations; it is
not a dependency, and `menzarath` does not reproduce its implementation.

## Mathematical scope

### Menzerath–Altmann relationship

The Menzerath–Altmann law describes a statistical relationship between the
size of a construct and the mean size of its constituents.

The basic power-law form is:

```text
y = a * x ** b