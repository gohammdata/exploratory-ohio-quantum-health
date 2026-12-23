# Exploratory Ohio Quantum Health

A test out of a hybrid quantum-classical research system for forecasting infectious-disease outbreaks from Ohio wastewater surveillance data. It uses classical time-series feature engineering and a Qiskit fidelity kernel, with adapters for exact local simulation and IBM Quantum hardware.

> This project is a decision-support research prototype. It must not be used as the sole basis for a public-health intervention or individual medical decision.

## Why this design

Ohio samples untreated wastewater at participating treatment facilities and uses pathogen markers as an early indicator of changing disease activity. Raw statewide data are too large and noisy to place directly on current quantum hardware. This project therefore:

1. validates and groups observations by site and pathogen;
2. turns recent time windows into six interpretable features;
3. maps those features onto six qubits;
4. measures quantum-state fidelity as a similarity kernel;
5. estimates the probability that disease activity will materially increase in the forecast horizon.

The first milestone predicts a binary event: **will the pathogen concentration increase by at least 50% within 14 days?** The threshold and horizon are configuration, not hard-coded public-health policy.

## Project layout

```text
src/ohio_quantum_health/
├── application/       # feature engineering and use-case orchestration
├── domain/            # stable business concepts and validation
├── infrastructure/    # CSV and IBM Runtime adapters
├── ml/                # kernel classifier
├── quantum/           # Qiskit feature map and local quantum kernel
└── cli.py              # command-line entry point
tests/                  # fast unit tests
docs/                   # architecture and engineering decisions
configs/                # runtime configuration
```

## Environment

This project requires Python 3.11 or newer and pins the current Qiskit 2.6 release line.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

Run the synthetic end-to-end demo on Qiskit's local statevector simulator:

```bash
ohio-quantum-health demo
```

Run the dependency-light unit suite:

```bash
make test
```

## IBM Quantum access

Install the optional runtime adapter:

```bash
python -m pip install -e '.[ibm]'
```

Set `QISKIT_IBM_TOKEN` in your shell or use IBM's supported account storage. Never commit credentials. Hardware runs are deliberately explicit because a full kernel matrix needs `N(N+1)/2` circuit evaluations.

The initial CLI uses local exact simulation. The `IBMRuntimeQuantumKernel` adapter in `infrastructure/ibm_runtime_kernel.py` implements the same interface and is ready to be wired to a budgeted experiment command after we choose the first real dataset and hardware budget.

## Expected CSV schema

| Column | Type | Meaning |
|---|---|---|
| `site_id` | text | Stable wastewater site identifier |
| `county` | text | Ohio county |
| `pathogen` | text | Marker such as `sars_cov_2` or `influenza_a` |
| `sampled_at` | ISO-8601 | Sample collection timestamp |
| `concentration_gc_l` | number | Gene copies per liter |
| `flow_mgd` | number | Facility flow in million gallons/day |
| `population_served` | integer | Estimated sewershed population |
| `detected` | boolean | Laboratory detection flag |

Raw or restricted data belongs under ignored `data/raw/`; fixtures and synthetic data may be committed under `data/fixtures/`.

