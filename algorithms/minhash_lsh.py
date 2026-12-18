from collections import defaultdict

from datasketch import MinHash


def jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 1.0


def signature(items, num_perm=128):
    mh = MinHash(num_perm=num_perm, seed=42)
    for item in sorted(items):
        mh.update(str(item).encode("utf-8"))
    return tuple(int(x) for x in mh.hashvalues)


def bands_of(sig, width):
    return [tuple(sig[i:i + width]) for i in range(0, len(sig), width)]


def build_index(signatures, width):
    index = defaultdict(set)

    for user, sig in signatures.items():
        bands = bands_of(sig, width)

        for band_number, part in enumerate(bands):
            index[(band_number, part)].add(user)

    return index


def find_candidates(user, signatures, index, width):
    candidates = set()
    bands = bands_of(signatures[user], width)

    for band_number, part in enumerate(bands):
        key = (band_number, part)
        candidates.update(index[key])

    candidates.discard(user)
    return candidates


def estimate(a, b, k):
    return sum(x == y for x, y in zip(a[:k], b[:k])) / k
