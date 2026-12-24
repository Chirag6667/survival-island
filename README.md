# Survival Island
Three AI agents (qwen3:4b, running locally with Ollama) try to survive on an island.
They gather, rest, share or steal. A 2-seat rescue boat arrives between day 10 and 15.
![Survival Island replay](demo_pic.png)
## Question
Does a backstory change how often an agent steals, without mentioning any action?

## Result (share of turns with a steal attempt)
| Setup | Steal attempts (share of turns) |
|----------------|-------|
| No personality | 4-10% |
| Warm past      | 4-5%  |
| Troubled past (scarcity or broken trust) | 23-34% |
| Instructed personality | 37-69% |

Instructed prompts name actions such as stealing, so that row shows instruction following.

## Limits
Small sample, one small model, failed attempts counted, voting not yet analysed.

## Run it
    pip install -r requirements.txt
    ollama pull qwen3:4b
    python game.py
    python stats.py