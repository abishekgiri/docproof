# From a formula image to a tentative transcription

Optical character recognition (OCR) predicts characters or tokens from pixels. Ordinary text often follows a line. Mathematics puts meaning above, below and inside other marks. Imagine cutting away the bottom of a sum. The visible terms can survive while the starting index becomes unknowable. Open the pilot review sheet at quadrature-7.

## Follow one image through the worker

1. A PNG contains compressed pixel data. A hash identifies those bytes. An identical picture encoded differently may have a different hash. We retain both the original identity and the digest of the resized RGB pixels.
2. Pix2Text expects three channels. Composite transparency on white, then resize to 384 × 384 using bicubic interpolation. This changes proportions. A wider equation may become tall and narrow. Small strokes may blur. We keep the original and record the change. For channel value 0 the normalized value is −1, for 255 it is +1. A batch of one has shape [1,3,384,384].
3. The pretrained DeiT vision encoder processes 16 × 16 patches. There are 24 × 24 = 576 patches. The observed hidden state has 578 positions including two extra tokens, each with 384 features. These are learned measurements, not a list of symbols. Transformer attention lets each position weight information from other positions. It can connect a thin fraction rule to nearby digits.
4. A decoder maps that visual evidence into a sequence. Its self-attention uses earlier tokens. Cross-attention consults the encoder. At each step the graph returns scores for 1,868 vocabulary entries. Take the largest score at the last position. Append that token ID and run the decoder again with the full prefix. This is greedy autoregressive generation. A poor early choice can distort every later choice. We stop at ID 2 or a cap of 128 new tokens.
5. A tokenizer supplies a dictionary and decoding rules. Tokens can represent fragments, punctuation or whitespace. The smoke input m=12 produced IDs [1,81,270,268,269,2]. Removing control tokens with the supplied decoder gave m = 1 2. We preserve both. A token's winning score is no calibrated estimate of overall correctness.

The numerical parameters learned during training are weights. ONNX describes the computational graphs and tensors. ONNX Runtime performs the arithmetic on this Mac's CPU. CPU inference avoids dependence on a GPU but still needs memory for parameters, intermediate activations and runtime buffers. Threads, precision and libraries can change behavior. Repeating a run on the same machine measures only one kind of reproducibility.

## Reading the experiment

LaTeX describes notation with commands, delimiters and grouping. In the nested fraction case the model wrote an inner fraction with two single-token arguments and no grouping braces. That can be faithful even though an exact comparison rejects it. In the summation case one character changed from j to 1. The normalized edit distance was only .05, yet the index changed. In switching-3 a full row disappeared from the automatic input. Recognition did not recover the row.

Levenshtein distance counts insertions, deletions and substitutions. Keep the least expensive prefix comparison for each pair of positions. Each cell needs the previous row and its left neighbor, so two rows suffice. Time grows as the product of string lengths. Divide by the longer normalized string length for this experiment. This tells us how much the strings changed, without identifying mathematical importance.

A model can also guess what was clipped. The partial exponent in lab-1 yielded the expected output. The missing pixels remain a reason to review. Multiple models trained on related sources may make correlated mistakes. Even two identical outputs would leave the operator error in register-1 unresolved.

## Ownership and study sequence

The model authors supplied the machine learning, weights, tokenization and processor specification. ONNX Runtime supplies execution. DocProof supplies the source links, selected crops, bounded adapter, evidence, evaluation conventions, judgments and failure records. Study image arrays and geometry, transformer attention, tokenization, greedy versus beam decoding, dynamic programming for edit distance and paired experimental design. Reproduce the [pilot](../research/phase2b.md) before interpreting the [raw results](../research/phase2b-results.json).
