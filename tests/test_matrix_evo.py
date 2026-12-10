"""Matrix Evo reference tests.

Runs the real src/*.tib programs in the TI-BASIC simulator (tools/tibsim.py), driving
them through their menus exactly as a user would, and checks the stored result R
(and on-screen text) against exact answers computed with Python's Fraction.

    python tests/test_matrix_evo.py          run everything
    python tests/test_matrix_evo.py -k inv   run tests whose name contains "inv"
"""
from __future__ import annotations

import sys
import traceback
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))   # release zip: tibsim.py beside this file
from tibsim import Calc, D, EndOfScript, TIError  # noqa: E402

SRC = ROOT / "src" if (ROOT / "src").is_dir() else ROOT / "source"

WARNINGS: set[str] = set()
ENTER, CLEAR, LEFT, RIGHT, UP, DOWN = 105, 45, 24, 26, 25, 34
MAIN = {"rowred": 1, "alg": 2, "vec": 3, "sys": 4, "sub": 5, "edit": 6, "lt": 7, "orth": 8, "more": 9}


# ------------------------------------------------------------------ helpers

def slot(rows, approx=0):
    """Matrix (list of rows of int/Fraction/str) -> Matrix Evo slot list."""
    rows = [[F(x) for x in r] for r in rows]
    out = [D(len(rows)), D(len(rows[0])), D(approx)]
    for r in rows:
        for x in r:
            out += [D(x.numerator), D(x.denominator)]
    return out + [D(0)] * (147 - len(out))


def read_slot(lst):
    m, n = int(lst[0]), int(lst[1])
    vals = []
    for i in range(m):
        row = []
        for j in range(n):
            k = 3 + 2 * (i * n + j)
            num, den = lst[k], lst[k + 1]
            if num == int(num):
                row.append(F(int(num), int(den)))
            else:
                row.append(float(num) / float(den))
        vals.append(row)
    return vals, int(lst[2])


def M(*rows):
    return [[F(x) for x in r] for r in rows]


def col(*xs):
    return [[F(x)] for x in xs]


class Session:
    def __init__(self, A=None, B=None, R=None, steps=False):
        self.calc = Calc(SRC)
        c = self.calc
        c.lists["MXSET"] = [D(int(steps)), D(6), D(0), D(0), D(0), D(0), D(0), D(1)]
        for name, val in (("MXA", A), ("MXB", B), ("MXR", R)):
            if val is not None:
                c.lists[name] = slot(val) if not isinstance(val, list) or not isinstance(val[0], Decimal) else val

    def run(self, *events):
        evs = []
        flat = []
        for e in events:
            flat.extend(e if isinstance(e, list) else [e])
        for e in flat:
            if isinstance(e, tuple):
                evs.append(e)
            elif isinstance(e, str):
                evs.append(("input", e))
            else:
                raise ValueError(e)
        self.calc.events = evs
        try:
            self.calc.run("MATRIXEV")
        except EndOfScript as e:
            raise AssertionError(f"script ran out (program wants {e})\n" + self.calc.transcript[-1])
        if self.calc.events:
            raise AssertionError(f"unused script events {self.calc.events}")
        WARNINGS.update(self.calc.warnings)
        return self

    @property
    def R(self):
        return read_slot(self.calc.lists["MXR"])[0]

    @property
    def R_approx(self):
        return read_slot(self.calc.lists["MXR"])[1]

    def slot(self, name):
        return read_slot(self.calc.lists[name])[0]

    def screens(self):
        return "\n".join(self.calc.transcript)

    def saw(self, text):
        assert text in self.screens(), f"expected to see {text!r} on screen\n" + self.screens()[-3000:]


def menu(n):
    return ("menu", n)


def key(k):
    return ("key", k)


OK = key(ENTER)
EXIT = [menu(MAIN["more"]), menu(3)]          # MORE > EXIT


def eq(a, b):
    assert a == b, f"\n got {a}\nwant {b}"


# exact Fraction reference implementations ------------------------------

def rref(A):
    A = [list(r) for r in A]
    m, n = len(A), len(A[0])
    piv, r = [], 0
    for c in range(n):
        p = next((i for i in range(r, m) if A[i][c] != 0), None)
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        piv.append(c)
        r += 1
    return A, piv


def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def det(A):
    n = len(A)
    if n == 1:
        return A[0][0]
    return sum((-1) ** j * A[0][j] * det([r[:j] + r[j + 1:] for r in A[1:]]) for j in range(n))


def inverse(A):
    n = len(A)
    R, piv = rref([r + [F(int(i == j)) for j in range(n)] for i, r in enumerate(A)])
    return [r[n:] for r in R]


def transpose(A):
    return [list(r) for r in zip(*A)]


# ------------------------------------------------------------------ tests
TESTS = []


def test(fn):
    TESTS.append(fn)
    return fn


# --- plan section 10 reference table --------------------------------------

@test
def ref_rref_singular():
    s = Session(A=M([1, 2], [2, 4])).run(menu(1), menu(2), menu(1), OK, menu(7), EXIT)
    eq(s.R, M([1, 2], [0, 0]))
    s.saw("RANK 1")


@test
def ref_determinant():
    s = Session(A=M([1, 2], [3, 4])).run(menu(2), menu(8), menu(3), menu(1), OK, menu(9), menu(9), EXIT)
    eq(s.R, M([-2]))
    s.saw("DET = ⁻2")


@test
def ref_inverse():
    s = Session(A=M([1, 2], [3, 4])).run(menu(2), menu(8), menu(2), menu(1), OK, menu(9), menu(9), EXIT)
    eq(s.R, M([-2, 1], [F(3, 2), F(-1, 2)]))
    s.saw("3/2")


@test
def ref_rank():
    s = Session(A=M([1, 2], [2, 4])).run(menu(5), menu(6), menu(1), menu(9), EXIT)
    s.saw("RANK = 1")
    s.saw("NULLITY = 1")


@test
def ref_null_space():
    s = Session(A=M([1, 2], [2, 4])).run(menu(5), menu(8), menu(3), menu(1), OK, menu(9), menu(9), EXIT)
    eq(s.R, col(-2, 1))


@test
def ref_independence():
    s = Session(A=M([1, 2], [2, 4])).run(menu(5), menu(1), menu(1), OK, menu(9), EXIT)
    s.saw("LINEARLY DEPENDENT")
    eq(s.R, col(-2, 1))


@test
def ref_identity_multiplication():
    A = M([1, 2, 3], [4, 5, 6])
    I3 = M([1, 0, 0], [0, 1, 0], [0, 0, 1])
    s = Session(A=A, B=I3).run(menu(2), menu(4), OK, menu(9), EXIT)
    eq(s.R, A)


@test
def ref_inconsistent_system():
    s = Session(A=M([1, 1], [1, 1]), B=col(1, 2)).run(menu(4), menu(1), OK, menu(7), EXIT)
    s.saw("NO SOLUTION")


@test
def ref_underdetermined_system():
    s = Session(A=M([1, 1]), B=col(3)).run(menu(4), menu(1), OK, OK, menu(7), EXIT)
    s.saw("INFINITELY MANY")
    s.saw("FREE: X2")
    eq(s.R, M([3, -1], [0, 1]))   # x = (3,0) + t(-1,1)


@test
def ref_rational_arithmetic():
    c = Calc(SRC)
    c.reals.update(P=D(1), Q=D(3), R=D(1), S=D(6), O=D(1), V=D(0))
    c.call("EVOFRAC")
    eq((c.reals["P"], c.reals["Q"]), (D(1), D(2)))
    c.reals.update(P=D(6), Q=D(8), R=D(0), S=D(1), O=D(1))
    c.call("EVOFRAC")
    eq((c.reals["P"], c.reals["Q"]), (D(3), D(4)))


# --- additional cases -------------------------------------------------------

@test
def rref_needs_row_swap_and_fractions():
    A = M([0, 2, 4, 2], [3, 1, 0, -1], [1, 1, 1, 1])
    s = Session(A=A).run(menu(1), menu(2), menu(1), OK, menu(7), EXIT)
    eq(s.R, rref(A)[0])
    assert s.R_approx == 0


@test
def ref_matches_echelon_form():
    A = M([2, 4, -2], [4, 9, -3], [-2, -3, 7])
    s = Session(A=A).run(menu(1), menu(1), menu(1), OK, menu(7), EXIT)
    eq(s.R, M([2, 4, -2], [0, 1, 1], [0, 0, 4]))


@test
def rref_rectangular_wide_and_tall():
    for A in (M([1, 2, 3, 4], [2, 4, 6, 9]), M([1, 2], [3, 4], [5, 6], [7, 9])):
        s = Session(A=A).run(menu(1), menu(2), menu(1), OK, menu(7), EXIT)
        eq(s.R, rref(A)[0])


