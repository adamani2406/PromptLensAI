import json
import requests
from Backend.ollama_client import call_ollama_json

def clamp_score(score):
    try:
        score = int(score)
    except (ValueError, TypeError):
        print(f"Warning: Score '{score}' is not an integer. Defaulting to 0.")
        return 0
    
    return max(0, min(score, 2))

def normalize_prompt_evaluation(evaluation):
    if isinstance(evaluation, list):
        evaluation = evaluation[0] if evaluation else {}

    if not isinstance(evaluation, dict):
        evaluation = {}
    
    normalized = {
        "clarity_score": clamp_score(evaluation.get("clarity_score")),
        "context_score": clamp_score(evaluation.get("context_score")),
        "constraint_score": clamp_score(evaluation.get("constraint_score")),
        "specificity_score": clamp_score(evaluation.get("specificity_score")),
        "actionability_score": clamp_score(evaluation.get("actionability_score")),
        "prompt_structure_insight": str(
            evaluation.get("prompt_structure_insight")
            or "No prompt structure insight returned."
        )
    }
    
    normalized["total_prompt_score"] = (
        normalized["clarity_score"]
        + normalized["context_score"]
        + normalized["constraint_score"]
        + normalized["specificity_score"]
        + normalized["actionability_score"]
    )

    return {
        "clarity_score": normalized["clarity_score"],
        "context_score": normalized["context_score"],
        "constraint_score": normalized["constraint_score"],
        "specificity_score": normalized["specificity_score"],
        "actionability_score": normalized["actionability_score"],
        "total_prompt_score": normalized["total_prompt_score"],
        "prompt_structure_insight": normalized["prompt_structure_insight"]
    }


def run_prompt_evaluator_agent(user_prompt, model):
    evaluator_prompt = f"""
        You are a Prompt Structure Evaluator.

        Evaluate ONLY the quality of the user's prompt.
        Do not evaluate the AI response.
        Do not evaluate runtime metrics.

        USER PROMPT:
        {user_prompt}

        Score each dimension from 0 to 2:

        clarity_score:
        0 = unclear task
        1 = somewhat clear
        2 = clear task

        context_score:
        0 = missing important user/domain context
        1 = some context
        2 = enough context for a tailored answer

        constraint_score:
        0 = no format/length/depth constraints
        1 = some constraints
        2 = clear constraints

        specificity_score:
        0 = broad or generic
        1 = moderately specific
        2 = highly specific

        actionability_score:
        0 = hard to produce a useful answer
        1 = usable but generic
        2 = likely to produce a useful tailored answer

        Important:
        A prompt can be clear but still low-quality if it lacks context.
        For example, "Explain how to file taxes" has clarity_score 2 but context_score 0.

        Return ONLY valid JSON.

        {{
            "clarity_score": 0,
            "context_score": 0,
            "constraint_score": 0,
            "specificity_score": 0,
            "actionability_score": 0,
            "prompt_structure_insight": ""
        }}
    """
    
    messages = [
            {
                "role": "system",
                "content": "You are a Prompt Structure Evaluator. Return only valid JSON."
            },
            {
                "role": "user",
                "content": evaluator_prompt
            }
    ]
    
    try:
        parsed = call_ollama_json(model=model, messages=messages)
        print("\n========== PROMPT EVALUATOR OUTPUT ==========")
        print(json.dumps(parsed, indent=2))
        return normalize_prompt_evaluation(parsed)
    except requests.exceptions.RequestException as e:
        print(f"run_prompt_evaluator_agent - Error calling Ollama API: {e}")
        return {
            "clarity_score": 0,
            "context_score": 0,
            "constraint_score": 0,
            "specificity_score": 0,
            "actionability_score": 0,
            "total_prompt_score": 0,
            "prompt_structure_insight": "No prompt structure insight returned."
    }
