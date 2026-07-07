---
id: "slide_62"
title: "Step 3: Example Query Using DGIM"
created_at: 2026-07-07T06:33:10.636523Z
discipline: "Data Stream Processing"
source_material: "BDA_DataMining.pptx"
tags:
  - "#DGIM"
  - "#query processing"
  - "#data stream"
parent_concept: "Data Stream Algorithms"
related_concepts:
  - "Bloom Filter"
  - "Flajolet-Martin Algorithm"
  - "Count-Min Sketch"
safety_clearance: "PASSED_SANITIZATION_V1"
evaluation_metric: "PASSED (Atomicity: 1.0, Links: 1.0)"
---

# Step 3: Example Query Using DGIM

## Core Insight
To answer a query about the number of times product X was sold in the last k transactions using DGIM, the algorithm checks only the buckets that overlap with the last k window. For example, if k = 5 and the last 5 transactions are: 0 1 1 0 1, the algorithm would consider the buckets fully inside this window and take half of the size of the oldest overlapping bucket. In this case, it would count 2 (from a bucket of size 2) + 1 (from a bucket of size 1), resulting in an approximate count of 3.
