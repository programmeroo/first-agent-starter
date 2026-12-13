#!/usr/bin/env python3
"""A tiny first agent: send one prompt to Gemini and print the reply.

The API key comes from the GEMINI_API_KEY environment variable (a Codespaces
secret, or GEMINI_API_KEY on your own machine). Never put the key in this file.

Optional: set GEMINI_MODEL to try a different Gemini model. The default is
gemini-3.5-flash-lite, which Google lists as free of charge on the free tier.
"""

import os
import sys
from pathlib import Path

from google import genai

DEFAULT_MODEL = "gemini-3.5-flash-lite"


def load_env_file(path: Path = Path(__file__).resolve().parent / ".env") -> None:
    """Load KEY=value lines from a local .env file, if the file exists.

    A value that is already set in the environment (a Codespaces secret or a
    shell export) is always kept, so .env never overwrites it.
    """
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[len("export "):]
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if key:
            os.environ.setdefault(key, value)


def status_code_of(error: Exception):
    """Return the HTTP status code from an SDK error, if it has one."""
    for name in ("status_code", "code"):
        value = getattr(error, name, None)
        if isinstance(value, int):
            return value
    return None


def explain_api_error(error: Exception, model: str) -> str:
    """Turn an API error into a short, plain-language hint."""
    code = status_code_of(error)
    detail = str(getattr(error, "message", "") or error).lower()

    if code == 429 or "quota" in detail or "resource_exhausted" in detail:
        return (
            "Gemini says you have hit a rate limit (too many requests for now).\n"
            "Wait a minute and run the script again. Free-tier daily limits reset "
            "at midnight Pacific time.\n"
            f"If it keeps happening, try another free-tier model, for example:\n"
            f"  export GEMINI_MODEL=gemini-3.8-flash\n"
            "You can check your limits at https://aistudio.google.com/."
        )
    if code in (401, 403) or "api key not valid" in detail or "api_key_invalid" in detail:
        return (
            "Gemini did not accept your API key.\n"
            "Check the GEMINI_API_KEY secret at https://github.com/settings/codespaces "
            "(name spelled exactly, value copied in full from Google AI Studio). "
            "Then stop and restart the codespace so the new value loads."
        )
    if code == 404 or "not found" in detail:
        return (
            f"Gemini could not find the model '{model}'.\n"
            "Check the model name for typos, or pick a current one from "
            "https://ai.google.dev/gemini-api/docs/models and set it with:\n"
            f"  export GEMINI_MODEL={DEFAULT_MODEL}"
        )
    if code is not None and code >= 500:
        return (
            "Gemini's servers had a problem or are busy right now. "
            "This is not something you did wrong. Wait a minute and try again."
        )
    return (
        "Gemini returned an error.\n"
        "Check your internet connection and your GEMINI_API_KEY secret, then try again.\n"
        f"(Technical detail: {type(error).__name__}, status {code})"
    )


def main() -> int:
    load_env_file()  # Read a local .env file, if there is one.
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print(
            "Hi! I could not find your Gemini API key yet.\n\n"
            "To fix this in Codespaces:\n"
            "  1. Open https://github.com/settings/codespaces\n"
            "  2. Under 'Codespaces secrets', click 'New secret'\n"
            "  3. Name it exactly GEMINI_API_KEY and paste your key from Google AI Studio\n"
            "  4. Give only this repository access to the secret, then click 'Add secret'\n"
            "  5. Stop this codespace and start it again, then run: python hello-agent.py\n\n"
            "Never paste your key into this file or commit it to GitHub."
        )
        return 1

    model = os.environ.get("GEMINI_MODEL", "").strip() or DEFAULT_MODEL

    # Pass the key explicitly so only GEMINI_API_KEY is used.
    client = genai.Client(api_key=api_key)
    try:
        interaction = client.interactions.create(
            model=model,
            input=(
                "You are a friendly helper. In two short sentences, welcome a "
                "beginner who is building their first AI agent this weekend."
            ),
        )
    except Exception as error:  # API and network errors from the SDK
        print(explain_api_error(error, model))
        return 1

    print(f"Model: {model}\n")
    print(interaction.output_text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
