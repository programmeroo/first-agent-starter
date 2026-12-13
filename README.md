# First Agent Starter

A tiny starter for your first AI agent. It runs in **GitHub Codespaces**, a ready-made coding room in your browser, so you do not have to install Python on your computer. You can also run it on your own computer in VS Code (see below).

## What is in here

| File | What it does |
| --- | --- |
| `.devcontainer/devcontainer.json` | Tells Codespaces to set up Python 3.12 and install the packages |
| `requirements.txt` | The Google Gen AI Python library, pinned to `google-genai==3.8.0` |
| `hello-agent.py` | **Step 1: test your setup.** One prompt in, one reply out |
| `triage_agent.py` | **Step 2: run the Folder & Notes Triage Agent.** It reads the files in `inbox/`, decides which tools to use, and asks you before it saves a report to `output/` |
| `inbox/` | Four sample files for the triage agent: meeting notes, a support ticket, a customer inquiry, and a server log |
| `.gitignore` | Keeps `.env` files, the `output/` folder, and Python clutter out of the repo |

## Steps

1. **Get a free Gemini API key** at [Google AI Studio](https://aistudio.google.com/apikey). Treat it like a password. Never paste it into a file or commit it.

2. **Add the key as a Codespaces secret.** Open [github.com/settings/codespaces](https://github.com/settings/codespaces). Under "Codespaces secrets", click **New secret**. Name it exactly `GEMINI_API_KEY`, paste the key, and under "Repository access" choose **only this repository** (`first-agent-starter`). Click **Add secret**.

3. **Open a codespace.** On this repo's page, click **Code**, then the **Codespaces** tab, then **Create codespace**. If you see "New with options", pick a **2-core** machine so your free hours last longer. The first build takes a few minutes.

4. **Step 1: test your setup.** In the terminal at the bottom of the editor:
   ```bash
   python hello-agent.py
   ```
   If you added the secret after the codespace started, stop the codespace and start it again first, so the secret loads.

5. **Step 2: run the Folder & Notes Triage Agent.**
   ```bash
   python triage_agent.py
   ```
   Watch the `[Step N/6]` lines: the agent lists the `inbox/` folder, reads each file, and then asks to save a report. When you see `Approve saving this file? (y/n):`, type `y` to save it to `output/triage-report.md`, or `n` to skip saving. This is the safety habit for this course: **make it ask before it acts.** The agent stops by itself after 6 steps.

6. **Stop the codespace when you are done.** **Closing the browser tab does not stop it.** Go to [github.com/codespaces](https://github.com/codespaces), open the "..." menu next to the codespace, and click **Stop codespace**.

## Running on your own computer with VS Code

```bash
git clone https://github.com/programmeroo/first-agent-starter.git
cd first-agent-starter
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY=your-key
python triage_agent.py
```

The `export` only lasts for that terminal window. Instead of `export`, you can also create a file named `.env` in this folder containing one line, `GEMINI_API_KEY=your-key`. Both scripts read it automatically. `.env` is already listed in `.gitignore`, so git will not commit it.

## Free Codespaces hours

A GitHub Free personal account includes **120 core-hours per month**. A 2-core machine uses 2 core-hours for each hour it runs, so that is **about 60 hours on a 2-core codespace**. Stopped codespaces still use a little storage, so delete old ones when you no longer need them.

## Try a different model

The default model is `gemini-3.5-flash-lite`, which Google lists as free of charge on the free tier ([Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing)). To try another one:

```bash
export GEMINI_MODEL=gemini-3.8-flash
python triage_agent.py
```

## If something goes wrong

The scripts print a plain-language hint for the common problems: a missing key, a key Gemini does not accept, a rate limit, or a model name it cannot find.
