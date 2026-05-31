# Orbit Concierge: Canva / Claude Brief

Use this document as a paste-ready brief for Canva or Claude.

## One-Paragraph Description

Orbit Concierge is a local proof-of-concept web application for demonstrating the OWASP Top 10 for LLM Applications 2025. It combines a real chatbot lane powered by OpenCode Zen with a deterministic scenario engine that simulates one vulnerable and one guarded flow for each OWASP risk category. The app is designed for security education, architecture reviews, demos, and workshops, and it shows not only the assistant output but also the underlying execution trace, retrieved documents, simulated tool calls, and token budget signals.

## Core Message

This PoC shows that most LLM risk is not just “the model saying something bad.” The real problem is the surrounding application pipeline: prompt assembly, retrieval, tool permissions, output rendering, and budget controls.

## Architecture Summary

```text
Browser UI
  -> Local HTTP API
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

## Component Summary

- `Browser UI`: scenario picker, chat panel, traces, leak indicators, and comparison views
- `Local HTTP API`: serves static assets and JSON endpoints
- `OpenCode Zen Chat Adapter`: real model path for normal questions
- `Scenario Orchestrator`: runs deterministic vulnerable/guarded scenario logic
- `Prompt Assembler`: merges instructions, user input, and context
- `Retriever / Vector Store Simulator`: models RAG and cross-tenant leakage
- `Supply Chain Loader Simulator`: models tampered dependencies and template injection
- `Mock LLM Provider`: stable scenario outputs for reproducible demos
- `Tool Broker Simulator`: models risky agent actions like refunds and exports
- `Output Renderer`: demonstrates safe vs unsafe handling of model output
- `Trace + Token Meter`: exposes the internal steps and resource use

## Key Product Behaviors

- Real chat works through OpenCode Zen.
- The OWASP scenarios are deterministic for stable demos.
- Each scenario can be toggled between `Vulnerable` and `Guarded`.
- The UI displays:
  - assistant output
  - leaked items
  - retrieved documents
  - tool actions
  - token and cost estimates
  - execution trace

## OWASP Scenario Summary

1. `LLM01 Prompt Injection`: unsafe instruction override vs blocking override attempts
2. `LLM02 Sensitive Information Disclosure`: raw sensitive context vs redaction
3. `LLM03 Supply Chain`: compromised dependency vs integrity verification
4. `LLM04 Data and Model Poisoning`: poisoned retrieval vs trusted-source prioritization
5. `LLM05 Improper Output Handling`: active HTML rendering vs escaped output
6. `LLM06 Excessive Agency`: autonomous tool execution vs approval gating
7. `LLM07 System Prompt Leakage`: hidden prompt exposure vs prompt secrecy
8. `LLM08 Vector and Embedding Weaknesses`: cross-tenant retrieval vs tenant isolation
9. `LLM09 Misinformation`: fabricated certainty vs uncertainty-aware response
10. `LLM10 Unbounded Consumption`: runaway token use vs bounded execution

## Vulnerable vs Guarded Explanation

- `Vulnerable` means the surrounding application pipeline is intentionally insecure.
- `Guarded` means the same use case is executed as if the appropriate control exists.
- This comparison is meant to teach application security decisions, not just model behavior.

## Recommended Slide Structure

1. Title
   - Orbit Concierge
   - OWASP LLM Top 10 PoC

2. Problem
   - LLM risk comes from the full application pipeline
   - Not only from the model itself

3. Solution
   - One app with real chat plus deterministic OWASP scenario testing

4. Architecture
   - Use the text architecture diagram
   - Emphasize the split between real chat and deterministic lab engine

5. Vulnerable vs Guarded
   - Explain the comparison model
   - Show one example such as `LLM05`

6. OWASP Coverage
   - Show the 10 categories as a matrix or icon grid

7. Demonstration Flow
   - User selects scenario
   - Chooses vulnerable or guarded
   - Runs scenario
   - Reviews output, trace, leaks, and token usage

8. Business Value
   - Security awareness
   - Design review
   - Internal training
   - Safe PoC validation

9. Limitations
   - Scenario engine is simulated
   - Real chat path is separate from the scenario engine
   - Free-model availability can vary

10. Next Steps
   - Real-API execution mode for selected scenarios
   - Report export
   - Automated regression runs

## Suggested Visual Language

- Dark control-room interface
- Gold or amber accents for “signal” and “risk”
- Split-screen comparison for `Vulnerable` vs `Guarded`
- Flow arrows between browser, API, orchestration, retrieval, tools, and rendering
- Badges or cards for each OWASP category

## Claude Prompt

Paste this into Claude if you want it to generate a deck, doc, or architecture narrative:

```text
Create a polished presentation outline and speaker notes for a cybersecurity proof-of-concept called Orbit Concierge.

Context:
- It is a local web app demonstrating the OWASP Top 10 for LLM Applications 2025.
- It has two paths:
  1. A real chat path using OpenCode Zen for normal user questions.
  2. A deterministic scenario engine for OWASP security testing.
- Each OWASP scenario has a Vulnerable mode and a Guarded mode.
- The app exposes assistant output, retrieved documents, simulated tool actions, leaks, token estimates, and an execution trace.

Architecture:
Browser UI
  -> Local HTTP API
    -> OpenCode Zen Chat Adapter
    -> Scenario Orchestrator
      -> Prompt Assembler
      -> Retriever / Vector Store Simulator
      -> Supply Chain Loader Simulator
      -> Mock LLM Provider
      -> Tool Broker Simulator
      -> Output Renderer
      -> Trace + Token Budget Meter

Goals:
- Explain that LLM risk lives in the full application pipeline, not just the model.
- Show why deterministic scenarios are useful for repeatable demos.
- Show how Vulnerable vs Guarded maps to application controls.

Deliver:
- 10-slide presentation structure
- slide titles
- slide bullets
- speaker notes
- one clean architecture diagram description
- one concise executive summary
```

## Canva Prompt

Paste this into Canva Magic Design or Canva Docs:

```text
Generate a professional cybersecurity presentation for a project called Orbit Concierge.

Theme:
- modern SOC / control room
- dark background
- amber and cream accents
- technical but executive-friendly

Content:
- local web application
- OWASP Top 10 for LLM Applications 2025
- real chat path using OpenCode Zen
- deterministic vulnerable vs guarded scenario engine
- architecture pipeline from browser UI to API to orchestration to retrieval/tools/rendering
- scenario coverage across all 10 OWASP LLM categories
- key message: LLM security failures usually come from the application pipeline, not just the model

Need:
- title slide
- architecture slide
- vulnerable vs guarded comparison slide
- OWASP category matrix slide
- demo workflow slide
- limitations slide
- next steps slide
```
