# Quantum Circuit Analyzer

A small research-to-product project for analyzing one-qubit data-reuploading circuits.

## What it does

The app lets a user build a short circuit from:

- `RY(x)` — data encoding
- `RX(theta)` — trainable rotation
- `RY(theta)` — trainable rotation
- `RZ(theta)` — trainable rotation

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
