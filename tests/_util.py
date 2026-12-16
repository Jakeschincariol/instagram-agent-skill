"""Piccoli aiuti condivisi dai test. Solo libreria standard."""
import importlib.util
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS = os.path.join(ROOT, "tests", "corpus")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def load_skill_module(skill, name):
    """Importa skills/<skill>/<name>.py senza installare niente."""
    folder = os.path.join(ROOT, "skills", skill)
    if folder not in sys.path:
        sys.path.insert(0, folder)
    spec = importlib.util.spec_from_file_location(f"{skill}_{name}", os.path.join(folder, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_corpus(name):
    with open(os.path.join(CORPUS, name), encoding="utf-8") as fh:
        return json.load(fh)


class Checker:
    """Conta i controlli passati e falliti, stampa ogni fallimento."""

    def __init__(self, title):
        self.title = title
        self.ok = 0
        self.failed = []
        print(f"\n{title}\n" + "=" * len(title))

    def check(self, cond, label):
        if cond:
            self.ok += 1
        else:
            self.failed.append(label)
            print(f"  FALLITO  {label}")
        return cond

    def summary(self):
        total = self.ok + len(self.failed)
        print(f"\n  {self.ok}/{total} controlli passati  ({self.title})")
        return not self.failed


def auc(pos, neg):
    """AUC = probabilità che un elemento 'buono' preso a caso batta uno 'scarso'.
    Pari = mezzo punto. 0.50 è una moneta, 1.00 è separazione perfetta."""
    wins = 0.0
    for p in pos:
        for n in neg:
            wins += 1.0 if p > n else 0.5 if p == n else 0.0
    return wins / (len(pos) * len(neg))
