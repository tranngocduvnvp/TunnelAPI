from app.core.config import settings

def calculate_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    if model not in settings.COST_CONFIG:
        return 0.0
    
    config = settings.COST_CONFIG[model]
    input_cost = (prompt_tokens / 1000) * config["input_cost_per_1k"]
    output_cost = (completion_tokens / 1000) * config["output_cost_per_1k"]
    
    return input_cost + output_cost
