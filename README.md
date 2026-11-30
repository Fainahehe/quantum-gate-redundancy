# Quantum Circuit Analyzer

## What it does

The app lets a user build a short circuit (up to 6 gates, joined with `->`) from:

- `RX(x)`, `RY(x)`, `RZ(x)` — data encoding
- `RX(theta)`, `RY(theta)`, `RZ(theta)` — trainable rotations

It then:

1. builds the symbolic unitary,
2. computes the exact `<Z>` expectation value,
3. extracts the accessible Fourier frequencies in `x`,
4. detects simple same-axis gate redundancy,
5. compares original and simplified gate counts,
6. plots the output function.

## Why this is interesting

Quantum machine-learning circuits often grow by adding more layers and more gates. But more gates do not always mean more useful expressive power.

This project asks:

> Which gates add genuinely new mathematical behaviour, and which are redundant?

## Scope

This MVP intentionally focuses on one qubit and one encoded variable so that the mathematics can be derived and explained exactly.

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```
