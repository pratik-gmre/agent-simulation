import math
import json
import datetime
from typing import Any

# ── Tool functions ──────────────────────────────────────────────

def calculator(expression: str) -> str:
    """Safely evaluate a math expression."""
    try:
        allowed_names = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
        result = eval(expression, {"__builtins__": {}}, allowed_names)
        return str(result)
    except Exception as e:
        return f"Error evaluating expression: {e}"


def get_current_datetime(timezone: str = "UTC") -> str:
    """Return the current UTC date and time."""
    now = datetime.datetime.utcnow()
    return json.dumps({
        "datetime": now.strftime("%Y-%m-%d %H:%M:%S"),
        "timezone": "UTC",
        "day": now.strftime("%A"),
    })


def word_counter(text: str) -> str:
    """Count words, characters, and sentences in a text."""
    words = len(text.split())
    chars = len(text)
    chars_no_space = len(text.replace(" ", ""))
    sentences = text.count('.') + text.count('!') + text.count('?')
    return json.dumps({
        "words": words,
        "characters": chars,
        "characters_no_spaces": chars_no_space,
        "sentences": sentences,
    })


def unit_converter(value: float, from_unit: str, to_unit: str) -> str:
    """Convert between common units."""
    conversions: dict[tuple, float] = {
        ("km", "miles"): 0.621371,
        ("miles", "km"): 1.60934,
        ("kg", "lbs"): 2.20462,
        ("lbs", "kg"): 0.453592,
        ("celsius", "fahrenheit"): None,  # special case
        ("fahrenheit", "celsius"): None,
        ("meters", "feet"): 3.28084,
        ("feet", "meters"): 0.3048,
        ("liters", "gallons"): 0.264172,
        ("gallons", "liters"): 3.78541,
    }

    key = (from_unit.lower(), to_unit.lower())

    if key == ("celsius", "fahrenheit"):
        result = (value * 9 / 5) + 32
    elif key == ("fahrenheit", "celsius"):
        result = (value - 32) * 5 / 9
    elif key in conversions:
        result = value * conversions[key]
    else:
        return f"Conversion from {from_unit} to {to_unit} is not supported."

    return json.dumps({
        "input": f"{value} {from_unit}",
        "result": f"{round(result, 4)} {to_unit}",
    })


# ── OpenAI tool schemas ─────────────────────────────────────────

TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate a mathematical expression. Supports +, -, *, /, ** and math functions like sqrt(), sin(), cos(), log(), etc.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "The math expression to evaluate, e.g. 'sqrt(144) + 2**8'"
                    }
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_datetime",
            "description": "Get the current date, time, and day of the week in UTC.",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "Timezone identifier (only UTC supported currently)",
                        "default": "UTC"
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "word_counter",
            "description": "Count the number of words, characters, and sentences in a given text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The text to analyze"
                    }
                },
                "required": ["text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "unit_converter",
            "description": "Convert values between units: km↔miles, kg↔lbs, celsius↔fahrenheit, meters↔feet, liters↔gallons.",
            "parameters": {
                "type": "object",
                "properties": {
                    "value": {
                        "type": "number",
                        "description": "The numeric value to convert"
                    },
                    "from_unit": {
                        "type": "string",
                        "description": "The source unit (e.g. 'km', 'celsius', 'kg')"
                    },
                    "to_unit": {
                        "type": "string",
                        "description": "The target unit (e.g. 'miles', 'fahrenheit', 'lbs')"
                    }
                },
                "required": ["value", "from_unit", "to_unit"]
            }
        }
    }
]

# Map tool name → function
TOOL_MAP: dict[str, Any] = {
    "calculator": calculator,
    "get_current_datetime": get_current_datetime,
    "word_counter": word_counter,
    "unit_converter": unit_converter,
}
