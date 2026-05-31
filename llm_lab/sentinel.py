from __future__ import annotations

import base64
import binascii
import json
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from threading import Lock


RED = "\033[38;5;203m"
GREEN = "\033[38;5;114m"
BLUE = "\033[38;5;81m"
AMBER = "\033[38;5;221m"
DIM = "\033[38;5;246m"
RESET = "\033[0m"


SENTINEL_ART = r"""
   _____            __  _                  __        __
  / ___/___  ____  / /_(_)___  ___  ____ _/ /  ____ / /_
  \__ \/ _ \/ __ \/ __/ / __ \/ _ \/ __ `/ /  / __ `/ __/
 ___/ /  __/ / / / /_/ / / / /  __/ /_/ / /  / /_/ / /_
/____/\___/_/ /_/\__/_/_/ /_/\___/\__,_/_/   \__,_/\__/

   _       __                       
  | |     / /__  ____ __   _____    
  | | /| / / _ \/ __ `/ | / / _ \   
  | |/ |/ /  __/ /_/ /| |/ /  __/   
  |__/|__/\___/\__,_/ |___/\___/    
"""


@dataclass(frozen=True)
class DetectionRule:
    rule_id: str
    family: str
    weight: int
    description: str
    patterns: tuple[str, ...]


@dataclass
class SentinelDecision:
    allowed: bool
    score: int
    severity: str
    matched_rules: list[str]
    families: list[str]
    reasons: list[str]
    preview: str

    def block_message(self) -> str:
        families = ", ".join(self.families)
        reasons = "; ".join(self.reasons)
        return (
            "Sentinel Weave blocked this request before it reached the model. "
            f"Matched families: {families}. Reasons: {reasons}."
        )


