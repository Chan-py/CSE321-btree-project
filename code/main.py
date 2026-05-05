"""
Examples:
    python3 main.py --exp insertion --csv ../data/student.csv --tree btree --order 5
    python3 main.py --exp search    --csv ../data/student.csv --tree btree --order 5 --n 10000
    python3 main.py --exp range     --csv ../data/student.csv --tree btree --order 5 --lo 202000000 --hi 202100000 --gender Male
    python3 main.py --exp deletion  --csv ../data/student.csv --tree btree --order 5 --fraction 0.1
"""

import argparse
from func import run_insertion, run_search, run_range, run_deletion


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--exp", required=True,
                   choices=["insertion", "search", "range", "deletion"])
    # common
    p.add_argument("--csv", required=True, help="path to students CSV")
    p.add_argument("--order", type=int, default=5, help="tree order d")
    p.add_argument("--tree", required=True,
                   choices=["btree", "bstar", "bplus"],
                   help="which tree to run the experiment on")
    # search
    p.add_argument("--n", type=int, default=10000, help="number of search queries")
    # range
    p.add_argument("--lo", type=int, default=202000000)
    p.add_argument("--hi", type=int, default=202100000)
    p.add_argument("--gender", default="Male")
    # deletion
    p.add_argument("--fraction", type=float, default=0.1)

    args = p.parse_args()

    if args.exp == "insertion":
        run_insertion(args.csv, args.tree, args.order)
    elif args.exp == "search":
        run_search(args.csv, args.tree, args.order, n_queries=args.n)
    elif args.exp == "range":
        run_range(args.csv, args.tree,args.order, lo=args.lo, hi=args.hi, gender=args.gender)
    elif args.exp == "deletion":
        run_deletion(args.csv, args.tree, args.order, fraction=args.fraction)


if __name__ == "__main__":
    main()