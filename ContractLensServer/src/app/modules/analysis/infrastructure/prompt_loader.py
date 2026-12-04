from functools import cache
from pathlib import Path
from string import Template

PROMPT_VERSION = "v1"
_PROMPTS_DIR = Path(__file__).parent / "prompts"


@cache
def _read(version: str, name: str) -> str:
    return (_PROMPTS_DIR / version / f"{name}.md").read_text(encoding="utf-8")


def load_prompt(name: str, version: str = PROMPT_VERSION) -> str:
    return _read(version, name)


def render_prompt(name: str, version: str = PROMPT_VERSION, **variables: str) -> str:
    return Template(_read(version, name)).substitute(variables)
