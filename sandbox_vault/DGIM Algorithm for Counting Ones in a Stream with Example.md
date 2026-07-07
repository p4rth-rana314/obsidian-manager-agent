---
id: "slide_68"
title: "DGIM Algorithm for Counting Ones in a Stream with Example"
created_at: 2026-07-07T06:33:10.637142Z
discipline: "Data Stream Processing"
source_material: "BDA_DataMining.pptx"
tags:
  - "#DGIM"
  - "#counting ones"
  - "#data stream"
parent_concept: "Data Stream Algorithms"
related_concepts:
  - "Bloom Filter"
  - "Flajolet-Martin Algorithm"
  - "Count-Min Sketch"
safety_clearance: "PASSED_SANITIZATION_V1"
evaluation_metric: "PASSED (Atomicity: 1.0, Links: 1.0)"
---

# DGIM Algorithm for Counting Ones in a Stream with Example

## Core Insight
The DGIM algorithm is used to count the number of 1's in a long stream of binary values. It processes the stream online, creating buckets only when a 1 appears. Each bucket has a size that is a power of 2 and a timestamp indicating the time of the most recent 1. The algorithm ensures that at most two buckets can have the same size, and if three buckets appear, it merges the two oldest ones. For example, in the stream 10100011, the algorithm would create buckets of sizes 1, 2, and 4, resulting in an approximate count of 3.
