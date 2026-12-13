"""Ornaments of the test piece, drawn from its subject: quadratic functions and the points of gradient descent."""

RHO = -0.75   # factor of one step: the points change sides and come closer to the minimum


def ground():
    X = lambda x: 50 + x / 1.6 * 44
    Y = lambda y: 92 - y / 2.4 * 84
    xs = [-1.6 + 3.2 * i / 60 for i in range(61)]
    thin = [[(X(x), Y(0.5 * a * x * x)) for x in xs] for a in (0.25, 0.5, 0.9, 1.5, 2.5, 4.2, 7.5, 14.0)]
    x, path = 1.5, []
    for _ in range(9):                      # the points of gradient descent on the curve with a = 0.9
        path.append((X(x), Y(0.45 * x * x)))
        x *= RHO
    return {"thin": thin, "thick": [path]}


def headpiece_cell():
    pts = [(-24 + 6 * i, -12 * RHO ** i) for i in range(9)]
    upper = [(-24 + 48 * t / 20, -12 * 0.75 ** (8 * t / 20)) for t in range(21)]
    lower = [(x, -y) for x, y in upper]
    return {"w": 56, "h": 26, "thin": [upper, lower], "thick": [pts]}
