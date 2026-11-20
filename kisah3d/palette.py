import numpy as np
def C(h, k=1.0):
    h = h.lstrip('#'); c = np.array([int(h[i:i+2], 16) / 255 for i in (0, 2, 4)])
    return tuple((c ** 2.2) * k)