@test
def rref_zero_matrix():
    s = Session(A=M([0, 0, 0], [0, 0, 0])).run(menu(1), menu(2), menu(1), OK, menu(7), EXIT)
    eq(s.R, M([0, 0, 0], [0, 0, 0]))
    s.saw("RANK 0")


@test
def rref_with_steps_navigation():
    A = M([1, 2, 3], [2, 5, 8])
    # step screens: START, op1, op2 (back to op1), op2, final ENTER exits viewer
    s = Session(A=A, steps=True).run(menu(1), menu(2), menu(1),
                                     OK, OK, key(LEFT), OK, OK, OK, menu(7), EXIT)
    eq(s.R, rref(A)[0])
    s.saw("RREF STEP 1/2")
    s.saw("R2=R2-2R1")
    s.saw("R1=R1-2R2")


@test
def steps_clear_skips_to_result():
    A = M([2, 1], [1, 3])
    s = Session(A=A, steps=True).run(menu(1), menu(2), menu(1), OK, key(CLEAR), OK, menu(7), EXIT)
    eq(s.R, M([1, 0], [0, 1]))
    s.saw("R1=(1/2)R1")


@test
def gaussian_elimination_unique():
    A = M([2, 1, -1], [-3, -1, 2], [-2, 1, 2])
    b = col(8, -11, -3)
    s = Session(A=A, B=b).run(menu(1), menu(3), OK, OK, menu(7), EXIT)
    s.saw("UNIQUE SOLUTION")
    eq(s.R, col(2, 3, -1))


@test
def gauss_jordan_with_steps():
    A = M([1, 1], [1, -1])
    b = col(3, 1)
    s = Session(A=A, B=b, steps=True).run(menu(1), menu(4), key(CLEAR), OK, OK, menu(7), EXIT)
    eq(s.R, col(2, 1))
    s.saw("G-JORDAN STEP")


@test
def pivots_and_free_variables():
    A = M([1, 2, 0, 3], [0, 0, 1, 4], [1, 2, 1, 7])
    s = Session(A=A).run(menu(1), menu(6), menu(1), OK, menu(7), EXIT)
    s.saw("PIVOT COLUMNS: 1 3")
    s.saw("FREE COLUMNS: 2 4")


@test
def manual_row_operations():
    A = M([1, 2], [3, 4])
    s = Session(A=A).run(menu(1), menu(5), menu(1),
                         OK, menu(3), "2", "1", "-3",      # R2 = R2 - 3R1
                         OK, menu(2), "2", "-1/2",         # R2 = (-1/2)R2
                         OK, menu(1), "1", "2",            # swap
                         OK, menu(4), OK, menu(7), EXIT)
    eq(s.R, M([0, 1], [1, 2]))
    s.saw("R2=R2-3R1")
    s.saw("R2=-(1/2)R2")
    s.saw("R1<>R2")
    eq(s.slot("MXA"), A)  # the stored matrix is untouched


@test
def parametric_solution_two_free_vars():
    A = M([1, 2, -1, 3], [2, 4, 0, 2])
    b = col(4, 6)
    s = Session(A=A, B=b).run(menu(4), menu(1), OK, OK, menu(7), EXIT)
    s.saw("FREE: X2 X4")
    P = [r[0] for r in s.R]
    V1 = [r[1] for r in s.R]
    V2 = [r[2] for r in s.R]
    for t1, t2 in ((0, 0), (1, 0), (0, 1), (F(2, 3), -5)):
        x = [[p + t1 * a + t2 * c] for p, a, c in zip(P, V1, V2)]
        eq(matmul(A, x), b)


@test
def consistency_test():
    s = Session(A=M([1, 2], [2, 4]), B=col(3, 6)).run(menu(4), menu(2), menu(7), EXIT)
    s.saw("CONSISTENT")
    s = Session(A=M([1, 2], [2, 4]), B=col(3, 7)).run(menu(4), menu(2), menu(7), EXIT)
    s.saw("INCONSISTENT")


@test
def homogeneous_system():
    A = M([1, 2, 3], [4, 5, 6], [7, 8, 9])
    s = Session(A=A).run(menu(4), menu(3), OK, OK, menu(7), EXIT)
    s.saw("INFINITELY MANY")
    eq(s.R, M([0, 1], [0, -2], [0, 1]))


@test
def homogeneous_trivial():
    s = Session(A=M([1, 2], [3, 4])).run(menu(4), menu(3), OK, OK, menu(7), EXIT)
    s.saw("UNIQUE SOLUTION")
    eq(s.R, col(0, 0))


@test
def dimension_mismatch_messages():
    s = Session(A=M([1, 2]), B=M([1, 2, 3])).run(menu(2), menu(1), menu(9), EXIT)
    s.saw("DIMENSION MISMATCH")
    s = Session(A=M([1, 2]), B=M([1, 2])).run(menu(2), menu(4), menu(9), EXIT)
    s.saw("DIMENSION MISMATCH")
    s = Session(A=M([1, 2]), B=col(1, 2)).run(menu(4), menu(1), menu(7), EXIT)
    s.saw("DIMENSION MISMATCH")


# --- Chapter 3 ----------------------------------------------------------------

@test
def add_subtract_scalar():
    A, B = M([1, F(1, 2)], [F(-2, 3), 4]), M([F(1, 3), F(1, 2)], [1, -4])
    s = Session(A=A, B=B).run(menu(2), menu(1), OK, menu(9), EXIT)
    eq(s.R, [[a + b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)])
    s = Session(A=A, B=B).run(menu(2), menu(2), OK, menu(9), EXIT)
    eq(s.R, [[a - b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)])
    s = Session(A=A, B=B).run(menu(2), menu(3), menu(2), "-3/4", OK, menu(9), EXIT)
    eq(s.R, [[F(-3, 4) * b for b in r] for r in B])


@test
def matrix_products():
    A = M([1, 2, 3], [4, 5, 6])
    B = M([F(1, 2), 0], [1, -1], [2, F(1, 3)])
    s = Session(A=A, B=B).run(menu(2), menu(4), OK, menu(9), EXIT)
    eq(s.R, matmul(A, B))
    x = col(1, -1, 2)
    s = Session(A=A, B=x).run(menu(2), menu(5), OK, menu(9), EXIT)
    eq(s.R, matmul(A, x))


@test
def transpose_and_power():
    A = M([1, 2, 3], [4, 5, 6])
    s = Session(A=A).run(menu(2), menu(6), menu(1), OK, menu(9), EXIT)
    eq(s.R, transpose(A))
    S = M([1, 1], [1, 0])
    s = Session(A=S).run(menu(2), menu(7), menu(1), "10", OK, menu(9), EXIT)
    eq(s.R, M([89, 55], [55, 34]))
    s = Session(A=S).run(menu(2), menu(7), menu(1), "0", OK, menu(9), EXIT)
    eq(s.R, M([1, 0], [0, 1]))
    s = Session(A=S).run(menu(2), menu(7), menu(1), "1", OK, menu(9), EXIT)
    eq(s.R, S)


@test
def identity_and_zero():
    s = Session().run(menu(2), menu(8), menu(1), menu(1), "3", OK, menu(9), menu(9), EXIT)
    eq(s.R, M([1, 0, 0], [0, 1, 0], [0, 0, 1]))
    s = Session().run(menu(2), menu(8), menu(1), menu(2), "2", "3", OK, menu(9), menu(9), EXIT)
    eq(s.R, M([0, 0, 0], [0, 0, 0]))


@test
def inverse_3x3_with_steps():
    A = M([2, -1, 0], [-1, 2, -1], [0, -1, 2])
    s = Session(A=A, steps=True).run(menu(2), menu(8), menu(2), menu(1), key(CLEAR), OK, menu(9), menu(9), EXIT)
    eq(s.R, inverse(A))
    eq(matmul(A, s.R), M([1, 0, 0], [0, 1, 0], [0, 0, 1]))


@test
def inverse_singular():
    s = Session(A=M([1, 2], [2, 4])).run(menu(2), menu(8), menu(2), menu(1), OK, menu(9), menu(9), EXIT)
    s.saw("NO INVERSE EXISTS")


@test
def determinant_requires_square():
    s = Session(A=M([1, 2, 3])).run(menu(2), menu(8), menu(3), menu(1), menu(9), menu(9), EXIT)
    s.saw("NEED A SQUARE MATRIX")


@test
def determinant_4x4_with_swaps():
    A = M([0, 1, 2, 3], [1, 0, 1, 0], [2, 3, 0, 1], [1, 1, 1, 2])
    s = Session(A=A).run(menu(2), menu(8), menu(3), menu(1), OK, menu(9), menu(9), EXIT)
    eq(s.R, M([det(A)]))


@test
def minor_and_cofactor():
    A = M([1, 2, 3], [0, 4, 5], [1, 0, 6])
    s = Session(A=A).run(menu(2), menu(8), menu(4), menu(1), "1", "2", OK, menu(9), menu(9), EXIT)
    # M12 = det([[0,5],[1,6]]) = -5 ; C12 = 5
    s.saw("MINOR M12 = ⁻5")
    eq(s.R, M([5]))


