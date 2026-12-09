"""Regression checks for humanize.py. Run: python tests/test_humanize.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "skills", "ig-human"))
from humanize import humanize, load_lexicon  # noqa: E402

LEX = load_lexicon()


def clean(text):
    return humanize(text, LEX)[0]


def test_deleted_closer_leaves_no_dangling_connector():
    out = clean("Let's dive into the content. Stop scrolling and follow for more!")
    assert "And!" not in out and "and!" not in out.lower(), out
    assert ".!" not in out, out


def test_ordinary_connectors_survive():
    out = clean("Tom and Jerry went home, and then they slept.")
    assert "and" in out and "then" in out, out


def test_real_ellipsis_kept():
    out = clean("Wait... this matters.")
    assert "..." in out, out


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok  ", name)
