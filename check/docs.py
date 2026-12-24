#!/usr/bin/env python3
"""Проверка текста курса: ссылки, блоки кода, Python-фрагменты, смешанные алфавиты, ответы.

Запуск из корня курса: python3 check/docs.py. Зависимостей нет.
"""
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Соседние курсы лежат вне этого репозитория: в CI их нет
OUTSIDE_OK = ("../Linux_in_depth/",)
FENCE = re.compile(r"^( *)```([\w+-]*)\n(.*?)^\1```", re.S | re.M)

errors = []


def err(path, text, pos, msg):
    line = text.count("\n", 0, pos) + 1
    errors.append(f"{path.relative_to(ROOT)}:{line}: {msg}")


def check(path):
    text = path.read_text(encoding="utf-8")
    if text.count("```") % 2:
        err(path, text, text.rindex("```"), "незакрытый блок ```")

    # Замена на пробелы сохраняет номера строк
    prose = FENCE.sub(lambda m: re.sub(r"[^\n]", " ", m[0]), text)
    for m in re.finditer(r"\]\(((?:\\.|[^)\s])+)\)", prose):
        target = re.sub(r"\\(.)", r"\1", m[1]).split("#")[0]
        if not target or re.match(r"[a-z]+:", target) or target in OUTSIDE_OK:
            continue
        if not os.path.exists(path.parent / target):
            err(path, text, m.start(), f"нет файла по ссылке {target}")

    for m in re.finditer(r"[A-Za-zА-Яа-яЁё]+", text):
        if re.search("[A-Za-z]", m[0]) and re.search("[А-Яа-яЁё]", m[0]):
            err(path, text, m.start(), f"латиница и кириллица в одном слове: {m[0]}")

    for m in FENCE.finditer(text):
        if m[2] != "python":
            continue
        code = re.sub(rf"^{m[1]}", "", m[3], flags=re.M)
        try:
            compile(code, str(path), "exec")
        except SyntaxError as e:
            err(path, text, m.start(), f"Python-блок, строка {e.lineno}: {e.msg}")


def check_answers(module):
    """У каждого вопроса чекпоинта есть ответ с тем же номером и текстом."""
    cp = module / "checkpoint.md"
    m = re.search(r"^## Вопросы.*?\n(.*?)(?=^## |\Z)", cp.read_text(encoding="utf-8"), re.S | re.M)
    if not m:
        return
    questions = re.findall(r"^(\d+\. .*)$", m[1], re.M)
    ans = module / "answers.md"
    have = re.findall(r"^\*\*(\d+\. .*)\*\*$", ans.read_text(encoding="utf-8"), re.M) if ans.exists() else []
    for q in questions:
        if q not in have:
            errors.append(f"{ans.relative_to(ROOT)}: нет ответа на «{q}»")
    for q in have:
        if q not in questions:
            errors.append(f"{ans.relative_to(ROOT)}: вопроса «{q}» нет в checkpoint.md")


for p in sorted(ROOT.rglob("*.md")):
    if ".git" not in p.parts:
        check(p)
for cp in sorted(ROOT.glob("[01][0-9]-*/checkpoint.md")):
    check_answers(cp.parent)

print("\n".join(errors) if errors else "docs: ok")
sys.exit(bool(errors))
