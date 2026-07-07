---
id: "slide_67"
title: "Flajolet-Martin Algorithm for Estimating Distinct Elements"
created_at: 2026-07-07T06:33:10.637117Z
discipline: "Data Stream Processing"
source_material: "BDA_DataMining.pptx"
tags:
  - "#Flajolet-Martin Algorithm"
  - "#distinct elements"
  - "#data stream"
parent_concept: "Data Stream Algorithms"
related_concepts:
  - "DGIM"
  - "Bloom Filter"
  - "Count-Min Sketch"
safety_clearance: "PASSED_SANITIZATION_V1"
evaluation_metric: "PASSED (Atomicity: 1.0, Links: 1.0)"
---

# Flajolet-Martin Algorithm for Estimating Distinct Elements

## Core Insight
The Flajolet-Martin algorithm is used to estimate the number of distinct elements in a data stream. It uses hash functions and bit vectors to track the presence of elements. For example, if the stream is S = {2, 1, 6, 1, 5, 9, 2, 3, 5} and the hash function h(x) = 4x + 1 mod 16, the algorithm would process each element, update the bit vector, and finally estimate the number of distinct elements based on the longest run of zeros in the bit vector.
