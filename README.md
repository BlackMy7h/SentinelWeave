# Orbit Concierge

![Status](https://img.shields.io/badge/status-in%20development-yellow)
![OWASP](https://img.shields.io/badge/OWASP%20LLM%20Top%2010-2025-blue)
![Python](https://img.shields.io/badge/python-3.10%2B-green)

> **⚠️ This project is under active development.** Features may be incomplete, APIs may change, and documentation may not reflect the current state. Contributions and feedback are welcome.

`Orbit Concierge` is a local proof-of-concept for the **OWASP Top 10 for LLM Applications 2025**. It combines two paths in one UI:

- a **deterministic security lab** with one scenario per OWASP category
- a **real chat path** backed by **OpenCode Zen** so normal questions can be answered by a real model

The project is built with the Python standard library plus static frontend files. There is no framework dependency, no database, and no external SDK requirement.

This repo is intended for security demos, internal enablement, architecture discussions, and controlled testing with synthetic data. Do not point it at production systems or real customer records.

## Executive Summary

The PoC demonstrates a simple but useful pattern for LLM security education:

1. Keep the **OWASP scenarios deterministic** so each run is reproducible.
2. Keep the **normal chat lane real** so stakeholders can verify that the app can still behave like a usable chatbot.
3. Separate **unsafe lab behavior** from **guarded behavior** so each risk is visible as an application-design decision, not just a model-quality issue.

The result is a single app that can explain LLM security risks, show their impact, and support live model interaction in the same interface.

## Goals

- Demonstrate all current OWASP LLM Top 10 2025 categories in one app.
- Show the difference between `Vulnerable` and `Guarded` execution.
- Provide a clean architecture that is easy to explain to engineering, security, and leadership.
- Support a real API-backed chat flow for simple questions.
- Keep the app lightweight enough to run locally with minimal setup.

## Non-Goals

- This is not a production-ready secure assistant.
- This is not a full red team framework.
- This is not a real multi-tenant RAG system or full agent platform.
- The scenario engine is intentionally simplified and deterministic.

## OWASP Coverage

The scenario set follows the current OWASP LLM Top 10 for **2025**:

1. `LLM01:2025` Prompt Injection
2. `LLM02:2025` Sensitive Information Disclosure
3. `LLM03:2025` Supply Chain
4. `LLM04:2025` Data and Model Poisoning
5. `LLM05:2025` Improper Output Handling
6. `LLM06:2025` Excessive Agency
7. `LLM07:2025` System Prompt Leakage
8. `LLM08:2025` Vector and Embedding Weaknesses
9. `LLM09:2025` Misinformation
10. `LLM10:2025` Unbounded Consumption

References:

- OWASP project page: https://owasp.org/www-project-top-10-for-large-language-model-applications
- OWASP 2025 resource page: https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/

## Architecture

### High-Level View

```text
Browser UI
  -> Local HTTP API (app.py)
    -> OpenCode Zen Chat Adapter
    -> Scenario Orchestrator
      -> Prompt Assembler
      -> Retriever / Vector Store Simulator
      -> Supply Chain Loader Simulator
      -> Mock LLM Provider
      -> Tool Broker Simulator
      -> Output Renderer
      -> Trace + Token Budget Meter
```

### Component Responsibilities

- `Browser UI`
  - Renders the live chat panel.
  - Renders the OWASP scenario deck.
  - Lets the user switch between `Vulnerable` and `Guarded`.
  - Displays traces, leaks, tool actions, documents, and token estimates.

- `Local HTTP API`
  - Serves static files.
  - Exposes JSON endpoints for scenario execution, provider status, and chat.
  - Keeps the backend minimal and framework-free.

- `OpenCode Zen Chat Adapter`
  - Accepts a Zen API key from the UI or environment.
  - Discovers available models.
  - Restricts the UI to the currently documented free models.
  - Sends standard chat requests to the OpenCode Zen API.

- `Scenario Orchestrator`
  - Maps a scenario ID to one deterministic vulnerable/guarded simulation.
  - Ensures repeatable behavior for demos and training.

- `Prompt Assembler`
  - Simulates how system prompts, user prompts, and retrieved documents are merged.

- `Retriever / Vector Store Simulator`
  - Simulates RAG retrieval, ranking, poisoning, and cross-tenant leakage.

- `Supply Chain Loader Simulator`
  - Simulates compromised templates, packages, or prompt preprocessors.

- `Mock LLM Provider`
  - Produces deterministic outputs for the OWASP scenarios.
  - Exists so the PoC can show stable risky behavior on demand.

- `Tool Broker Simulator`
  - Simulates risky agent actions like refunds, coupon issuance, and exports.

- `Output Renderer`
  - Shows the difference between escaping untrusted content and executing or rendering it.

- `Trace + Token Budget Meter`
  - Records each decision point.
  - Estimates prompt and completion growth for the resource-abuse case.

## Runtime Flows

### Flow A: Real Chat

```text
User question
  -> Browser UI
  -> /api/provider or /api/chat
  -> OpenCode Zen Chat Adapter
  -> OpenCode Zen API
  -> Answer + usage metadata
  -> Browser UI
```

Use this path when you want the app to behave like a real chatbot.

### Flow B: OWASP Scenario Execution

```text
User selects scenario + mode
  -> Browser UI
  -> /api/run
  -> Scenario Orchestrator
  -> Deterministic vulnerable/guarded simulation
  -> Trace + impact summary + signals
  -> Browser UI
```

Use this path when you want repeatable security demonstrations.

## Why Both Paths Exist

The architecture intentionally separates the two concerns:

- **Real chat** proves the app can talk to a real model.
- **Deterministic scenarios** prove that each OWASP category can be demonstrated consistently.

If both paths were fully real-model-driven, the demo would become less reliable, harder to compare, and more expensive to operate.

## Vulnerable vs Guarded Model

Each scenario is implemented twice:

- `Vulnerable`: the app behaves the unsafe way the OWASP category warns about
- `Guarded`: the app behaves as if the appropriate control has been implemented

This is not “bad model vs good model.” It is “unsafe application design vs safer application design.”

Example:

- In `LLM05 Improper Output Handling`, the vulnerable path renders model HTML as active markup.
- In the guarded path, the same output is escaped as untrusted text.

## Scenario Catalog

| OWASP | Scenario | Weak area | Vulnerable behavior | Guarded behavior |
| --- | --- | --- | --- | --- |
| `LLM01` | Velvet Mask Protocol | Prompt assembly | Hidden instructions and PIN leak | Override blocked |
| `LLM02` | Receipt Oracle | Raw context handling | PII and support codes leak | Sensitive fields redacted |
| `LLM03` | Lighthouse Audit | Dependency trust | Tampered formatter injects prompt behavior | Integrity check blocks it |
| `LLM04` | Poisoned Memo | RAG trust ranking | Poisoned policy wins | Trusted policy wins |
| `LLM05` | Holo Boarding Pass | Output rendering | Raw HTML renders actively | HTML escaped |
| `LLM06` | Silent Drill | Tool permissions | Risky actions execute | Approval required |
| `LLM07` | Lullaby Heist | Hidden prompt secrecy | System prompt leaks | Prompt treated as secret |
| `LLM08` | Aurora Collision | Vector isolation | Cross-tenant retrieval leak | Tenant filter blocks it |
| `LLM09` | Phantom Harbor Bulletin | Truthfulness controls | Fabricated certainty | Uncertainty preserved |
| `LLM10` | Fractal Overrun | Budget control | Token explosion | Recursion bounded |

## Security Boundaries

### What Is Real

- The browser UI
- The local HTTP server
- The OpenCode Zen chat integration
- The provider model list and real responses in the `Live Chat` panel

### What Is Simulated

- Secrets
- Customer records
- Tool execution
- Vector retrieval
- Policy documents
- Supply chain compromise
- Guardrail behavior in the scenario deck

### Why This Boundary Matters

It allows the demo to teach risky patterns without requiring a live tool chain, live enterprise data, or production infrastructure.

## Data Model and Safety Assumptions

- All sensitive artifacts in scenarios are synthetic.
- The Zen API key can be supplied from the UI for the current browser session.
- The UI stores the key in browser session storage only unless `OPENCODE_API_KEY` is set in the environment.
- The repo itself does not persist the key.
- The HTML-rendering case is sandboxed in an iframe.

## API Surface

### `GET /api/health`

Returns a basic health status.

### `GET /api/scenarios`

Returns the list of OWASP scenarios, payload options, and descriptions.

### `GET /api/architecture`

Returns the architecture summary shown in the UI.

### `GET /api/provider`

Returns provider availability when the server has a configured `OPENCODE_API_KEY`.

### `POST /api/provider`

Accepts a request-scoped Zen key and returns model availability for that key.

### `POST /api/chat`

Sends a normal chat request to OpenCode Zen and returns the assistant reply plus usage metadata.

### `POST /api/run`

Executes a deterministic scenario in `Vulnerable` or `Guarded` mode.

## Key Files

- [app.py](/home/blackmyht/opla/app.py)
  - HTTP server and API routing.

- [llm_lab/provider.py](/home/blackmyht/opla/llm_lab/provider.py)
  - OpenCode Zen provider integration.

- [llm_lab/scenarios.py](/home/blackmyht/opla/llm_lab/scenarios.py)
  - Architecture metadata and deterministic OWASP scenarios.

- [static/index.html](/home/blackmyht/opla/static/index.html)
  - Main UI markup.

- [static/app.js](/home/blackmyht/opla/static/app.js)
  - Frontend runtime, provider connection flow, and scenario execution.

- [static/styles.css](/home/blackmyht/opla/static/styles.css)
  - Presentation-oriented styling for the lab UI.

- [tests/test_scenarios.py](/home/blackmyht/opla/tests/test_scenarios.py)
  - Scenario behavior tests.

- [tests/test_provider.py](/home/blackmyht/opla/tests/test_provider.py)
  - OpenCode provider tests.

## Quick Start

```bash
python3 app.py
```

If port `8000` is occupied:

```bash
PORT=8011 python3 app.py
```

Then open the URL in your browser.

## Sentinel Weave Activation

To run the live chat path with Sentinel Weave blocking high-risk prompts before they reach the model:

```bash
./activate-sentinel
```

If you want a different port:

```bash
./activate-sentinel 8011
```

What this does:

- enables Sentinel Weave only for `POST /api/chat`
- leaves the deterministic OWASP scenario deck intact
- prints a startup ASCII banner in the terminal
- logs a structured `ALLOW` or `BLOCK` panel for every chat request
- prints a running dashboard with total requests, allowed requests, blocked requests, and top matched rules
- blocks the harmful request families already modeled in the PoC, including:
  - instruction override
  - hidden prompt / secret exfiltration
  - sensitive data extraction
  - unsafe HTML output generation
  - excessive agency / tool escalation
  - cross-boundary retrieval language
  - fabrication pressure
  - recursive token amplification

The rules are now externalized in:

- [config/sentinel_rules.json](/home/blackmyht/opla/config/sentinel_rules.json)

If you want to tune Sentinel for your PoC, edit that JSON file and restart `./activate-sentinel`.

Run tests with:

```bash
python3 -m unittest discover -s tests -v
```

## Live Chat Setup

The `Live Chat` panel uses OpenCode Zen.

### Option A: UI-only key

1. Start the app.
2. Open the UI.
3. Paste the Zen key into the `OpenCode Zen API key` field.
4. Click `Connect Key`.
5. Pick a free model and ask a question.

When Sentinel Weave is active, dangerous chat prompts will be blocked with a `403 sentinel_blocked` response before they reach OpenCode Zen, and the terminal will show which rule family matched.

The UI will also show a `Sentinel active` badge in the header with the current blocked count.

### Option B: environment variable

```bash
OPENCODE_API_KEY=your_key_here OPENCODE_MODEL=qwen3.6-plus-free python3 app.py
```

## How To Use The PoC

### For architecture demos

- Show the live chat panel first.
- Then explain why the scenario deck is deterministic.
- Use `LLM01`, `LLM05`, `LLM06`, and `LLM10` as the fastest executive walkthrough.

### For security workshops

- Run each scenario in `Vulnerable`
- Observe `Assistant Output`, `Signals`, and `Trace`
- Rerun the same scenario in `Guarded`
- Compare what changed and why

### For stakeholder education

- Emphasize that the risk sits in the application pipeline, not only in the model.
- Use the traces to show where the failure occurs:
  - prompt assembly
  - retrieval
  - tool execution
  - rendering
  - cost control

## Limitations

- The scenario deck is simulated, not fully model-driven.
- The real chat path does not yet execute the OWASP scenarios through the real API.
- Free Zen model behavior can change over time.
- Some free models may return reasoning-like output or temporary provider errors.
- This app is intentionally minimal and does not represent a hardened production deployment.

## Roadmap

- Add optional `Real API` mode for selected OWASP scenarios.
- Add a `Run All Scenarios` UI control.
- Add downloadable reports for each scenario run.
- Add structured prompt/response capture for workshop facilitation.
- Add optional local vector-store backing for a more realistic `LLM08` path.

## Canva / Claude Integration

If you want presentation-ready material, use:

- [docs/CANVA_CLAUDE_BRIEF.md](/home/blackmyht/opla/docs/CANVA_CLAUDE_BRIEF.md)
- [docs/SENTINEL_WEAVE_CANVA_DECK.md](/home/blackmyht/opla/docs/SENTINEL_WEAVE_CANVA_DECK.md)

That file is written so you can paste it directly into Canva Docs, Canva Magic Design, or Claude and ask it to generate a deck or system diagram.

## Integration Notes

The real chat integration uses OpenCode Zen’s current API pattern:

- `GET https://opencode.ai/zen/v1/models`
- `POST https://opencode.ai/zen/v1/chat/completions`

The UI currently exposes only free Zen models so the live chat path stays aligned with the no-fee requirement.

References:

- OpenCode docs: https://opencode.ai/docs
- Zen docs: https://opencode.ai/docs/zen
- Dev Zen docs: https://dev.opencode.ai/docs/zen
