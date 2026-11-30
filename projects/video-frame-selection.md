# Query-Guided Frame Selection in the Vision Encoder

**Keywords**  
#EfficientVideoLLM #FrameSelection

---

## 01 — Overview

- **Background.** When frame selection happens inside the LLM, every sampled frame has already passed through the entire vision encoder and the first few LLM layers.
    
- **Research question.** Can the vision encoder select frames relevant to the question before they reach the LLM?
    
- **Finding.** Yes. The challenge is matching frames to long, complex questions using only visual features and frozen text embeddings.
    

---

## 02 — Problem

**Base architecture** · Vision encoder with a frozen text embedding layer

![Full VLM architecture and the proposed similarity comparison between intermediate video features and query embeddings.](../assets/projects/frame-selection/architecthre_final.png)

- The selector compares intermediate frame features with the embedding of the full question.
    
- A vision encoder pretrained on simple image–text pairs may struggle with a question that combines visual details, an action, and a subtitle cue. In a single embedding, those details can dilute the signal from the words that identify the scene.
    

---

## 03 — Solution

- **Refine the question.** Use Qwen3-3.5-9B as a query-refinement oracle to extract one to five focus phrases directly from the question.
    
- **Rank the frames.** For each frame, compare its layer-8 visual features with each phrase embedding, average the similarity scores, and keep the top 30% of frames.
    
- **Test alignment.** Compare the fully frozen setup with linear layers and projectors trained on COCO image–text pairs using a contrastive loss.
    

> **Question**  
> In the orange-red sunset, what is the girl, who is sitting back to the camera on a kayak with short sleeves and hair tied, doing when the subtitle “exciting activities like kayaking and” appears?
> 
> **Extracted phrases**  
> “orange-red sunset” · “girl” · “sitting back to the camera” · “kayak” · “short sleeves”

---

## 04 — Result

**Model** · Qwen3-VL-9B  
**Benchmark** · KFS-Bench, with ground-truth clip annotations for Video-MME and LongVideoBench

![KFS-Bench accuracy: dense sampling 57.58%, full-question similarity 59.08%, and mean keyword similarity 59.95% at 70% pruning.](../assets/projects/frame-selection/Result.png)

- At the same 70% pruning rate, ranking frames by mean keyword similarity raises video QA accuracy from **59.08% to 59.95% (+0.87 percentage points)** compared with full-question similarity.
    
- The fully frozen setup also scores slightly higher than the best COCO-trained variant, a frozen projector with a trainable linear layer (**59.95% vs. 59.79%**).
    

---

## 05 — Next

- Design a lightweight query-refinement module to extract the visual cues needed for frame selection.
    
- **Base architecture** · TBD
