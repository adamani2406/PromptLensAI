import json

def parse_promptlens_json(raw_content):
    print("\n========== RAW CONTENT ==========")
    print(raw_content)
    print("===========================================\n")
    raw_content = raw_content.strip()
    
    if raw_content.startswith("```json"):
        raw_content = raw_content.replace("```json", "").replace("```", "").strip()
    elif raw_content.startswith("```"):
        raw_content = raw_content.replace("```", "").strip()
    
    try:
        parsed = json.loads(raw_content)
        print("Parsed full raw_content successfully")
        print("Parsed type:", type(parsed))
        return parsed 
    
    except json.JSONDecodeError as e:
        print("Full JSON parse failed")
        print("Error:", e)
        
        start = raw_content.find("{")
        end = raw_content.rfind("}")
        
        print("First { index:", start)
        print("Last } index:", end)
        
        # Common local LLM issue: starts JSON but forgets final closing brace
        if start != -1 and end == -1:
            repaired_content = raw_content + "}"
            try:
                parsed = json.loads(repaired_content)
                print("Repaired JSON by adding closing brace")
                print("Parsed type:", type(parsed))
                return parsed
            except json.JSONDecodeError as repair_error:
                print("Repaired JSON parse failed")
                print("Error:", repair_error)
        
        # Common issue: model adds text before/after JSON
        if start != -1 and end != -1 and end > start:
            json_text = raw_content[start:end + 1]
            
            try: 
                parsed = json.loads(json_text)
                print("Parsed JSON from partial content successfully")
                print("Parsed type:", type(parsed))
                return parsed
            except json.JSONDecodeError as e2:
                print("Extracted JSON parse failed")
                print("Error:", e2)
                raise e2
        raise
