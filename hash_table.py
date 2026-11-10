from __future__ import annotations

from typing import Any


class MyHashMap:
    MAX_LOAD_FACTOR = 0.75

    def __init__(self, capacity: int = 8):
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.size = 0
        self.buckets: list[list[tuple[Any, Any]]] = [[] for _ in range(capacity)]

    def _index(self, key: Any) -> int:
        return hash(key) % self.capacity

    def _resize(self) -> None:
        old = self.buckets
        self.capacity *= 2
        self.buckets = [[] for _ in range(self.capacity)]
        for bucket in old:
            for key, value in bucket:
                self.buckets[self._index(key)].append((key, value))

    def put(self, key: Any, value: Any) -> None:
        bucket = self.buckets[self._index(key)]
        for i, (old_key, _) in enumerate(bucket):
            if old_key == key:
                bucket[i] = (key, value)
                return
        if (self.size + 1) / self.capacity > self.MAX_LOAD_FACTOR:
            self._resize()
        self.buckets[self._index(key)].append((key, value))
        self.size += 1

    def get(self, key: Any, default: Any = None) -> Any:
        for stored_key, value in self.buckets[self._index(key)]:
            if stored_key == key:
                return value
        return default

    def contains(self, key: Any) -> bool:
        return self.get(key, _MISSING) is not _MISSING

    def remove(self, key: Any) -> bool:
        bucket = self.buckets[self._index(key)]
        for i, (stored_key, _) in enumerate(bucket):
            if stored_key == key:
                del bucket[i]
                self.size -= 1
                return True
        return False

    def stats(self) -> dict[str, int | float]:
        lengths = [len(bucket) for bucket in self.buckets]
        return {"size": self.size, "capacity": self.capacity, "load_factor": self.size / self.capacity,
                "empty_buckets": sum(length == 0 for length in lengths), "longest_bucket": max(lengths, default=0)}

    def __len__(self) -> int:
        return self.size


_MISSING = object()


import pandas as pd
import time


df = pd.read_csv("/home/leonid/Documents/Semestrovki/AISD/first_100k.csv").reset_index(drop=True)

if "trip_id" not in df.columns:
    raise ValueError("В датасете отсутствует столбец trip_id")

print(f"Загружено поездок: {len(df):,}")

trip_index = MyHashMap()

start_time = time.perf_counter()

for row_index, trip_id in enumerate(df["trip_id"]):
    if pd.notna(trip_id):
        trip_index.put(trip_id, row_index)

build_time = time.perf_counter() - start_time

def find_trip(trip_id):
    row_index = trip_index.get(trip_id)

    if row_index is None:
        return None

    return df.iloc[row_index].to_dict()

# Берём существующий trip_id из датасета
example_id = df.loc[df["trip_id"].notna(), "trip_id"].iloc[0]

start_time = time.perf_counter()

trip = find_trip(example_id)

search_time = time.perf_counter() - start_time

print("\n" + "=" * 60)
print("HASH TABLE — CHICAGO TAXI TRIPS")
print("=" * 60)

print(f"\nПример trip_id: {example_id}")
print("\nНайденная поездка:")

if trip is not None:
    for key, value in trip.items():
        print(f"{key}: {value}")
else:
    print("Поездка не найдена.")

stats = trip_index.stats()

print("\nСТАТИСТИКА")
print("-" * 60)

print(f"Количество элементов: {stats['size']:,}")
print(f"Вместимость: {stats['capacity']:,}")
print(f"Коэффициент заполнения: {stats['load_factor']:.3f}")
print(f"Пустых корзин: {stats['empty_buckets']:,}")
print(f"Максимальная длина корзины: {stats['longest_bucket']}")

print(f"\nВремя построения: {build_time * 1000:.3f} мс")
print(f"Время поиска: {search_time * 1000:.6f} мс")
