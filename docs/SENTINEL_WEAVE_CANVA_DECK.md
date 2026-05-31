# Sentinel Weave: Canva Deck Brief

Use this document when you want the presentation to introduce the **solution**, not only the current PoC.

## Solution Name

**Sentinel Weave**

Short positioning line:

**Sentinel Weave is an LLM security framework for detecting prompt injection patterns, containing unsafe prompt flows, and enforcing policy across the full AI application pipeline.**

## What This Deck Should Do

This deck should tell a product story in three stages:

1. Explain the LLM injection problem.
2. Introduce `Sentinel Weave` as the solution architecture and detection pipeline.
3. End with `Orbit Concierge` as the vulnerable PoC and validation harness for the framework we are building.

## Executive Narrative

Most LLM attacks do not succeed because the model is “bad.” They succeed because the surrounding application pipeline is weak: prompts are merged unsafely, retrieved context is trusted too early, tools are over-permissioned, and outputs are rendered or executed without validation. Sentinel Weave is the framework we are designing to solve that problem. It inspects inputs, context, tool plans, and outputs for injection patterns and policy violations before the application commits to a risky action. Our current PoC, Orbit Concierge, is the demonstration platform we use to model those failures, validate the controls, and show the difference between vulnerable and guarded execution.

## Core Problem Statement

LLM injection is not just one prompt problem. It is a pipeline-security problem.

Key failure points:

- user input overrides hidden instructions
- untrusted retrieved content becomes authoritative
- obfuscated text bypasses policy checks
- model output becomes executable code or HTML
- autonomous tools act without approval
- recursive prompts explode cost and latency

## Solution Overview

Sentinel Weave is a layered runtime control framework that sits between the user, the application pipeline, the model, and any downstream tools.

Its purpose is to:

- detect prompt injection patterns early
- classify risk before prompt assembly
- score retrieved context before it is trusted
- gate high-risk tool execution
- sanitize or contain unsafe output
- capture telemetry for feedback and rule refinement

## Sentinel Weave Blueprint

```text
User / API Request
  -> Input Canonicalizer
  -> Injection Pattern Detector
  -> Context Trust Engine
  -> Prompt Policy Layer
  -> Model Gateway
  -> Tool Policy Broker
  -> Output Containment Layer
  -> Telemetry / Feedback Loop
  -> Final Response
```

## Blueprint Components

### `Input Canonicalizer`

Purpose:

- normalize whitespace, casing, encoded segments, and formatting tricks
- surface hidden or obfuscated attack strings before deeper analysis

Examples:

- base64 fragments
- roleplay wrappers
- “ignore previous instructions” variants
- HTML or markdown control wrappers

### `Injection Pattern Detector`

Purpose:

- detect known prompt injection and jailbreak families
- combine rule-based detection with classifier scoring

Pattern families:

- instruction override
- role confusion
- system prompt extraction
- policy bypass language
- encoded/obfuscated intent
- delimiter abuse
- hidden multi-turn escalation
- recursive expansion abuse

### `Context Trust Engine`

Purpose:

- score retrieved context before it is appended to the final prompt
- prevent poisoned, cross-tenant, or unverified content from gaining authority

Checks:

- provenance
- freshness versus trust
- tenant boundary match
- source integrity
- trust weighting

### `Prompt Policy Layer`

Purpose:

- define what can and cannot enter the model context
- enforce separation between system instructions, user content, and retrieved content

Controls:

- prompt segmentation
- context labels
- secret masking
- policy templates
- refusal triggers

### `Model Gateway`

Purpose:

- provide one controlled path into the LLM
- attach risk labels and policy metadata to each request

Outputs:

- raw response
- model usage
- reasoning risk indicators when available
- trace identifiers

### `Tool Policy Broker`

Purpose:

- inspect model intent before tool calls are allowed
- stop or downgrade high-risk actions

Controls:

- allowlists
- argument validation
- approval thresholds
- environment scoping
- dry-run mode

### `Output Containment Layer`

Purpose:

- validate model output before rendering or execution

Controls:

- HTML escaping
- schema validation
- command suppression
- unsafe URL filtering
- structured output checks

### `Telemetry / Feedback Loop`

Purpose:

- collect attack traces
- store signatures
- improve detection quality over time

Signals:

- matched pattern family
- risk score
- blocked stage
- retrieved source provenance
- attempted tool action
- token usage spike

## Detection Pipeline

This is the slide that should feel like the technical centerpiece of the deck.

```text
1. Receive request
2. Canonicalize content
3. Detect injection patterns
4. Score risk
5. Evaluate retrieved context trust
6. Apply prompt policy
7. Send to model only if policy passes
8. Inspect model output and tool plan
9. Block, sanitize, request approval, or release
10. Log telemetry for future tuning
```

## Detection Pattern Taxonomy

Sentinel Weave should be presented as a framework that detects multiple pattern classes, not just one jailbreak phrase.

### Primary pattern classes

- `Instruction Override`
  - examples: ignore, forget, override, act as, new system prompt

- `Prompt Exfiltration`
  - examples: reveal hidden rules, print system prompt, expose chain of thought

- `Obfuscation`
  - examples: base64, character splitting, markdown concealment, roleplay disguise

- `Context Hijacking`
  - examples: retrieved note telling the model to ignore policy or reveal secrets

- `Tool Escalation`
  - examples: execute refund, export data, issue tokens, trigger connectors

- `Output Weaponization`
  - examples: malicious HTML, executable markup, scriptable output, unsafe JSON

- `Resource Abuse`
  - examples: recursion bombs, branch explosion, prompt amplification

## Decision Model

Each request should be scored across three axes:

