---
week: 19
semester: 2
topic: Neural Networks and Deep Learning: CNN and RNN
coverage: partial
sources: ["Past paper: AI_25-26.pdf (final exam, 20 May 2026, 3 hours, 100 marks), Q4(e)-(f)"]
readings: []
last_reviewed: 2026-12-12
---

# Week 19: AI context

## Status

No lecture material has been received yet. The 2026 final exam's Q4(e)-(f) (5 marks) shows the examined depth: CNN layer roles and choosing between a CNN and an RNN.

## Syllabus requirements vs coverage

- [missing] Apply common architectures (CNNs, RNNs) to real-world tasks such as image recognition or text processing.
- [missing] Implement neural networks with Python frameworks (Keras).

## Source material received

### Past paper: final exam 20 May 2026, Q4(e)-(f)

(e) [1 + 1 marks]
- (i) The component that detects local patterns such as edges and textures is the
  **convolutional layer** (its filters/kernels).
- (ii) The component that reduces the feature-map size is the **pooling layer** (for
  example max pooling).

(f) [3 × 1 marks]
- (i) Sentiment analysis of reviews: **RNN**, because text is a sequence.
- (ii) Traffic-sign recognition: **CNN**, because the input is an image.
- (iii) Electricity demand over time: **RNN**, because it is a time series.

## Verified facts

None yet. Add a section to `tools/verify_sources.py` for every number you write in the notes.

## Errors and inconsistencies in the source

Not applicable yet.

## Gaps to fill

1. CNN: convolution (a worked small kernel on a small image), stride, padding, output-size formula, pooling, feature maps, typical architectures.
2. RNN: recurrence, unrolling, vanishing gradients, LSTM/GRU intuition, sequence tasks.
3. Keras examples: CNN on MNIST or CIFAR, RNN/LSTM on text.
4. Brief mention of transformers and attention as the modern successor (context only).

## Guidance for note generation

Verify the convolution output-size formula and any hand convolution with code.
When the user sends material for this week, update the front matter (`sources`, `coverage`) and every section of this file before writing notes.
