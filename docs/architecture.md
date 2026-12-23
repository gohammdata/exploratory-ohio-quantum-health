# Architecture

## Objective

Estimate near-term outbreak risk for each monitored `(site, pathogen)` pair while keeping raw environmental data processing separate from quantum execution.

```text
Ohio/CDC data → validation → rolling feature vectors → quantum fidelity kernel
                                                        ↓
public-health review ← calibrated risk record ← kernel classifier
```

## Boundaries

- **Domain** owns observations, feature vectors, and risk records. It imports no vendor SDK.
- **Application** owns feature engineering and forecasting use cases.
- **Quantum** owns the Qiskit circuit and a backend-neutral kernel protocol.
- **ML** owns the small kernel classifier. It depends only on the protocol.
- **Infrastructure** owns CSV ingestion and IBM Quantum Runtime integration.
- **CLI** is a replaceable delivery mechanism, not the application core.

This dependency direction allows unit tests to use a deterministic fake kernel and allows the same forecast use case to run on a statevector simulator or IBM hardware.

## Six quantum features

1. latest log pathogen concentration;
2. short-term log-concentration slope;
3. longer-term log-concentration slope;
4. fraction of recent positive detections;
5. normalized flow variability;
6. log sewershed population.

Features are smoothly bounded to `[-π, π]` before angle encoding. The first real-data iteration should add rainfall, laboratory-method identifiers, censoring/limit-of-detection handling, and epidemiological labels.

## Hardware cost control

A symmetric kernel matrix for `N` training samples needs `N(N+1)/2` unique overlaps. The default hardware cap is 24 samples, or 300 overlap circuits before repeats and mitigation. Statewide production inference would cache landmark embeddings or use a small representative reference set rather than recomputing a full historical matrix.

## Safety and evaluation

- Split train/test sets chronologically, never randomly across future observations.
- Group by site during validation to measure geographic generalization.
- Compare against logistic regression, gradient boosting, and classical RBF kernels.
- Report recall, precision, calibration error, lead time, and false-alert burden.
- Require epidemiologist review before defining outbreak labels or alert thresholds.
- Preserve provenance for data revisions, laboratory method changes, and model versions.

