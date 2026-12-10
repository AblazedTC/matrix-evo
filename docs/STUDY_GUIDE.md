# Matrix Evo study guide

The same guides are on the calculator: `MATRIXEV` → **9 GUIDES, SETTINGS, EXIT** → **1 STUDY GUIDES**. `CALC:` lines give the menu path, e.g. `4 SYSTEMS > 5 WRITE-UP` means main menu item 4, then item 5. On the calculator `>` in a row operation stands for the arrow.

_Generated from `guides/guides.txt` by `tools/gen_guides.py`._

## 1. Systems, Row Reduction

### Augmented matrix

For a system of m equations in x1..xn:

- coefficient matrix A: the numbers in front of the x's, one row per equation
- augmented matrix [A:b]: A with the right-hand sides added as a last column

Put a 0 where a variable is missing. Line the variables up in the same order in every row.

Example: 3x1 + x3 = 0 has a 0 for x2:

```text
[3 0 1 : 0]
```

CALC: 6 MATRIX EDITOR, put A = coefficients and B = right-hand side column. Or type the whole augmented matrix into A and use 4 SYSTEMS > 5 WRITE-UP > 2.

### RREF by hand, notation

Write each step with the class notation:

- scaling:  kRi > Ri
- swap:     Ri <> Rj
- replace:  kRi + Rj > Rj

(on paper draw an arrow where the calculator shows >)

CALC: 1 ROW REDUCTION > 2 RREF WITH STEPS. Turn on 9 > SETTINGS > ROW OPS: CLASS to see steps exactly in this notation. ENTER = next step, LEFT = back.

Copy every step and every matrix. Several replacements that use the same pivot row can be written as one step.

Tip: a swap that brings a 1 to the pivot spot first avoids fractions (the exam key did R1 <> R2 first). Any correct sequence of row operations gives the same RREF.

RREF rules: leading 1 in each nonzero row, zeros above and below each leading 1, leading 1s move right as you go down, zero rows at the bottom.

### Equivalent system

Each row of the RREF of [A:b] is one equation. Read it off column by column:

```text
[1 4/3 -4/3 : 0]
[0  0    0  : 1]
```

gives

```text
x1 + (4/3)x2 - (4/3)x3 = 0
0 = 1
```

A zero row [0 ... 0 : 0] gives 0 = 0 (always true; you may drop it).

A row [0 ... 0 : c] with c not 0 gives 0 = c: impossible, so NO solution.

CALC: 4 SYSTEMS > 5 WRITE-UP prints the equivalent system for you.

Sentence: "The given system is equivalent to the system ..."

### Solution set, how many

Look at the RREF of [A:b]:

- a row [0..0 : nonzero]: no solutions. Solution set is the empty set.
- else, no free variables: exactly one solution.
- else (consistent with a free variable): infinitely many.

Template (no solution): "The solution set is the empty set because of the equation 0 = 1, which cannot be satisfied by any (x1, x2, x3). The system has no solutions."

Template (unique): "The only solution is (x1,x2,x3) = (0,0,0). The system has exactly one solution."

Template (infinite): "Let t be any real number and set the free variable x3 = t. The solution set is x1 = -(1/2)t, x2 = 0, x3 = t. The system has infinitely many solutions."

CALC: 4 SYSTEMS > 5 WRITE-UP gives all of this.

### Free variables, param.

Pivot columns of A give basic variables; non-pivot columns give free variables.

1. Name each free variable with a parameter (s, t).

2. Solve each RREF equation for its basic variable.

3. Write every xj in terms of the parameters.

Vector form: x = p + s v1 + t v2. Example (Exam 2):

```text
x = s(1,-2,1,0)+t(2,-3,0,1)
```

CALC: 4 SYSTEMS > 1 SOLVE saves R = [p v1 v2]. WRITE-UP prints x1 = ..., xn = ... and the vector form. 1 ROW REDUCTION > 6 lists pivot and free columns.

### Outcomes for any b

Question type: "no matter how b is chosen, which of none / one / infinitely many can happen?" Use only rref(A), the coefficient matrix.

- pivot in every row: always consistent (never 0 = 1)
- pivot in every column: no free variables (at most one solution)
- both: exactly one solution for every b
- every row only: infinitely many for every b
- every column only: none or exactly one
- neither: none or infinitely many

CALC: 4 SYSTEMS > 6 POSSIBLE OUTCOMES.

Template: "The only possibility is a unique solution. The system is always consistent because every row of A contains a pivot. The solution is always unique because every column of A contains a pivot, so there are no free variables."

### Homogeneous Ax = 0

Ax = 0 is always consistent: x = 0 (the trivial solution) works.

- pivot in every column: only the trivial solution
- a free variable: infinitely many (nontrivial solutions exist)

A homogeneous system with more unknowns than equations always has a free variable.

CALC: 4 SYSTEMS > 3 HOMOGENEOUS, or WRITE-UP with b = 0.

### Network, traffic flow

At every node (intersection):

```text
flow in = flow out
```

Write one equation per node, move the unknowns to the left, numbers to the right. Example (node A: in x3 and 100, out x1):

```text
x3 + 100 = x1
```

which in standard form is

```text
-x1 + x3 = -100
```

Solve with 4 SYSTEMS > 5 WRITE-UP. A free variable t gives infinitely many flows, e.g. x1 = 100 + t, x2 = 70 + t, x3 = t.

If traffic must follow the arrows, every xj must be at least 0. WRITE-UP prints the range of t that does this (for one free variable), e.g. 0 is at most t.

## 2. Vectors, Span

### Vector PQ, same?

The directed segment from P to Q is the vector PQ = Q - P (end minus start).

PQ and RS represent the same vector exactly when Q - P = S - R: same length AND same direction (where they sit does not matter).

If not the same: compare lengths (norms) and directions (is one a positive multiple of the other?). Say which one fails, or both.

CALC: put the points as columns of A = [P Q R S] (3 VECTOR TOOLS > 8 MORE > 5 SEGMENTS). It prints PQ, RS, both lengths and the verdict.

Template: "Q is reached from P by going 8 units left and 2 units up, and S is reached from R in the same way. So PQ and RS represent the same vector, (-8, 2)."

Draw: arrows from P to Q and from R to S, the arrowhead at the end point.

### Adding vectors, sketch

x + y adds entries: (1,2) + (-3,1) = (-2,3).

