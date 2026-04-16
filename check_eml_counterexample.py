import cmath
import math

EPS = 1e-12

def loglower(z):
    z = complex(z)
    if abs(z.imag) < EPS and z.real < 0:
        return math.log(-z.real) - 1j * math.pi
    return cmath.log(z)

def EML(x, y):
    return cmath.exp(x) - loglower(y)

def expEML(x):
    return EML(x, 1)

def logEML(x):
    # Equivalent to EML[1, Exp[EML[1, x]]], but avoids cmath.log(0).
    return math.e - loglower(cmath.exp(math.e - loglower(x)))

def subtractEML(x, y):
    # EML[logEML[x], expEML[y]]
    return cmath.exp(logEML(x)) - loglower(cmath.exp(y))

def minusEML(x):
    # Closed form of subtractEML[0, x]. The direct expansion would call
    # logEML(0), which is where Python raises on log(0).
    return -loglower(cmath.exp(x))

def plusEML(x, y):
    return subtractEML(x, minusEML(y))

def invEML(x):
    return expEML(minusEML(logEML(x)))

def timesEML(x, y):
    return expEML(plusEML(logEML(x), logEML(y)))

def divideEML(x, y):
    return timesEML(x, invEML(y))

def halfEML(x):
    return divideEML(x, 2)

def avgEML(x, y):
    return halfEML(plusEML(x, y))

def iConst():
    return expEML(halfEML(logEML(-1)))

def piConst():
    return divideEML(logEML(-1), iConst())

def sqrtEML(x):
    return expEML(halfEML(logEML(x)))

def hypotEML(x, y):
    return sqrtEML(plusEML(timesEML(x, x), timesEML(y, y)))

def coshEML(x):
    return avgEML(expEML(x), expEML(minusEML(x)))

def sinhEML(x):
    return hypotEML(1j, coshEML(x))

def cosEML(x):
    return coshEML(divideEML(x, 1j))

def sinEML(x):
    return cosEML(subtractEML(x, halfEML(piConst())))

def tanhEML(x):
    return divideEML(sinhEML(x), coshEML(x))

def tanEML(x):
    return hypotEML(1j, invEML(cosEML(x)))

def arcSinhEML(x):
    return logEML(plusEML(x, hypotEML(-1, x)))

def arcCoshEML(x):
    return arcSinhEML(hypotEML(1j, x))

def arcCosEML(x):
    return arcCoshEML(cosEML(arcCoshEML(x)))

def arcSinEML(x):
    return arcCosEML(sinEML(arcCosEML(x)))

def arcTanhEML(x):
    return arcSinhEML(tanEML(arcSinEML(x)))

def arcTanEML(x):
    return arcSinEML(tanhEML(arcSinhEML(x)))

for x in [-1, -0.5]:
    print(f"x = {x}")
    print("  sinhEML(x) =", sinhEML(x), "   Sinh(x) =", cmath.sinh(x))
    print("  tanhEML(x) =", tanhEML(x), "   Tanh(x) =", cmath.tanh(x))
    print("  arcTanEML(x) =", arcTanEML(x), " ArcTan(x) =", cmath.atan(x))
    print("  arcCosEML(x) =", arcCosEML(x), " ArcCos(x) =", cmath.acos(x))
    print()
