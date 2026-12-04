# make-a-funny-joke

[![CI](https://github.com/mcassano/make-a-funny-joke/actions/workflows/ci.yml/badge.svg)](https://github.com/mcassano/make-a-funny-joke/actions/workflows/ci.yml)

Ask an LLM for a joke and you get something shaped like a joke. It has a setup and a punchline, so as far as the model can tell, the job is done. It just isn't funny.

LLMs are good at code because we keep handing them requirements as we go. With a joke, nobody can hand over the punchline, because nobody has it yet. This tool supplies the next best thing. It is an interactive workshop that runs the process professional comedy writers use, with the LLM as a tireless staff writer and **you as the head writer** who decides what is funny. Your point of view and your ratings are the requirements.

## How it works

| Step | What happens | Why it helps |
|---|---|---|
| 1. **Premise** | You give a topic, *your take on it*, and a few true details from your own life. | Generic input makes generic jokes. Funny comes from a specific point of view. |
| 2. **Ban the hack** | The model lists the 10 most obvious jokes on the topic. They go on a banned list that every later prompt includes. | This is the biggest single fix for LLM blandness: it is forced off the first, most likely answer. |
| 3. **Association lists** | You pick two "handles". The model and you brainstorm about 15 concrete associations for each, and you star the charged ones. | Many jokes are a surprising link between two lists (Joe Toplyn, *Comedy Writing for Late-Night TV*). |
| 4. **Setups** | The model drafts setups and analyses each one: the audience's *target assumption*, the *connector*, and other readings. | A punchline reveals that the connector meant something else (Greg Dean's method). |
| 5. **Punchline storm** | 25 jokes across mechanisms: reinterpretation, exaggeration, reversal, specificity, rule of three, act-out, misdirection, link. You rate each one 0–3 by typing a single string like `3010201…`. | Volume plus a human judge. The model is a fine generator and a poor judge of its own humor. |
| 6. **Punch-up** | Rounds of variations and *tags* (follow-up laughs), written toward your high ratings and away from your zeros. Add your own lines at any time. | Your ratings are the spec. Each round learns your taste. |
| 7. **Polish** | Pick a winner and get tightened versions: fewer words, funniest word last, concrete nouns. Choose one or edit it yourself. | Execution matters. The same idea can bomb or kill. |

The final joke is added to `jokes.md`. The whole session (premise, bans, lists and every rating) is saved to `sessions/<timestamp>.json`.

## Install

Requires Python 3.10+ and an [OpenRouter](https://openrouter.ai/keys) API key.

```bash
git clone https://github.com/mcassano/make-a-funny-joke.git
cd make-a-funny-joke
pip install -e .
cp .env.example .env   # then paste your key into .env
```

## Use

```bash
funnyjoke                      # or: python -m funnyjoke
funnyjoke --dry-run            # try the flow offline with canned responses
funnyjoke --model anthropic/claude-sonnet-5.5 --temperature 1.1
funnyjoke --out ~/comedy       # where jokes.md and sessions/ go
```

At any prompt, type `back` to redo the previous step or `quit` to stop. Your session is saved either way.

The default model is `anthropic/claude-opus-5.5`. To use any other [OpenRouter model](https://openrouter.ai/models), pass `--model` or set `OPENROUTER_MODEL` in `.env`. Creative work benefits from the strongest model you can afford.

### Tips for funnier results

- **Make the attitude a real opinion.** "Airport security is theater and we all know our lines" works much better than "airport security is annoying".
- **Make the specifics true and odd.** The yogurt they confiscated is better than "they take your liquids".
- **Rate honestly and fast.** Zeros are as useful as threes, because they tell the model what to stop doing.
- **Write your own lines when something sparks.** They are saved as 3s and steer the next round.
- **Say it out loud.** A joke that's funny on the page can still fail when spoken.

## Privacy

Everything you type is sent to OpenRouter and the model provider you choose, so leave out anything you wouldn't want to share. Your key stays in `.env`, which is git-ignored. `jokes.md` and `sessions/` are written locally and are git-ignored too.

## Development

```bash
pip install -e ".[dev]"
pytest
```

| File | Purpose |
|---|---|
| `funnyjoke/workshop.py` | The seven stages and the navigation between them |
| `funnyjoke/prompts.py` | One prompt per stage, plus the shared context that carries your material and ratings |
| `funnyjoke/llm.py` | Minimal OpenRouter client with tolerant JSON parsing |
| `funnyjoke/ui.py` | Terminal prompts, pick and rating parsers, `back`/`quit` handling |
| `funnyjoke/session.py` | Session state and saving |
| `funnyjoke/fake.py` | Offline LLM stand-in for `--dry-run` and tests |

Issues and pull requests are welcome, especially new joke mechanisms and better prompts.

## License

[MIT](LICENSE)
