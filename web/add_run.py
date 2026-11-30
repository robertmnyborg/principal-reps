"""Append one graded dialogue run to $PRINCIPAL_REPS_DIR/runs.jsonl.

Usage: python3 web/add_run.py <judged.json> <bank.md> <scenario-id> "<title>" "<type>" "<takeaway>" [transcript-path]
judged.json is grade_dialogue.py output; bank.md is the scenario's scoring bank (for each part's max).
"""
import datetime, json, os, pathlib, re, sys

judged, bank, scen, title, kind, takeaway = sys.argv[1:7]
transcript = sys.argv[7] if len(sys.argv) > 7 else ""
text = pathlib.Path(bank).read_text()
scoring = text[text.index("## Scoring"):text.index("## Known-strong path")]
maxes = {re.sub(r"[^a-z-]", "", n.lower()): float(w)
         for n, w in re.findall(r"^- ([A-Za-z -]+) \((0?\.\d+)\):", scoring, re.M)}
r = next(x for x in json.loads(pathlib.Path(judged).read_text()) if x["label"] == "candidate")
judges = {k.removeprefix("judge_"): round(v, 3) for k, v in r.items()
          if k.startswith("judge_") and k.count("_") == 1 and isinstance(v, float)}
unlocked = sorted(set().union(*(v for k, v in r.items() if k.endswith("_unlocked"))))
row = {
    "date": datetime.date.today().isoformat(), "scenario": scen, "title": title, "type": kind,
    "score": round(r["mean"], 3), "judges": judges,
    "parts": {p: [round(r[p.replace("-", "")], 3), mx] for p, mx in maxes.items()},
    "unlocked": unlocked, "missed": r["missed"], "takeaway": takeaway, "transcript": transcript,
}
out = pathlib.Path(os.environ["PRINCIPAL_REPS_DIR"]) / "runs.jsonl"
with out.open("a") as f:
    f.write(json.dumps(row) + "\n")
print(f"Added {scen} ({row['score']:.2f}) to {out}")
