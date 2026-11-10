from __future__ import annotations

from typing import Any


def last_true(left: int, right: int, check) -> int:
    while left < right:
        mid = (left + right + 1) // 2
        if check(mid):
            left = mid
        else:
            right = mid - 1
    return left


def first_true(left: int, right: int, check) -> int:
    while left < right:
        mid = (left + right) // 2
        if check(mid):
            right = mid
        else:
            left = mid + 1
    return left


def analyze_thresholds(rows: list[dict[str, Any]], k: int = 3, share: float = 0.9, budget_cents: int = 1_000_000) -> dict[str, Any]:
    distances = [r["trip_miles_hundredths"] for r in rows if r["trip_miles_hundredths"] is not None]
    totals = [r["trip_total_cents"] for r in rows if r["trip_total_cents"] is not None]
    fares = [r["fare_cents"] for r in rows if r["fare_cents"] is not None]
    result: dict[str, Any] = {"k": k, "share_pct": round(share * 100), "budget": budget_cents / 100,
                              "distance": None, "percentile_total": None, "budget_fare": None}
    if distances:
        k = min(max(1, k), len(distances))
        answer = last_true(min(distances), max(distances), lambda x: sum(value >= x for value in distances) >= k)
        result["distance"] = {"threshold": answer / 100, "k": k,
                              "check_answer": sum(value >= answer for value in distances) >= k,
                              "check_next": sum(value >= answer + 1 for value in distances) >= k}
    if totals:
        needed = max(1, __import__("math").ceil(share * len(totals)))
        answer = first_true(min(totals), max(totals), lambda x: sum(value <= x for value in totals) >= needed)
        result["percentile_total"] = {"threshold": answer / 100, "covered": sum(value <= answer for value in totals),
                                      "needed": needed, "share_pct": round(share * 100)}
    if fares:
        # Inclusive threshold cost is non-decreasing; search its last affordable point.
        answer = last_true(min(0, min(fares)), max(0, max(fares)), lambda x: sum(value for value in fares if value <= x) <= budget_cents)
        result["budget_fare"] = {"threshold": answer / 100,
                                 "spent": sum(value for value in fares if value <= answer) / 100,
                                 "budget": budget_cents / 100}
    return result


import pandas as pd

df = pd.read_csv("first_100k.csv")

print(f"Загружено поездок: {len(df):,}")

required_columns = ["trip_miles", "trip_total", "fare"]

missing = [col for col in required_columns if col not in df.columns]
if missing:
    raise ValueError(f"Отсутствуют столбцы: {missing}")

for column in required_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

rows = [
    {
        "trip_miles_hundredths": round(r.trip_miles * 100)
            if pd.notna(r.trip_miles) else None,

        "trip_total_cents": round(r.trip_total * 100)
            if pd.notna(r.trip_total) else None,

        "fare_cents": round(r.fare * 100)
            if pd.notna(r.fare) else None
    }
    for r in df.itertuples(index=False)
]

K = 3
SHARE = 0.90
BUDGET = 10_000_00  # $10 000 в центах

# BINARY SEARCH ON ANSWER

result = analyze_thresholds(
    rows=rows,
    k=K,
    share=SHARE,
    budget_cents=BUDGET
)

print("\n" + "=" * 65)
print("BINARY SEARCH ON ANSWER — CHICAGO TAXI TRIPS")
print("=" * 65)


# ЗАДАЧА 1
print("\n1. МАКСИМАЛЬНОЕ РАССТОЯНИЕ ДЛЯ K ПОЕЗДОК")
print("-" * 65)

distance = result["distance"]

if distance:
    print(f"K: {distance['k']}")
    print(
        f"Максимальное расстояние: "
        f"{distance['threshold']:.2f} миль"
    )
    print(
        f"Поездок с расстоянием не менее порога: "
        f"{sum(r['trip_miles_hundredths'] >= round(distance['threshold'] * 100) for r in rows if r['trip_miles_hundredths'] is not None)}"
    )
    print(f"Проверка ответа: {distance['check_answer']}")
    print(f"Проверка следующего значения: {distance['check_next']}")
else:
    print("Нет данных о расстоянии.")


# ЗАДАЧА 2
print("\n2. МИНИМАЛЬНЫЙ ПОРОГ TRIP_TOTAL ДЛЯ ЗАДАННОГО ПРОЦЕНТА")
print("-" * 65)

percentile = result["percentile_total"]

if percentile:
    print(f"Требуемый охват: {percentile['share_pct']}%")
    print(f"Количество поездок: {percentile['needed']:,}")
    print(
        f"Минимальный порог trip_total: "
        f"${percentile['threshold']:.2f}"
    )
    print(
        f"Поездок с trip_total не выше порога: "
        f"{percentile['covered']:,}"
    )
else:
    print("Нет данных о стоимости поездок.")


# ЗАДАЧА 3
print("\n3. МАКСИМАЛЬНЫЙ ПОРОГ FARE В РАМКАХ БЮДЖЕТА")
print("-" * 65)

fare = result["budget_fare"]

if fare:
    print(f"Бюджет: ${fare['budget']:,.2f}")
    print(
        f"Максимальный порог fare: "
        f"${fare['threshold']:.2f}"
    )
    print(
        f"Суммарная стоимость включённых поездок: "
        f"${fare['spent']:,.2f}"
    )
    print(
        f"Остаток бюджета: "
        f"${fare['budget'] - fare['spent']:,.2f}"
    )
else:
    print("Нет данных о тарифах.")

print("\n" + "=" * 65)
