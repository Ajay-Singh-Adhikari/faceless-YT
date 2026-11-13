#!/usr/bin/env python3
"""score.py — score candidate video ideas across 5 dimensions and rank them.

    python3 score.py               # reads ideas.json -> prints table + writes ranked-ideas.json

ideas.json is a list of candidate ideas, each with 1-10 scores on five axes (higher = better on
ALL of them, competition is stored as OPPORTUNITY = 10 - saturation):
  { "id","arche","title", "search","velocity","opportunity","feasibility","monet" }
Claude fills these from the rank.py winners + the channel's reality. Weights are tuned for a
views -> retention -> subscribers -> revenue sprint and can be edited in WEIGHTS below.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WEIGHTS = {"search": 0.25, "velocity": 0.20, "opportunity": 0.15, "feasibility": 0.20, "monet": 0.20}
ARCHE = {"A": "Mystery/what-if science", "B": "Mythology curiosity",
         "C": "Relatable comedy", "D": "Counterintuitive fact"}


def main():
    ideas = json.load(open(os.path.join(HERE, "ideas.json"), encoding="utf-8"))
    rows = []
    for d in ideas:
        comp = {k: float(d.get(k, 0)) for k in WEIGHTS}
        wtd = round(sum(comp[k] * WEIGHTS[k] for k in WEIGHTS), 2)
        rows.append({**d, "wtd": wtd})
    rows.sort(key=lambda r: -r["wtd"])

    print(f"\n  {'rk':>2} {'wtd':>4} {'A':<1} {'Sd':>2} {'Ve':>2} {'Op':>2} {'Fe':>2} {'Mo':>2}  idea")
    for i, r in enumerate(rows, 1):
        print(f"  {i:>2} {r['wtd']:>4} {r['arche']:<1} {r['search']:>2} {r['velocity']:>2} "
              f"{r['opportunity']:>2} {r['feasibility']:>2} {r['monet']:>2}  {r['title'][:54]}")

    bya = {}
    for r in rows:
        bya.setdefault(r["arche"], []).append(r["wtd"])
    print("\n  archetype means (weighted):")
    for a in sorted(bya, key=lambda x: -sum(bya[x]) / len(bya[x])):
        print(f"     {a} {ARCHE.get(a, a):<26} {sum(bya[a])/len(bya[a]):.2f}  (n={len(bya[a])})")

    dest = os.path.join(HERE, "ranked-ideas.json")
    json.dump({"weights": WEIGHTS, "ideas": rows}, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n  wrote {dest}\n")


if __name__ == "__main__":
    main()
