#!/usr/bin/env python3
"""Esegue tutti i test e la calibrazione. Esce con 1 se un test fallisce.

Uso:  python tests/run_all.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = ["test_human.py", "test_hook.py", "test_caption.py", "calibra_durata.py"]


def main():
    failed = []
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    for name in TESTS:
        code = subprocess.call([sys.executable, os.path.join(HERE, name)], cwd=HERE, env=env)
        if code:
            failed.append(name)
    print("\n" + ("TUTTI I TEST PASSATI" if not failed else "FALLITI: " + ", ".join(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
