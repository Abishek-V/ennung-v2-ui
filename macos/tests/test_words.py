from __future__ import annotations

from ennung_ember.words import Run, layout_words, line_width, tail, wrap


def test_styles_follow_current_word() -> None:
    runs = layout_words(["open", "the", "pdf"], current=1)
    assert [r.style for r in runs] == ["heard", "current", "upcoming"]


def test_none_current_means_all_heard() -> None:
    assert {r.style for r in layout_words(["a", "b"], None)} == {"heard"}


def test_correction_strikes_then_replaces() -> None:
    runs = layout_words(["send", "to", "Anand"], None, {2: "Adnan"})
    assert runs[-2:] == [Run("Anand", "struck"), Run("Adnan", "corrected")]


def test_empty_words_skipped() -> None:
    assert layout_words(["a", "", "b"], 0) == [Run("a", "current"), Run("b", "upcoming")]


def test_wrap_greedy_and_widths() -> None:
    runs = layout_words("aa bb cc dd".split(), None)
    lines = wrap(runs, max_width=5, char_width=1)
    assert [[r.text for r in line] for line in lines] == [["aa", "bb"], ["cc", "dd"]]
    assert line_width(lines[0], 1) == 5


def test_long_word_gets_own_line_and_pill_pad_counts() -> None:
    runs = [Run("x", "heard"), Run("abcdefgh", "current")]
    lines = wrap(runs, max_width=6, char_width=1, pad=1)
    assert len(lines) == 2
    assert line_width(lines[1], 1, pad=1) == 10


def test_tail_keeps_last_lines() -> None:
    assert tail([[Run(str(i), "heard")] for i in range(5)], 3)[0][0].text == "2"
