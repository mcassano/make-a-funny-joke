import builtins
import json

from funnyjoke import prompts
from funnyjoke.fake import FakeLLM
from funnyjoke.session import Candidate, Session
from funnyjoke.workshop import Workshop

SCRIPT = [
    "airport security", "it is theater for adults",
    "they took my yogurt", "", "", "",   # specifics, audience, form
    "",                                    # extra hacks
    "1 2", "", "", "1 3",                  # handles, own assoc x2, stars
    "2",                                   # setup
    "3010201000102000300010002", "",       # 25 ratings, own lines
    "", "300020001000", "p",               # punch-up round, ratings, polish
    "1", "2",                              # pick joke, pick version
]


def run_script(monkeypatch, tmp_path, script):
    answers = iter(script)
    monkeypatch.setattr(builtins, "input", lambda _="": next(answers))
    llm = FakeLLM()
    session = Workshop(llm, tmp_path).run()
    return session, llm


def test_full_dry_run(monkeypatch, tmp_path):
    s, llm = run_script(monkeypatch, tmp_path, SCRIPT)
    assert s.final == "Polished version 1."
    assert len(s.banned) == 10
    assert s.starred == ["association 1.1", "association 1.3"]
    assert s.rounds == 2 and len(s.candidates) == 37
    assert "Polished version 1." in (tmp_path / "jokes.md").read_text()
    saved = json.loads(next((tmp_path / "sessions").glob("*.json")).read_text())
    assert saved["final"] == s.final
    stages = [stage for stage, _ in llm.calls]
    assert stages == ["hacks", "handles", "associations", "associations", "setups", "punchlines", "punchup", "polish"]


def test_ratings_feed_later_prompts(monkeypatch, tmp_path):
    _, llm = run_script(monkeypatch, tmp_path, SCRIPT)
    punchup_prompt = next(u for stage, u in llm.calls if stage == "punchup")
    assert "RATED HIGH" in punchup_prompt and "Sample joke 1." in punchup_prompt
    assert "RATED 0" in punchup_prompt
    assert "Obvious joke #1" in punchup_prompt  # bans persist


def test_back_returns_to_previous_stage(monkeypatch, tmp_path):
    # "back" at the handles prompt reruns the hack stage, then carries on
    script = SCRIPT[:7] + ["back", ""] + SCRIPT[7:]
    s, llm = run_script(monkeypatch, tmp_path, script)
    assert s.final
    assert [st for st, _ in llm.calls].count("hacks") == 2


def test_quit_saves_session(monkeypatch, tmp_path):
    s, _ = run_script(monkeypatch, tmp_path, SCRIPT[:7] + ["quit"])
    assert not s.final
    assert list((tmp_path / "sessions").glob("*.json"))
    assert not (tmp_path / "jokes.md").exists()


def test_top_orders_by_rating():
    s = Session(candidates=[Candidate("a", rating=1), Candidate("b", rating=3), Candidate("c", rating=0), Candidate("d")])
    assert [c.text for c in s.top()] == ["b", "a"]


def test_context_includes_user_material():
    s = Session(topic="t", attitude="att", specifics=["spec"], banned=["hack"], starred=["star"])
    ctx = prompts.context(s)
    for needle in ("att", "spec", "hack", "star"):
        assert needle in ctx
