import json
from Backend.ollama_client import call_ollama_json


def classify_token_usage(total_token):
    if total_token < 500:
        return "LOW"
    elif total_token < 2000:
        return "MEDIUM"
    else:
        return "HIGH"

def classify_latency(total_latency_seconds):
    if total_latency_seconds < 3:
        return "LOW"
    elif total_latency_seconds < 10:
        return "MEDIUM"
    return "HIGH"

def classify_context_usage(context_usage):
    context_usage_pct = context_usage * 100
    if context_usage_pct < 25:
        return "LOW"
    elif context_usage_pct < 75:
        return "MEDIUM"
    return "HIGH"

def classify_latency_driver(prompt_processing_latency_seconds, generation_latency):
    if prompt_processing_latency_seconds > generation_latency * 1.25:
        return "PROMPT_PROCESSING"
    elif generation_latency > prompt_processing_latency_seconds * 1.25:
        return "GENERATION"
    return "BALANCED"


def run_performance_interpreter_agent(run_stats, model):
    token_usage_level = classify_token_usage(run_stats.get("total_tokens",0))
    latency_level = classify_latency(run_stats.get("total_latency_seconds",0))
    context_usage_level = classify_context_usage(run_stats.get("context_usage",0))
    primary_latency_driver = classify_latency_driver(
        run_stats.get("prompt_processing_latency_seconds",0),
        run_stats.get("generation_latency_seconds",0)
    )
    
    deterministic_summary = {
        "token_usage_level": token_usage_level,
        "latency_level": latency_level,
        "context_usage_level": context_usage_level,
        "primary_latency_driver": primary_latency_driver
    }
    
    interpreter_prompt = f"""
        You are a Performance Interpreter Agent.

        Your job is to explain LLM runtime metrics in simple terms.

        Do NOT evaluate prompt quality.
        Do NOT rewrite the user's prompt.
        Do NOT discuss CPU, GPU, hardware, or infrastructure.
        Do NOT change the deterministic classification.

        RUN STATS:
        {json.dumps(run_stats, indent=2)}

        DETERMINISTIC CLASSIFICATION:
        {json.dumps(deterministic_summary, indent=2)}

        Return ONLY valid JSON.

        Only fill these two fields:

        {{
            "performance_insight": "",
            "next_turn_performance_impact": ""
        }}
    """

    
    messages = [
            {
                "role": "system",
                "content": "You explain LLM performance metrics. Return only valid JSON."
            },
            {
                "role": "user",
                "content": interpreter_prompt
            }
    ]
    
    try:
        parsed = call_ollama_json(model=model, messages=messages)
        
        print("\n========== PERFORMANCE INTERPRETER OUTPUT ==========")
        print(json.dumps(parsed, indent=2))
        return {
            "token_usage_level": token_usage_level,
            "latency_level": latency_level,
            "context_usage_level": context_usage_level,
            "primary_latency_driver": primary_latency_driver,
            "performance_insight": parsed.get("performance_insight", "No performance insight returned."),
            "next_turn_performance_impact": parsed.get("next_turn_performance_impact", "No next turn impact insight returned.")
        }
    except Exception as e:
        print(f"run_performance_interpreter_agent error: {e}")
        
        return {
            "token_usage_level": token_usage_level,
            "latency_level": latency_level,
            "context_usage_level": context_usage_level,
            "primary_latency_driver": primary_latency_driver,
            "performance_insight": "Performance interpretation could not be generated.",
            "next_turn_performance_impact": "Unavailable."
        }
