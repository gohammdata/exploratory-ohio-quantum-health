# ADR 0001: Use a hybrid quantum fidelity kernel

- Status: accepted for prototype
- Date: 2026-12-22

## Context

Wastewater surveillance produces noisy, irregular time series across many sites. Current QPUs cannot load or process the raw statewide stream efficiently. IBM Quantum hardware can evaluate compact circuit overlaps, which can serve as entries in a similarity kernel.

## Decision

Classical code will validate, aggregate, and encode each recent site history into six features. A Qiskit feature map will encode those features into a quantum state. Squared state overlap provides the kernel value used by a small, auditable classifier.

## Consequences

- The project has a genuine quantum execution step with simulator/hardware parity.
- Data loading and time-series reasoning remain classical.
- Hardware experiment size must be capped because kernel evaluation is quadratic in sample count.
- Quantum performance must be compared with strong classical baselines; no advantage is assumed.

