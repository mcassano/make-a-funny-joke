"""The guided workshop: seven stages from premise to polished joke."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any, Callable, Optional

from . import prompts, ui
from .llm import LLMError
from .session import Candidate, Session

TOTAL = 7
PUNCHLINE_COUNT = 25
PUNCHUP_COUNT = 12


def str_list(data: Any, key: str) -> list[str]:
    """Pull a clean list of strings out of model JSON, ignoring junk."""
    items = data.get(key, []) if isinstance(data, dict) else data
    if not isinstance(items, list):
        return []
    return [str(x).strip() for x in items if isinstance(x, (str, int, float)) and str(x).strip()]


def dict_list(data: Any, key: str, required: str) -> list[dict]:
    items = data.get(key, []) if isinstance(data, dict) else data
    if not isinstance(items, list):
        return []
    return [x for x in items if isinstance(x, dict) and str(x.get(required, "")).strip()]


class Workshop:
    def __init__(self, llm: Any, out_dir: Path, session: Optional[Session] = None):
        self.llm = llm
        self.out_dir = out_dir
        self.s = session or Session()
        self.stages: list[Callable[[], Optional[int]]] = [
            self.premise,
            self.hacks,
            self.handles,
            self.setups,
            self.punchlines,
            self.punchup,
            self.polish,
        ]

    # ── plumbing ──────────────────────────────────────────────────────────

    def run(self) -> Session:
        i = 0
        try:
            while i < len(self.stages):
                try:
                    jump = self.stages[i]()
                    i = jump if jump is not None else i + 1
                except ui.Back:
                    if i == 0:
                        ui.say(ui.dim("  (already at the first step)"))
                    i = max(0, i - 1)
        except (ui.Quit, KeyboardInterrupt):
            ui.say("\nStopping.")
        finally:
            if self.s.topic:
                path = self.s.save(self.out_dir)
                ui.say(ui.dim(f"Session saved to {path}"))
        return self.s

    def call(self, stage: str, prompt: tuple[str, str]) -> Any:
        system, user = prompt
        while True:
            ui.say(ui.dim(f"  thinking ({self.llm.model})..."))
            try:
                return self.llm.chat_json(system, user, stage=stage)
            except (LLMError, ValueError) as e:
                ui.say(f"  LLM error: {e}")
                if ui.ask("Retry? (y/n)", default="y").lower() != "y":
                    raise ui.Quit from None

    def show_jokes(self, cands: list[Candidate]) -> None:
        ui.numbered([f"{c.text}  {ui.dim('(' + c.mechanism + ')')}" if c.mechanism else c.text for c in cands])

    def rate_batch(self, cands: list[Candidate]) -> None:
        if not cands:
            ui.say("The model returned nothing usable this time. Try another round.")
            return
        ui.say()
        ui.say(ui.dim("0 = nothing, 1 = smile, 2 = laugh, 3 = would tell it tonight"))
        for c, r in zip(cands, ui.rate(len(cands))):
            c.rating = r
        hits = Counter(c.mechanism for c in cands if c.rating and c.rating >= 2)
        if hits:
            ui.say(ui.dim("What's working for you: " + ", ".join(f"{m} ×{k}" for m, k in hits.most_common())))

    def add_own(self, round_no: int) -> None:
        own = ui.ask_lines("Any lines of your own this sparked?")
        for text in own:
            self.s.candidates.append(Candidate(text=text, mechanism="yours", round=round_no, rating=3))

    # ── stages ────────────────────────────────────────────────────────────

    def premise(self) -> None:
        s = self.s
        ui.header(1, TOTAL, "Premise", "Funny comes from a point of view, not a topic. Give the real version: what you actually think, and details only you would know.")
        s.topic = ui.ask("What's the joke about?", default=s.topic, required=True)
        s.attitude = ui.ask("What's your take? What's weird, stupid, annoying, scary or hard about it?", default=s.attitude, required=True)
        if s.specifics:
            ui.say(ui.dim("Current specifics: " + " | ".join(s.specifics)))
        new = ui.ask_lines("Two or three TRUE, specific details from your own experience of it:", min_items=0 if s.specifics else 1)
        if new:
            s.specifics = new
        s.audience = ui.ask("Who's it for?", default=s.audience or "general adults")
        s.form = ui.ask("Form: one-liner or short bit?", default=s.form or "one-liner")

    def hacks(self) -> None:
        ui.header(2, TOTAL, "Ban the hack", "First, get the obvious jokes out of the way. Everyone writes these, so they're off the table.")
        hacks = str_list(self.call("hacks", prompts.hacks(self.s)), "hacks")
        ui.numbered(hacks)
        extra = ui.ask_lines("Any other tired takes on this you've heard? They get banned too.")
        self.s.banned = hacks + extra
        ui.say(ui.dim(f"{len(self.s.banned)} jokes banned."))

    def handles(self) -> None:
        s = self.s
        ui.header(3, TOTAL, "Association lists", "Pick two handles. We'll brainstorm raw material for each, and jokes often live where the two lists collide.")
        options = str_list(self.call("handles", prompts.handles(s)), "handles")
        ui.numbered(options)
        while True:
            raw = ui.ask("Pick two by number (e.g. 1 4), or type your own separated by ';':", required=True)
            if ";" in raw:
                chosen = [h.strip() for h in raw.split(";") if h.strip()]
            else:
                try:
                    chosen = [options[i] for i in ui.parse_picks(raw, len(options))]
                except ValueError as e:
                    ui.say(ui.dim(f"  {e}"))
                    continue
            if len(chosen) == 2:
                break
            ui.say(ui.dim("  exactly two, please"))
        s.handles = chosen
        s.associations = {}
        for h in chosen:
            ui.say(f"\n{ui.bold(h)}")
            items = str_list(self.call("associations", prompts.associations(s, h)), "associations")
            ui.numbered(items)
            items += ui.ask_lines(f"Add your own associations for '{h}':")
            s.associations[h] = items

        pool = [x for h in chosen for x in s.associations[h]]
        ui.say(f"\n{ui.bold('Both lists together:')}")
        ui.numbered(pool)
        picks = ui.pick("Star anything that feels charged, true or weird (e.g. 2 7 18):", len(pool))
        s.starred = [pool[i] for i in picks]

    def setups(self) -> None:
        s = self.s
        ui.header(4, TOTAL, "Setups", "A setup plants an assumption. The punchline reveals that the 'connector' meant something else.")
        s.setups = dict_list(self.call("setups", prompts.setups(s)), "setups", "setup")
        for i, st in enumerate(s.setups, 1):
            ui.say(f"{ui.bold(str(i))}. {st['setup']}")
            ui.say(ui.dim(f"   assumes: {st.get('target_assumption', '')}"))
            ui.say(ui.dim(f"   connector: {st.get('connector', '')}  →  {'; '.join(map(str, st.get('reinterpretations', [])))}"))
        raw = ui.ask("Pick a setup by number, or type your own:", required=True)
        if raw.isdigit() and 1 <= int(raw) <= len(s.setups):
            s.chosen_setup = s.setups[int(raw) - 1]
        else:
            s.chosen_setup = {"setup": raw, "target_assumption": "", "connector": "", "reinterpretations": []}

    def punchlines(self) -> None:
        s = self.s
        ui.header(5, TOTAL, "Punchline storm", f"{PUNCHLINE_COUNT} swings across different joke mechanisms. Rate fast; your gut is the spec.")
        assert s.chosen_setup is not None
        data = self.call("punchlines", prompts.punchlines(s, s.chosen_setup, PUNCHLINE_COUNT))
        s.rounds += 1
        batch = [Candidate(text=str(j["text"]).strip(), mechanism=str(j.get("mechanism", "")), round=s.rounds) for j in dict_list(data, "jokes", "text")]
        self.show_jokes(batch)
        self.rate_batch(batch)
        s.candidates += batch
        self.add_own(s.rounds)

    def punchup(self) -> Optional[int]:
        s = self.s
        while True:
            ui.header(6, TOTAL, "Punch-up", "The model now writes toward what you rated high and away from what you rated 0.")
            top = s.top(8)
            if top:
                ui.say(ui.bold("Your best so far:"))
                self.show_jokes(top)
            else:
                ui.say("Nothing rated 1 or higher yet. Try another setup, or run a punch-up round anyway.")
            ui.say()
            choice = ui.ask("[Enter] another round   [w] write your own   [n] new setup   [p] polish & finish").lower()
            if choice == "p":
                if not s.top(1):
                    ui.say(ui.dim("  rate something above 0 first (or write your own with 'w')"))
                    continue
                return 6
            if choice == "n":
                return 3
            if choice == "w":
                self.add_own(s.rounds)
                continue
            data = self.call("punchup", prompts.punchup(s, PUNCHUP_COUNT))
            s.rounds += 1
            batch = [Candidate(text=str(j["text"]).strip(), mechanism=str(j.get("mechanism", "")), round=s.rounds) for j in dict_list(data, "jokes", "text")]
            self.show_jokes(batch)
            self.rate_batch(batch)
            s.candidates += batch

    def polish(self) -> Optional[int]:
        s = self.s
        ui.header(7, TOTAL, "Polish", "Same joke, better execution: fewer words, funniest word last.")
        top = s.top(10)
        self.show_jokes(top)
        raw = ui.ask("Which one goes on stage? (number, or paste your own text)", required=True)
        joke = top[int(raw) - 1].text if raw.isdigit() and 1 <= int(raw) <= len(top) else raw
        versions = [joke] + str_list(self.call("polish", prompts.polish(s, joke)), "versions")
        ui.say()
        ui.say(ui.dim("1 is your original."))
        ui.numbered(versions)
        raw = ui.ask("Pick the final version (number, or type your own edit):", default="1")
        s.final = versions[int(raw) - 1] if raw.isdigit() and 1 <= int(raw) <= len(versions) else raw
        path = s.append_final(self.out_dir)
        ui.say()
        ui.say(ui.bold("Final:"))
        ui.say(f"  {s.final}")
        ui.say(ui.dim(f"\nAdded to {path}"))
        return None
