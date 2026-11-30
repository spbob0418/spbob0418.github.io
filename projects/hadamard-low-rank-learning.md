# Memory-Efficient Vision Training via Low-Rank Approximation

**Project Links**

- [Research poster (PDF)](../assets/projects/evmt-hla/poster.pdf)

**Keywords**  
#MemoryEfficientTraining #SelfSupervisedLearning #HadamardTransform #LowRankApproximation

---

## 01 — Overview


- **EVMT-HLA reduces training memory across SimCLR, BYOL, and DeiT.**
- Self-supervised models retain their full-precision accuracy with less memory and *even increase the performance*.

---

## 02 — Problem

- Large batches and multiple augmented views of training images make self-supervised training **memory-intensive**.
- With ResNet-50 on CIFAR-10 at a batch size of 4,096, **SimCLR uses 19 GB** and **BYOL uses 85 GB**.

---

## 03 — Solution

- **Key observation**
  Hadamard low-rank approximation can extract low-frequency components at low computational cost.
- **Method (EVMT-HLA)**
  During the backward pass, we use a low-rank approximation of saved activations to reduce memory and applies the Hadamard transform to gradients and weights for frequency-domain multiplication.

![Poster figure comparing full-precision and EVMT-HLA backward passes.](../assets/projects/evmt-hla/backward-pass.png)

---

## 04 — Result

### Performance

![EBMT HLA performance](../assets/projects/evmt-hla/EBMT_HLA_performance.png)

- EVMT-HLA preserves pretraining loss and accuracy in DeiT, and even demonstrates improving performace compared to full-precision in self supervised learning method.

<details class="project-explanation" markdown="1">
<summary>Why? Possible explanation...</summary>

- During backpropagation, ESL-HLA computes weight gradients using only the low-frequency components of activations and output gradients.
- The authors suggest that this may reduce overfitting by helping the model focus on broad patterns in the data.
- On CIFAR-10, ESL-HLA increased **SimCLR classification accuracy from 65.56% to 66.05% (+0.49 percentage points)** and reduced **BYOL training loss from 0.7788 to 0.5357** compared with full-precision training.

<div class="project-references" markdown="1">

**Source**

- [Paper · p. 2 · §§3–4 · Table 1](https://chatgpt.com/library?file_id=libfile_feb76d21b2dc8191b3a4151c1a3e1c32&account_id=personal)

</div>

</details>

### Memory reduction

![EVMT HLA memoryReduction](../assets/projects/evmt-hla/EVMT_HLA_memoryReduction.png)

- EVMT-HLA reduces up to 50% of memory reduction compared to FP training.

### Loss Convergence

![EVMT HLA training loss](../assets/projects/evmt-hla/EVMT_HLA_training_loss.png)

- EVMT-HLA demonstrates faster loss convergence compared to FP training.
