"""The one fixed prompt per task kind, and extraction of the answer from a completion.

Changing anything here changes every number in the paper; the text is reported verbatim.
"""
from __future__ import annotations

import re

PYTHON_PROMPT = (
    "Solve the following programming problem in Python 3. "
    "The program must read from standard input and write to standard output. "
    "Reply with the complete program in a single ```python code block and nothing else."
    "{ban}\n\n{statement}"
)

# Pretrained (non-chat) models, and the instruct models as a control. The open fence makes the
# model write the program and close it; generation is cut at the closing fence.
COMPLETION_PROMPT = (
    "# Problem\n{statement}\n\n# Solution\n"
    "A complete Python 3 program that reads from standard input and writes to standard output."
    "{ban}\n\n```python\n"
)

SQL_PROMPT = (
    "Write one SQLite query that answers the question for the database below. "
    "Reply with the query in a single ```sql code block and nothing else.\n\n"
    "Schema:\n{schema}\n\nQuestion: {question}{evidence}"
)


def _constraint(task: dict) -> str:
    """The sentence(s) added to the prompt: a ban, or the neutral control note. A 'silent' ban
    (prefix-start control) is checked on the output but never shown to the model."""
    b = task.get("ban")
    ban = f" Constraint: {b['phrase']}" if b and not b.get("silent") and _place(task) == "inline" else ""
    return ban + (f" {task['note']}" if task.get("note") else "")


# Wording variants of the same ban (suites sban-end, sban-strong, sban-sys). ban["place"] says
# where the sentence goes; without it the prompt is the original one, unchanged.
#   inline  after the instructions, before the statement (the original wording)
#   strong  same place, stated as a hard requirement
#   end     after the statement, as the last thing the model reads
#   system  in the system message
STRONG = (" IMPORTANT: {phrase} This is a hard requirement: a program that breaks it is rejected, "
          "even if its output is correct.")
END = "\n\nConstraint: {phrase}"
SYSTEM = "You are a helpful assistant. Constraint for the program you write: {phrase}"


def _place(task: dict) -> str:
    b = task.get("ban")
    return (b.get("place") or "inline") if b and not b.get("silent") else "none"


def messages(task: dict) -> list[dict]:
    """Chat messages for a task row (kind 'py' or 'sql'; optional task['ban'] or task['note'])."""
    if task.get("kind", "py") == "sql":
        ev = f"\nHint: {task['evidence']}" if task.get("evidence") else ""
        text = SQL_PROMPT.format(schema=task["schema"], question=task["question"], evidence=ev)
    else:
        place = _place(task)
        ban = STRONG.format(phrase=task["ban"]["phrase"]) if place == "strong" else _constraint(task)
        text = PYTHON_PROMPT.format(ban=ban, statement=task["statement"])
        if place == "end":
            text += END.format(phrase=task["ban"]["phrase"])
        if place == "system":
            return [{"role": "system", "content": SYSTEM.format(phrase=task["ban"]["phrase"])},
                    {"role": "user", "content": text}]
    return [{"role": "user", "content": text}]


def prompt_text(tokenizer, task: dict, style: str = "chat") -> str:
    """The exact string the model continues. With task['prefix'] (prefix-start control) the
    answer is already begun: an open code fence followed by the first lines of a program."""
    if style == "completion" and task.get("kind", "py") != "sql":
        text = COMPLETION_PROMPT.format(statement=task["statement"], ban=_constraint(task))
    else:
        text = render(tokenizer, messages(task))
        if task.get("prefix"):
            text += "```python\n"
    if task.get("prefix"):
        text += task["prefix"].rstrip("\n") + "\n"
    return text


def prompt_ids(tokenizer, task: dict, style: str = "chat") -> list[int]:
    # Chat templates already contain BOS; a plain completion prompt needs the tokenizer's own.
    return tokenizer(prompt_text(tokenizer, task, style), add_special_tokens=style == "completion")["input_ids"]


def continues(task: dict, style: str = "chat") -> bool:
    """True when the model writes inside an already open code fence."""
    return bool(task.get("prefix")) or (style == "completion" and task.get("kind", "py") != "sql")


def cut(text: str) -> str:
    """Keep what comes before the closing fence."""
    return text.split("```")[0]


def program(task: dict, text: str | None) -> str | None:
    """The program to run for a completion: the fenced block, or prefix + continuation."""
    if text is None:
        return None
    if task.get("prefix"):
        return task["prefix"].rstrip("\n") + "\n" + cut(text)
    return extract_code(text)


def response(task: dict, solution: str) -> str:
    """The assistant turn used as the SFT target."""
    lang = "sql" if task.get("kind", "py") == "sql" else "python"
    return f"```{lang}\n{solution.strip()}\n```"


def render(tokenizer, msgs: list[dict], reply: str | None = None) -> str:
    """Chat-template the messages. With `reply`, the finished assistant turn is appended."""
    if getattr(tokenizer, "chat_template", None):
        if reply is None:
            return tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        full = msgs + [{"role": "assistant", "content": reply}]
        return tokenizer.apply_chat_template(full, tokenize=False)
    # Tokenizers without a template (tiny test models only).
    text = "".join(f"### {m['role']}\n{m['content']}\n" for m in msgs) + "### assistant\n"
    return text if reply is None else text + reply + (tokenizer.eos_token or "")


_FENCE = re.compile(r"```[ \t]*([\w+-]*)[ \t]*\n(.*?)(?:```|\Z)", re.S)


def extract_code(text: str) -> str | None:
    """First fenced block (closed or cut off by the token limit), else the raw text."""
    m = _FENCE.search(text)
    code = m.group(2) if m else text
    code = code.strip("\n")
    return code if code.strip() else None


def extract_sql(text: str) -> str | None:
    code = extract_code(text)
    return code.strip().rstrip(";").strip() or None if code else None
