import pytest

from funnyjoke.llm import extract_json
from funnyjoke.ui import parse_picks, parse_ratings
from funnyjoke.workshop import dict_list, str_list


def test_extract_json_plain():
    assert extract_json('{"a": 1}') == {"a": 1}


def test_extract_json_fenced_with_prose():
    assert extract_json('Sure!\n```json\n{"hacks": ["x"]}\n```\nEnjoy') == {"hacks": ["x"]}


def test_extract_json_embedded():
    assert extract_json('Here you go: {"a": [1, 2]} hope that helps') == {"a": [1, 2]}


def test_extract_json_garbage():
    with pytest.raises(ValueError):
        extract_json("no json here")


@pytest.mark.parametrize(
    "raw,expected",
    [("1 3", [0, 2]), ("3,1", [0, 2]), ("2-4", [1, 2, 3]), ("4-2 1", [0, 1, 2, 3]), ("", [])],
)
def test_parse_picks(raw, expected):
    assert parse_picks(raw, 5) == expected


@pytest.mark.parametrize("raw", ["0", "6", "a", "1-9"])
def test_parse_picks_rejects(raw):
    with pytest.raises(ValueError):
        parse_picks(raw, 5)


def test_parse_ratings():
    assert parse_ratings("3012", 4) == [3, 0, 1, 2]
    assert parse_ratings("3 0, 1 2", 4) == [3, 0, 1, 2]


@pytest.mark.parametrize("raw", ["301", "30124", "3014"])
def test_parse_ratings_rejects(raw):
    with pytest.raises(ValueError):
        parse_ratings(raw, 4)


def test_str_list_filters_junk():
    assert str_list({"k": ["a", " ", None, {"x": 1}, 3]}, "k") == ["a", "3"]
    assert str_list({"k": "not a list"}, "k") == []
    assert str_list(["bare", "list"], "k") == ["bare", "list"]


def test_dict_list_requires_field():
    data = {"jokes": [{"text": "ok"}, {"text": ""}, {"mechanism": "x"}, "str"]}
    assert dict_list(data, "jokes", "text") == [{"text": "ok"}]
