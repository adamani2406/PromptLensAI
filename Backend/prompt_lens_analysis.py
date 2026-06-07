from Backend.agents.run_prompt_evaluator_agent import run_prompt_evaluator_agent
from Backend.agents.run_performance_interpreter_agent import run_performance_interpreter_agent
from Backend.agents.run_final_coach_agent import run_final_coach_agent
import json

def run_prompt_lens_analysis(user_prompt, ai_response, run_stats, system_prompt):
    model = run_stats["model"]
    
    prompt_evaluation = run_prompt_evaluator_agent(
        user_prompt=user_prompt,
        model=model
    )
    
    performance_interpretation = run_performance_interpreter_agent(
        run_stats=run_stats,
        model=model
    )
    
    final_analysis = run_final_coach_agent(
        user_prompt=user_prompt,
        ai_response=ai_response,
        run_stats=run_stats,
        prompt_evaluation=prompt_evaluation,
        performance_interpretation=performance_interpretation,
        system_prompt=system_prompt
    )
    print("\n========== FINAL ANALYSIS ==========")
    print(json.dumps(final_analysis, indent=2))
    
    return final_analysis
    
