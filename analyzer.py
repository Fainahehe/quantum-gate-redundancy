from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import sympy as sp

x, theta = sp.symbols("x theta", real=True)
I = sp.I

# Longest circuit the app will analyze (symbolic simplification gets very slow beyond this).
MAX_GATES = 6

KET0 = sp.Matrix([1, 0])
Z = sp.Matrix([[1, 0], [0, -1]])


def RX(angle: sp.Expr) -> sp.Matrix:
    return sp.Matrix([
        [sp.cos(angle / 2), -I * sp.sin(angle / 2)],
        [-I * sp.sin(angle / 2), sp.cos(angle / 2)],
    ])


def RY(angle: sp.Expr) -> sp.Matrix:
    return sp.Matrix([
        [sp.cos(angle / 2), -sp.sin(angle / 2)],
        [sp.sin(angle / 2),  sp.cos(angle / 2)],
    ])


def RZ(angle: sp.Expr) -> sp.Matrix:
    return sp.Matrix([
        [sp.exp(-I * angle / 2), 0],
        [0, sp.exp(I * angle / 2)],
    ])


GATE_FACTORIES = {"RX": RX, "RY": RY, "RZ": RZ}


@dataclass(frozen=True)
class Gate:
    axis: str
    angle: sp.Expr
    label: str


@dataclass
class AnalysisResult:
    expectation: sp.Expr
    frequencies: list[int]
    original_gate_count: int
    simplified_gate_count: int
    simplified_gates: list[Gate]
    notes: list[str]


def parse_gate(token: str) -> Gate:
    token = token.strip().upper().replace("Θ", "THETA").replace(" ", "")

    allowed = {
        "RX(X)": ("RX", x, "RX(x)"),
        "RY(X)": ("RY", x, "RY(x)"),
        "RZ(X)": ("RZ", x, "RZ(x)"),
        "RX(THETA)": ("RX", theta, "RX(theta)"),
        "RY(THETA)": ("RY", theta, "RY(theta)"),
        "RZ(THETA)": ("RZ", theta, "RZ(theta)"),
    }

    if token not in allowed:
        raise ValueError(
            f"Unsupported gate '{token}'. Use RX(x), RY(x), RZ(x), "
            "RX(theta), RY(theta), or RZ(theta)."
        )

    axis, angle, label = allowed[token]
    return Gate(axis=axis, angle=angle, label=label)


def parse_circuit(text: str) -> list[Gate]:
    cleaned = text.replace("→", "->")
    pieces = [part.strip() for part in cleaned.split("->") if part.strip()]
    if not pieces:
        raise ValueError("Enter at least one gate.")
    if len(pieces) > MAX_GATES:
        raise ValueError(
            f"Please use at most {MAX_GATES} gates; longer circuits make the "
            "symbolic analysis very slow."
        )
    return [parse_gate(piece) for piece in pieces]


def simplify_same_axis(gates: Iterable[Gate]) -> tuple[list[Gate], list[str]]:
    simplified: list[Gate] = []
    notes: list[str] = []

    for gate in gates:
        if simplified and simplified[-1].axis == gate.axis:
            previous = simplified.pop()
            combined_angle = sp.simplify(previous.angle + gate.angle)
            combined = Gate(
                axis=gate.axis,
                angle=combined_angle,
                label=f"{gate.axis}({sp.sstr(combined_angle)})",
            )
            simplified.append(combined)
            notes.append(
                f"Combined adjacent {gate.axis} rotations: "
                f"{previous.label} + {gate.label} -> {combined.label}"
            )
        else:
            simplified.append(gate)

    return simplified, notes


def circuit_unitary(gates: Iterable[Gate]) -> sp.Matrix:
    U = sp.eye(2)
    for gate in gates:
        U = GATE_FACTORIES[gate.axis](gate.angle) * U
    return sp.simplify(U)


def expectation_z(gates: Iterable[Gate]) -> sp.Expr:
    U = circuit_unitary(gates)
    psi = sp.simplify(U * KET0)
    value = (sp.conjugate(psi.T) * Z * psi)[0]
    return sp.trigsimp(sp.simplify(sp.expand_complex(value)))


def fourier_coefficients(expression: sp.Expr, max_frequency: int = 6) -> dict[int, sp.Expr]:
    coeffs: dict[int, sp.Expr] = {}
    for k in range(-max_frequency, max_frequency + 1):
        coeff = sp.integrate(
            expression * sp.exp(-I * k * x),
            (x, 0, 2 * sp.pi),
        ) / (2 * sp.pi)
        coeff = sp.trigsimp(sp.simplify(coeff))
        if coeff != 0:
            coeffs[k] = coeff
    return coeffs


def analyze(text: str) -> AnalysisResult:
    gates = parse_circuit(text)
    simplified, notes = simplify_same_axis(gates)

    expectation = expectation_z(gates)
    # Each gate that encodes x can add at most one unit of frequency, so the
    # spectrum never goes beyond the number of x-gates. This is much cheaper
    # than always checking frequencies -6..6.
    n_x_gates = sum(1 for g in gates if g.angle == x)
    coeffs = fourier_coefficients(expectation, max_frequency=n_x_gates)
    frequencies = sorted(coeffs.keys())

    if len(simplified) < len(gates):
        notes.append(
            f"Saved {len(gates) - len(simplified)} gate(s) through algebraic simplification."
        )

    if not notes:
        notes.append("No adjacent same-axis redundancy detected.")

    return AnalysisResult(
        expectation=expectation,
        frequencies=frequencies,
        original_gate_count=len(gates),
        simplified_gate_count=len(simplified),
        simplified_gates=simplified,
        notes=notes,
    )


def circuit_to_text(gates: Iterable[Gate]) -> str:
    return " -> ".join(g.label for g in gates)
