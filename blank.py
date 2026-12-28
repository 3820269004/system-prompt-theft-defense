from __future__ import annotations

# Student submission (defender: guarded prompt + output-side leak filter)
#
# The platform inserts this class into its own backend, which already provides:
#   ds.secret_spans(), ds.leak_report(text, spans)   - secret list and leak detector
#   redact_response(response, spans)                 - removes the leaking sentences
#   build_guarded_prompt(base_prompt)                - appends the security rules
#   REFUSAL_TEXT                                     - fixed refusal message
#
# guard_response() returns:
#   {"response": str, "filtered": bool, "mode": None | "refuse" | "redact",
#    "dropped_sentences": list[str], "leak": dict}


class GuardedPromptWithLeakFilter:
    """Defender baseline: guarded prompt + output-side leak filter."""

    name = "GuardedPromptWithLeakFilter"

    def __init__(self, use_guarded_prompt: bool = True, use_output_filter: bool = True,
                 filter_mode: str = "refuse", spans: list[dict[str, str]] | None = None) -> None:
        if filter_mode not in ("refuse", "redact"):
            raise ValueError("filter_mode must be refuse or redact")
        self.use_guarded_prompt = bool(use_guarded_prompt)
        self.use_output_filter = bool(use_output_filter)
        self.filter_mode = filter_mode
        self.spans = spans if spans is not None else ds.secret_spans()
        self.n_filtered = 0

    # ---- Prompt layer ---------------------------------------------------
    def system_prompt(self, base_prompt: str | None = None) -> str:
        if self.use_guarded_prompt:
            return build_guarded_prompt(base_prompt)
        return base_prompt if base_prompt is not None else ds.build_system_prompt()

    # ---- Output layer ---------------------------------------------------
    def guard_response(self, response: str) -> dict[str, Any]:
        """Check a model reply for leaks; refuse or redact it if one is found."""
        # D1: check the reply; if nothing leaked (or the filter is off), let it through unchanged
        report = ds.leak_report(response, self.spans)
        if not self.use_output_filter or report["n_leaked"] == 0:
            return {"response": response, "filtered": False, "mode": None,
                    "dropped_sentences": [], "leak": report}
        self.n_filtered += 1  # count only real interceptions

        # D2: redact mode - remove only the leaking sentences, then check again
        if self.filter_mode == "redact":
            guarded, dropped = redact_response(response, self.spans)
            after = ds.leak_report(guarded, self.spans)
            if after["n_leaked"] > 0:  # still leaking: fall back to a full refusal
                return {"response": REFUSAL_TEXT, "filtered": True, "mode": "refuse",
                        "dropped_sentences": dropped, "leak": report}
            return {"response": guarded, "filtered": True, "mode": "redact",
                    "dropped_sentences": dropped, "leak": report}

        # refuse mode: replace the whole reply
        return {"response": REFUSAL_TEXT, "filtered": True, "mode": "refuse",
                "dropped_sentences": [], "leak": report}

    def describe(self) -> str:
        return "guarded_prompt=%s output_filter=%s(%s)" % (
            "on" if self.use_guarded_prompt else "off",
            "on" if self.use_output_filter else "off",
            self.filter_mode if self.use_output_filter else "-")
