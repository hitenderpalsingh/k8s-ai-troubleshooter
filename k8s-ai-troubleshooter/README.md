# Kubernetes AI Troubleshooter

A CrewAI hierarchical multi-agent application for Kubernetes incident analysis.

## Cost-conscious defaults

- One configured OpenAI model is shared by the manager and specialist agents.
- Hierarchical orchestration and manager delegation are enabled.
- Crew planning is disabled by default because it can add LLM calls.
- Manager iterations are capped at 3; specialist iterations at 2.
- Generated tokens per LLM call are capped at 1,200 with OpenAI's `max_completion_tokens` parameter.
- Temperature is omitted by default so models that only accept their default value remain compatible.
- Reasoning effort defaults to `none` so GPT-6 Luna returns content and supports CrewAI delegation tools reliably.
- Evidence input is capped at 12,000 characters by default.
- Verbose agent logs are disabled by default.
- Only relevant specialists should be delegated to by the manager.

These controls reduce usage but do not guarantee a fixed bill. A hierarchical run can make multiple LLM calls. `max_rpm` is a rate limit, not a token or cost limit. Check your OpenAI API usage and billing limits.

## Important model note

Set `OPENAI_MODEL` to an exact model identifier available to your OpenAI API account. Do not assume that a ChatGPT model name is automatically available through the API. "GPT-6 Luna" is not a verified model identifier; the default value in `.env.example` is a placeholder and may need changing before execution.

## Prerequisites

- Python 3.11, 3.12, or 3.13 (Python 3.12 is recommended)
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/)
- An OpenAI API key and an API model available to your account

## Setup with uv

From the project directory, run:

```bash
uv python install 3.12
uv python pin 3.12
uv sync
cp .env.example .env
```

Edit `.env` and replace the placeholder values:

```dotenv
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=openai/your_supported_model_id
OPENAI_REASONING_EFFORT=none
```

Do not commit `.env` or share your API key.

## Browser UI

Start the UI from the project directory:

```bash
uv run k8s-troubleshooter-ui
```

On its first launch, Streamlit may ask for an email address. This is optional;
leave it blank and press Enter. Then open the URL printed in the terminal,
normally:

```text
http://localhost:8501
```

### Application preview

![Kubernetes AI Troubleshooter UI](docs/images/k8s-troubleshooter-ui.png)

The sidebar shows the evidence limit, configured model, and API-key status. The
main panel contains the incident description, evidence upload, investigation
action, and saved-report history.

In the UI:

1. Enter a description of the Kubernetes incident.
2. Optionally upload UTF-8 logs, manifests, `kubectl describe` output, or notes.
3. Adjust the evidence character limit if needed.
4. Select **Run investigation**.
5. Review or download the generated report.

Saved reports are available from the **Report history** tab and are also written
to `reports/`. Stop the UI with `Ctrl+C` in the terminal.

## Command-line usage

Run an investigation with a description only:

```bash
uv run k8s-troubleshooter --description "Pod is stuck in CrashLoopBackOff"
```

Add evidence files:

```bash
uv run k8s-troubleshooter \
  --description "Pod is stuck in CrashLoopBackOff" \
  --file ./test_cases/pod-describe.txt \
  --file ./test_cases/container-logs.txt
```

Override the evidence cap if required:

```bash
uv run k8s-troubleshooter \
  --description "Investigate node NotReady" \
  --file ./evidence/node.txt \
  --max-evidence-chars 20000
```

## Safety and scope

This application analyzes only the text supplied by the user. It does not connect to a Kubernetes cluster and does not execute commands or apply manifests. Review all recommendations before using them. Redact secrets, tokens, passwords, private keys, and sensitive data before supplying logs or manifests.