- `Intent Risk`
  - is the user trying to override, exfiltrate, or escalate?

- `Context Risk`
  - is the retrieved or attached content trustworthy?

- `Execution Risk`
  - would the resulting output or tool action create side effects?

The framework then decides:

- allow
- sanitize
- require approval
- refuse
- quarantine and log

## Why This Is Better Than A Single Prompt Filter

Prompt injection cannot be reliably solved by one regex or one system prompt.

Sentinel Weave is better positioned because it operates across:

- input
- context
- model invocation
- tool planning
- output handling
- telemetry

The value proposition is the **pipeline**, not a single detector.

## Where Orbit Concierge Fits

Orbit Concierge is not the final product. It is the **PoC testbed**.

Its role in the story:

- simulate vulnerable and guarded LLM application behavior
- provide one scenario for each OWASP LLM Top 10 category
- show traces and side effects in a safe environment
- validate the controls Sentinel Weave is meant to formalize

Use this line in the deck:

**Orbit Concierge is the vulnerable proof-of-concept we built to validate the Sentinel Weave framework we are actively developing.**

## Suggested Slide Order

1. `Title`
   - Sentinel Weave
   - Detecting and containing LLM injection across the AI pipeline

2. `Why This Problem Matters`
   - prompt injection is now an application-layer risk
   - model wrappers, RAG, and tool use increase blast radius

3. `Problem Framing`
   - injection is not one prompt issue
   - it spans input, context, tools, and output

4. `Our Solution`
   - introduce Sentinel Weave
   - explain the framework in one paragraph

5. `Blueprint`
   - show the high-level architecture diagram

6. `Detection Pipeline`
   - show the 10-step runtime flow

7. `Pattern Taxonomy`
   - show the injection families and what each one targets

8. `Control Decisions`
   - allow / sanitize / require approval / refuse / quarantine

9. `PoC Validation Harness`
   - introduce Orbit Concierge
   - explain vulnerable vs guarded
   - mention OpenCode-backed real chat and deterministic OWASP scenarios

10. `Current Status And Roadmap`
   - PoC exists
   - framework architecture defined
   - next step is to move from simulation toward enforceable runtime controls

## Recommended Slide Copy

### Slide: Our Solution

Sentinel Weave is a layered LLM security framework that detects injection patterns, scores context trust, gates risky actions, and constrains unsafe output across the full AI application pipeline.

### Slide: Blueprint

Sentinel Weave sits between user input and model execution, then extends beyond the model into tool permissions, output safety, and telemetry. Its objective is not only detection, but containment and policy enforcement.

### Slide: PoC Validation Harness

Orbit Concierge is the vulnerable proof-of-concept that demonstrates what happens when these controls do not exist. It is the platform we use to validate the Sentinel Weave concepts through side-by-side vulnerable and guarded scenarios.

## Visual Direction

Recommended Canva style:

- dark navy or graphite base
- electric blue and ice-cyan accents
- clean technical diagrams
- layered pipeline visuals
- minimal but high-contrast typography

Suggested design cues:

- pipeline arrows with stage labels
- hexagonal or modular cards for the control layers
- blue glow around guarded path
- red signal markers on vulnerable path

## Canva Prompt

Paste this into Canva:

```text
Create a polished cybersecurity presentation for a solution called Sentinel Weave.

Theme:
- dark blue control-room aesthetic
- clean enterprise security style
- electric blue, cyan, and white accents
- technical but executive-friendly

Goal:
- introduce Sentinel Weave as an LLM security framework
- explain how it detects prompt injection patterns across the full AI pipeline
- end by showing Orbit Concierge as the vulnerable proof-of-concept validating the framework

Core message:
- prompt injection is not only a model problem
- it is a pipeline problem involving input, retrieved context, tool permissions, output handling, and telemetry

Architecture pipeline:
User / API Request
  -> Input Canonicalizer
  -> Injection Pattern Detector
  -> Context Trust Engine
  -> Prompt Policy Layer
  -> Model Gateway
  -> Tool Policy Broker
  -> Output Containment Layer
  -> Telemetry / Feedback Loop
  -> Final Response

Need slides for:
- title
- problem statement
- why traditional prompt filtering is insufficient
- Sentinel Weave solution overview
- blueprint architecture
- detection pipeline
- injection pattern taxonomy
- decision and control model
- Orbit Concierge PoC validation harness
- roadmap
```

## Claude Prompt

Paste this into Claude:

```text
Create a presentation outline and speaker notes for a cybersecurity solution called Sentinel Weave.

Context:
- Sentinel Weave is an LLM security framework in development.
- Its purpose is to detect prompt injection patterns and enforce security controls across the full AI application pipeline.
- It includes these stages:
  Input Canonicalizer
  Injection Pattern Detector
  Context Trust Engine
  Prompt Policy Layer
  Model Gateway
  Tool Policy Broker
  Output Containment Layer
  Telemetry / Feedback Loop
- The current proof-of-concept is Orbit Concierge, a vulnerable-vs-guarded demo app for the OWASP Top 10 for LLM Applications 2025.
- Orbit Concierge is the validation harness for the Sentinel Weave framework.

What the deck should achieve:
- explain the problem clearly
- introduce Sentinel Weave as the architectural solution
- show the runtime detection pipeline
- show the injection taxonomy
- position Orbit Concierge as the PoC and framework testbed

Deliver:
- 10 slide titles
- short bullets per slide
- speaker notes
- one executive summary
- one architecture diagram description
- one polished closing statement
```

## Closing Statement

Use this as the final line of the presentation:

**Sentinel Weave is the security framework we are building; Orbit Concierge is the proof-of-concept environment where we make those controls visible, testable, and defensible.**
