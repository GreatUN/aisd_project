import numpy as np


def bootstrap(values, repeats=1000, statistic=np.mean, seed=42):
    rng = np.random.default_rng(seed)
    results = []

    n = len(values)

    for _ in range(repeats):
        sample = rng.choice(values, size=n, replace=True)
        results.append(statistic(sample))

    return np.array(results)
