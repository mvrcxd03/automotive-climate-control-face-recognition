def trapmf(x, a, b, c, d):
    # in afara trapezului
    if x < a or x > d:
        return 0.0
    # platoul de sus
    elif b <= x <= c:
        return 1.0
    # rampa din stanga
    elif a <= x < b:
        return (x - a) / (b - a) if b != a else 1.0
    # rampa din dreapta
    elif c < x <= d:
        return (d - x) / (d - c) if d != c else 1.0
    else:
        return 0.0


def trimf(x, a, b, c):
    if x <= a or x >= c:
        return 0.0
    elif a < x < b:
        return (x - a) / (b - a)
    elif b < x < c:
        return (c - x) / (c - b)
    elif x == b:
        return 1.0
    else:
        return 0.0