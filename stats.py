import json
from collections import Counter
from pathlib import Path

counts = Counter()
# the 5 newest game logs (names contain the time, so sorting works)
for file in sorted(Path("logs").glob("*.json"))[-5:]:
    for turn in json.loads(file.read_text()):
        # count each agent's chosen action
        counts[(turn["name"], turn["decision"]["action"])] += 1

for (name, action), n in sorted(counts.items()):
    print(f"{name:6} {action:7} {n}")