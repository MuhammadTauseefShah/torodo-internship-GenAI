# Torodo Generative AI Internship

Welcome to the official repository for my Torodo Generative AI Internship. This project documents my journey into Generative AI, starting from foundational text generation models to more complex architectures.

## Internship Overview

This internship focuses on:
*   **Statistical Language Modeling**: Understanding how n-gram models learn probability distributions from text.
*   **Decoding Strategies**: Exploring how greedy, sampling, top-$k$, and top-$p$ strategies affect output fluency and diversity.
*   **Evaluation Metrics**: Learning to measure model quality using perplexity, distinct-$n$ metrics, and fact-checking against real-world data.
*   **Practical Implementation**: Writing maintainable, testable code for generative tasks.

## Tasks Roadmap

| Task | Topic | Status |
| :--- | :--- | :--- |
| **Task 1** | Project Environment & Setup | Complete |
| **Task 2** | N-Gram Text Generator, Evaluation, and Fact-Checking | Complete |
| **Task 3** | *Future Task* | Pending |
| **Task 4** | *Future Task* | Pending |
| **Task 5** | *Future Task* | Pending |

---

## Detailed Task Documentation

### Task 2: N-Gram Text Generator
This task involved fixing and completing a custom n-gram text generation package (`tinygen`). It highlights the inherent limitations of statistical models—specifically, why they generate fluent but factually incorrect announcements.

#### Generation Pipeline
```mermaid
graph TD
    A[Raw Corpus] --> B(Normalisation & Cleaning)
    B --> C{Tokenisation}
    C --> D[Training Data]
    D --> E[NGram Model]
    E --> F[Next Token Distribution]
    F --> G{Decoding Strategies}
    G -->|Greedy| H[Determinant Output]
    G -->|Sampling| I[Stochastic Output]
    I --> J[Top-K/Top-P Filtering]
    J --> K[Generated Announcement]
    K --> L[Fact Checker]
    L --> M[Metric Evaluation]
```

---

## How to Contribute
This repository is primarily for internship submission and progress tracking. If you are a mentor reviewing this work, please check the `FINDINGS.md` file within each task directory for detailed analysis and bug logs.
