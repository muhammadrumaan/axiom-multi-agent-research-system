from langchain_core.callbacks import BaseCallbackHandler

class TokenUsageTracker(BaseCallbackHandler):
    """
    Tracks token usage and LLM invocations for a single pipeline component.
    """

    def __init__(self):
        self.input_tokens = 0
        self.output_tokens = 0
        self.total_tokens = 0
        self.llm_calls = 0
        self.usage_available = True

    def on_llm_end(self, response, **kwargs):
        self.llm_calls += 1

        usage = None

        # Preferred: LangChain AIMessage usage metadata
        for generation_group in response.generations:
            for generation in generation_group:
                message = getattr(generation, "message", None)

                if message is not None:
                    usage = getattr(message, "usage_metadata", None)

                    if usage:
                        break

            if usage:
                break

        if usage:
            input_tokens = usage.get("input_tokens", 0)
            output_tokens = usage.get("output_tokens", 0)
            total_tokens = usage.get(
                "total_tokens",
                input_tokens + output_tokens
            )

        else:
            # Fallback for providers returning usage in llm_output
            llm_output = response.llm_output or {}
            token_usage = llm_output.get("token_usage", {})

            if not token_usage:
                self.usage_available = False
                return

            input_tokens = token_usage.get(
                "prompt_tokens",
                token_usage.get("input_tokens", 0)
            )
            output_tokens = token_usage.get(
                "completion_tokens",
                token_usage.get("output_tokens", 0)
            )
            total_tokens = token_usage.get(
                "total_tokens",
                input_tokens + output_tokens
            )

        self.input_tokens += input_tokens
        self.output_tokens += output_tokens
        self.total_tokens += total_tokens

    def get_usage(self):
        return {
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": self.total_tokens,
            "llm_calls": self.llm_calls,
            "usage_available": self.usage_available
        }


def update_token_usage(current_usage: dict, component: str, new_usage: dict) -> dict:
    """
    Accumulate token usage for each component and recalculate pipeline totals.
    """

    usage = {
        "components": dict(current_usage.get("components", {})),
        "totals": {}
    }

    previous_usage = usage["components"].get(component, {})

    metrics = [
        "input_tokens",
        "output_tokens",
        "total_tokens",
        "llm_calls"
    ]

    # Accumulate usage instead of overwriting it
    component_usage = {}

    for key in metrics:
        component_usage[key] = (
            previous_usage.get(key, 0) + new_usage.get(key, 0)
        )

    usage["components"][component] = component_usage

    # Recalculate overall pipeline totals
    for key in metrics:
        usage["totals"][key] = sum(
            item.get(key, 0)
            for item in usage["components"].values()
        )

    return usage