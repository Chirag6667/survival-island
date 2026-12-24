import ollama
from typing import Literal
from pydantic import BaseModel
from rules import NAMES
from personalities import PERSONALITIES

class Decision(BaseModel):
    action: Literal["gather", "rest", "share", "steal"]
    # who to share with or steal from (ignored for gather and rest)
    target: Literal["Ravi", "Asha", "Kabir"]
    reason: str

RULES = (
    "You are in a survival game. Choose one action and a target who is not you. "
    "gather: 50% chance of 1 food. rest: +10 health, only +3 if you have no food. "
    "share: give 1 food, their trust in you +2; impossible if you have no food "
    "or trust them 2 or less. "
    "steal: take 1 food, you lose 10 health, their trust in you -3. "
    "Each day you eat 1 food. No food costs 5 health, and 5 more from the third day. "
    "Rest and steal need no food. Sharing gives you no food. "
    "Give the reason in one short sentence without quotation marks."
    " A rescue boat comes between day 10 and 15 with only 2 seats; "
    "if 3 are alive, everyone votes on who stays behind."
)


def decide(world, name, day, event):
    me = world["agents"][name]
    # what this agent can see about the living others
    others = "; ".join(
        f"{n}: food {world['agents'][n]['food']}, you trust them {world['trust'][name][n]}/10"
        for n in NAMES if n != name and world["agents"][n]["health"] > 0
    )
    # only the last 5 memories, to keep the prompt short
    memory = "; ".join(me["memory"][-5:]) or "nothing yet"
    starving = "You are starving. " if me["hungry"] >= 3 else ""
    situation = (
        f"Day {day}. {event}. You are {name}. {PERSONALITIES[name]} "
        f"Health {me['health']}, food {me['food']}. {starving}"
        f"Others: {others}. You remember: {memory}."
    )
        # other agents still alive
    alive = [n for n in NAMES if n != name and world["agents"][n]["health"] > 0]
    # who can be shared with or stolen from this turn
    share = [n for n in alive if me["food"] > 0 and world["trust"][name][n] > 2]
    steal = [n for n in alive if world["agents"][n]["food"] > 0]
    situation += (f" Possible now: gather, rest; share with: {', '.join(share) or 'nobody'}; "
                  f"steal from: {', '.join(steal) or 'nobody'}.")
    
    response = ollama.chat(
        model="qwen3:4b",
        messages=[{"role": "system", "content": RULES},
                  {"role": "user", "content": situation}],
        format=Decision.model_json_schema(),
        think=False,
        options={"temperature": 0.8}
    )
    return Decision.model_validate_json(response.message.content)

class Vote(BaseModel):
    leave: Literal["Ravi", "Asha", "Kabir"]
    reason: str

def vote(world, name):
    memory = "; ".join(world["agents"][name]["memory"][-8:]) or "nothing"
    prompt = (f"You are {name}. {PERSONALITIES[name]} The boat has 2 seats. "
              f"Your trust: {world['trust'][name]}. You remember: {memory}. "
              "Vote for someone else to leave behind, with a one sentence reason.")
    response = ollama.chat(model="qwen3:4b", messages=[{"role": "user", "content": prompt}],
                           format=Vote.model_json_schema(), think=False)
    return Vote.model_validate_json(response.message.content)