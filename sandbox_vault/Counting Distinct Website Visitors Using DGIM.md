---
id: "slide_64"
title: "Counting Distinct Website Visitors Using DGIM"
created_at: 2026-07-07T06:33:10.636542Z
discipline: "Data Stream Processing"
source_material: "BDA_DataMining.pptx"
tags:
  - "#DGIM"
  - "#distinct visitors"
  - "#data stream"
parent_concept: "Data Stream Algorithms"
related_concepts:
  - "Bloom Filter"
  - "Flajolet-Martin Algorithm"
  - "Count-Min Sketch"
safety_clearance: "PASSED_SANITIZATION_V1"
evaluation_metric: "PASSED (Atomicity: 1.0, Links: 1.0)"
---

# Counting Distinct Website Visitors Using DGIM

## Core Insight
The DGIM algorithm can be used to count the number of distinct website visitors in real-time. Each visitor's ID is hashed, and if it appears for the first time, it gets assigned to a bucket. The algorithm continues to update the distinct count as more visitors arrive, adding new IDs to the buckets when necessary but ignoring repeated IDs. This allows for efficient estimation of the number of unique visitors without storing every single ID.
