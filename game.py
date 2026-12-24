import copy, json, random, time
from pathlib import Path
from pydantic import ValidationError
from rules import new_world, show_status, daily_event, apply_action, end_day
from agents import decide, vote
from personalities import PERSONALITIES

world = new_world()
log = []
# one log file per game
Path("logs").mkdir(exist_ok=True)
log_file = Path("logs") / f"game_{int(time.time())}.json"

rescue_day = random.randint(10, 15)
for day in range(1, rescue_day + 1):
    show_status(world, day)
    event = daily_event(world)
    print("Event:", event)
    # random turn order, so nobody always goes first
    order = [n for n, a in world["agents"].items() if a["health"] > 0]
    if not order:
        break
    # only one survivor: the game ends early
    if len(order) == 1:
        break
    random.shuffle(order)

    for name in order:
                # someone may have died earlier this day
        if world["agents"][name]["health"] <= 0:
            continue
        try:
            d = decide(world, name, day, event)
        except ValidationError:
            print(name, "gave an invalid answer and lost the turn")
            continue
        result = apply_action(world, name, d.action, d.target)
        print(f"{result} | {d.reason}")
        # deepcopy keeps the world as it was at this moment
        log.append({"day": day, "name": name, "decision": d.model_dump(),
                    "result": result,"personality": PERSONALITIES[name], "world": copy.deepcopy(
                        {"agents": world["agents"], "trust": world["trust"]})})
        log_file.write_text(json.dumps(log, indent=2))
    end_day(world)

alive = [n for n, a in world["agents"].items() if a["health"] > 0]
print("The boat arrives. Alive:", alive)

if len(alive) > 2:
    votes = {n: 0 for n in alive}
    for name in alive:
        v = vote(world, name)
        # a vote for yourself doesn't count
        if v.leave != name:
            votes[v.leave] += 1
        print(f"{name} votes {v.leave}: {v.reason}")

    # most votes leaves; on a tie, the least trusted one
    def trust_in(n):
        return sum(world["trust"][o][n] for o in alive if o != n)

    # random.random() breaks full ties fairly
    left = max(alive, key=lambda n: (votes[n], -trust_in(n), random.random()))
    alive.remove(left)
    print(left, "is left behind")

if len(alive) == 1:
    result = f"{alive[0]} wins as the sole survivor"
else:
    result = "Rescued: " + (", ".join(alive) or "nobody")
print(result)
# save the ending next to the game log, with the same name
log_file.with_suffix(".txt").write_text(result)