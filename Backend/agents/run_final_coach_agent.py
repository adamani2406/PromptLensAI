import json
from Backend.ollama_client import call_ollama_json

def infer_prompt_category(prompt_evaluation_score):
    if prompt_evaluation_score >= 8:
        return "CLEAR_AND_SPECIFIC"
    elif prompt_evaluation_score >= 5:
        return "BROAD_BUT_USABLE"
    elif prompt_evaluation_score >= 3:
        return "OUTPUT_UNCONSTRAINED"
    return "VAGUE"

def normalize_final_coach_output(parsed, user_prompt, prompt_evaluation, performance_interpretation):
    if isinstance(parsed, list):
        parsed = parsed[0] if parsed else {}
    
    if not isinstance(parsed, dict):
        parsed = {}
    
    total_score = prompt_evaluation.get("total_prompt_score", 0)
    prompt_category = infer_prompt_category(total_score)

    final_output = {
        "prompt_quality_score": total_score,
        "prompt_category": parsed.get("prompt_category") or prompt_category,
        "observation": parsed.get("observation") or "No observation returned.",
        "diagnosis": parsed.get("diagnosis") or "No diagnosis returned.",
        "next_turn_impact": (
            parsed.get("next_turn_impact")
            or performance_interpretation.get("next_turn_performance_impact")
            or "No next-turn impact returned."
        ),
        "improved_prompt": parsed.get("improved_prompt") or user_prompt,
        "prompt_engineering_lesson": (
            parsed.get("prompt_engineering_lesson")
            or "No prompt engineering lesson returned."
        ),
        "prompt_evaluation": prompt_evaluation,
        "performance_interpretation": performance_interpretation
    }
    
    return final_output
    
def run_final_coach_agent(user_prompt, ai_response, run_stats, prompt_evaluation, performance_interpretation, system_prompt):
    final_prompt = f"""
        You are the Final PromptLens Coach.

        Your job is to synthesize the prompt evaluation and performance interpretation into a final user-facing coaching report.

        Do NOT rescore the prompt.
        Do NOT override the prompt evaluation scores.
        Do NOT invent problems.
        Do NOT discuss CPU, GPU, hardware, or infrastructure.

        USER PROMPT:
        {user_prompt}

        AI RESPONSE:
        {ai_response}

        RUN STATS:
        {json.dumps(run_stats, indent=2)}

        PROMPT EVALUATION:
        {json.dumps(prompt_evaluation, indent=2)}

        PERFORMANCE INTERPRETATION:
        {json.dumps(performance_interpretation, indent=2)}

        Rules:
        - prompt_quality_score must equal prompt_evaluation_score ONLY.
        - prompt_category should be based on the prompt evaluation scores.
        - improved_prompt must never be empty.
        - improved_prompt must preserve the user's original intent.
        - If the user asked for bullets, keep bullets.
        - If the user asked for a specific count, keep that count.
        - Use performance interpretation only to explain token/latency/context behavior.
        - Keep the response practical and concise.

        Return ONLY valid JSON.

        {{
            "prompt_quality_score": 0,
            "prompt_category": "",
            "diagnosis": "",
            "improved_prompt": "",
            "prompt_engineering_lesson": ""
        }}
    """
    
    messages = [
            {
                "role": "system",
                "content": "You are the Final PromptLens Coach. Return only valid JSON."
            },
            {
                "role": "user",
                "content": final_prompt
            }
    ]
    
    try:
        parsed = call_ollama_json(model=run_stats["model"], messages=messages)
        final_output = normalize_final_coach_output(parsed, user_prompt, prompt_evaluation, performance_interpretation)
        print("\n========== FINAL COACH OUTPUT ==========")
        print(json.dumps(final_output, indent=2))
        return final_output
    
    except Exception as e:
        print(f"run_final_coach_agent error: {e}")
        return {
            "prompt_quality_score": prompt_evaluation.get("total_prompt_score", 0),
            "prompt_category": infer_prompt_category(prompt_evaluation.get("total_prompt_score", 0)),
            "diagnosis": "Final coaching generation failed, but prompt evaluation and performance interpretation are still available.",
            "improved_prompt": user_prompt,
            "prompt_engineering_lesson": "PromptLens uses fallback handling so the app remains stable even when LLM-generated coaching fails.",
            "prompt_evaluation": prompt_evaluation,
            "performance_interpretation": performance_interpretation
        }
        
