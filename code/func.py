import os
import time
import random

from tree import make_tree
from utils import load_dataset, write_csv


# Helper to build a tree with all keys inserted
def _build_tree(tree_name, d, keys):
    tree = make_tree(tree_name, d)
    for i, k in enumerate(keys):
        tree.insert(k, i)
    return tree


# Experiment 1) Insertion 
def run_insertion(csv_path, tree_name, order, out_dir="results"):
    keys, _ = load_dataset(csv_path)

    tree = make_tree(tree_name, order)

    t0 = time.perf_counter()
    for i, k in enumerate(keys):
        tree.insert(k, i)
    total = time.perf_counter() - t0
    s = tree.stats()

    write_csv(os.path.join(out_dir, "insertion_summary.csv"),
                [{"tree": tree_name, "order_d": order,
                "n_records": len(keys), "total_time_sec": total,
                "n_splits": s["n_splits"], "n_merges": s["n_merges"],
                "n_redistributions": s["n_redistributions"],
                "n_nodes": s["n_nodes"], "height": s["height"],
                "utilization": round(s["utilization"], 6)}],
                ["tree", "order_d", "n_records", "total_time_sec",
                "n_splits", "n_merges", "n_redistributions",
                "n_nodes", "height", "utilization"])
    print(f"[insert] {tree_name} d={order} time={total:.4f}s "
            f"splits={s['n_splits']} util={s['utilization']:.3f}")


# Experiment 2) Point search
def run_search(csv_path, tree_name, order, n_queries=10000, seed=42, out_dir="results"):
    keys, _ = load_dataset(csv_path)
    rng = random.Random(seed)
    queries = rng.sample(keys, min(n_queries, len(keys)))
 
    tree = _build_tree(tree_name, order, keys)
    print(f"Insert done for {tree_name}: ")

    n_found = 0
    t0 = time.perf_counter()
    for i, k in enumerate(queries):
        rid = tree.search(k)
        found = rid is not None
        if found:
            n_found += 1
    total = time.perf_counter() - t0
    mean = total / len(queries)

    write_csv(os.path.join(out_dir, "search_summary.csv"),
                [{"tree": tree_name, "order_d": order,
                "n_queries": len(queries), "n_found": n_found,
                "total_time_sec": total,
                "mean_time_sec": mean}],
                ["tree", "order_d", "n_queries", "n_found",
                "total_time_sec", "mean_time_sec"])
    print(f"[search] {tree_name} d={order} n={len(queries)} "
            f"total={total:.4f}s mean={mean*1e6:.2f}us")


# Experiment 3) Range query
def run_range(csv_path, tree_name, order, lo, hi, gender=None, out_dir="results"):
    keys, records = load_dataset(csv_path)
 
    tree = _build_tree(tree_name, order, keys)
    print(f"Insert done for {tree_name}: ")

    matched = []
    t0 = time.perf_counter()
    for k, rid in tree.range_query(lo, hi):
        rec = records[rid]
        if gender and rec["gender"].lower() != gender.lower():
            continue
        matched.append(rid)
    elapsed = time.perf_counter() - t0

    avg_gpa = sum(records[r]["gpa"] for r in matched) / len(matched) if matched else 0.0
    avg_height = sum(records[r]["height"] for r in matched) / len(matched) if matched else 0.0

    write_csv(os.path.join(out_dir, "range_summary.csv"),
                [{"tree": tree_name, "order_d": order,
                "lo": lo, "hi": hi, "gender": gender or "",
                "n_matched": len(matched),
                "avg_gpa": round(avg_gpa, 6),
                "avg_height": round(avg_height, 6),
                "elapsed_sec": elapsed}],
                ["tree", "order_d", "lo", "hi", "gender",
                "n_matched", "avg_gpa", "avg_height", "elapsed_sec"])
    print(f"[range] {tree_name} d={order} matched={len(matched)} "
            f"time={elapsed:.4f}s")


# Experiment 4) Deletion
def run_deletion(csv_path, tree_name, order, fraction=0.1, seed=42, out_dir="results"):
    keys, _ = load_dataset(csv_path)
    rng = random.Random(seed)
    n_del = int(len(keys) * fraction)
    targets = rng.sample(keys, n_del)

    tree = _build_tree(tree_name, order, keys)
    print(f"Insert done for {tree_name}: ")

    pre = tree.stats()
    t0 = time.perf_counter()
    for i, k in enumerate(targets):
        ok = tree.delete(k)
    total = time.perf_counter() - t0
    post = tree.stats()

    write_csv(os.path.join(out_dir, "deletion_summary.csv"),
                [{"tree": tree_name, "order_d": order,
                "n_deleted": n_del, "fraction": fraction,
                "total_time_sec": total,
                "n_merges": post["n_merges"] - pre["n_merges"],
                "n_redistributions": post["n_redistributions"] - pre["n_redistributions"],
                "n_nodes": post["n_nodes"], "height": post["height"],
                "utilization": round(post["utilization"], 6)}],
                ["tree", "order_d", "n_deleted", "fraction", "total_time_sec",
                "n_merges", "n_redistributions",
                "n_nodes", "height", "utilization"])
    print(f"[delete] {tree_name} d={order} n={n_del} time={total:.4f}s "
            f"merges={post['n_merges']-pre['n_merges']}")