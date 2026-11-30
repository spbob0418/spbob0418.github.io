# Register Caching–Based Outlier Mitigation for Vision Encoder Quantization

**Project Links**

- [Paper (arXiv)](https://arxiv.org/abs/2510.04547)
- [GitHub](https://github.com/spbob0418/RegCache)

**Keywords**

#VLM #VisionEncoder #Quantization

---

## 01 — Overview

![RegCache overview](../assets/projects/regcache/Overview.png)

- **RegCache caches reusable register-like prefixes in middle layers to suppress activation outliers and make vision encoder PTQ much easier, especially at low bit-widths.**

#training-free #plug-in #modular

---

## 02 — Problem

- In large-scale vision encoders (e.g. CLIP, SigLIP), quantization performance drops sharply in a few **middle layers**, where high-attention patch tokens emerge with large activation outliers.

> These outliers expand the activation range, increase quantization error, and become the main bottleneck for low-bit PTQ.

![Activation outliers in vision encoders](../assets/projects/regcache/outlier_state.png)

![Quantization sensitivity in middle layers](../assets/projects/regcache/middle_layer.png)

---

## 03 — Solution

### Key Observation

![Similarity of outlier-prone tokens across images](../assets/projects/regcache/similarity.png)

- Outlier-prone tokens become **highly similar across images** around the quantization-sensitive layer, which ***makes them reusable as cached registers***.

### Method Overview

![RegCache method overview](../assets/projects/regcache/method.png)

- Collects candidate sink tokens from reference images, then finds general prefixes.

- Caches them in **middle-to-final layers** as a precomputed KV prefix.

---

## 04 — Result

### Vision Encoder

![Vision encoder image classification results](../assets/projects/regcache/Result_imageClassification.png)

- RegCache consistently improves quantized performance across **CLIP, OpenCLIP, SigLIP, SigLIP2, and DINOv2**, with especially strong gains in **4-bit** settings.

### VLM

![Vision-language model results](../assets/projects/regcache/Result_VLM.png)

- It also transfers to VLMs, improving Qwen3-VL and LLaVA variants when the vision encoder is quantized.

### Latency

![Inference latency and overhead](../assets/projects/regcache/result_latency.png)

- The practical cost is very small: RegCache adds only **marginal inference overhead** (up to **1.54%**) while preserving most of the acceleration benefits of INT8 execution.