@test
def cofactor_matrix_and_adjugate():
    A = M([1, 2, 3], [0, 4, 5], [1, 0, 6])
    s = Session(A=A).run(menu(2), menu(8), menu(5), menu(1), OK, OK, menu(9), menu(9), EXIT)
    adj = s.R
    eq(matmul(A, adj), [[det(A) * int(i == j) for j in range(3)] for i in range(3)])


@test
def cramers_rule():
    A = M([2, 1, -1], [-3, -1, 2], [-2, 1, 2])
    b = col(8, -11, -3)
    s = Session(A=A, B=b).run(menu(2), menu(8), menu(6), OK, menu(9), menu(9), EXIT)
    eq(s.R, col(2, 3, -1))
    s.saw("DET(A) = ⁻1")


@test
def cramers_rule_singular():
    s = Session(A=M([1, 2], [2, 4]), B=col(1, 2)).run(menu(4), menu(4), menu(7), EXIT)
    s.saw("CRAMER'S RULE DOES")


@test
def invertibility_test():
    s = Session(A=M([1, 2], [3, 4])).run(menu(2), menu(8), menu(7), menu(1), menu(9), menu(9), EXIT)
    s.saw("INVERTIBLE, SINCE:")
    s = Session(A=M([1, 2], [2, 4])).run(menu(2), menu(8), menu(7), menu(1), menu(9), menu(9), EXIT)
    s.saw("NOT INVERTIBLE, SINCE:")
    s = Session(A=M([1, 2, 3])).run(menu(2), menu(8), menu(7), menu(1), menu(9), menu(9), EXIT)
    s.saw("NOT SQUARE")


# --- Chapter 2 ----------------------------------------------------------------

U3, V3 = col(1, 2, 2), M([3, 0, 4])


@test
def vector_add_sub_scale():
    s = Session(A=U3, B=V3).run(menu(3), menu(1), OK, menu(9), EXIT)
    eq(s.R, col(4, 2, 6))
    s = Session(A=U3, B=V3).run(menu(3), menu(2), OK, menu(9), EXIT)
    eq(s.R, col(-2, 2, -2))
    s = Session(A=U3, B=V3).run(menu(3), menu(3), "1/2", OK, menu(9), EXIT)
    eq(s.R, col(F(1, 2), 1, 1))


@test
def dot_product_and_orthogonal():
    s = Session(A=U3, B=V3).run(menu(3), menu(4), menu(9), EXIT)
    eq(s.R, M([11]))
    s = Session(A=col(1, -1), B=col(1, 1)).run(menu(3), menu(4), menu(9), EXIT)
    s.saw("ORTHOGONAL")


@test
def norm_exact_and_unit_vector():
    s = Session(A=U3).run(menu(3), menu(5), OK, menu(9), EXIT)
    s.saw("NORM(U) = 3")
    eq(s.R, col(F(1, 3), F(2, 3), F(2, 3)))
    assert s.R_approx == 0


@test
def norm_irrational_is_marked_approximate():
    s = Session(A=col(1, 1)).run(menu(3), menu(5), OK, menu(9), EXIT)
    s.saw("NORM(U) = SQRT(2)")
    s.saw("(APPROX)")
    assert s.R_approx == 1
    vals = s.R
    assert abs(vals[0][0] - 2 ** -0.5) < 1e-9


@test
def distance():
    s = Session(A=col(1, 2), B=col(4, 6)).run(menu(3), menu(6), menu(9), EXIT)
    s.saw("NORM(U-V) = 5")


@test
def cross_product():
    s = Session(A=col(1, 2, 3), B=col(4, 5, 6)).run(menu(3), menu(7), OK, menu(9), EXIT)
    eq(s.R, col(-3, 6, -3))
    s = Session(A=col(1, 2), B=col(4, 5)).run(menu(3), menu(7), menu(9), EXIT)
    s.saw("TWO VECTORS IN R^3")


@test
def projection():
    s = Session(A=col(2, 3), B=col(1, 1)).run(menu(3), menu(8), menu(1), OK, menu(6), menu(9), EXIT)
    eq(s.R, col(F(5, 2), F(5, 2)))
    s = Session(A=col(2, 3), B=col(0, 0)).run(menu(3), menu(8), menu(1), menu(6), menu(9), EXIT)
    s.saw("CANNOT PROJECT ONTO")


@test
def linear_combination():
    A = M([1, 0], [0, 1], [1, 1])
    s = Session(A=A, B=col(2, -3)).run(menu(3), menu(8), menu(2), OK, menu(6), menu(9), EXIT)
    eq(s.R, col(2, -3, -1))


@test
def span_membership():
    A = M([1, 0], [0, 1], [1, 1])
    s = Session(A=A, B=col(2, 3, 5)).run(menu(3), menu(8), menu(3), OK, menu(6), menu(9), EXIT)
    s.saw("YES: B IS IN THE SPAN")
    eq(s.R, col(2, 3))
    s = Session(A=A, B=col(2, 3, 4)).run(menu(3), menu(8), menu(3), menu(6), menu(9), EXIT)
    s.saw("NO: B IS NOT IN THE")


@test
def vector_validation():
    s = Session(A=M([1, 2], [3, 4]), B=col(1, 2)).run(menu(3), menu(1), menu(9), EXIT)
    s.saw("U = A IS NOT A VECTOR")
    s = Session(A=col(1, 2), B=col(1, 2, 3)).run(menu(3), menu(1), menu(9), EXIT)
    s.saw("SAME LENGTH AS U")


# --- Chapter 4 ----------------------------------------------------------------

A4 = M([1, 2, 0, 1], [2, 4, 1, 4], [3, 6, 1, 5])   # rank 2


@test
def span_and_basis():
    s = Session(A=A4).run(menu(5), menu(2), menu(1), OK, menu(9), EXIT)
    s.saw("HAS DIMENSION 2")
    s.saw("THEY DO NOT SPAN R^3")
    eq(s.R, M([1, 0], [2, 1], [3, 1]))
    s = Session(A=A4).run(menu(5), menu(3), menu(1), OK, menu(9), EXIT)
    eq(s.R, M([1, 0], [2, 1], [3, 1]))
    s.saw("COLUMNS 1 3 OF THE MATRIX")


@test
def basis_test():
    s = Session(A=M([1, 1], [0, 1])).run(menu(5), menu(4), menu(1), menu(9), EXIT)
    s.saw("YES: A BASIS OF R^2")
    s = Session(A=A4).run(menu(5), menu(4), menu(1), menu(9), EXIT)
    s.saw("NO: NOT A BASIS OF R^3")
    s.saw("VECTORS ARE DEPENDENT")


@test
def dimension_and_rank_nullity():
    s = Session(A=A4).run(menu(5), menu(5), menu(1), menu(9), EXIT)
    s.saw("DIM NUL(A) = 2")
    s.saw("DIM NUL(AT) = 1")
    s = Session(A=A4).run(menu(5), menu(6), menu(1), menu(9), EXIT)
    s.saw("RANK + NULLITY = 4")


@test
def coordinates_relative_to_basis():
    Bm = M([1, 1], [1, -1])
    s = Session(A=Bm, B=col(3, 1)).run(menu(5), menu(7), OK, menu(9), EXIT)
    eq(s.R, col(2, 1))
    s = Session(A=M([1, 2], [2, 4]), B=col(1, 2)).run(menu(5), menu(7), menu(9), EXIT)
    s.saw("DEPENDENT: NOT A BASIS")


@test
def four_fundamental_subspaces():
    A = A4
    Rr, piv = rref(A)
    # column space
    s = Session(A=A).run(menu(5), menu(8), menu(1), menu(1), OK, menu(9), menu(9), EXIT)
    eq(s.R, [[A[i][j] for j in piv] for i in range(3)])
    # row space
    s = Session(A=A).run(menu(5), menu(8), menu(2), menu(1), OK, menu(9), menu(9), EXIT)
    eq(s.R, Rr[:2])
    # null space: every basis vector solves Ax = 0 and there are n - r of them
    s = Session(A=A).run(menu(5), menu(8), menu(3), menu(1), OK, menu(9), menu(9), EXIT)
    eq(len(s.R[0]), 2)
    eq(matmul(A, s.R), [[0, 0]] * 3)
    # left null space
    s = Session(A=A).run(menu(5), menu(8), menu(4), menu(1), OK, menu(9), menu(9), EXIT)
    eq(matmul(transpose(A), s.R), [[0]] * 4)
    eq(len(s.R[0]), 1)
    # all four in one pass
    s = Session(A=A).run(menu(5), menu(8), menu(5), menu(1), OK, OK, OK, OK, menu(9), menu(9), EXIT)
    s.saw("NUL(AT): DIM 1 IN R^3")
    eq(matmul(transpose(A), s.R), [[0]] * 4)


