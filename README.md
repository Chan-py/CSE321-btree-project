# CSE321 Project #1: B-tree / B*-tree / B+-tree

Implementation and experimental analysis of three tree-based index structures.

## Environment

- Python 3.8+
- No external dependencies (standard library only)

For generating the figures: `pandas`, `numpy`, `matplotlib`

## Files

- `tree.py` — implementations of `BTree`, `BStarTree`, `BPlusTree`
- `utils.py` — dataset loading and CSV writing helpers
- `func.py` — experiment runners (`run_insertion`, `run_search`, `run_range`, `run_deletion`)
- `main.py` — CLI entry point

## Dataset

Place the provided student CSV at `../data/student.csv` (or pass any path via `--csv`).

## Running the Experiments

Each experiment is selected by the `--exp` flag. Results are written to `results/` as CSV files (appended on each run).

### 1. Insertion

Insert all 100,000 records into a fresh tree.

```bash
python3 main.py --exp insertion --csv ../data/student.csv --tree btree --order 6
```

### 2. Point Search

Search for `--n` randomly sampled keys (default: 10000).

```bash
python3 main.py --exp search --csv ../data/student.csv --tree btree --order 6 --n 10000
```

### 3. Range Query

Run the analytical query: average GPA and height of male students with IDs in `[lo, hi]`.

```bash
python3 main.py --exp range --csv ../data/student.csv --tree btree --order 6 \
    --lo 202000000 --hi 202100000 --gender Male
```

### 4. Deletion

Delete a `--fraction` of records randomly.

```bash
python3 main.py --exp deletion --csv ../data/student.csv --tree btree --order 6 --fraction 0.1
```

## Arguments

| Flag         | Description                                       | Default       |
| ------------ | ------------------------------------------------- | ------------- |
| `--exp`      | `insertion` / `search` / `range` / `deletion`     | (required)    |
| `--csv`      | path to the dataset CSV                           | (required)    |
| `--tree`     | `btree` / `bstar` / `bplus`                       | (required)    |
| `--order`    | tree order *d* (max children per node, *d* ≥ 4)   | 5             |
| `--n`        | number of random search queries (`search` only)   | 10000         |
| `--lo`       | range query lower bound (`range` only)            | 202000000     |
| `--hi`       | range query upper bound (`range` only)            | 202100000     |
| `--gender`   | gender filter for range query (`range` only)      | Male          |
| `--fraction` | fraction of records to delete (`deletion` only)   | 0.1           |
