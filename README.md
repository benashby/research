# research

Results and test data behind the articles at [benashby.com](https://benashby.com). Each article has one study folder here, with the measurements behind its numbers and the analysis that turns them into the figures you read.

The work is about running AI models for real-time audio and media: what they need, how fast they run on named hardware, and where they break.

## Studies

| Study | Article | Hardware |
|---|---|---|
| [Kokoro-82M on ONNX Runtime's CUDA provider](studies/kokoro-onnxruntime-cuda-graph-split/) | [124 ms to 19.9 ms per streamed chunk](https://www.benashby.com/kokoro-onnxruntime-cuda-graph-split/) | RTX 3090 |

Each study folder has its own README: what was measured, how to check the numbers, what is not released, and any corrections. Some studies include code. Where a model or a tool is not public, the README says so.

## How to use this repository

Read it, run it, fork it. It has one author and accepts no pull requests. To report an error in a result, see [SECURITY.md](SECURITY.md) for private reports and [ERRATA.md](ERRATA.md) for corrections already made.

## Licences

Prose (the Markdown files) is [CC BY 4.0](LICENSE-CC-BY-4.0). Code and everything else is [MIT](LICENSE). Third-party data keeps its own licence, named in the study that uses it.