@test
def rank_nullity_check():
    s = Session(A=A4).run(menu(5), menu(8), menu(6), menu(1), menu(9), menu(9), EXIT)
    s.saw("RANK-NULLITY VERIFIED")
    s.saw("ROW RANK = COLUMN RANK")


@test
def full_rank_null_space_is_zero():
    s = Session(A=M([1, 2], [3, 4])).run(menu(5), menu(8), menu(3), menu(1), menu(9), menu(9), EXIT)
    s.saw("NULL SPACE = {0}")


# --- Chapter 5: vector spaces Pn, Mmn (coordinate vectors) -------------------------

VS = (menu(5), menu(8), menu(7))          # SUBSPACES > MORE > VECTOR SPACES
VS_OUT = (menu(4), menu(9), menu(9), EXIT)


@test
def matrix_to_coordinate_vector():
    s = Session(A=M([2, -4], [3, 1])).run(*VS, menu(2), menu(1), OK, *VS_OUT)
    eq(s.R, col(2, -4, 3, 1))


@test
def columns_as_polynomials():
    s = Session(A=M([8, 0, -1], [-8, 1, 0], [-2, -1, 1])).run(*VS, menu(3), menu(1), *VS_OUT)
    s.saw("P1=8-8X-2X^2")
    s.saw("P2=X-X^2")
    s.saw("P3=-1+X^2")


@test
def polynomial_coordinates_in_basis():
    # B = {1, 1+x, 2-x-x^2}, p = 8-8x-2x^2  ->  [p]B = (10, -6, 2)
    s = Session(A=M([1, 1, 2], [0, 1, -1], [0, 0, -1]), B=col(8, -8, -2)).run(menu(5), menu(7), OK, menu(9), EXIT)
    eq(s.R, col(10, -6, 2))


# --- Chapter 6: linear transformations ---------------------------------------------

LT = menu(MAIN["lt"])
LT_OUT = (menu(9), EXIT)
STD = (LT, menu(6))
STD_OUT = (menu(6), *LT_OUT)


@test
def transformation_image():
    s = Session(A=M([0, -1], [1, 0]), B=col(-2, 1)).run(LT, menu(1), OK, *LT_OUT)
    eq(s.R, col(-1, -2))


@test
def range_and_kernel():
    A = M([2, 1, -2], [2, 3, 6])
    s = Session(A=A).run(LT, menu(2), menu(1), OK, OK, *LT_OUT)
    s.saw("DIM 1 IN R^3")
    eq(s.R, M([2, 1], [2, 3]))


@test
def onto_one_to_one_invertible():
    s = Session(A=M([2, 1, -2], [2, 3, 6])).run(LT, menu(3), menu(1), *LT_OUT)
    s.saw("ONTO: PIVOT IN EVERY ROW")
    s.saw("NOT ONE-TO-ONE:")
    s = Session(A=M([1, 0], [0, 0])).run(LT, menu(3), menu(1), *LT_OUT)
    s.saw("NOT ONTO")
    s.saw("NOT INVERTIBLE")
    s = Session(A=M([0, -1], [1, 0])).run(LT, menu(3), menu(1), OK, *LT_OUT)
    s.saw("INVERTIBLE: T^-1(Y) = A^-1Y")
    eq(s.R, M([0, 1], [-1, 0]))


@test
def image_of_line():
    A = M([1, 3], [2, 6])
    s = Session(A=A, B=M([1, -1], [1, 1])).run(LT, menu(4), OK, *LT_OUT)
    eq(s.R, M([4, 2], [8, 4]))
    s.saw("T(L): X = T(P) + T*T(D)")
    s = Session(A=A, B=M([1, -3], [1, 1])).run(LT, menu(4), OK, *LT_OUT)
    s.saw("T(L) IS A POINT")


@test
def composition_of_transformations():
    AT = M([-1, 0], [3, -1], [-2, 3])
    AS = M([2, 1, 0], [2, 1, 1])
    s = Session(A=AT, B=AS).run(LT, menu(5), OK, *LT_OUT)
    eq(s.R, matmul(AT, AS))
    s.saw("T(S): R^3 TO R^3")


@test
def standard_matrices():
    s = Session().run(*STD, menu(2), "1", "1", OK, *STD_OUT)
    eq(s.R, M([0, 1], [1, 0]))
    s = Session().run(*STD, menu(2), "2", "1", OK, *STD_OUT)
    eq(s.R, M([F(3, 5), F(4, 5)], [F(4, 5), F(-3, 5)]))
    s = Session().run(*STD, menu(3), "1", "1", OK, *STD_OUT)
    eq(s.R, M([F(1, 2), F(1, 2)], [F(1, 2), F(1, 2)]))
    s = Session().run(*STD, menu(3), "1/2", "0", OK, *STD_OUT)
    eq(s.R, M([1, 0], [0, 0]))
    s = Session().run(*STD, menu(1), "0", "1", OK, *STD_OUT)
    eq(s.R, M([0, -1], [1, 0]))
    s = Session().run(*STD, menu(1), "√(3)/2", "1/2", OK, *STD_OUT)
    eq(s.R_approx, 1)
    assert abs(s.R[0][1] + 0.5) < 1e-9 and abs(s.R[1][1] - 3 ** 0.5 / 2) < 1e-9, s.R
    s = Session().run(*STD, menu(4), "2", OK, *STD_OUT)
    eq(s.R, M([2, 0], [0, 2]))
    s = Session().run(*STD, menu(5), "1", OK, *STD_OUT)
    eq(s.R, M([1, 1], [0, 1]))


@test
def similar_matrices():
    # projection onto x2 = x1 is similar to projection onto the x1 axis
    P = M([F(1, 2), F(1, 2)], [F(1, 2), F(1, 2)])
    s = Session(A=P, B=M([1, -1], [1, 1])).run(LT, menu(7), OK, *LT_OUT)
    eq(s.R, M([1, 0], [0, 0]))
    s = Session(A=P, B=M([1, 2], [2, 4])).run(LT, menu(7), *LT_OUT)
    s.saw("C = B IS SINGULAR:")


# --- past exams (FA26 Exams 1-3) and Chapter 9 -------------------------------------

VEC2 = (menu(3), menu(8))
VEC2_OUT = (menu(6), menu(9), EXIT)
SYS_OUT = (menu(7), EXIT)
ORTH = menu(MAIN["orth"])
ORTH_OUT = (menu(9), EXIT)


def class_notation(s):
    s.calc.lists["MXSET"][2] = D(1)
    return s


@test
def exam1_q1_directed_segments():
    # P=(3,0) Q=(-5,2) R=(5,0) S=(-3,2) as the columns of A
    s = Session(A=M([3, -5, 5, -3], [0, 2, 0, 2])).run(*VEC2, menu(5), *VEC2_OUT)
    s.saw("PQ = Q - P = (-8,2)")
    s.saw("RS = S - R = (-8,2)")
    s.saw("LENGTH OF PQ = 2SQRT(17)")
    s.saw("SAME VECTOR: PQ = RS")
    s = Session(A=M([0, 1, 0, -1], [0, 1, 0, -1])).run(*VEC2, menu(5), *VEC2_OUT)
    s.saw("- DIFFERENT DIRECTIONS")
    assert "DIFFERENT LENGTHS" not in s.screens()
    s = Session(A=M([0, 1, 0, 2], [0, 1, 0, 2])).run(*VEC2, menu(5), *VEC2_OUT)
    s.saw("- DIFFERENT LENGTHS")
    assert "DIFFERENT DIRECTIONS" not in s.screens()


@test
def exam1_q3_parallel_orthogonal_neither():
    s = Session(A=col(4, 5, -2), B=col(-8, -10, 4)).run(*VEC2, menu(4), *VEC2_OUT)
    s.saw("PARALLEL: V = ⁻2U")
    s.saw("OPPOSITE DIRECTIONS")
    s = Session(A=col(-4, -5, 2), B=col(6, "7.5", -3)).run(*VEC2, menu(4), *VEC2_OUT)
    s.saw("PARALLEL: V = (⁻3/2)U")
    s = Session(A=col(-1, -2, 5), B=col(-25, 20, 3)).run(*VEC2, menu(4), *VEC2_OUT)
    s.saw("ORTHOGONAL: U.V = 0")
    assert "PARALLEL:" not in s.screens()
    s = Session(A=col(1, 2), B=col(3, 1)).run(*VEC2, menu(4), *VEC2_OUT)
    s.saw("NEITHER")


