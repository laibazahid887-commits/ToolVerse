import json

def normalize_quotes(text: str) -> str:
    """Replaces smart/curly quotes with standard ASCII quotes."""
    return text.replace('“', '"').replace('”', '"').replace('‘', "'").replace('’', "'")

def process_json_view(raw_json_str: str) -> dict:
    """
    Validates, parses, formats, and generates clean JSON tree data with strict key order preservation.
    """
    if not raw_json_str or not raw_json_str.strip():
        return {'success': False, 'error': 'Please paste or type a valid JSON payload.'}

    cleaned_str = normalize_quotes(raw_json_str.strip())

    try:
        parsed_data = json.loads(cleaned_str)

        formatted_json = json.dumps(parsed_data, indent=2, sort_keys=False)
        minified_json = json.dumps(parsed_data, separators=(',', ':'), sort_keys=False)

        def count_keys(obj):
            if isinstance(obj, dict):
                return len(obj) + sum(count_keys(v) for v in obj.values())
            elif isinstance(obj, list):
                return sum(count_keys(item) for item in obj)
            return 0

        def get_max_depth(obj):
            if isinstance(obj, dict) and obj:
                return 1 + max(get_max_depth(v) for v in obj.values())
            elif isinstance(obj, list) and obj:
                return 1 + max(get_max_depth(item) for item in obj)
            return 1

        total_keys = count_keys(parsed_data)
        max_depth = get_max_depth(parsed_data)
        byte_size = len(formatted_json.encode('utf-8'))

        return {
            'success': True,
            'isValid': True,
            'formattedJson': formatted_json,
            'minifiedJson': minified_json,
            'parsedData': parsed_data,
            'totalKeys': total_keys,
            'maxDepth': max_depth,
            'byteSize': byte_size
        }
    except json.JSONDecodeError as err:
        return {
            'success': False,
            'isValid': False,
            'error': f"Invalid JSON Syntax: {err.msg} at line {err.lineno}, column {err.colno}"
        }
    except Exception as e:
        raise ValueError(f"JSON processing error: {str(e)}")
