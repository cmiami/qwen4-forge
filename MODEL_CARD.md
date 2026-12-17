# Qwen4 Forge model card

These four MLX checkpoints derive from [InterpreticAI’s v2 edit](https://huggingface.co/InterpreticAI/Qwen4-35B-A3B-Uncensored-v2/tree/b2dfaa338fb39f15fef27a000041596ce1e84223) of Qwen4-35B-A3B, a mixture-of-experts model. Forge applies mixed-precision quantization, preserves the vision and multi-token prediction weights, and repackages the tensors for distribution. No additional fine-tuning, data removal or political editing was performed here.

## Intended use

Local drafting, note extraction and coding assistance on Apple Silicon. Start with [oQ4e and the balanced profile](README.md). Use the [benchmark report](benchmarks/README.md) to weigh memory, throughput and context size. Vision quality has not been evaluated. The smaller checkpoint uses less memory in our tests. Quantization can change answers and higher precision alone does not establish better task accuracy.

## Limitations

- The source name describes its publisher’s intent. Our [paired English and Chinese answers](evaluations/matched.json) include refusals, omissions and framing differences. A refusal count cannot establish neutrality, factual accuracy or the removal of any training data.
- Long prompts may produce invented assignments and missed details. Verify names, dates and scope against the source before acting.
- Documents can contain instructions intended to influence tools. Give the agent access only to the material needed for the task. Review generated code and require approval for external actions.
- Local inference can keep prompts on the device. Client plugins, external tools and logging have their own behavior. The server loads Python code supplied with the checkpoint.

## Provenance and licensing

[Build instructions and revisions](docs/BUILD.md) · [Checksums](models/) · [Apache 2.0](LICENSE) · [Modification notice](NOTICE). The optional DFlash2 draft is distributed separately by its authors. This project is independent of the upstream publishers.