@test
def exam1_q5_rref_steps_in_class_notation():
    A = M([4, -1, -4], [1, -1, -4], [-2, 3, 4])
    s = class_notation(Session(A=A, steps=True))
    s.run(menu(1), menu(2), menu(1), OK, OK, OK, OK, key(CLEAR), OK, menu(7), EXIT)
    eq(s.R, M([1, 0, 0], [0, 1, 0], [0, 0, 1]))
    s.saw("(1/4)R1>R1")
    s.saw("-R1+R2>R2")
    s.saw("2R1+R3>R3")


@test
def exam1_q6_writeup_no_solution():
    s = Session(A=M([3, 4, -4], [-6, -8, 8]), B=col(-1, -2)).run(menu(4), menu(5), menu(1), OK, OK, *SYS_OUT)
    s.saw("X1+(4/3)X2-(4/3)X3 = 0")
    s.saw("0 = 1")
    s.saw("NUMBER OF SOLUTIONS: NONE")


@test
def exam1_q7_writeup_trivial_solution():
    s = Session(A=M([3, 0, 1], [3, 1, -1], [2, 0, -1]), B=col(0, 0, 0)).run(menu(4), menu(5), menu(1), OK, OK, *SYS_OUT)
    s.saw("(X1,...,X3) = (0,0,0)")
    s.saw("(THE TRIVIAL SOLUTION)")
    s.saw("EXACTLY ONE SOLUTION")
    eq(s.R, col(0, 0, 0))


@test
def exam1_q8_writeup_parametric():
    # the augmented matrix typed straight into A
    s = Session(A=M([2, -2, 1, 0], [4, -2, 2, 0], [-2, -1, -1, 0])).run(menu(4), menu(5), menu(2), OK, OK, *SYS_OUT)
    s.saw("X1+(1/2)X3 = 0")
    s.saw("X1 = -(1/2)T")
    s.saw("X2 = 0")
    s.saw("X3 = T")
    s.saw("INFINITELY MANY SOLUTIONS")
    eq(s.R, M([0, F(-1, 2)], [0, 0], [0, 1]))


@test
def exam1_q9_possible_outcomes():
    A = M([1, -3, -3, 4], [-1, 0, 5, 1], [5, -2, 3, -5], [-5, 1, 5, -2])
    s = Session(A=A).run(menu(4), menu(6), menu(1), *SYS_OUT)
    s.saw("FOR EVERY B: EXACTLY ONE")
    s = Session(A=M([1, 2, 3], [4, 5, 6])).run(menu(4), menu(6), menu(1), *SYS_OUT)
    s.saw("FOR EVERY B: INFINITELY MANY")
    s = Session(A=M([1, 0], [0, 1], [1, 1])).run(menu(4), menu(6), menu(1), *SYS_OUT)
    s.saw("NO SOLUTION OR EXACTLY ONE")
    s = Session(A=M([1, 2], [2, 4])).run(menu(4), menu(6), menu(1), *SYS_OUT)
    s.saw("NO SOLUTION OR INFINITELY")


@test
def exam2_q1_row_and_column_vectors():
    A = M([2, 1, 2, 0, 2], [3, 3, -1, 2, 2], [2, 3, 3, -2, 3])
    s = Session(A=A).run(menu(2), menu(8), menu(8), menu(1), menu(9), menu(9), EXIT)
    s.saw("ROW2(A) = (3,3,-1,2,2)")
    s.saw("COL3(A) = (2,-1,3)")
    s.saw("COL5(A) = (2,2,3)")


@test
def exam2_q2_ax_two_ways():
    A = M([2, 1, 2, 0, 2], [3, 3, -1, 2, 2], [2, 3, 3, -2, 3])
    s = Session(A=A, B=col(4, -2, 1, 0, -1)).run(menu(2), menu(5), OK, menu(9), EXIT)
    eq(s.R, col(6, 3, 2))
    s.saw("ROW1.X = 2(4)+1(⁻2)+2(1)+0(0)+")
    s.saw("2(⁻1) = 6")
    s.saw("4COL1(A)-2COL2(A)+COL3(A)")
    s.saw("-COL5(A)")
    s.saw("= (6,3,2)")


@test
def exam2_q5_column_row_null_bases():
    A = M([1, 4, 7, 10], [2, 5, 8, 11], [3, 6, 9, 12])
    s = Session(A=A).run(menu(5), menu(8), menu(1), menu(1), OK, menu(9), menu(9), EXIT)
    eq(s.R, M([1, 4], [2, 5], [3, 6]))
    s = Session(A=A).run(menu(5), menu(8), menu(2), menu(1), OK, menu(9), menu(9), EXIT)
    eq(s.R, M([1, 0, -1, -2], [0, 1, 2, 3]))
    s = Session(A=A).run(menu(5), menu(8), menu(3), menu(1), OK, menu(9), menu(9), EXIT)
    eq(s.R, M([1, 2], [-2, -3], [1, 0], [0, 1]))


@test
def exam2_q6_ftla_dimensions():
    FT = (menu(5), menu(8), menu(8), "8", "10")
    FT_OUT = (menu(9), menu(9), EXIT)
    s = Session().run(*FT, menu(1), "7", *FT_OUT)
    s.saw("DIM N(A) = N-R = 10-7 = 3")
    s = Session().run(*FT, menu(1), "1", *FT_OUT)
    s.saw("DIM N(AT) = M-R = 8-1 = 7")
    s = Session().run(*FT, menu(2), "3", *FT_OUT)
    s.saw("DIM RS(A) = R = 7")
    s = Session().run(*FT, menu(4), *FT_OUT)
    s.saw("MAX DIM CS(A) = 8")
    s = Session().run(*FT, menu(1), "9", "6", *FT_OUT)    # 9 > min(8,10) is refused
    s.saw("DIM N(A) = N-R = 10-6 = 4")


@test
def exam2_q7_traffic_flow():
    A = M([-1, 0, 1], [1, -1, 0], [0, 1, -1])
    s = Session(A=A, B=col(-100, 30, 70)).run(menu(4), menu(5), menu(1), OK, OK, *SYS_OUT)
    s.saw("X1-X3 = 100")
    s.saw("X1 = 100+T")
    s.saw("X2 = 70+T")
    s.saw("X3 = T")
    s.saw("X =")
    s.saw("(100,70,0)+T(1,1,1)")
    s.saw(" 0 ≤ T")
    eq(s.R, M([100, 1], [70, 1], [0, 1]))


@test
def exam3_q1_not_linear():
    s = Session(A=M([1, 5, 6], [2, 6, 8]), B=M([3, 7, 9], [4, 8, 10])).run(LT, menu(8), *LT_OUT)
    s.saw("X3 = X1+X2")
    s.saw("T(X3) = T(X1)+T(X2)")
    s.saw("   = (10,12)")
    s.saw("BUT T(X3) = (9,10)")
    s.saw("SO T IS NOT LINEAR.")
    # T(0) must be 0
    s = Session(A=M([1, 0], [0, 0]), B=M([1, 5], [1, 5])).run(LT, menu(8), *LT_OUT)
    s.saw("X2 = 0")
    s.saw("NOT LINEAR")


@test
def exam3_linear_data_gives_standard_matrix():
    s = Session(A=M([1, 5], [2, 6]), B=M([3, 7], [4, 8])).run(LT, menu(8), OK, *LT_OUT)
    s.saw("NO CONTRADICTION")
    eq(s.R, M([-1, 2], [-2, 3]))
    # Exam 3 Q6: T(e1..e4) given directly; a dependent input that is consistent
    s = Session(A=M([1, 0, 1], [0, 1, 1]), B=M([1, 2, 3], [0, 1, 1], [2, 0, 2])).run(LT, menu(8), OK, *LT_OUT)
    eq(s.R, M([1, 2], [0, 1], [2, 0]))
    s = Session(A=col(1, 1), B=col(2, 2)).run(LT, menu(8), *LT_OUT)
    s.saw("INPUTS DON'T SPAN R^2")


@test
def exam3_q2_matrix_in_span_and_coordinates():
    # A=[3 0,1 3], B=[1 -1,2 0] as coordinate columns, C=[-5 2,-5 -3]
    s = Session(A=M([3, 1], [0, -1], [1, 2], [3, 0]), B=col(-5, 2, -5, -3)).run(menu(5), menu(7), OK, menu(9), EXIT)
    eq(s.R, col(-1, -2))


@test
def exam3_q4_q5_transform_matrices():
    h = F(1, 2)
    s = Session(A=M([h, h], [h, h])).run(LT, menu(2), menu(1), OK, OK, *LT_OUT)
    s.saw("DIM 1 IN R^2")
    eq(s.R, M([h], [h]))
    s = Session(A=M([4, 3], [5, 4])).run(LT, menu(3), menu(1), OK, *LT_OUT)
    eq(s.R, M([4, -3], [-5, 4]))


