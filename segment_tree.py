class SegmentTree:
    def __init__(self, values: list[int]):
        self.n = len(values)
        self.tree = [0] * max(1, 4 * self.n)
        if self.n:
            self._build(1, 0, self.n - 1, values)

    def _build(self, node: int, left: int, right: int, values: list[int]) -> None:
        if left == right:
            self.tree[node] = values[left]
            return
        mid = (left + right) // 2
        self._build(node * 2, left, mid, values)
        self._build(node * 2 + 1, mid + 1, right, values)
        self.tree[node] = self.tree[node * 2] + self.tree[node * 2 + 1]

    def query(self, left: int, right: int) -> int:
        if not self.n or left < 0 or right >= self.n or left > right:
            raise ValueError("Invalid inclusive range")
        return self._query(1, 0, self.n - 1, left, right)

    def _query(self, node: int, lo: int, hi: int, ql: int, qr: int) -> int:
        if ql <= lo and hi <= qr:
            return self.tree[node]
        mid = (lo + hi) // 2
        total = 0
        if ql <= mid:
            total += self._query(node * 2, lo, mid, ql, qr)
        if qr > mid:
            total += self._query(node * 2 + 1, mid + 1, hi, ql, qr)
        return total

    def update(self, pos: int, value: int) -> None:
        if pos < 0 or pos >= self.n:
            raise ValueError("Invalid position")
        self._update(1, 0, self.n - 1, pos, value)

    def _update(self, node: int, lo: int, hi: int, pos: int, value: int) -> None:
        if lo == hi:
            self.tree[node] = value
            return
        mid = (lo + hi) // 2
        if pos <= mid:
            self._update(node * 2, lo, mid, pos, value)
        else:
            self._update(node * 2 + 1, mid + 1, hi, pos, value)
        self.tree[node] = self.tree[node * 2] + self.tree[node * 2 + 1]



import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
df = pd.read_csv(BASE_DIR / "first_100k.csv")

required_columns = ["trip_start_timestamp", "trip_total"]

missing = [col for col in required_columns if col not in df.columns]
if missing:
    raise ValueError(f"Отсутствуют столбцы: {missing}")

print(f"Загружено поездок: {len(df):,}")

data = df[required_columns].copy()

# Преобразуем дату и стоимость
data["trip_start_timestamp"] = pd.to_datetime(
    data["trip_start_timestamp"], errors="coerce"
)

data["trip_total"] = pd.to_numeric(
    data["trip_total"], errors="coerce"
)

# Удаляем поездки с некорректной датой
invalid_dates = data["trip_start_timestamp"].isna().sum()
data = data.dropna(subset=["trip_start_timestamp"])

# Пропущенные стоимости считаем нулями
data["trip_total"] = data["trip_total"].fillna(0)

# Переводим доллары в центы
data["total_cents"] = (
    data["trip_total"] * 100
).round().astype("int64")

# Сортируем поездки по дате
data = data.sort_values(
    "trip_start_timestamp"
).reset_index(drop=True)

values = data["total_cents"].tolist()

start_build = pd.Timestamp.now()

segment_tree = SegmentTree(values)

build_time = (
    pd.Timestamp.now() - start_build
).total_seconds() * 1000

def sum_trip_total(start_date: str, end_date: str) -> dict:

    start = pd.Timestamp(start_date).normalize()
    end = pd.Timestamp(end_date).normalize()

    if start > end:
        raise ValueError("Начальная дата позже конечной")

    # Находим границы диапазона в отсортированном массиве
    dates = data["trip_start_timestamp"].values.astype(
        "datetime64[ns]"
    )

    left = dates.searchsorted(
        start.to_datetime64(), side="left"
    )

    right = dates.searchsorted(
        end.to_datetime64(), side="right"
    ) - 1

    # Если поездок за период нет
    if left > right:
        return {
            "start_date": start_date,
            "end_date": end_date,
            "trips": 0,
            "total": 0.0
        }

    # Запрашиваем сумму в Segment Tree
    total_cents = segment_tree.query(left, right)

    return {
        "start_date": start_date,
        "end_date": end_date,
        "trips": right - left + 1,
        "total": total_cents / 100
    }

# Измени даты на интересующий тебя период
START_DATE = "2024-01-01"
END_DATE = "2024-01-07"

result = sum_trip_total(START_DATE, END_DATE)

print("\n" + "=" * 60)
print("SEGMENT TREE — CHICAGO TAXI TRIPS")
print("=" * 60)

print(f"\nПериод: {result['start_date']} — {result['end_date']}")

print(f"Количество поездок: {result['trips']:,}")

print(
    f"Общая стоимость поездок: "
    f"${result['total']:,.2f}"
)

print("\nСТАТИСТИКА")
print("-" * 60)

print(f"Размер дерева: {len(segment_tree.tree):,}")
print(f"Количество элементов: {segment_tree.n:,}")
print(f"Некорректных дат: {invalid_dates:,}")
print(f"Время построения дерева: {build_time:.3f} мс")

print("=" * 60)
