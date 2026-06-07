import requests
import time
from Backend.config import OLLAMA_API_URL
from Backend.output_parser import parse_promptlens_json


def call_ollama(model, messages, timeout=120, response_format=None):
    """
    Calls the Ollama API with the given model and messages.
    Args:
        model (str): The name of the model to use.
        messages (list): A list of message dicts, each with 'role' and 'content' keys.
        timeout (int): The maximum time to wait for a response, in seconds.
        response_format (str): Optional Ollama response format, such as "json".
    Returns:
        dict: The raw response data and request latency.
    Raises:
        requests.exceptions.RequestException: If the API call fails or times out.
    """

    payload = {
        "model": model,
        "messages": messages,
        "stream": False
    }

    if response_format:
        payload["format"] = response_format
    
    start = time.time()
    response = requests.post(OLLAMA_API_URL, json=payload, timeout=timeout)
    response.raise_for_status()
    end = time.time()

    return {
        "data": response.json(),
        "latency": end - start
    }


def call_ollama_json(model, messages, timeout=120):
    response = call_ollama(
        model=model,
        messages=messages,
        timeout=timeout,
        response_format="json"
    )
    raw_content = response["data"].get("message", {}).get("content", "")
    return parse_promptlens_json(raw_content)