@test
def exam3_q7_rotation_projection_do_not_commute():
    s = Session(A=M([0, -1], [1, 0]), B=M([0, 0], [0, 1])).run(LT, menu(5), OK, *LT_OUT)
    eq(s.R, M([0, -1], [0, 0]))
    s.saw("ORDER MATTERS: AT*AS ≠ AS*AT")
    s.saw(" (0,0)")
    s.saw(" (1,0)")
    s = Session(A=M([2, 0], [0, 2]), B=M([1, 2], [3, 4])).run(LT, menu(5), OK, *LT_OUT)
    s.saw("HERE AT*AS = AS*AT")


@test
def ch9_orthogonal_set_test():
    V = transpose(M([3, 0, -3, 1], [2, 1, 1, -3], [1, 5, 2, 3]))
    s = Session(A=V).run(ORTH, menu(1), menu(1), *ORTH_OUT)
    s.saw("YES: AN ORTHOGONAL SET")
    s.saw("V1.V3 = 3(1)+0(5)+(⁻3)(2)+1(3)\n = 0")
    s.saw("NOT ORTHONORMAL")
    s = Session(A=transpose(M([1, -1, 3], [-1, 2, 1], [6, 3, -1]))).run(ORTH, menu(1), menu(1), *ORTH_OUT)
    s.saw("V2.V3 = (⁻1)(6)+2(3)+1(⁻1) =\n⁻1")
    s.saw("NO: NOT AN ORTHOGONAL SET")
    s = Session(A=col(1, 0, -3, 0)).run(ORTH, menu(1), menu(1), *ORTH_OUT)
    s.saw("(ONE NONZERO VECTOR)")
    s = Session(A=M([1, 0], [0, 0])).run(ORTH, menu(1), menu(1), *ORTH_OUT)
    s.saw("NOT AN ORTHOGONAL SET (THE")
    s = Session(A=M([1, 0], [0, 1])).run(ORTH, menu(1), menu(1), *ORTH_OUT)
    s.saw("ORTHONORMAL TOO")


@test
def ch9_normalize():
    s = Session(A=transpose(M([2, 2, 1], [-2, 1, 2], [1, -2, 2]))).run(ORTH, menu(2), menu(1), OK, *ORTH_OUT)
    third = F(1, 3)
    eq(s.R, [[2 * third, -2 * third, third], [2 * third, third, -2 * third], [third, 2 * third, 2 * third]])
    s = Session(A=transpose(M([1, 1, 1], [1, -1, 0], [1, 1, -2]))).run(ORTH, menu(2), menu(1), OK, *ORTH_OUT)
    s.saw("NORM(V1) = SQRT(3)")
    s.saw("U1 = (1/SQRT(3))(1,1,1)")
    s.saw("NORM(V2) = SQRT(2)")
    s.saw("NORM(V3) = SQRT(6)")
    assert s.R_approx == 1
    assert abs(s.R[0][0] - 3 ** -0.5) < 1e-9


@test
def ch9_coordinates_in_orthogonal_basis():
    V = transpose(M([3, 0, -3, 1], [2, 1, 1, -3], [1, 5, 2, 3]))
    s = Session(A=V, B=col(3, 3, -2, 4)).run(ORTH, menu(3), OK, *ORTH_OUT)
    eq(s.R, col(1, F(-1, 3), F(2, 3)))
    s.saw("C1 = 19 / 19 = 1")
    s.saw("EXACTLY, SO [X]B = C")
    s = Session(A=M([1, 1], [2, 0], [3, -1]), B=col(1, 1, 1)).run(ORTH, menu(3), *ORTH_OUT)
    s.saw("NOT A")

@test
def ch9_textbook_exercises():
    # 9.2.3: closest point on 4x - y = 0 (direction (1,4)) to P = (6,1), and the distance
    s = Session(A=col(1, 4), B=col(6, 1)).run(ORTH, menu(4), OK, *ORTH_OUT)
    eq(s.R, M([F(10, 17), F(92, 17)], [F(40, 17), F(-23, 17)]))
    s.saw("DIST = NORM(Z) = 23SQRT(17)/17")
    # 9.5.2: x = xH + xH-perp for H = Span{(-2,-2,1)}
    s = Session(A=col(-2, -2, 1), B=col(3, 2, -2)).run(ORTH, menu(4), OK, *ORTH_OUT)
    eq(s.R, M([F(8, 3), F(1, 3)], [F(8, 3), F(-2, 3)], [F(-4, 3), F(-2, 3)]))
    # 9.6.1: weights in an orthogonal basis
    S = transpose(M([-2, 2, 1], [2, 2, 0], [1, -1, 4]))
    s = Session(A=S, B=col(-9, -7, 14)).run(ORTH, menu(3), OK, *ORTH_OUT)
    eq(s.R, col(2, -4, 3))
    # 9.6.2(b): the formula gives weights, but v is not in Span(S)
    S = transpose(M([1, 8, 1], [-2, 1, -6]))
    s = Session(A=S, B=col(-2, -2, 6)).run(ORTH, menu(3), OK, *ORTH_OUT)
    s.saw("X IS NOT IN SPAN(V1..VK):")


@test
def dot_products_written_out():
    # Practice Exam 4: the products are shown so they can be copied as work
    S = M([1, 3], [2, -1], [-1, 1])
    s = Session(A=S).run(ORTH, menu(1), menu(1), *ORTH_OUT)
    s.saw("V1.V2 = 1(3)+2(⁻1)+(⁻1)(1) = 0")
    s.saw("V1.V1 = 1(1)+2(2)+(⁻1)(⁻1) = 6")
    s = Session(A=S, B=col(5, 3, -1)).run(ORTH, menu(3), OK, *ORTH_OUT)
    s.saw("X.V1 = 1(5)+2(3)+(⁻1)(⁻1) = 12")
    s.saw("X.V2 = 3(5)+(⁻1)(3)+1(⁻1) =")   # the original x, not the remainder
    eq(s.R, col(2, 1))
    A = M([1, 1], [1, -1], [0, 1], [1, 0])
    s = Session(A=A, B=col(5, 1, 2, 0)).run(ORTH, menu(4), OK, *ORTH_OUT)
    s.saw("X.V2 = 1(5)+(⁻1)(1)+1(2)+")
    s.saw("Z.V1 = 1(1)+1(1)+0(0)+1(⁻2) =")
    eq(s.R, M([4, 1], [0, 1], [2, 0], [2, -2]))
    s = Session(A=col(1, 1, 1)).run(ORTH, menu(2), menu(1), OK, *ORTH_OUT)
    s.saw("V1.V1 = 1(1)+1(1)+1(1) = 3")
    s = Session(A=col(1, 2, -1), B=col(3, -1, 1)).run(menu(3), menu(4), menu(9), EXIT)
    s.saw("U.V = 1(3)+2(⁻1)+(⁻1)(1) = 0")
    eq(s.R, M([0]))



def proj_ref(A, x):
    """projection of x onto Col(A) and the residual, by the normal equations"""
    At = transpose(A)
    R, piv = rref([r + [v] for r, v in zip(matmul(At, A), [row[0] for row in matmul(At, x)])])
    c = [[R[i][-1]] for i in range(len(piv))]
    xh = matmul([[row[p] for p in piv] for row in A], c)
    return [[a[0], b[0] - a[0]] for a, b in zip(xh, x)]


@test
def ch9_projection_line_and_distance():
    # L: 3x + 2y = 0 has direction (-2,3); P = (-5,2)
    s = Session(A=col(-2, 3), B=col(-5, 2)).run(ORTH, menu(4), OK, *ORTH_OUT)
    eq(s.R, M([F(-32, 13), F(-33, 13)], [F(48, 13), F(-22, 13)]))
    s.saw("C1 = 16 / 13 = 16/13")
    s.saw("DIST = NORM(Z) = 11SQRT(13)/13")
    s.saw("CHECK Z.XH = 0")
    s = Session(A=col(1, 2, -3), B=col(1, 0, -2)).run(ORTH, menu(4), OK, *ORTH_OUT)
    eq(s.R, M([F(1, 2), F(1, 2)], [1, -1], [F(-3, 2), F(-1, 2)]))
    s = Session(A=col(4, 3, 4), B=col(-4, -1, 4)).run(ORTH, menu(4), OK, *ORTH_OUT)
    eq(s.R, proj_ref(col(4, 3, 4), col(-4, -1, 4)))


@test
def ch9_projection_onto_subspace():
    A = M([2, -2], [2, 1], [1, 2])
    s = Session(A=A, B=col(19, -8, 5)).run(ORTH, menu(4), OK, *ORTH_OUT)
    eq(s.R, M([14, 5], [2, -10], [-5, 10]))
    s.saw("NORM(Z) = 15")
    A = M([1, -1], [0, 2], [0, 1], [1, 1])
    s = Session(A=A, B=col(8, -7, -2, -4)).run(ORTH, menu(4), OK, *ORTH_OUT)
    eq(s.R, proj_ref(A, col(8, -7, -2, -4)))
    # a basis that is not orthogonal goes through Gram-Schmidt first
    A = M([1, 1], [2, 0], [3, -1])
    s = Session(A=A, B=col(1, 5, 2)).run(ORTH, menu(4), OK, *ORTH_OUT)
    s.saw("GRAM-SCHMIDT GIVES U'S FIRST")
    eq(s.R, proj_ref(A, col(1, 5, 2)))