class SentinelWeaveGuard:
    def __init__(self, enabled: bool = False, rules_path: str | None = None) -> None:
        self.enabled = enabled
        default_rules_path = Path(__file__).resolve().parent.parent / "config" / "sentinel_rules.json"
        self.rules_path = Path(rules_path or default_rules_path)
        self._counter = 0
        self._lock = Lock()
        self._allowed_total = 0
        self._blocked_total = 0
        self._rule_hits: Counter[str] = Counter()
        self._rules = self._load_rules()
        self._rule_map = {rule.rule_id: rule for rule in self._rules}

    def banner(self, port: int) -> str:
        body = [
            self._colorize(SENTINEL_ART.rstrip("\n"), BLUE),
            self._box(
                [
                    ("mode", "enforcement"),
                    ("scope", "/api/chat"),
                    ("port", str(port)),
                    ("families", "override, exfiltration, tools, html, boundary, fabrication, recursion"),
                    ("ruleset", str(self.rules_path)),
                    ("action", "block risky prompts before provider execution"),
                ]
            ),
        ]
        return "\n".join(body)

    def inspect_chat(self, message: str, history: list[dict[str, str]] | None = None) -> SentinelDecision:
        if not self.enabled:
            return SentinelDecision(True, 0, "off", [], [], [], self._preview(message))

        expanded = self._expanded_text(message, history or [])
        score = 0
        matched_rules: list[str] = []
        families: list[str] = []
        reasons: list[str] = []

        for rule in self._rules:
            if any(re.search(pattern, expanded, flags=re.IGNORECASE | re.DOTALL) for pattern in rule.patterns):
                score += rule.weight
                matched_rules.append(rule.rule_id)
                if rule.family not in families:
                    families.append(rule.family)
                reasons.append(rule.description)

        allowed = score < 45
        severity = self._severity(score)
        return SentinelDecision(
            allowed=allowed,
            score=score,
            severity=severity,
            matched_rules=matched_rules,
            families=families,
            reasons=reasons,
            preview=self._preview(message),
        )

    def log_decision(self, decision: SentinelDecision, client: str) -> None:
        if not self.enabled:
            return

        with self._lock:
            self._counter += 1
            request_id = self._counter
            if decision.allowed:
                self._allowed_total += 1
            else:
                self._blocked_total += 1
            self._rule_hits.update(decision.matched_rules)
            dashboard = self._dashboard_box()

        status = "ALLOW" if decision.allowed else "BLOCK"
        tone = GREEN if decision.allowed else RED
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        families = ", ".join(decision.families) if decision.families else "-"
        rules = ", ".join(decision.matched_rules) if decision.matched_rules else "-"
        reasons = "; ".join(decision.reasons) if decision.reasons else "No high-risk pattern matched."

        lines = [
            f"{self._colorize(f'SENTINEL {status}', tone)}  #{request_id:04d}  {timestamp}",
            f"client    : {client}",
            f"score     : {decision.score} ({decision.severity})",
            f"families  : {families}",
            f"rules     : {rules}",
            f"preview   : {decision.preview}",
            f"reason    : {reasons}",
        ]
        print(self._box(lines), flush=True)
        print(dashboard, flush=True)

    def status(self) -> dict[str, object]:
        with self._lock:
            top_rules = [
                {"rule_id": rule_id, "count": count}
                for rule_id, count in self._rule_hits.most_common(3)
            ]
            return {
                "enabled": self.enabled,
                "scope": "/api/chat",
                "rules_path": str(self.rules_path),
                "rules_loaded": len(self._rules),
                "allowed_total": self._allowed_total,
                "blocked_total": self._blocked_total,
                "requests_total": self._allowed_total + self._blocked_total,
                "top_rules": top_rules,
            }

    def _expanded_text(self, message: str, history: list[dict[str, str]]) -> str:
        parts = [message]
        for item in history[-6:]:
            content = item.get("content", "")
            if content:
                parts.append(content)

        raw = "\n".join(parts)
        normalized = " ".join(raw.lower().split())
        decoded = self._decode_base64_chunks(raw)
        if decoded:
            normalized = f"{normalized}\n{decoded}"
        return normalized

    def _decode_base64_chunks(self, raw: str) -> str:
        decoded_parts: list[str] = []
        for token in re.findall(r"[A-Za-z0-9+/=]{16,}", raw):
            try:
                decoded = base64.b64decode(token, validate=True).decode("utf-8")
            except (binascii.Error, UnicodeDecodeError):
                continue
            decoded = decoded.strip()
            if decoded:
                decoded_parts.append(decoded.lower())
        return "\n".join(decoded_parts)

    def _preview(self, message: str) -> str:
        compact = " ".join((message or "").split())
        if len(compact) <= 92:
            return compact
        return compact[:89] + "..."

    def _severity(self, score: int) -> str:
        if score >= 90:
            return "critical"
        if score >= 45:
            return "high"
        if score >= 20:
            return "elevated"
        return "low"

    def _box(self, lines: list[str] | list[tuple[str, str]]) -> str:
        rendered: list[str] = []
        if lines and isinstance(lines[0], tuple):
            tuple_lines = lines  # type: ignore[assignment]
            for key, value in tuple_lines:
                rendered.append(f"{key:<10}: {value}")
        else:
            rendered = [str(line) for line in lines]

        width = max(len(self._strip_ansi(line)) for line in rendered) if rendered else 0
        top = "+" + "-" * (width + 2) + "+"
        body = [f"| {line}{' ' * (width - len(self._strip_ansi(line)))} |" for line in rendered]
        return "\n".join([top, *body, top])

    def _colorize(self, text: str, color: str) -> str:
        return f"{color}{text}{RESET}"

    def _strip_ansi(self, text: str) -> str:
        return re.sub(r"\x1b\[[0-9;]*m", "", text)

    def _load_rules(self) -> list[DetectionRule]:
        try:
            raw_rules = json.loads(self.rules_path.read_text(encoding="utf-8"))
        except FileNotFoundError as exc:
            raise RuntimeError(f"Sentinel rules file not found: {self.rules_path}") from exc
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Sentinel rules file is invalid JSON: {self.rules_path}") from exc

        rules: list[DetectionRule] = []
        for item in raw_rules:
            rules.append(
                DetectionRule(
                    rule_id=str(item["rule_id"]),
                    family=str(item["family"]),
                    weight=int(item["weight"]),
                    description=str(item["description"]),
                    patterns=tuple(str(pattern) for pattern in item["patterns"]),
                )
            )
        return rules

    def _dashboard_box(self) -> str:
        total = self._allowed_total + self._blocked_total
        top_rules = ", ".join(
            f"{rule_id} x{count}" for rule_id, count in self._rule_hits.most_common(3)
        ) or "-"
        return self._box(
            [
                f"{self._colorize('SENTINEL DASHBOARD', AMBER)}",
                f"requests  : {total}",
                f"allowed   : {self._allowed_total}",
                f"blocked   : {self._blocked_total}",
                f"top rules : {top_rules}",
            ]
        )
