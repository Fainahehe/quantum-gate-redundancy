import sympy as sp

from analyzer import analyze, x, theta


def test_single_ry():
    result = analyze("RY(x)")
    assert sp.simplify(result.expectation - sp.cos(x)) == 0
    assert result.frequencies == [-1, 1]


def test_same_axis_merge():
    result = analyze("RY(x) -> RY(theta)")
    assert result.simplified_gate_count == 1
    assert sp.simplify(result.expectation - sp.cos(x + theta)) == 0


def test_reuploading_rz():
    result = analyze("RY(x) -> RZ(theta) -> RY(x)")
    assert {-2, 0, 2}.issubset(set(result.frequencies))