def gram_schmidt(cols):
    out = []
    for v in cols:
        u = list(v)
        for w in out:
            ww = sum(a * a for a in w)
            if ww:
                c = sum(a * b for a, b in zip(v, w)) / ww
                u = [a - c * b for a, b in zip(u, w)]
        out.append(u)
    return [u for u in out if any(u)]


@test
def ch9_gram_schmidt():
    A = M([1, 1], [2, 0], [3, -1])
    s = Session(A=A).run(ORTH, menu(5), menu(1), OK, *ORTH_OUT)
    eq(s.R, M([1, F(8, 7)], [2, F(2, 7)], [3, F(-4, 7)]))
    s.saw("U2 = V2+(1/7)U1")
    s.saw("SCALED U2: (4,1,-2)")
    for rows in ([[1, 0, 4], [-3, 2, 1]], [[1, 6, 0, 1], [1, -1, 1, 0]],
                 [[1, 1, 1, 1], [1, 0, 1, 0], [1, 1, 1, 0]], [[1, 2, 3], [2, 4, 6], [0, 1, 1]]):
        A = transpose(M(*rows))
        s = Session(A=A).run(ORTH, menu(5), menu(1), OK, *ORTH_OUT)
        eq(transpose(s.R), gram_schmidt(M(*rows)))
    s.saw("V2 DEPENDS ON EARLIER V'S:")


@test
def ch9_orthogonal_complement():
    A = M([-4, -3], [4, -4], [4, 1])
    s = Session(A=A).run(ORTH, menu(6), menu(1), OK, *ORTH_OUT)
    s.saw("DIM H PERP = 3 - 2 = 1")
    eq(s.R, col(F(5, 7), F(-2, 7), 1))
    s = Session(A=col(-2, -2, 1)).run(ORTH, menu(6), menu(1), OK, *ORTH_OUT)
    eq(matmul(transpose(col(-2, -2, 1)), s.R), [[0, 0]])


@test
def ch9_least_squares():
    s = Session(A=M([1, 0], [1, 1], [1, 2]), B=col(6, 0, 0)).run(ORTH, menu(7), OK, OK, OK, *ORTH_OUT)
    eq(s.R, col(5, -3))
    s.saw("UNIQUE SOLUTION")


@test
def settings_row_op_notation_toggle():
    s = Session().run(menu(9), menu(2), menu(4), menu(5), *EXIT)
    assert s.calc.lists["MXSET"][2] == 1
    s.saw("ROW OPS: R2=R2-4R1")
    s.saw("ROW OPS: -4R1+R2>R2 (CLASS)")


# --- Section 10.2 random walks (textbook examples) ----------------------------------

WALK = (ORTH, menu(8))
WALK_OUT = (menu(7), *ORTH_OUT)
EX1021 = M([1, F(1, 2), 0], [0, 0, F(1, 2)], [0, F(1, 2), F(1, 2)])


def rat_maze():
    t = F(1, 3)
    h = F(1, 2)
    return M([0, h, 0, t, 0, h], [t, 0, 0, 0, 0, 0], [0, h, 1, t, 0, 0],
             [t, 0, 0, 0, h, 0], [0, 0, 0, t, 0, h], [t, 0, 0, 0, h, 0])


def walk_ref(A, p, t):
    for _ in range(t):
        p = matmul(A, p)
    return p


@test
def walk_build_transition_matrix_from_rules():
    # Example 10.2.1: 1 stays, 2 -> 1 or 3 (coin), 3 -> 2 or stays
    s = Session().run(*WALK, menu(1), "3", "1", "", "13", "", "", "23", "", "", OK, *WALK_OUT)
    eq(s.slot("MXA"), EX1021)
    # explicit probabilities
    s = Session().run(*WALK, menu(1), "2", "12", ".7", "3/10", "2", "", OK, *WALK_OUT)
    eq(s.slot("MXA"), M([F(7, 10), 0], [F(3, 10), 1]))


@test
def walk_check_and_rules_in_words():
    s = Session(A=EX1021).run(*WALK, menu(2), *WALK_OUT)
    s.saw("FROM 2: TO 1 (1/2) TO 3 (1/2)")
    s.saw("FROM 3: TO 2 (1/2) STAY (1/2)")
    s.saw("NODE 1 IS ABSORBING")
    s.saw("A IS A TRANSITION MATRIX")
    s = Session(A=M([1, F(1, 2)], [F(1, 2), F(1, 3)])).run(*WALK, menu(2), *WALK_OUT)
    s.saw("COLUMN SUM = 3/2, NOT 1")
    s.saw("NOT A TRANSITION MATRIX")


@test
def walk_location_vector_at_time_t():
    s = Session(A=EX1021).run(*WALK, menu(3), "3", "3", OK, *WALK_OUT)
    eq(s.R, col(F(3, 8), F(1, 4), F(3, 8)))
    s.saw("NODE 1: 3/8 = .375")
    s.saw("MOST LIKELY AT NODE 1,3")
    # p(0) typed into B instead of a start node
    s = Session(A=EX1021, B=col(0, 0, 1)).run(*WALK, menu(3), "", "2", OK, *WALK_OUT)
    eq(s.R, col(F(1, 4), F(1, 4), F(1, 2)))
    # Example 10.2.2 (rat): after 60 s (t = 2) most likely back at node 1
    A = rat_maze()
    s = Session(A=A).run(*WALK, menu(3), "1", "2", OK, *WALK_OUT)
    eq(s.R, col(F(4, 9), 0, F(5, 18), 0, F(5, 18), 0))
    s.saw("MOST LIKELY AT NODE 1")
    s = Session(A=A).run(*WALK, menu(3), "1", "10", OK, *WALK_OUT)
    p = walk_ref(A, col(1, 0, 0, 0, 0, 0), 10)
    eq(s.R, p)
    assert round(float(p[2][0]), 2) == 0.75


@test
def walk_table_and_first_time():
    s = Session(A=EX1021).run(*WALK, menu(4), "3", "3", *WALK_OUT)
    s.saw("T=3: .375 .25 .375")
    # earliest time at least 90 percent sure to be at node 1 is t = 12
    s = Session(A=EX1021).run(*WALK, menu(5), "3", "1", ".9", OK, *WALK_OUT)
    s.saw("T = 12")
    eq(s.R, walk_ref(EX1021, col(0, 0, 1), 12))
    # level 0: shortest time the rat can reach the trap (node 3) and the chance then
    s = Session(A=rat_maze()).run(*WALK, menu(5), "1", "3", "0", OK, *WALK_OUT)
    s.saw("NODE 3: T = 2")
    s.saw("P3(2) = 5/18")


@test
def walk_steady_state():
    s = Session(A=M([0, F(1, 2), 0], [1, 0, 1], [0, F(1, 2), 0])).run(*WALK, menu(6), OK, *WALK_OUT)
    eq(s.R, col(F(1, 4), F(1, 2), F(1, 4)))
    s = Session(A=M([F(1, 2), F(1, 2)], [F(1, 2), F(1, 2)])).run(*WALK, menu(6), OK, *WALK_OUT)
    eq(s.R, col(F(1, 2), F(1, 2)))
    s = Session(A=M([1, 0], [0, 1])).run(*WALK, menu(6), *WALK_OUT)
    s.saw("NOT UNIQUE")


# --- study guides ---------------------------------------------------------------------

def guide_data():
    sys.path.insert(0, str(ROOT / "tools"))
    import gen_guides
    return gen_guides.parse()


@test
def guides_are_generated_and_current():
    if not (ROOT / "guides" / "guides.txt").exists():
        return  # release zip: the generated programs are tested below
    import subprocess
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "gen_guides.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


@test
def guides_every_page_displays():
    if not (ROOT / "guides" / "guides.txt").exists():
        return
    import gen_guides
    cats = guide_data()
    for k, c in enumerate(cats, 1):
        events = [menu(9), menu(1), *(menu(i) for i in gen_guides.menu_path(k, len(cats)))]
        for t, topic in enumerate(c.topics, 1):
            events += [menu(t)] + [OK] * len(topic.pages)
        events += [menu(len(c.topics) + 1)]
        if gen_guides.menu_path(k, len(cats))[0] == 8 and len(cats) > 8:
            events += [menu(len(cats) - 7 + 1)]          # STUDY GUIDES 2 > PREVIOUS PAGE
        events += [menu(gen_guides.menu_back(len(cats))), *EXIT]
        s = Session().run(*events)
        for topic in c.topics:
            for page in topic.pages:
                for line in page:
                    assert line in s.screens(), (c.prog, topic.name, line)


