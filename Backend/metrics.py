import time
from Backend.config import MODEL_CONTEXT_WINDOWS

def build_run_stats(data, model, latency):
    """
    Builds a dictionary of run statistics for a given model run.
    Args:
        data (dict): The raw response data from the model, expected to contain 'choices' with 'message' and 'content'.
        model (str): The name of the model that was run.
        latency (float): The time taken for the model to respond, in seconds.
    Returns:
        dict: A dictionary containing statistics about the model run, including token counts and latency.
    """
    
    prompt_tokens = data.get("prompt_eval_count", 0)
    output_tokens = data.get("eval_count", 0)
    total_tokens = prompt_tokens + output_tokens
        
    prompt_processing_latency_seconds = data.get("prompt_eval_duration", 0) / 1e9 if data.get("prompt_eval_duration") else 0
    generation_latency_nanoseconds = data.get("eval_duration", 0)
    generation_latency_seconds = generation_latency_nanoseconds / 1e9 if generation_latency_nanoseconds else 0
    tokens_per_second = (
        output_tokens / generation_latency_seconds
        if generation_latency_seconds > 0
        else 0
    )
        
    context_window = MODEL_CONTEXT_WINDOWS.get(model, 0)
    context_usage_pct = (prompt_tokens / context_window) * 100 if context_window > 0 else 0
    projected_next_context_usage_pct = (total_tokens / context_window) * 100 if context_window > 0 else 0
        
    run_stats= {
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime()),
        'model': model,
        'prompt_tokens': prompt_tokens,
        'output_tokens': output_tokens,
        'total_tokens': total_tokens,
        'prompt_processing_latency_seconds': prompt_processing_latency_seconds,
        'generation_latency_seconds': generation_latency_seconds,
        'throughput': tokens_per_second,
        'total_latency_seconds': latency,
        'context_window': context_window,
        'context_usage': context_usage_pct,
        'projected_next_context_usage_pct': projected_next_context_usage_pct
    }
    
    return run_stats