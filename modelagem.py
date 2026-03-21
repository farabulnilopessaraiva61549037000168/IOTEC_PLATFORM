import numpy as np

def curva_impacto(meses=12):

    L = 10
    k = 0.7
    x0 = 6

    x = np.linspace(0, meses, 100)

    y = L/(1+np.exp(-k*(x-x0)))

    return x,y