@test
def guides_back_and_clear_keys():
    if not (ROOT / "guides" / "guides.txt").exists():
        return
    import gen_guides
    cats = guide_data()
    n = len(cats[0].topics[0].pages)
    assert n >= 2
    # topic 1 of guide 1: next page, back with LEFT, then CLEAR to the topic list
    s = Session().run(menu(9), menu(1), menu(1), menu(1), OK, key(LEFT), key(CLEAR), menu(len(cats[0].topics) + 1),
                      menu(gen_guides.menu_back(len(cats))), *EXIT)
    s.saw(f"1/{n} ENTER:NEXT <:BACK CLR:EXIT")
    s.saw(f"2/{n} ENTER:NEXT")
    assert s.screens().count(f"1/{n} ENTER:NEXT") == 2


# --- editor, storage, settings ---------------------------------------------------

@test
def editor_enter_all_and_save():
    s = Session().run(menu(6), menu(1), OK, menu(3), "2", "3",   # resize to 2x3
                      OK, menu(1), "1", "-2/4", "0.25", "3", "", "⁻7",
                      OK, menu(7), EXIT)
    eq(s.slot("MXA"), M([1, F(-1, 2), F(1, 4)], [3, 0, -7]))


@test
def editor_cancel_keeps_matrix():
    A = M([1, 2], [3, 4])
    s = Session(A=A).run(menu(6), menu(1), OK, menu(2), "1", "1", "99", OK, menu(8), EXIT)
    eq(s.slot("MXA"), A)


@test
def editor_rejects_bad_input():
    s = Session().run(menu(6), menu(2), OK, menu(2), "3", "1", "2", "1/0", "1.2.3", "5/", "7/3",
                      OK, menu(7), EXIT)
    eq(s.slot("MXB")[0][1], F(7, 3))
    s.saw("INVALID ENTRY")


@test
def editor_identity_copy_and_approx_entry():
    s = Session(R=M([5, 6])).run(menu(6), menu(1), OK, menu(4), "3", OK, menu(7), EXIT)
    eq(s.slot("MXA"), M([1, 0, 0], [0, 1, 0], [0, 0, 1]))
    s = Session(R=M([5, 6])).run(menu(6), menu(2), OK, menu(6), menu(3), OK, menu(7), EXIT)
    eq(s.slot("MXB"), M([5, 6]))
    s = Session().run(menu(6), menu(1), OK, menu(2), "1", "1", "√(2)", OK, menu(7), EXIT)
    assert read_slot(s.calc.lists["MXA"])[1] == 1


@test
def results_do_not_corrupt_inputs():
    A, B = M([1, 2], [3, 4]), M([5, 6], [7, 8])
    s = Session(A=A, B=B).run(menu(2), menu(4), OK, menu(1), OK, menu(8), menu(2), menu(1), OK,
                              menu(3), menu(1), OK, menu(9), menu(9), EXIT)
    eq(s.slot("MXA"), A)
    eq(s.slot("MXB"), B)


@test
def settings_toggle_steps_and_first_run_init():
    c = Calc(SRC)
    c.events = [menu(9), menu(2), menu(1), menu(5), *EXIT]
    c.run("MATRIXEV")
    assert c.lists["MXSET"][0] == 0      # first run defaults to steps on, toggled off
    eq(read_slot(c.lists["MXA"])[0], M([0, 0], [0, 0]))


@test
def approximate_mode_overflow_is_flagged():
    big = 99999
    A = M([big, 1, 0], [1, big, 1], [0, 1, big])
    s = Session(A=A).run(menu(2), menu(8), menu(2), menu(1), OK, menu(9), menu(9), EXIT)
    ref = inverse(A)
    got = s.R
    if s.R_approx:
        for gr, rr in zip(got, ref):
            for g, r in zip(gr, rr):
                assert abs(float(g) - float(r)) <= 1e-9 * abs(float(r)), (g, r)
        s.saw("APPROX")
    else:
        eq(got, ref)


@test
def approximate_entries_keep_singular_classification():
    # [[√2, 2], [1, √2]] is singular; rounding must not turn rank 1 into rank 2
    s = Session().run(menu(6), menu(1), OK, menu(1), "√(2)", "2", "1", "√(2)", OK, menu(7),
                      menu(1), menu(2), menu(1), OK, menu(7), EXIT)
    s.saw("RANK 1")
    s.saw("APPROX")
    assert s.R_approx == 1
    assert s.R[1] == [0, 0]


@test
def max_size_6x6_inverse():
    A = [[F(1, i + j + 1) for j in range(4)] for i in range(4)]  # Hilbert 4x4: exact fractions
    s = Session(A=A).run(menu(2), menu(8), menu(2), menu(1), OK, menu(9), menu(9), EXIT)
    eq(s.R, inverse(A))
    A6 = [[F((i * 7 + j * 3) % 5 - 2 + (i == j) * 6) for j in range(6)] for i in range(6)]
    s = Session(A=A6).run(menu(2), menu(8), menu(2), menu(1), OK, menu(9), menu(9), EXIT)
    eq(s.R, inverse(A6))
    s = Session(A=A6).run(menu(2), menu(8), menu(3), menu(1), OK, menu(9), menu(9), EXIT)
    eq(s.R, M([det(A6)]))


# --- randomized cross-checks against exact Fraction arithmetic ----------------

def rand_matrix(rng, m, n):
    pool = [0, 0, 1, -1, 2, -3, 5, F(1, 2), F(-2, 3), F(3, 4), 7]
    return [[F(rng.choice(pool)) for _ in range(n)] for _ in range(m)]


def engine(A, F_mode):
    c = Calc(SRC)
    c.lists["MXA"] = slot(A)
    c.reals.update(Z=D(1), V=D(0))
    c.call("EVOLOAD")
    c.reals.update(F=D(F_mode), E=c.reals["N"], L=D(0))
    c.call("EVOROW")
    m, n = int(c.reals["M"]), int(c.reals["N"])
    out = [[F(int(c.mats["I"][i][j]), int(c.mats["J"][i][j])) for j in range(n)] for i in range(m)]
    piv = [j for j in range(n) if c.lists["MXPR"][j] != 0]
    return c, out, piv


@test
def fuzz_rref_rank_det():
    import random
    rng = random.Random(2026)
    for trial in range(150):
        m, n = rng.randint(1, 5), rng.randint(1, 6)
        A = rand_matrix(rng, m, n)
        c, R, piv = engine(A, 2)
        want, wpiv = rref(A)
        assert c.reals["V"] == 0, "unexpected approximate mode"
        eq(R, want)
        eq(piv, wpiv)
        eq(int(c.reals["U"]), len(wpiv))
        # every stored fraction is in lowest terms with a positive denominator
        for i in range(m):
            for j in range(n):
                p, q = int(c.mats["I"][i][j]), int(c.mats["J"][i][j])
                assert q > 0 and F(p, q).denominator == q
        if m == n:
            c = Calc(SRC)
            c.lists["MXA"] = slot(A)
            c.reals.update(Z=D(1), V=D(0))
            c.call("EVOLOAD")
            c.call("EVODETC")
            eq(F(int(c.reals["P"]), int(c.reals["Q"])), det(A))


@test
def fuzz_inverse_and_null_space_via_menus():
    import random
    rng = random.Random(84)
    for trial in range(25):
        n = rng.randint(1, 4)
        A = rand_matrix(rng, n, n)
        s = Session(A=A).run(menu(2), menu(8), menu(2), menu(1), OK, menu(9), menu(9), EXIT)
        if det(A) != 0:
            eq(s.R, inverse(A))
        else:
            s.saw("NO INVERSE EXISTS")
        m, k = rng.randint(1, 4), rng.randint(2, 5)
        A = rand_matrix(rng, m, k)
        r = len(rref(A)[1])
        s = Session(A=A).run(menu(5), menu(8), menu(3), menu(1), *([OK] if r < k else []), menu(9), menu(9), EXIT)
        if r < k:
            eq(len(s.R[0]), k - r)
            eq(matmul(A, s.R), [[0] * (k - r)] * m)
            eq(len(rref(transpose(s.R))[1]), k - r)   # basis vectors are independent


# ------------------------------------------------------------------ runner

def main(argv):
    pat = argv[argv.index("-k") + 1] if "-k" in argv else ""
    failed = 0
    ran = 0
    for t in TESTS:
        if pat not in t.__name__:
            continue
        ran += 1
        try:
            t()
            print(f"PASS  {t.__name__}")
        except (AssertionError, TIError, Exception) as e:  # noqa: BLE001
            failed += 1
            print(f"FAIL  {t.__name__}: {type(e).__name__}: {e}")
            if "-v" in argv:
                traceback.print_exc()
    for w in sorted(WARNINGS):
        print("WARN ", w)
    print(f"\n{ran - failed}/{ran} passed, {len(WARNINGS)} screen-layout warnings")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
