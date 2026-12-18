import numpy as np
import pandas as pd

from algorithms.bootstrap import bootstrap
from algorithms.binary_heap import BinaryHeap
from algorithms.binary_search_on_answer import solve_1, solve_2
from algorithms.hash_map import build_hash_index, linear_search
from algorithms.heap_sort import heap_sort
from algorithms.kosaraju import kosaraju
from algorithms.segment_tree import SegmentTree
from webapp.dataset import load_demo_frame


def _numeric(frame, column):
    values = _to_numeric(frame[column])
    return values.replace([np.inf, -np.inf], np.nan).dropna()


def _to_numeric(values):
    if pd.api.types.is_object_dtype(values.dtype) or pd.api.types.is_string_dtype(values.dtype):
        values = values.astype("string").str.replace("$", "", regex=False).str.replace(",", "", regex=False)
    return pd.to_numeric(values, errors="coerce")


def run_algorithm(slug, parameters):
    if slug == "bootstrap":
        frame, path, _ = load_demo_frame(["trip_seconds"])
        values = _numeric(frame, "trip_seconds") / 60
        values = values[values > 0].to_numpy(dtype=float)
        repeats = int(parameters.get("repeats", 500))
        estimates = bootstrap(values, repeats=repeats)
        low, high = np.percentile(estimates, [2.5, 97.5])
        return {
            "dataset": path.name,
            "rows_used": len(values),
            "statistic": "Средняя длительность поездки",
            "estimate": round(float(values.mean()), 2),
            "confidence_interval_95": [round(float(low), 2), round(float(high), 2)],
            "unit": "минут",
            "repeats": repeats,
        }

    if slug == "binary-search":
        frame, path, _ = load_demo_frame(["trip_miles", "trip_total"])
        distances = (_numeric(frame, "trip_miles") * 100).round().astype("int64").to_numpy()
        totals = (_numeric(frame, "trip_total") * 100).round().astype("int64").to_numpy()
        k = min(max(1, int(parameters.get("k", 1000))), len(distances))
        share = min(1.0, max(0.01, float(parameters.get("share", 0.9))))
        distance_threshold = solve_1(distances, K=k)
        total_threshold = solve_2(totals, share=share)
        return {
            "dataset": path.name,
            "rows_used": min(len(distances), len(totals)),
            "largest_distance_for_k_trips_miles": round(distance_threshold / 100, 2),
            "k": k,
            "minimum_total_fare_for_share_dollars": round(total_threshold / 100, 2),
            "share": share,
        }

    if slug == "segment-tree":
        frame, path, _ = load_demo_frame(["trip_seconds"])
        values = _numeric(frame, "trip_seconds").to_numpy(dtype=float)
        values = values[np.isfinite(values) & (values >= 0)]
        tree = SegmentTree(values.tolist())
        right = len(values) - 1
        initial_sum = tree.query(0, right)
        position = right // 2
        old_value = values[position]
        tree.update(position, old_value + 60)
        updated_sum = tree.query(0, right)
        return {
            "dataset": path.name,
            "rows_used": len(values),
            "operation": f"Сумма trip_seconds на строках 0–{right}; к элементу {position} добавлено 60 секунд",
            "sum_before": round(float(initial_sum), 2),
            "sum_after": round(float(updated_sum), 2),
        }

    if slug == "hash-map":
        frame, path, _ = load_demo_frame(["trip_id"])
        keys = frame["trip_id"].dropna().tolist()
        index = build_hash_index(keys)
        target = keys[len(keys) // 2]
        return {
            "dataset": path.name,
            "rows_used": len(keys),
            "indexed_key": "trip_id",
            "target": target,
            "linear_search_row": linear_search(keys, target),
            "hash_map_row": index.get(target),
            "hash_map_capacity": index.capacity,
            "load_factor": round(index.load_factor(), 3),
        }

    if slug == "minhash-lsh":
        from algorithms.minhash_lsh import build_index, find_candidates, signature

        frame, path, _ = load_demo_frame(["taxi_id", "dropoff_community_area"])
        pairs = frame[["taxi_id", "dropoff_community_area"]].dropna().drop_duplicates()
        pairs["dropoff_community_area"] = pairs["dropoff_community_area"].astype(str)
        profiles = pairs.groupby("taxi_id")["dropoff_community_area"].agg(set).to_dict()
        profiles = {taxi: areas for taxi, areas in profiles.items() if len(areas) >= 2}
        if len(profiles) < 2:
            raise ValueError("В выбранных строках недостаточно профилей такси для сравнения")
        signatures = {taxi: signature(areas) for taxi, areas in profiles.items()}
        band_width = 4
        index = build_index(signatures, band_width)
        target = next(iter(profiles))
        candidates = find_candidates(target, signatures, index, band_width)
        return {
            "dataset": path.name,
            "rows_used": len(pairs),
            "profiles_indexed": len(profiles),
            "target_taxi": target,
            "candidate_count": len(candidates),
            "candidate_taxis": sorted(candidates)[:10],
            "profile_definition": "такси → районы высадки",
        }

    if slug == "isolation-forest":
        from algorithms.isolation_forest import find_anomalies, iqr_mask

        columns = ["trip_seconds", "trip_miles", "fare", "tips", "trip_total"]
        frame, path, _ = load_demo_frame(columns)
        for column in columns:
            frame[column] = _to_numeric(frame[column])
        frame["duration_min"] = frame["trip_seconds"] / 60
        features = ["duration_min", "trip_miles", "fare", "tips", "trip_total"]
        frame = frame.replace([np.inf, -np.inf], np.nan).dropna(subset=features)
        frame = frame[(frame["duration_min"].between(0.01, 1440)) & (frame["trip_miles"] >= 0)
                      & (frame["fare"] >= 0) & (frame["tips"] >= 0) & (frame["trip_total"] >= 0)]
        if frame.empty:
            raise ValueError("В датасете не найдено подходящих числовых строк")
        X = frame[features].astype(float)
        model, scores, labels = find_anomalies(X)
        iqr = pd.concat([iqr_mask(X[col]) for col in features], axis=1).any(axis=1)
        top_positions = np.argsort(-scores, kind="stable")[:5]
        top = frame.iloc[top_positions][features].round(2).to_dict(orient="records")
        return {
            "dataset": path.name,
            "rows_used": len(frame),
            "feature_names": features,
            "iqr_outlier_share": round(float(iqr.mean()), 4),
            "isolation_forest_outlier_share": round(float(np.mean(labels == -1)), 4),
            "highest_anomaly_scores": [round(float(scores[i]), 4) for i in top_positions],
            "top_rows": top,
        }

    if slug == "heap-sort":
        frame, path, _ = load_demo_frame(["trip_total"])
        values = (_numeric(frame, "trip_total") * 100).round().astype("int64").tolist()
        ordered = heap_sort(values)
        return {
            "dataset": path.name,
            "rows_sorted": len(ordered),
            "smallest_10_totals_dollars": [round(value / 100, 2) for value in ordered[:10]],
            "largest_10_totals_dollars": [round(value / 100, 2) for value in ordered[-10:]],
        }

    if slug == "binary-heap":
        frame, path, _ = load_demo_frame(["trip_total"])
        values = (_numeric(frame, "trip_total") * 100).round().astype("int64").tolist()
        heap = BinaryHeap(values)
        smallest = [heap.pop() for _ in range(min(10, len(heap)))]
        return {
            "dataset": path.name,
            "rows_in_heap": len(values),
            "heap_type": "min-heap",
            "smallest_10_totals_dollars": [round(value / 100, 2) for value in smallest],
        }

    if slug == "kosaraju":
        frame, path, _ = load_demo_frame(["pickup_community_area", "dropoff_community_area"])
        frame = frame.apply(_to_numeric)
        frame = frame.dropna().astype("int64").drop_duplicates()
        graph = {}
        for start, end in frame.itertuples(index=False, name=None):
            start, end = int(start), int(end)
            graph.setdefault(start, set()).add(end)
            graph.setdefault(end, set())
        components = kosaraju(graph)
        components.sort(key=len, reverse=True)
        return {
            "dataset": path.name,
            "trip_routes_used": len(frame),
            "graph_nodes": len(graph),
            "strongly_connected_components": len(components),
            "largest_components": [sorted(component) for component in components[:10]],
            "edge_definition": "pickup_community_area → dropoff_community_area",
        }

    raise ValueError("Неизвестный алгоритм")
