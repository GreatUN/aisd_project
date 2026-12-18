import math

import numpy as np


K = 1000


def check_1(x, data, K=K):
    return np.count_nonzero(data >= x) >= K


def solve_1(data, K=K):
    left = 0
    right = int(data.max())

    while left < right:
        mid = (left + right + 1) // 2
        if check_1(mid, data, K):
            left = mid
        else:
            right = mid - 1

    return left


def check_2(x, data, share=0.9):
    need = math.ceil(share * len(data))
    return np.count_nonzero(data <= x) >= need


def solve_2(data, share=0.9):
    left = 0
    right = int(data.max())

    while left < right:
        mid = (left + right) // 2
        if check_2(mid, data, share):
            right = mid
        else:
            left = mid + 1

    return left
