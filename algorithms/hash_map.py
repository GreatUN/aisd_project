class MyHashMap:
    MAX_LOAD_FACTOR = 0.75

    def __init__(self, capacity=8):
        if capacity < 1:
            raise ValueError("capacity должен быть положительным")

        self.capacity = capacity
        self.size = 0
        self.buckets = [[] for _ in range(capacity)]

    def _index(self, key):
        return hash(key) % self.capacity

    def load_factor(self):
        return self.size / self.capacity

    def _resize(self):
        old_buckets = self.buckets

        self.capacity *= 2
        self.buckets = [[] for _ in range(self.capacity)]

        for bucket in old_buckets:
            for key, value in bucket:
                index = self._index(key)
                self.buckets[index].append((key, value))

    def put(self, key, value):
        index = self._index(key)
        bucket = self.buckets[index]

        for i, (old_key, old_value) in enumerate(bucket):
            if old_key == key:
                bucket[i] = (key, value)
                return

        if (self.size + 1) / self.capacity > self.MAX_LOAD_FACTOR:
            self._resize()

        index = self._index(key)
        self.buckets[index].append((key, value))
        self.size += 1

    def get(self, key):
        index = self._index(key)

        for stored_key, value in self.buckets[index]:
            if stored_key == key:
                return value

        return None

    def contains(self, key):
        index = self._index(key)

        for stored_key, _ in self.buckets[index]:
            if stored_key == key:
                return True

        return False

    def remove(self, key):
        index = self._index(key)
        bucket = self.buckets[index]

        for i, (stored_key, _) in enumerate(bucket):
            if stored_key == key:
                del bucket[i]
                self.size -= 1
                return True

        return False

    def __len__(self):
        return self.size


def linear_search(values, target):
    for i in range(len(values)):
        value = values[i]
        if value == target:
            return i


def build_hash_index(values):
    index = MyHashMap()

    for row_id, key in enumerate(values):
        index.put(key, row_id)

    return index
