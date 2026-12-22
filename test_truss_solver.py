"""Unit tests for truss_solver.py.

Run with:  pytest
The expected values come from the hand calculation in hand_calculation.pdf
(method of joints on the triangular truss, see README).
"""
import math
import pytest

from truss_solver import build_truss_from_dict

E = 200e9   # Pa
A = 1e-3    # m^2
F = 10e3    # N, downward load at N3


def triangle_data(load_node="N3", fy=-F):
    """Triangular truss used in the hand calculation: span 4 m, height 3 m."""
    return {
        "nodes": {
            "N1": {"x": 0.0, "y": 0.0, "fix_x": True, "fix_y": True},
            "N2": {"x": 4.0, "y": 0.0, "fix_y": True},
            "N3": {"x": 2.0, "y": 3.0},
        },
        "members": [
            {"name": "M1", "start": "N1", "end": "N2", "E": E, "A": A},
            {"name": "M2", "start": "N2", "end": "N3", "E": E, "A": A},
            {"name": "M3", "start": "N3", "end": "N1", "E": E, "A": A},
        ],
        "loads": {load_node: {"fy": fy}},
    }


@pytest.fixture
def solved_triangle():
    truss = build_truss_from_dict(triangle_data())
    return truss, truss.solve()


# --- Comparison with the hand calculation ---------------------------------

def test_reactions_match_hand_calculation(solved_triangle):
    _, result = solved_triangle
    r = result["reactions"]
    assert r[("N1", "x")] == pytest.approx(0.0, abs=1e-6)
    assert r[("N1", "y")] == pytest.approx(F / 2)
    assert r[("N2", "y")] == pytest.approx(F / 2)


def test_diagonals_in_compression(solved_triangle):
    _, result = solved_triangle
    expected = -5 * math.sqrt(13) / 3 * 1e3      # -6009.3 N
    assert result["forces"]["M2"] == pytest.approx(expected)
    assert result["forces"]["M3"] == pytest.approx(expected)


def test_bottom_chord_in_tension(solved_triangle):
    _, result = solved_triangle
    assert result["forces"]["M1"] == pytest.approx(10 / 3 * 1e3)   # +3333.3 N


def test_roller_displacement_equals_chord_elongation(solved_triangle):
    truss, result = solved_triangle
    ix, _ = truss.dof_indices("N2")
    expected = (10 / 3 * 1e3) * 4.0 / (E * A)        # N*L/(E*A)
    assert result["u"][ix] == pytest.approx(expected)


# --- General checks --------------------------------------------------------

def test_global_equilibrium(solved_triangle):
    truss, result = solved_triangle
    truss.check_equilibrium(result)   # raises AssertionError if it fails


def test_member_direction_does_not_change_forces():
    data = triangle_data()
    data["members"][2]["start"], data["members"][2]["end"] = "N1", "N3"  # flip M3
    result = build_truss_from_dict(data).solve()
    assert result["forces"]["M3"] == pytest.approx(-5 * math.sqrt(13) / 3 * 1e3)


def test_load_on_support_gives_zero_member_forces():
    result = build_truss_from_dict(triangle_data(load_node="N1")).solve()
    for force in result["forces"].values():
        assert force == pytest.approx(0.0, abs=1e-6)


def test_unstable_truss_raises_error():
    data = triangle_data()
    data["nodes"]["N1"]["fix_x"] = False          #no horizontal restraint left
    with pytest.raises(ValueError):
        build_truss_from_dict(data).solve()


def test_member_to_undefined_node_raises_error():
    data = triangle_data()
    data["members"][0]["end"] = "N9"
    with pytest.raises(ValueError):
        build_truss_from_dict(data)


def test_duplicate_node_raises_error():
    truss = build_truss_from_dict(triangle_data())
    with pytest.raises(ValueError):
        truss.add_node("N1", 10.0, 10.0)