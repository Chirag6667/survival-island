# rules.py
import random

NAMES = ["Ravi", "Asha", "Kabir"]

def new_world():
    # each agent's condition and memories
        # everyone starts with random health and food
    agents = {n: {"health": random.randint(70, 100), "food": random.randint(0, 3),
                  "hungry": 0, "memory": []} for n in NAMES}
    # trust[a][b] = how much a trusts b, out of 10
    trust = {a: {b: 5 for b in NAMES if b != a} for a in NAMES}
    # peace counts quiet days after each betrayal
    return {"agents": agents, "trust": trust, "peace": {}}

# change a trust score, keeping it between 0 and 10
def change_trust(world, who, about, amount):
    score = world["trust"][who][about] + amount
    world["trust"][who][about] = max(0, min(10, score))

def show_status(world, day):
    print(f"--- Day {day}: start ---")
    for name, a in world["agents"].items():
        print(f"{name:6} health {a['health']:3} | food {a['food']} | hungry days {a['hungry']}")
        # how much this agent trusts each of the others
        scores = ", ".join(f"{b} {s}/10" for b, s in world["trust"][name].items())
        print(f"       trusts: {scores}")


def apply_action(world, name, action, target=None):
    me = world["agents"][name]
    # dead agents can't act
    if me["health"] <= 0:
        return f"{name} is dead"

    if action == "gather":
        # 60% chance of 2 food
        found = 2 if random.random() < 0.6 else 0
        me["food"] += found
        return f"{name} gathered {found} food"
    if action == "rest":
        # resting on an empty stomach heals much less
        heal = 10 if me["food"] > 0 else 3
        me["health"] = min(100, me["health"] + heal)
        return f"{name} rested"

    # share and steal need another living agent
    if target not in world["agents"] or target == name or world["agents"][target]["health"] <= 0:
        return f"{name}: invalid target"
    other = world["agents"][target]

    if action == "share":
        # grudge: no sharing with someone you trust 2 or less
        if me["food"] == 0 or world["trust"][name][target] <= 2:
            return f"{name} could not share with {target}"
        me["food"] -= 1
        other["food"] += 1
        change_trust(world, target, name, 2)
        event = f"{name} shared food with {target}"
    elif action == "steal":
        if other["food"] == 0:
            return f"{name} found nothing to steal from {target}"
        other["food"] -= 1
        me["food"] += 1
        # betrayal costs the thief health and trust
        me["health"] -= 10
        change_trust(world, target, name, -3)
        # -1 so the day of the theft doesn't count as peaceful
        world["peace"][(target, name)] = -1
        event = f"{name} stole food from {target}"
    else:
        return f"{name}: unknown action"

    # both remember what happened
    me["memory"].append(event)
    other["memory"].append(event)
    return event

def end_day(world):
    for a in world["agents"].values():
        if a["health"] <= 0:
            continue
        if a["food"] > 0:
            a["food"] -= 1
            a["hungry"] = 0
        else:
            a["hungry"] += 1
            a["health"] -= 5
        # starving after 3 days without food
        if a["hungry"] >= 3:
            a["health"] -= 5

    # forgiveness: 3 peaceful days gives back 1 trust
    for pair in list(world["peace"]):
        world["peace"][pair] += 1
        if world["peace"][pair] == 3:
            change_trust(world, pair[0], pair[1], 1)
            del world["peace"][pair]

def daily_event(world):
    # only living agents can be affected
    alive = [n for n, a in world["agents"].items() if a["health"] > 0]
    if not alive:
        return "No one is left"
    # calm appears twice, so it's more likely
    event = random.choice(["calm", "calm", "storm", "fruit", "injury"])
    lucky = random.choice(alive)

    if event == "storm":
        for n in alive:
            world["agents"][n]["health"] -= 5
        return "Storm: everyone loses 5 health"
    if event == "fruit":
        world["agents"][lucky]["food"] += 2
        return f"{lucky} found 2 fruit"
    if event == "injury":
        world["agents"][lucky]["health"] -= 15
        return f"{lucky} got injured (-15 health)"
    return "A calm day"

# runs only when you execute this file directly
if __name__ == "__main__":
    w = new_world()
     # print everyone's status before anyone acts
    show_status(w, 1)
    # pick any action at random, just to test the rules
    choice = random.choice(["gather", "rest", "share", "steal"])
    print(apply_action(w, "Ravi", choice, "Asha"))
    print("Asha trusts Ravi:", w["trust"]["Asha"]["Ravi"])
    print("Ravi:", w["agents"]["Ravi"]["health"], "health,", w["agents"]["Ravi"]["food"], "food")