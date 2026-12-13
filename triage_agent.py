#!/usr/bin/env python3
"""Folder & Notes Triage Agent: an AI agent that reads a messy inbox/ folder
and writes a tidy triage report, but asks you before it saves anything.

How it works (the "agent loop"):
  1. We give Gemini a task and three tools: list_files, read_file, save_report.
  2. Gemini decides which tool to call. Our script runs that tool and sends
     the result back to Gemini.
  3. This repeats until Gemini is done, or until we reach MAX_STEPS.

The API key comes from the GEMINI_API_KEY environment variable.
Never put the key in this file. Optional: set GEMINI_MODEL to try another model.
"""

import os
import sys
from pathlib import Path

from google import genai

DEFAULT_MODEL = "gemini-3.5-flash-lite"
MAX_STEPS = 6  # Safety guardrail: the agent can call tools at most 6 times.

# The agent may only look inside inbox/ and only save inside output/.
INBOX_DIR = Path(__file__).parent / "inbox"
OUTPUT_DIR = Path(__file__).parent / "output"

SYSTEM_INSTRUCTION = """You are a helpful triage assistant.
Look through the files in the inbox folder and write one short triage report.
Steps: call list_files, then read_file for each file, then save_report once
with the filename triage-report.md. Then give a two-sentence summary.
The report should be Markdown with these sections: Summary, Urgent items,
Action items (who does what), and Suggested replies or next steps.
Only use facts found in the files."""

# Tell Gemini which tools exist and what arguments they take.
TOOLS = [
    {
        "type": "function",
        "name": "list_files",
        "description": "List the names of all files in the inbox folder.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "type": "function",
        "name": "read_file",
        "description": "Read one file from the inbox folder.",
        "parameters": {
            "type": "object",
            "properties": {"filename": {"type": "string", "description": "File name, e.g. meeting-notes.txt"}},
            "required": ["filename"],
        },
    },
    {
        "type": "function",
        "name": "save_report",
        "description": "Save the finished triage report to the output folder. The user must approve first.",
        "parameters": {
            "type": "object",
            "properties": {
                "filename": {"type": "string", "description": "Report file name, e.g. triage-report.md"},
                "content": {"type": "string", "description": "The full report text in Markdown"},
            },
            "required": ["filename", "content"],
        },
    },
]


def safe_path(base: Path, filename: str) -> Path:
    """Return base/filename, or raise ValueError if it would escape base.

    This blocks tricks like '../secret.txt' or '/etc/passwd', so the agent
    can never read or write files outside the folder we allow.
    """
    if not filename or Path(filename).is_absolute():
        raise ValueError(f"Not allowed: '{filename}' (use a plain file name).")
    base = base.resolve()
    target = (base / filename).resolve()
    if target == base or base not in target.parents:
        raise ValueError(f"Not allowed: '{filename}' is outside {base.name}/.")
    return target


def list_files() -> str:
    """Tool: list the files in inbox/."""
    names = sorted(p.name for p in INBOX_DIR.iterdir() if p.is_file())
    return "\n".join(names) if names else "(the inbox folder is empty)"


def read_file(filename: str) -> str:
    """Tool: read one file from inbox/."""
    try:
        path = safe_path(INBOX_DIR, filename)
    except ValueError as error:
        return str(error)
    if not path.is_file():
        return f"File not found: {filename}"
    return path.read_text(encoding="utf-8", errors="replace")


def save_report(filename: str, content: str) -> str:
    """Tool: save a report to output/, but only after the user says yes."""
    try:
        path = safe_path(OUTPUT_DIR, filename)
    except ValueError as error:
        return str(error)

    print(f"\nThe agent wants to save a file: output/{path.name}")
    print("-" * 60)
    print(content)
    print("-" * 60)
    try:
        answer = input("Approve saving this file? (y/n): ").strip().lower()
    except EOFError:
        answer = ""

    if answer in ("y", "yes"):
        OUTPUT_DIR.mkdir(exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return f"Saved output/{path.name}."
    return "User declined to save the file."


def run_tool(name: str, arguments: dict) -> str:
    """Run the tool Gemini asked for and return its result as text."""
    try:
        if name == "list_files":
            return list_files()
        if name == "read_file":
            return read_file(arguments.get("filename", ""))
        if name == "save_report":
            return save_report(arguments.get("filename", ""), arguments.get("content", ""))
    except OSError as error:
        return f"Tool error: {error}"
    return f"Unknown tool: {name}"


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
    for attr in ("status_code", "code"):
        value = getattr(error, attr, None)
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
            "You can check your limits at https://aistudio.google.com/."
        )
    if code in (401, 403) or "api key not valid" in detail or "api_key_invalid" in detail:
        return (
            "Gemini did not accept your API key.\n"
            "Check GEMINI_API_KEY: in Codespaces, the secret at "
            "https://github.com/settings/codespaces (then restart the codespace); "
            "on your own computer, run export GEMINI_API_KEY=your-key again."
        )
    if code == 404 or "not found" in detail:
        return (
            f"Gemini could not find the model '{model}'.\n"
            "Check the model name for typos, or go back to the default with:\n"
            f"  export GEMINI_MODEL={DEFAULT_MODEL}"
        )
    if code is not None and code >= 500:
        return (
            "Gemini's servers had a problem or are busy right now. "
            "This is not something you did wrong. Wait a minute and try again."
        )
    return (
        "Gemini returned an error.\n"
        "Check your internet connection and GEMINI_API_KEY, then try again.\n"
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
            "  5. Stop this codespace and start it again, then run: python triage_agent.py\n\n"
            "On your own computer, set it in the terminal first:\n"
            "  export GEMINI_API_KEY=your-key\n\n"
            "Never paste your key into this file or commit it to GitHub."
        )
        return 1

    model = os.environ.get("GEMINI_MODEL", "").strip() or DEFAULT_MODEL
    client = genai.Client(api_key=api_key)
    print(f"Folder & Notes Triage Agent (model: {model})\n")

    next_input = "Please triage the files in the inbox folder."
    previous_id = None

    # The agent loop. Each step is one round trip to Gemini.
    for step in range(1, MAX_STEPS + 1):
        try:
            interaction = client.interactions.create(
                model=model,
                input=next_input,
                tools=TOOLS,  # Tool list must be sent on every request.
                system_instruction=SYSTEM_INSTRUCTION,
                previous_interaction_id=previous_id,
            )
        except Exception as error:  # API and network errors from the SDK
            print(explain_api_error(error, model))
            return 1

        calls = [s for s in (interaction.steps or []) if s.type == "function_call"]
        if not calls:
            # No tool request means Gemini is finished and wrote its answer.
            print(f"[Step {step}/{MAX_STEPS}] The agent is done.\n")
            print(interaction.output_text)
            return 0

        results = []
        for call in calls:
            args = dict(call.arguments or {})
            shown = ", ".join(repr(v) for k, v in args.items() if k != "content")
            print(f"[Step {step}/{MAX_STEPS}] Calling tool: {call.name}({shown})")
            output = run_tool(call.name, args)
            if call.name != "save_report":
                print(f"    -> {len(output.splitlines())} line(s) returned")
            else:
                print(f"    -> {output}")
            results.append({
                "type": "function_result",
                "name": call.name,
                "call_id": call.id,
                "result": [{"type": "text", "text": output}],
            })

        next_input = results
        previous_id = interaction.id

    print(f"\nStopped: the agent reached the limit of {MAX_STEPS} steps.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