Parallelogram picture: draw x and y from the origin. Draw a copy of y starting at the tip of x, and a copy of x starting at the tip of y. Both copies end at the same point: x + y is the diagonal from the origin to that point.

x - y is the arrow from the tip of y to the tip of x.

kx stretches x by k (k < 0 also flips it).

CALC: 3 VECTOR TOOLS > 1 U+V (u = A, v = B, a row or a column).

### Parallel or orthogonal

- parallel: y = kx for one scalar k (check that every ratio yj/xj is the same k)
- orthogonal: x.y = 0
- neither: not multiples and x.y is not 0

CALC: 3 VECTOR TOOLS > 8 MORE > 4 PARALLEL / ORTHOGONAL (u = A, v = B).

Templates:

"x and y are parallel because y = -2x."

"x and y are orthogonal because x.y = (-1)(-25) + (-2)(20) + (5)(3) = 0."

"Neither: x.y = 5 is not 0, and y is not a scalar multiple of x."

k > 0: same direction, k < 0: opposite directions.

### Linear combinations

A linear combination of v1..vk is c1v1 + ... + ckvk for scalars c1..ck (the weights).

Finding weights is solving a system: put v1..vk as the columns of A and the target as b, then solve Ax = b. The solution x lists the weights.

CALC: 3 VECTOR TOOLS > 8 MORE > 2 LINEAR COMBINATION (A's columns weighted by B).

### Is b in Span(S)?

Span(S) = all linear combinations of the vectors in S.

b is in Span(S) exactly when [v1 ... vk : b] is consistent (no row [0..0 : nonzero]).

CALC: 3 VECTOR TOOLS > 8 > 3 SPAN MEMBERSHIP (columns of A = S, B = b). If yes it gives weights.

Quick ones with no work:

- 0 is in every span: 0 = 0x1 + 0x2
- each vector of S is in Span(S): x1 = 1x1 + 0x2
- any multiple: (-3,9,-12,-6) = -3x1 + 0x2

Template: "Yes, because b is a linear combination of the vectors in S: b = -3x1 + 0x2."

### How many in a span?

If S contains at least one nonzero vector, Span(S) contains infinitely many vectors: c1x1 + c2x2 is in the span for every choice of the scalars, and different scalars give different vectors along a nonzero vector.

Only Span{0} = {0} has one vector.

Template: "There are infinitely many vectors in Span(S), because we can choose any scalars c1, c2 and form c1x1 + c2x2."

### Dot, length, distance

x.y = x1y1 + x2y2 + ... + xnyn

length (norm) = SQRT(x.x)

unit vector = x / norm(x)

distance between x and y = norm(x - y)

CALC: 3 VECTOR TOOLS: 4 DOT PRODUCT, 5 NORM AND UNIT VECTOR, 6 DISTANCE, 7 CROSS PRODUCT. Square roots are shown exactly, e.g. SQRT(19).

## 3. Matrices, Ax

### Row, column vectors

For an m x n matrix A:

```text
Rowi(A) = row i, in R^n
Colj(A) = column j, in R^m
```

Write them as vectors, e.g. Row1(A) = (2,1,2,0,2), Col1(A) = (2,3,2).

CALC: 2 MATRIX ALGEBRA > 8 MORE > 8 ROW AND COLUMN VECTORS lists them all in this notation.

### Ax two ways

Ax needs x in R^n (one entry per column of A).

Way 1, rows: entry i of Ax is Rowi(A).x (a dot product).

Way 2, columns: Ax = x1Col1(A) + x2Col2(A) + ... + xnColn(A), a linear combination of the columns with the entries of x as weights.

CALC: 2 MATRIX ALGEBRA > 5 A*X (x = B) prints both ways with every product written out, then saves Ax as R.

Show the dot products and the combination exactly as printed; that is the work the exam asks for.

### Products, inverse

AB is defined when cols of A = rows of B; entry (i,j) = Rowi(A).Colj(B). In general AB is not BA.

A is invertible when rref(A) = I. Find the inverse by row reducing [A : I] to [I : A^-1].

CALC: 2 MATRIX ALGEBRA: 4 A*B, 8 MORE > 2 INVERSE (STEPS), 3 DETERMINANT, 7 INVERTIBLE?

For 2x2: A = [a b, c d] has inverse (1/(ad-bc))[d -b, -c a] when ad - bc is not 0.

Check an inverse: A times A^-1 must be I.

### Invertible Matrix Thm.

For a square n x n A these all say the same thing (all true or all false):

- A invertible; det A not 0
- rref(A) = I; n pivots
- columns independent; columns span R^n; columns are a basis
- Ax = b has exactly one solution for every b
- N(A) = {0}; rank A = n
- T(x) = Ax is one-to-one, onto

CALC: 2 MATRIX ALGEBRA > 8 MORE > 7 INVERTIBLE?

## 4. Subspaces, Bases, Ftla

### Is H a subspace?

H is a subspace of R^n when:

1. 0 is in H

2. closed under addition: x, y in H gives x + y in H

3. closed under scalar mult.: x in H, c any real number, gives cx in H

To prove yes: take GENERAL vectors and show it. To prove no: give ONE specific counterexample.

Proof of closure (Exam 2, H = {(a,b): a,b at least 0}): "Let x = (a1,b1), y = (a2,b2) be in H. Then a1,b1,a2,b2 are at least 0, so a1+a2 and b1+b2 are at least 0. Since x+y = (a1+a2, b1+b2), x + y is in H."

Counterexample: "(2,3) is in H but -3(2,3) = (-6,-9) is not in H, so H is not closed under scalar multiplication. Therefore H is not a subspace."

Shortcuts: a span is always a subspace; N(A) and CS(A) are subspaces; a set that misses 0 (like x1 + x2 = 1) is not.

The calculator cannot do the proof, but it can check a specific counterexample (3 VECTOR TOOLS).

### Basis: count first

Every basis of R^n has exactly n vectors. So with no computation:

- more than n vectors: not a basis (dependent)
- fewer than n vectors: not a basis (cannot span)
- exactly n vectors: cannot decide yet; you must row reduce.

Templates:

"Any basis for R^2 contains exactly two vectors. Since S contains three vectors, it is not a basis for R^2."

"S contains exactly four vectors, the right number for R^4, so we cannot rule it in or out without computing."

### Is S a basis of R^n?

Put the vectors of S as the columns of A and row reduce.

S is a basis of R^n exactly when rref(A) = In (a pivot in every row and every column).

CALC: 5 SUBSPACES > 4 BASIS TEST.

Template: "Since rref(A) = I4, S is a basis for R^4." (Show A and its rref.)

### Independence

v1..vk are independent when c1v1 + ... + ckvk = 0 only for c1 = ... = ck = 0, i.e. Ax = 0 has only the trivial solution: a pivot in every column of A.

Two vectors: independent exactly when neither is a scalar multiple of the other.

More than n vectors in R^n are always dependent. A set containing 0 is dependent.

CALC: 5 SUBSPACES > 1 INDEPENDENCE. If dependent it shows weights with Ax = 0 (a dependence relation).

### Bases CS, RS, N(A)

Row reduce A (show rref(A)).

- CS(A): the pivot columns of the ORIGINAL A
- RS(A): the nonzero rows of rref(A)
- N(A): solve Ax = 0; one vector per free variable (the vectors next to s, t in the vector form)

Dimensions: dim CS = dim RS = rank = number of pivots; dim N(A) = number of free variables.

CALC: 5 SUBSPACES > 8 MORE > 1 COL, 2 ROW, 3 NULL, 5 ALL FOUR (also N(A^T)).

Write: "A basis for the column space of A is {(1,2,3), (4,5,6)} because columns 1 and 2 are the pivot columns."

### FTLA dimensions

For an m x n matrix A with rank r:

```text
dim CS(A) = dim RS(A) = r
dim CS(A) + dim N(A) = n
dim RS(A) + dim N(A^T) = m
r is at most min(m, n)
```

RS(A) = CS(A^T), and A^T has m columns.

Example, A is 8 x 10:

- dim CS = 7: dim N(A) = 10 - 7 = 3
- max dim CS = 8 (at most 8 pivots, one per row)
- dim CS = 1: dim N(A^T) = 8 - 1 = 7
- dim N(A) = 3: dim RS = 10 - 3 = 7

CALC: 5 SUBSPACES > 8 MORE > 8 FTLA DIMENSIONS: enter m, n and the known value; it prints every dimension and the reason.

### Rank, nullity, names

Class notation: CS(A), RS(A), N(A), N(A^T). The calculator prints COL(A), ROW(A), NUL(A), NUL(AT): the same spaces.

rank A = number of pivots, nullity = dim N(A) = number of free variables, rank + nullity = n (number of columns).

CALC: 5 SUBSPACES > 6 RANK AND NULLITY, 5 DIMENSION, 8 MORE > 6 RANK-NULLITY CHECK.

## 5. Vector Spaces (M, P, Seq)

### Coordinate vectors

Turn each vector into a column of numbers, then use the R^n tools.

- matrix [a b, c d]: (a,b,c,d), read row by row
- polynomial a0+a1x+a2x^2: (a0,a1,a2)

Put one vector per column of A. Independence, span, basis and coordinates in M2x2 or Pn become the same questions in R^4 or R^(n+1).

CALC: 5 SUBSPACES > 8 MORE > 7 VECTOR SPACES > 2 MATRIX TO [M]E.

### Two vectors indep.?

Two vectors (matrices, polynomials, sequences) are linearly independent exactly when neither one is a scalar multiple of the other.

Template: "The set {A, B} is linearly independent because neither matrix is a scalar multiple of the other."

Three or more: use the coordinate vectors and 5 SUBSPACES > 1 INDEPENDENCE.

### Is C in Span{A,B}?

Solve x1A + x2B = C. Compare entries: each entry gives one equation. Example: A = [3 0, 1 3], B = [1 -1, 2 0], C = [-5 2, -5 -3] gives

```text
3x1 +  x2 = -5
      -x2 =  2
 x1 + 2x2 = -5
3x1       = -3
```

Augmented matrix columns = [A]E, [B]E, [C]E. Row reduce: consistent means C is in the span, and the solution gives the weights.

CALC: put (3,0,1,3) and (1,-1,2,0) as columns of A, B = (-5,2,-5,-3), then 5 SUBSPACES > 7 COORDINATES [X]B gives (-1,-2): C = -1A + (-2)B.

Write the 4 equations, the augmented matrix and its rref.

### [C]B and dimension

If B = {A, B} is an ordered basis and C = x1A + x2B, the coordinate vector is [C]B = (x1, x2), the weights in order.

dim Span{A,B} = 2 = the number of vectors in a basis.

Going back: [c]B = (1,2) means c = 1a + 2b; compute it.

CALC: 5 SUBSPACES > 7 COORDINATES [X]B.

### Sequences R^infinity

Vectors are infinite lists (a1,a2,a3,...). Work entry by entry.

a = (1,0,1,0,..), b = (0,1,0,1,..):

- independent: neither is a multiple of the other
- c with [c]B = (1,2): c = 1a + 2b = (1,2,1,2,1,...)

Is d = (1,2,3,4,5,...) in Span{a,b}? x1a + x2b = (x1,x2,x1,x2,...) must equal d: entry 1 says x1 = 1, entry 3 says x1 = 3. Contradiction, so no.

CALC: enter the first 6 entries as columns (A = [a b], B = d) and use 3 VECTOR TOOLS > 8 > 3 SPAN MEMBERSHIP. A contradiction in the first entries already proves NOT in the span. "Yes" from finite entries needs the pattern argument too.

### Polynomials Pn

p(x) = a0 + a1x + ... + anx^n has coordinates (a0, a1, ..., an) in the standard basis {1, x, ..., x^n}. dim Pn = n + 1.

CALC: columns of A = coefficient lists; 5 SUBSPACES > 1 INDEPENDENCE, 4 BASIS TEST, 7 COORDINATES. 8 MORE > 7 > 3 COLUMNS AS POLYNOMIALS reads columns back as p(x).

## 6. Linear Transformations

### Show T is NOT linear

T is linear when T(x + y) = T(x) + T(y) and T(cx) = cT(x) for all x, y, c. Then also T(0) = 0.

To show NOT linear, find one violation. Look for an input that is a combination of others:

(6,8) = (1,2) + (5,6).

"If T were linear, T(6,8) = T(1,2) + T(5,6) = (3,4) + (7,8) = (10,12). But T(6,8) = (9,10), so T is not a linear transformation."

Other quick checks: T(0) not 0; a formula with x^2, xy, |x| or a constant term (x1 + 1).

CALC: 7 TRANSFORMS > 8 LINEAR? T FROM DATA: inputs = columns of A, outputs = columns of B. It finds the contradiction and writes it out.

### Standard matrix of T

A = [T(e1) T(e2) ... T(en)]: column j is the image of ej.

From a formula: plug in ej, or read the coefficient of xj in each output entry. T(x1,x2) = (x1/2 + x2/2, x1/2 + x2/2) gives

```text
A = [1/2 1/2]
    [1/2 1/2]
```

Show T(e1) = (1/2,1/2) and T(e2) = (1/2,1/2).

Given T on other inputs (not the ei), 7 TRANSFORMS > 8 LINEAR? T FROM DATA also builds the standard matrix when the inputs span R^n.

T: R^n to R^m gives an m x n matrix.

### Computing T(x) = Ax

T(x) = Ax = x1Col1(A) + ... (a combination of the columns). Show the combination:

T(2,1) = 2(4,5) + 1(3,4) = (11,14).

CALC: 7 TRANSFORMS > 1 IMAGE T(X) (x = B), or 2 MATRIX ALGEBRA > 5 A*X for the work in both ways.

Two different inputs with the same output (T(4,2) = T(2,4) = (3,3)) prove T is NOT one-to-one.

### Range and kernel

Range(T) = CS(A): pivot columns of A, write Range(T) = Span{...}.

ker(T) = N(A): solve Ax = 0, write ker(T) = Span{...}.

dim Range + dim ker = n.

CALC: 7 TRANSFORMS > 2 RANGE AND KERNEL (shows dims, then bases).

Example: A = [1/2 1/2, 1/2 1/2], rref = [1 1, 0 0]. Range(T) = Span{(1/2,1/2)} = Span{(1,1)}. x1 + x2 = 0 with x2 = t free gives ker(T) = Span{(-1,1)}.

Any nonzero multiple of a basis vector spans the same line.

### One-to-one and onto

T(x) = Ax, A is m x n:

- one-to-one: pivot in every column (ker T = {0}, no free variables)
- onto R^m: pivot in every row (Range T = R^m)

CALC: 7 TRANSFORMS > 3 ONTO / ONE-TO-ONE.

Template: "Since every row of A has a pivot, T maps R^4 onto R^2. Since not every column has a pivot, T is not one-to-one."

n > m: never one-to-one. n < m: never onto.

### Inverse transformation

T is invertible when A is square and invertible (rref A = I). The matrix of T^-1 is A^-1, from [A : I] to [I : A^-1].

T^-1(y) = A^-1 y; check: T(T^-1(y)) = y.

CALC: 7 TRANSFORMS > 3 ONTO / ONE-TO-ONE shows A^-1 when T is invertible. Then put A^-1 in A (editor, COPY FROM R) and use 1 IMAGE to get T^-1(y).

"T is invertible because A is invertible: [A : I2] row reduces to [I2 : A^-1]."

"Yes, they check out: since T(2,1) = (11,14), it must be that T^-1(11,14) = (2,1)."

### Rotation, projection

Find A from where e1, e2 go:

- rotate 90 deg CCW: e1 to (0,1), e2 to (-1,0): A = [0 -1, 1 0]
- rotate by angle a: [cos a  -sin a, sin a  cos a]
- project onto x2 axis: e1 to 0, e2 to e2: A = [0 0, 0 1]
- project onto x1 axis: [1 0, 0 0]
- reflect in x1 axis: [1 0, 0 -1]
- reflect in line x2 = x1: [0 1, 1 0]

CALC: 7 TRANSFORMS > 6 STANDARD MATRICES R^2.

### Composition, AB vs BA

Doing S first, then T, has matrix AT*AS (the right factor acts first).

Usually AB and BA differ. To explain with geometry, follow one vector: e1 projected onto the x2 axis gives 0, then rotating gives 0. Rotating e1 first gives (0,1), then projecting gives (0,1). Different results, so the matrices differ.

CALC: A = AT, B = AS, 7 TRANSFORMS > 5 COMPOSITION. For square matrices it also tells you whether AT*AS = AS*AT and prints the other product.

Example: A90 AP = [0 -1, 0 0], AP A90 = [0 0, 1 0].

## 7. Orthogonality (Ch 9)

### Orthogonal sets

S = {v1..vk} (nonzero vectors) is an orthogonal set when vi.vj = 0 for every pair i not j. Check every pair.

Orthonormal: orthogonal AND every vector has length 1.

An orthogonal set is linearly independent, so it is an orthogonal basis for Span(S); k = n vectors in R^n give an orthogonal basis of R^n.

CALC: 8 CH 9 > 1 ORTHOGONAL SET TEST (vectors = columns). It prints every vi.vj and vi.vi.

A single nonzero vector is an orthogonal set. A set containing 0 is not (the definition needs nonzero vectors).

Normalize to get an orthonormal basis: ui = vi / norm(vi). CALC: 8 > 2 NORMALIZE, e.g. u1 = (1/SQRT(3))(1,1,1).

### Coordinates, orthog.

If {v1..vk} is an ORTHOGONAL basis of H and x is in H:

```text
x = c1v1 + ... + ckvk
ci = (x.vi)/(vi.vi)
```

Orthonormal: ci = x.ui. No row reduction needed.

CALC: 8 CH 9 > 3 COORDS (basis = columns of A, x = B). It shows each ci = (x.vi)/(vi.vi) and checks that the combination gives x back.

Confirm by computing c1v1 + ... + ckvk = x.

### Projection onto a line

L = Span{v}, v not 0:

```text
proj_v x = ((x.v)/(v.v)) v
```

z = x - proj_v x is orthogonal to v (check z.proj = 0).

Closest point on L to the point x: proj_v x. Distance from x to L: norm(x - proj_v x).

Line given as ax + by = 0: a direction is v = (-b, a); e.g. 3x + 2y = 0 has v = (-2, 3).

Parallel v's give the same projection (proj along (-2,3) = proj along (4,-6)).

CALC: A = v (one column), B = x, 8 CH 9 > 4 PROJECT. It prints the coefficient, xH = projection, z, the check and the distance as an exact square root.

### Gram-Schmidt

From a basis v1..vk of H build an orthogonal basis:

```text
u1 = v1
u2 = v2 - c21 u1
u3 = v3 - c31 u1 - c32 u2
```

where cji = (vj.ui)/(ui.ui), the projection coefficient of vj on ui.

Then Span{u1..uj} = Span{v1..vj} at every step.

Why is {v1, v2} a basis but not orthogonal? Independent (neither is a multiple of the other) so a basis of its span; v1.v2 is not 0 so not orthogonal.

CALC: vectors as columns of A, 8 CH 9 > 5 GRAM-SCHMIDT: every coefficient and every uj, then the basis scaled to whole numbers (any nonzero multiple of a uj may replace it).

### Projection onto H

With an ORTHOGONAL basis v1..vk of H:

```text
projH x = c1v1 + ... + ckvk
ci = (x.vi)/(vi.vi)
```

x = xH + z with xH = projH x in H and z = x - xH orthogonal to every vector in H. This pair is unique.

Not orthogonal? Run Gram-Schmidt first (the formula needs an orthogonal basis).

Check: z.vi = 0 for each basis vector.

CALC: columns of A = basis of H, B = x, 8 CH 9 > 4 PROJECT. Gram-Schmidt is done for you if needed. R = [xH z].

### Complement H perp

H perp = all vectors orthogonal to every vector of H. It is enough to be orthogonal to a basis of H.

If H = Span{columns of A}: H perp = N(A^T). Solve A^T x = 0.

If H = RS(A): H perp = N(A).

dim H + dim H perp = n; H and H perp meet only in 0; (H perp) perp = H.

Decompose x = xH + xHperp: xH = projH x, xHperp = x - xH. Or project onto H perp with its own orthogonal basis; the two parts add to x.

CALC: 8 CH 9 > 6 COMPLEMENT (basis of N(A^T)), then 4 PROJECT for the split.

### Ch 9 proofs, why

x parallel to v gives proj_v x = x. Write: x = cv for a scalar c, so

```text
proj_v x = ((cv.v)/(v.v))v
  = c(v.v)/(v.v) v = cv = x
```

Orthogonal nonzero set is independent. Write: if c1v1 + ... + ckvk = 0, dot with vi: the vj.vi terms are 0, leaving ci(vi.vi) = 0. vi.vi > 0, so every ci = 0.

Range of PH(x) = projH x is H: every projection is in H and PH(h) = h. Kernel is H perp: projH x = 0 exactly when x.ui = 0 for every orthogonal basis vector of H.

proj_v is linear: (x+y).v = x.v + y.v and (cx).v = c(x.v), so proj_v(x+y) = proj_v x + proj_v y and proj_v(cx) = c proj_v x.

H perp is a subspace: 0.h = 0, and if x.h = 0 and y.h = 0 then (x+y).h = 0 and (cx).h = 0.

projH x does not depend on the orthogonal basis: xH is the unique vector of H with x - xH orthogonal to H.

ci = (x.vi)/(vi.vi) only rebuilds x when x is in Span(S), otherwise the sum is projH x.

n orthogonal nonzero vectors in R^n are a basis of R^n.

FTLA: (RS(A)) perp = N(A), (CS(A)) perp = N(A^T).

### Least squares

When Ax = b has no solution, a least-squares solution minimizes norm(b - Ax). It solves the normal equations

```text
A^T A x = A^T b
```

Then Ax is the projection of b onto CS(A).

CALC: A, B = b, 8 > 7 LEAST SQUARES shows [A^T A : A^T b] and solves it.

## 8. Random Walks (10.2)

### Walks, p(t)

Nodes 1..n. At each time step the walker moves by the rules (some moves chosen at random).

p(t) = location probability vector: entry i = probability of being at node i at time t. Entries are in [0,1] and add to 1.

Start at node 3: p(0) = (0,0,1) = e3.

p(t+1) = A p(t), so

```text
p(1) = A p(0)
p(2) = A p(1) = A^2 p(0)
p(t) = A^t p(0)
```

T(p) = Ap is the linear transformation of the walk.

CALC: 8 > 8 RANDOM WALKS > 3 P(T): start node (or ENTER to use p(0) = B) and t.

### Transition matrix A

Colj(A) = T(ej) = where you go FROM node j: entry (i,j) = probability of walking from node j to node i.

Every column has entries in [0,1] and sums to 1. A diagonal entry (j,j) = probability of staying at node j.

Example: 1 stays, 2 goes to 1 or 3 (coin), 3 goes to 2 or stays (coin):

```text
A = [ 1  1/2   0  ]
    [ 0   0   1/2 ]
    [ 0  1/2  1/2 ]
```

Rat that is always moving with 3 exits: 1/3 to each.

CALC: 8 > 8 > 1 BUILD A: type the nodes reachable from each node (e.g. 246), ENTER for equal chances.

### Rules, diagram from A

Read A column by column: Colj = the moves out of node j.

Rule template: If you are at node 2, then you walk to node 1 with probability 1/2 and to node 3 with probability 1/2.

Diagram: one circle per node, an arrow j to i labelled with entry (i,j) when it is not 0, a loop on j for a stay.

A column e_j (entry (j,j) = 1): node j is absorbing (once there you stay).

A = I: nobody ever moves. A permutation matrix: no randomness, each node has exactly one next node.

CALC: 8 > 8 > 2 CHECK A writes every rule in words, checks the column sums and names absorbing nodes.

### Computing p(1), p(2)

By hand: p(1) = A p(0) = the column of A for the start node. Then p(2) = A p(1) as a linear combination of the columns of A with weights p(1).

Answer sentence: At time t = 2 the probability of being at node 1 is 1/4 (25 percent), node 2 is 1/4 and node 3 is 1/2.

Most likely node at time t: the largest entry of p(t).

Time units: if one move takes 30 seconds, 60 seconds is t = 2 and 5 minutes is t = 10.

CALC: 8 > 8 > 3 gives p(t) exactly with each entry as a decimal and the most likely node. 4 TABLE lists p(0) .. p(t).

### Earliest, shortest t

Earliest t with pi(t) at least a level (e.g. 90 percent): compute p(t) for t = 1, 2, ... until entry i reaches the level.

Shortest possible time to reach node i: the first t with pi(t) not 0 (the fewest arrows along a path). The chance of making it that fast is pi(t) at that t.

Low or high chance of the shortest route? Multiply the probabilities along the shortest path(s) and add over the paths.

CALC: 8 > 8 > 5 FIRST T: start node, node i, level (.9) or 0 for the shortest time. Shows t, pi(t) and p(t).

### Long run, steady state

A steady state p has Ap = p with entries adding to 1: solve (A - I)p = 0 together with p1 + ... + pn = 1.

For most walks p(t) approaches it for any start. With an absorbing node the walker ends there.

Exceptions: a cycle 1 to 2 to 3 to 4 to 1 just repeats (p(4) = p(0)), and several absorbing nodes give a long run that depends on the start.

Coin flipping: A = [1/2 1/2 / 1/2 1/2], so p(t) = (1/2, 1/2) for every t at least 1: the 578th flip is tails with probability 1/2 no matter what came before.

CALC: 8 > 8 > 6 LONG RUN solves it, or use 3 P(T) with a large t.

## 9. Exam Tips, Tool Map

### Writing full answers

Never just "yes" or "no". Every answer:

1. states the conclusion in a full sentence,

2. names the reason (pivots, a dot product, a theorem),

3. shows the matrices the calculator gave you (original and rref).

Use the class notation: Row1(A), Col1(A), CS(A), RS(A), N(A), [x]B, projH x.

Phrases that earn credit:

"because every column of A has a pivot"

"because rref(A) = I4"

"because x.y = 0"

"because y = -2x"

"by the FTLA, dim CS(A) + dim N(A) = n"

"because neither is a scalar multiple of the other"

### Entering data fast

MATRIX EDITOR > A > ENTER ALL CELLS, row by row. Fractions as 4/3, decimals become exact (1.5 is 3/2).

Vectors: a 1 x n or n x 1 matrix. Several vectors: one per COLUMN of A.

A = coefficients, B = right side or x.

Results go to R; COPY FROM R puts a result into A or B for the next step.

### Exam 1 map

- PQ vs RS: 3 > 8 > 5 SEGMENTS
- x + y: 3 > 1
- parallel/orthogonal: 3 > 8 > 4
- span membership, weights: 3 > 8 > 3
- rref with steps: 1 > 2 (class notation in settings)
- equivalent system, solution set, count: 4 > 5 WRITE-UP
- outcomes for any b: 4 > 6

### Exam 2 map

- Row/Col vectors: 2 > 8 > 8
- Ax two ways: 2 > 5
- basis count rule: guide 4
- basis test: 5 > 4
- subspace (closure): guide 4
- CS, RS, N bases: 5 > 8 > 5
- FTLA dimensions: 5 > 8 > 8
- traffic flow: 4 > 5 WRITE-UP

### Exam 3 map

- not linear: 7 > 8 LINEAR? T FROM DATA
- M2x2 independence, span, [C]B: 5 > 7 COORDINATES (guide 5)
- sequences: guide 5
- standard matrix, T(x): 7 > 1, guide 6
- range, kernel: 7 > 2
- onto, one-to-one, inverse: 7 > 3
- rotation, projection: 7 > 6
- AB vs BA: 7 > 5

### Ch 9, 10.2 map

- orthogonal set, orthonormal: 8 > 1, 8 > 2
- coords in orthog. basis: 8 > 3
- projection on line or H, distance, x = xH + z: 8 > 4
- Gram-Schmidt: 8 > 5
- H perp: 8 > 6
- least squares: 8 > 7
- random walks: 8 > 8 (build A, rules, p(t), table, earliest time, long run)
- proofs and why: guide 7

### Reading results

Result screens show the matrix and save it as R (SAVED AS R). Use the arrow keys when MORE is shown.

APPROX means a decimal was involved (square roots or huge numbers); otherwise every answer is an exact fraction.

Text screens pause after 9 lines: press ENTER to continue.

SQRT(19) means the square root of 19.

## 10. How To: Span, Spaces

### Setup: enter, columns

Enter a matrix: 6 MATRIX EDITOR > A or B > ENTER > 3 RESIZE (rows, cols) > ENTER > 1 ENTER ALL CELLS (across each row, ENTER after each) > ENTER > 7 SAVE.

Negatives: the (-) key. Fractions: 4/3.

Any vector becomes a column:

- R^n: as it is.
- Matrices: read across the rows, [a b, c d] becomes (a,b,c,d).
- Polynomials: the coefficients, 3 + 2t - t^2 becomes (3,2,-1). Put 0 for a missing power.
- Sequences: the first 6 or so terms.

Use the same order for every vector in the problem.

### Is v in the span?

A = the spanning vectors as columns, side by side. B = the vector v you test.

CALC: 4 SYSTEMS > 5 WRITE-UP > 1 [A:B] shows the augmented matrix and its rref (your work).

Shortcut: 3 VECTORS > 8 MORE > 3 SPAN MEMBERSHIP.

Read the result:

- A row 0 ... 0 1 (0 = 1), NONE: v is NOT in the span.
- A solution x1, x2, ...: v IS in the span, v = x1v1 + x2v2 + ... (the weights; for a basis they are [v]B).
- Infinitely many: v is in the span, the set is dependent.

Why: v in the span means weights with x1v1 + x2v2 + ... = v exist, which is the system Ax = v.

Write (yes): v is in Span{...} because x1v1 + x2v2 = v has the solution x1 = __, x2 = __, so v = __v1 + __v2.

Write (no): v is not in Span{...} because the system is inconsistent: its augmented matrix reduces to a row [0 ... 0 1], 0 = 1.

### Matrices, polynomials

Setup once: calculator A = each given matrix or polynomial as a column. Calculator B = the one you test (C).

The calculator's A and B are NOT the exam's A and B.

Exam 3:

```text
A = [3 0, 1 3]
B = [1 -1, 2 0]
C = [-5 2, -5 -3]
```

give

```text
calc A = [3  1]
         [0 -1]
         [1  2]
         [3  0]
calc B = (-5,2,-5,-3)
```

Independent? 5 SUBSPACES > 1 INDEPENDENCE > A: yes when every column has a pivot (rank = number of vectors).

Two vectors: independent because neither is a scalar multiple of the other.

Dimension of the span: 5 SUBSPACES > 2 SPAN > A (= number of pivot columns). Write: dim = 2 because the basis {A, B} has two vectors.

C in the span? 4 SYSTEMS > 5 WRITE-UP > 1 [A:B] (see Is v in the span?). Exam 3: rref [1 0 -1, 0 1 -2, 0 0 0, 0 0 0], so C = -1A + (-2)B.

[C]B: 5 SUBSPACES > 7 COORDINATES [X]B, the same weights in basis order: [C]B = (-1,-2).

### Sequences R^infinity

A = the first 6 terms of each basis sequence as columns. Exam 3: a = (1,0,1,0,...), b = (0,1,0,1,...):

```text
A = [1 0, 0 1, 1 0,
     0 1, 1 0, 0 1]
```

ENTER ALL CELLS: 1 0 0 1 1 0 0 1 1 0 0 1.

Build c from [c]B = (k1,k2): B = (k1,k2), 2 ALGEBRA > 5 A*X. The 2nd screen shows k1COL1(A)+k2COL2(A) = (...).

Write: c = 1a + 2b = (1,0,1,...) + 2(0,1,0,...) = (1,2,1,2,1,...). Add the ... yourself.

Is d in the span? B = the first 6 terms of d, then 4 SYSTEMS > 5 WRITE-UP > 1 [A:B].

NONE (0 = 1): d is not in Span{a, b}. Name two entries that conflict, e.g. entry 1 needs x1 = 1 but entry 3 needs x1 = 3.

A no from a few terms is a full proof. A yes needs words: why the same weights work for every term.

## 11. How To: Transforms

### T not linear (data)

A = the inputs as columns, B = the outputs as columns in the SAME order.

CALC: 7 TRANSFORMS > 8 LINEAR? T FROM DATA. It finds an input that is a combination of others (x3 = x1 + x2) or a zero input with a nonzero output.

Write: A linear T must satisfy T(x + y) = T(x) + T(y). Since x3 = x1 + x2, linearity would give T(x3) = T(x1) + T(x2) = (__). But T(x3) = (__), so T is not linear.

Formula test: T(0) must be 0. A constant term, a square or a product of variables means not linear.

No conflict and the inputs span R^n: it gives the standard matrix (saved as R).

### Matrix of T, formula

T: R^n to R^m gives an m x n matrix.

Column j of A = T(ej): plug e1 = (1,0,..), e2 = (0,1,..), ... into the formula.

Faster: row i of A = the coefficients of x1, x2, ... in output entry i (0 for a missing one).

Exam 3: T(x1,x2) = (x1/2 + x2/2, x1/2 + x2/2). T(e1) = (1/2,1/2), T(e2) = (1/2,1/2), so A = [1/2 1/2, 1/2 1/2].

Write: T(e1) = (__), T(e2) = (__). The columns of A are T(e1) and T(e2), so A = [__].

Check: B = a test input, 7 > 1 IMAGE T(X) must match the formula.

R^2 rotation, reflection, projection, dilation, shear: 7 > 6 STANDARD MATRICES builds A.

### T from T(e1)..T(en)

The given outputs ARE the columns: column j of A = T(ej), written top to bottom. Nothing to compute.

Exam 3: T(e1) = (0,0), T(e2) = (-3,-3), T(e3) = (3,-1), T(e4) = (0,0):

```text
A = [0 -3  3 0]
    [0 -3 -1 0]
```

Why: x = x1e1 + ... + xnen, so T(x) = x1T(e1) + ... + xnT(en) = Ax (Ax is the same combination of the columns).

Check: B = e2, 7 > 1 IMAGE T(X) gives T(e2) back.

Write: Since T is linear, T(x) = x1T(e1) + ... + xnT(en) = Ax where the columns of A are T(e1), ..., T(en), so A = [__].

### Images, 1-1, onto

Images: B = the inputs as columns. 2 ALGEBRA > 4 A*B gives them all (column j = T(input j)). One input: 7 > 1 IMAGE T(X).

Pictures: arrows from the origin to each input and its image.

7 TRANSFORMS > 3 ONTO / ONE-TO-ONE > A.

- Onto R^m: a pivot in every row (rank = m).
- One-to-one: a pivot in every column (rank = n), ker T = {0}.
- Quick no: more rows than columns cannot be onto. More columns than rows cannot be one-to-one.
- Two different inputs with the same output: not one-to-one.

rref as work: 1 ROW REDUCTION > 2 RREF WITH STEPS > A.

Write: Every row of A has a pivot, so T maps R^n onto R^m. / Not every column of A has a pivot (columns __ have none), so T is not one-to-one.

### Range and kernel

CALC: 7 TRANSFORMS > 2 RANGE AND KERNEL > A, then ENTER through: the dimensions, a basis of ker T (FREE: lists the free variables), a basis of Range T (the pivot columns of A).

rref as work: 1 ROW REDUCTION > 2 RREF WITH STEPS > A.

Range basis = pivot columns of the ORIGINAL A, not of the rref. One kernel vector per free variable. Kernel only 0: ker T = {0} and T is one-to-one.

Exam 3: rref [1 1, 0 0], Range(T) = Span{(1/2,1/2)} = Span{(1,1)}, ker(T) = Span{(-1,1)}.

Write: rref(A) = [__]. The pivot columns of A are a basis for Range(T) = CS(A), so Range(T) = Span{__}. The rref gives __ with __ free, so every x in ker(T) is t(__) and ker(T) = Span{__}.

### Invertible T, T^-1

T(x): B = x, 2 ALGEBRA > 5 A*X. The 2nd screen shows x1COL1(A) + x2COL2(A) = ... (your work).

Invertible? 2 ALGEBRA > 8 MORE > 2 INVERSE (STEPS): [A : I] row reduces to [I : A^-1], saved as R. Or 7 > 3 ONTO / ONE-TO-ONE says INVERTIBLE.

Write: T is invertible because A is invertible: [A : I] reduces to [I : A^-1]. The matrix of T^-1 is A^-1 = [__].

NO INVERSE: T is not invertible because rref(A) is not I (a column has no pivot). Only square A can be invertible.

T^-1(y): 6 EDITOR > A > ENTER > COPY FROM A/B/R > R > SAVE puts A^-1 in A. B = y, then 2 > 5 A*X.

Check: if T(x) = y then T^-1(y) = x. Write: Yes. T(2,1) = (11,14), so T^-1 sends (11,14) back to (2,1), and it does.

Exam 3: A = [4 3, 5 4], A^-1 = [4 -3, -5 4].

### AB vs BA, commute

T o S = do S first, then T. Its matrix is AT AS (the right factor acts first).

Geometry (no matrices): follow e1 (or e2) through both orders, one step at a time. Different end vectors: different maps, so AT AS is not AS AT. Draw both paths.

Exam 3: project onto x2 axis then rotate 90: e1 to 0 to 0. Rotate then project: e1 to (0,1) to (0,1). Different, so A90 AP is not AP A90.

Matrices: see guide 6 > Rotation, projection, or 7 > 6 STANDARD MATRICES: rotation asks COS and SIN (90: 0 and 1), reflect/project ask a direction D (x2 axis: (0,1)).

Move R into A or B: 6 EDITOR > A > ENTER > COPY FROM A/B/R > R > SAVE.

A = the map done SECOND, B = the one done FIRST, then 7 > 5 COMPOSITION: both products and ORDER MATTERS, or HERE AT*AS = AS*AT.

Equal: two rotations always commute, and a dilation commutes with everything.

## 12. How To: Ch 9

### Dot product work

Dot product: multiply matching entries, then add.

```text
(1,2,-1).(3,-1,1)
= 1(3)+2(-1)+(-1)(1)
= 3 - 2 - 1 = 0
```

The calculator writes every product out (copy it as work): 3 VECTORS > 4 DOT PRODUCT, and every screen of menu 8 CH 9.

Orthogonal set? A = the vectors as columns, 8 CH 9 > 1 ORTHOGONAL SET TEST > A. It shows every vi.vj and vi.vi.

Write: v1.v2 = 1(3) + 2(-1) + (-1)(1) = 0, so S is an orthogonal set (check every pair).

### Weights, orthog. basis

For an ORTHOGONAL basis, no row reduction:

```text
ci = (x.vi)/(vi.vi)
```

CALC: A = v1, v2, ... as columns, B = x. 8 CH 9 > 3 COORDS shows x.vi, vi.vi and each ci, then the check.

EXACTLY, SO [X]B = C: x is in the span and these are the weights.

X IS NOT IN SPAN: the weights do not rebuild x. Then c1v1 + ... is projH x instead.

Not orthogonal: use Is v in the span? (row reduce) instead.

Write: Since S is an orthogonal basis, ci = (x.vi)/(vi.vi): c1 = __, c2 = __, c3 = __. So x = __v1 + __v2 + __v3. Check: (add them up) = x.

Exam 4: x = (6,1,-2), S = {(1,1,1), (1,-2,1), (1,0,-1)}: c = 5/3, 1/3, 4.

### Projection on a line

proj_v x = ((x.v)/(v.v)) v, z = x - proj_v x.

CALC: A = v (one column), B = x, 8 CH 9 > 4 PROJECT. XH = proj_v x = the closest point on the line, Z, CHECK Z.XH = 0, DIST = NORM(Z) = the distance.

Line ax + by = 0: v = any point on it except 0. Solve for y, plug in x = 1: 3x - y = 0 gives y = 3x, so v = (1,3).

Fraction? 2x + 3y = 0: x = 3 gives v = (3,-2). Shortcut: v = (-b, a).

Point P = (p1,p2) becomes x = (p1,p2).

Write: proj_v x = (__/__)(__) = (__). z = x - proj_v x = (__), and z.proj_v x = __ = 0, so z is orthogonal to proj_v x.

Closest point: L is parallel to v = (__). proj_v x = (__), so the closest point on L to P is (__), and the distance is norm(z) = SQRT(__).

A parallel w = cv gives the same projection (same line, the c cancels).

### Projection onto H

A = the basis of H as columns, B = x. 8 CH 9 > 4 PROJECT: each x.vi, vi.vi and ci, then Z.VI = 0 for every basis vector, XH, Z and the distance.

Not orthogonal: Gram-Schmidt runs first (the formula needs an orthogonal basis).

```text
xH = (x.u1/u1.u1)u1
   + (x.u2/u2.u2)u2
```

Write: xH = projH x = (__)u1 + (__)u2 = (__), z = x - xH = (__). Check: z.u1 = 0 and z.u2 = 0, so z is orthogonal to H. The distance from x to H is norm(z).

Another orthogonal basis of H: put it in A, keep B, PROJECT again. XH must be the same (the weights change).

Write: Using C, projH x = (__), the same xH. The projection does not depend on which orthogonal basis of H is used.

Exam 4: u1 = (1,1,0,1), u2 = (1,-1,1,0), x = (5,1,2,0): xH = (4,0,2,2), z = (1,1,0,-2), distance SQRT(6).

### H perp: dim, basis

H perp (read H perp) = every vector orthogonal to all of H. Enough: dot product 0 with each basis vector.

dim H + dim H perp = n.

CALC: A = the basis of H as columns, 8 CH 9 > 6 COMPLEMENT: the dimension, then a basis (saved as R). Clear fractions by multiplying.

rref as work: enter the basis vectors of H as ROWS, 1 ROW REDUCTION > 2 RREF WITH STEPS.

Write: dim H perp = n - dim H = __. y is in H perp when y.u1 = 0 and y.u2 = 0, the null space of [u1, u2] (rows). Its rref is [__], so __ with __ free, giving the basis {__}.

H = a line in R^2: H = Span{(a,b)} gives H perp = Span{(-b,a)}. (2,1) gives (-1,2).

Write: (x1,x2).(a,b) = 0 means ax1 + bx2 = 0, so every solution is a multiple of (-b,a).

The z from a projection onto H is always in H perp.

### Split x = xH + xHperp

Way 1, two projections: A = basis of H, B = x, 8 > 4 PROJECT: XH and Z = xHperp. For projHperp x as its own projection: A = basis of H perp, PROJECT again.

Check: the two parts add to x.

Way 2, augmented matrix: A = [basis of H, basis of H perp] as columns, B = x, 4 SYSTEMS > 5 WRITE-UP > 1 [A:B]. The weights on the H vectors build xH, the rest build xHperp.

Why: the two bases together are a basis of R^n.

Exam 4: H = Span{(2,1)}, x = (3,4). projH x = (10/5)(2,1) = (4,2), projHperp x = (5/5)(-1,2) = (-1,2), sum (3,4).

Augmented: [2 -1 3, 1 2 4] reduces to [1 0 2, 0 1 1], so xH = 2(2,1) and xHperp = 1(-1,2).
