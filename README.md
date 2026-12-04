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

## A real session

This is a real run by the author with the default model. It is unedited except that the premise is lightly tidied and one name the model invented is redacted. The full log is in [`examples/kids-morning-wake-up.json`](examples/kids-morning-wake-up.json).

**1. Premise.** Topic: *kids are really annoying and we all know it*. Take: *we raise them like they're precious, but really they're just super annoying*. True details: *they need to be woken up every morning or they won't make it to school; they don't care what we're doing if they need something; when we talk about our kids it's never the annoying stuff.* Audience: parents.

**2. Banned.** These were 10 hacks, including:
> You can't even go to the bathroom alone · Bedtime takes three hours: one more glass of water… · Before kids I was a person; now I'm a snack dispenser and Uber driver · Stepping on a LEGO barefoot in the dark

**3. Handles: *the morning wake-up* × *the curated kid brag*.** Starred from the association lists:
> second wake-up, same kid · the 6:45 alarm you set for them · standing in the doorway saying their full name · Eggo waffle going cold on the plate · the yelling-up-the-stairs voice · Honor roll bumper sticker · "He's just so curious" · "He's an old soul"

**4. Chosen setup.**
> My son has a 6:45 alarm. I set it. I hear it. I turn it off. So technically, it's working.

*Assumption:* the alarm exists to wake the kid. *Connector:* "working".

**5. Punchline storm.** Here are the 2s from 25 swings (nothing got a 3 on the first pass):

| Rating | Mechanism | Joke |
|---|---|---|
| 2 | reinterpretation | …So technically, it's working. It's my alarm. He's just the room I keep it in. |
| 2 | reversal | My son has a 6:45 alarm. Sleeps right through it. But if I open a bag of Doritos three floors down, he's standing behind me before the bag finishes crinkling. |
| 2 | act-out | …I go to his doorway with the yelling-up-the-stairs voice, except I'm already upstairs. So it's just yelling. "[FULL NAME]. The BUS. Is a REAL THING." |
| 2 | misdirection | …I gently whisper, "Good morning, sweetheart," and then I go back to bed, because it's Saturday and I just like reminding him how it feels. |
| 2 | link | …When people ask about him, I say, "He's an old soul." Meaning he's impossible to wake and he yells at me about the thermostat. |

The model's own "best" reading of the setup got a **0**: *"It works like a smoke detector. It alerts the adult. The kid stays on fire."* This is why a human does the judging.

<details>
<summary>All 25 with ratings</summary>

| | Mechanism | Joke |
|---|---|---|
| 2 | reinterpretation | It's my alarm. He's just the room I keep it in. |
| 0 | reinterpretation | It works like a smoke detector. It alerts the adult. The kid stays on fire. |
| 1 | reinterpretation | Its job was never to wake him. Its job is to start the seven-minute countdown to me in his doorway saying his middle name. |
| 0 | reinterpretation | It's a baby monitor, but for whether I've given up yet. |
| 1 | exaggeration | I hear it from the kitchen. I hear it from the shower. My neighbor hears it. His dog hears it. The kid has a dream where a duck honks politely. |
| 1 | exaggeration | It's an air raid siren now. A town in Ohio evacuated. He rolled over and said, "Five more minutes," to a fireman. |
| 1 | exaggeration | I've had it go off 4,000 mornings. He's heard it twice, and one of those was a dream about an alarm. |
| 0 | reversal | It's not his alarm clock. I'm his alarm clock. The phone is my alarm clock for being his alarm clock. |
| 1 | reversal | Basically I work for him. Unpaid, no benefits, and every morning the boss comes in at 7:20 and complains about the waffle. |
| 2 | reversal | Sleeps right through it. But if I open a bag of Doritos three floors down, he's standing behind me before the bag finishes crinkling. |
| 1 | reversal | Can't hear it. Can't hear me. But when I'm finally sitting on the toilet with my phone, his ears could pick up a whisper from a submarine. |
| 0 | specificity | The snooze button on my phone is worn smooth and his is still shiny. |
| 0 | specificity | The ringtone is called "Radar." I picked it in 2019. I hear it at the grocery store and I start walking up the stairs. |
| 0 | specificity | By 7:12 his Eggo is cold, his bus is at the Hendersons', and I've used his full name, his middle name, and the name of the lawyer I'll call. |
| 0 | rule of three | 6:45, the alarm. 6:52, the second wake-up. 7:03, the voice I last used on a guy who rear-ended me. |
| 1 | rule of three | I tried a gentle chime, a sunrise lamp, and opening his door just to stand there and breathe like his conscience. |
| 0 | act-out | "Beep beep beep. Hey, Dad. Not you, I know. Can you get him?" |
| 2 | act-out | …except I'm already upstairs. So it's just yelling. "[FULL NAME]. The BUS. Is a REAL THING." |
| 1 | act-out | "I'm UP." He's not up. That's a recording he does in his sleep, like a hostage. |
| 2 | misdirection | I gently whisper, "Good morning, sweetheart," and then I go back to bed, because it's Saturday and I just like reminding him how it feels. |
| 0 | misdirection | A 6:45 alarm, a gold-star chart, and an honor roll bumper sticker. Two of those wake up on time, and neither is a person. |
| 2 | link | "He's an old soul." Meaning he's impossible to wake and he yells at me about the thermostat. |
| 1 | link | Other parents say, "He's just so curious." Mine's curious too. Every morning he's curious how many times I'll come back. |
| 1 | link | I want a bumper sticker that says "My Child Was Woken Up Four Times So He Could Be On This Honor Roll." |
| 1 | link | At the school pickup line I tell the other moms, "He's so independent." He is. He's independent of the clock. |

</details>

**6–7. Polish.** The Doritos reversal went to polish. Here is the final bit:

> 6:45, his alarm screams. My son doesn't move. 6:46, I open Doritos three floors down. He's behind me, asking if they're Nacho Cheese.

The tool supplied the material. A person supplied the premise, the details, the taste and the final edit.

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
