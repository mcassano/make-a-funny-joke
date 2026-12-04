"""Prompt templates, one per workshop stage.

Each function returns ``(system, user)``. Every prompt carries the shared
context (premise, banned hacks, starred material, ratings so far) so the model
keeps building on what the human has already judged.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .session import Session

SYSTEM = """\
You are a staff writer in a comedy writers' room. Your job right now is to \
generate raw material in volume; a human head writer decides what is funny.

House rules:
- Specific beats general. Concrete nouns, real brands, exact numbers, sensory detail.
- Surprise comes from a second meaning or an unexpected link, not from randomness.
- Never use a banned joke or a close cousin of one. Rewording a hack is still a hack.
- Never explain the joke. No emojis. No "Why did the X..." riddle format unless asked.
- Puns only if the head writer's ratings show they like them.
- Write in the head writer's voice and attitude, for their stated audience."""

MECHANISMS = [
    "reinterpretation (a word/phrase in the setup secretly means something else)",
    "exaggeration (take the true thing to an absurd, specific extreme)",
    "reversal (flip who has power, or the expected outcome)",
    "specificity (one hyper-precise detail that says everything)",
    "rule of three (two normal items, a third that derails)",
    "act-out / quoted voice (say what the thing would say)",
    "misdirection (lead to an obvious ending, swerve at the last word)",
    "link (connect two unrelated association-list items)",
]


def context(s: Session) -> str:
    lines = [
        f"TOPIC: {s.topic}",
        f"HEAD WRITER'S ATTITUDE: {s.attitude}",
        "TRUE SPECIFICS FROM THEIR LIFE:",
        *[f"  - {x}" for x in s.specifics],
        f"AUDIENCE: {s.audience}",
        f"FORM: {s.form}",
    ]
    if s.banned:
        lines += ["BANNED (hack material, do not use or paraphrase):", *[f"  - {x}" for x in s.banned]]
    if s.starred:
        lines += ["STARRED MATERIAL (the head writer liked these):", *[f"  - {x}" for x in s.starred]]
    rated = [c for c in s.candidates if c.rating is not None]
    if rated:
        loved = [c for c in rated if c.rating >= 2]
        hated = [c for c in rated if c.rating == 0]
        if loved:
            lines += ["JOKES THE HEAD WRITER RATED HIGH (more like these):"]
            lines += [f"  [{c.rating}/3, {c.mechanism}] {c.text}" for c in loved[-12:]]
        if hated:
            lines += ["JOKES THE HEAD WRITER RATED 0 (avoid this kind of thing):"]
            lines += [f"  [{c.mechanism}] {c.text}" for c in hated[-12:]]
    return "\n".join(lines)


def hacks(s: Session) -> tuple[str, str]:
    return SYSTEM, (
        f"{context(s)}\n\n"
        "Before we write, list the 10 most obvious, overdone jokes or angles anyone "
        "would reach for on this topic: the ones a mediocre comic or a chatbot would "
        "write first. One line each.\n"
        'JSON: {"hacks": ["...", ...]}'
    )


def handles(s: Session) -> tuple[str, str]:
    return SYSTEM, (
        f"{context(s)}\n\n"
        "Propose 6 'handles': distinct nouns or ideas at the heart of this premise that "
        "could each anchor an association list. Include at least two drawn from the "
        "head writer's true specifics. Short phrases.\n"
        'JSON: {"handles": ["...", ...]}'
    )


def associations(s: Session, handle: str) -> tuple[str, str]:
    return SYSTEM, (
        f"{context(s)}\n\n"
        f'Brainstorm 15 associations for the handle "{handle}": people, places, objects, '
        "phrases people say, jargon, brands, sounds, smells, rituals, frustrations. "
        "Concrete and specific, 1 to 6 words each. Not jokes, just raw material.\n"
        'JSON: {"associations": ["...", ...]}'
    )


def setups(s: Session) -> tuple[str, str]:
    a, b = s.handles
    return SYSTEM, (
        f"{context(s)}\n\n"
        f'ASSOCIATIONS FOR "{a}": {", ".join(s.associations.get(a, []))}\n'
        f'ASSOCIATIONS FOR "{b}": {", ".join(s.associations.get(b, []))}\n\n'
        "Write 5 different joke SETUPS (not punchlines) built from the starred material "
        "and from links between the two lists. For each, analyse it the way Greg Dean "
        "teaches:\n"
        "- target_assumption: what the audience automatically assumes when they hear it\n"
        "- connector: the word or phrase that could be read another way\n"
        "- reinterpretations: 2 to 3 surprising alternative readings a punchline could reveal\n"
        'JSON: {"setups": [{"setup": "...", "target_assumption": "...", '
        '"connector": "...", "reinterpretations": ["...", ...]}, ...]}'
    )


def punchlines(s: Session, setup: dict, n: int = 25) -> tuple[str, str]:
    mech = "\n".join(f"  - {m}" for m in MECHANISMS)
    return SYSTEM, (
        f"{context(s)}\n\n"
        f"SETUP: {setup['setup']}\n"
        f"TARGET ASSUMPTION: {setup.get('target_assumption', '')}\n"
        f"CONNECTOR: {setup.get('connector', '')}\n"
        f"POSSIBLE REINTERPRETATIONS: {'; '.join(setup.get('reinterpretations', []))}\n\n"
        f"Write {n} complete jokes (setup plus punchline, adjusting the setup wording "
        "if it helps) using this setup. Spread them across these mechanisms:\n"
        f"{mech}\n"
        "Put the funniest word as close to the end as possible. Cut every unneeded word. "
        "Take risks: a 0 costs nothing, a 3 is gold.\n"
        'JSON: {"jokes": [{"text": "...", "mechanism": "short name"}, ...]}'
    )


def punchup(s: Session, n: int = 12) -> tuple[str, str]:
    return SYSTEM, (
        f"{context(s)}\n\n"
        "Punch-up round. Study what the head writer rated high and what they rated 0, "
        "and infer their taste. Then write "
        f"{n} new jokes: sharper variations of the high-rated ones (better word choice, "
        "tighter, stronger last word, a more specific detail), plus 'tags': extra "
        "follow-up punchlines that ride on a high-rated joke for a second laugh. "
        "For a tag, include the original joke followed by the tag.\n"
        'JSON: {"jokes": [{"text": "...", "mechanism": "variation|tag|<mechanism>", '
        '"based_on": "first few words of the joke it builds on"}, ...]}'
    )


def polish(s: Session, joke: str) -> tuple[str, str]:
    return SYSTEM, (
        f"{context(s)}\n\n"
        f"FINAL CANDIDATE: {joke}\n\n"
        "Give 5 polished versions of this exact joke. Do not change the idea, only the "
        "execution: fewest possible words, funniest word last, most concrete nouns, "
        "rhythm that is easy to say out loud, nothing explained. Vary which detail you "
        "sharpen.\n"
        'JSON: {"versions": ["...", ...]}'
    )
