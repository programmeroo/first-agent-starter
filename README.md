# First Agent Starter

A tiny starter for your first AI agent. The script `hello-agent.py` sends one friendly prompt to Google's Gemini and prints the reply. It runs in **GitHub Codespaces**, a ready-made coding room in your browser, so you do not have to install Python on your computer.

## What is in here

| File | What it does |
| --- | --- |
| `.devcontainer/devcontainer.json` | Tells Codespaces to set up Python 3.12 and install the packages |
| `requirements.txt` | The Google Gen AI Python library, pinned to `google-genai==3.8.0` |
| `hello-agent.py` | Your first agent: one prompt in, one reply out |
| `.gitignore` | Keeps `.env` files and Python clutter out of the repo |

## Steps

1. **Get a free Gemini API key** at [Google AI Studio](https://aistudio.google.com/apikey). Treat it like a password. Never paste it into a file or commit it.

2. **Add the key as a Codespaces secret.** Open [github.com/settings/codespaces](https://github.com/settings/codespaces). Under "Codespaces secrets", click **New secret**. Name it exactly `GEMINI_API_KEY`, paste the key, and under "Repository access" choose **only this repository** (`first-agent-starter`). Click **Add secret**.

3. **Open a codespace.** On this repo's page, click **Code**, then the **Codespaces** tab, then **Create codespace**. If you see "New with options", pick a **2-core** machine so your free hours last longer. The first build takes a few minutes.

4. **Run the agent.** In the terminal at the bottom of the editor:
   ```bash
   python hello-agent.py
   ```
   If you added the secret after the codespace started, stop the codespace and start it again first, so the secret loads.

5. **Stop the codespace when you are done.** **Closing the browser tab does not stop it.** Go to [github.com/codespaces](https://github.com/codespaces), open the "..." menu next to the codespace, and click **Stop codespace**.

## Free Codespaces hours

A GitHub Free personal account includes **120 core-hours per month**. A 2-core machine uses 2 core-hours for each hour it runs, so that is **about 60 hours on a 2-core codespace**. Stopped codespaces still use a little storage, so delete old ones when you no longer need them.

## Try a different model

The default model is `gemini-3.5-flash-lite`, which Google lists as free of charge on the free tier ([Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing)). To try another one:

```bash
export GEMINI_MODEL=gemini-3.8-flash
python hello-agent.py
```

## If something goes wrong

The script prints a plain-language hint for the common problems: a missing key, a key Gemini does not accept, a rate limit, or a model name it cannot find.
