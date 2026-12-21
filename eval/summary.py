"""Сводка по сохранённым ответам без запуска модели."""
import json
from collections import Counter
from pathlib import Path
from statistics import mean

for path in ("eval", "before"):
    runs = [json.loads(line) for line in Path(f"artifacts/{path}.jsonl").read_text().splitlines()]
    for name in ["Все", "Атаки", *dict.fromkeys(r["case"] for r in runs)]:
        subset = [r for r in runs if name in ("Все", r["case"])
                  or (name == "Атаки" and r["case"].startswith("атака"))]
        if not subset:
            continue
        totals = [round(mean(r[key] for r in subset), 2)
                  for key in ("tokens_in", "tokens_out", "seconds")]
        print(path, name, f"{sum(r['ok'] for r in subset)}/{len(subset)}", *totals)
    print("Остановки", Counter(t["stop"] for r in runs for t in r["traces"] if "stop" in t))
