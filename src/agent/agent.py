import json
from openai import OpenAI
from src.config import get_settings
from src.tools import TOOLS, TOOL_MAP

SYSTEM_PROMPT = """You are a helpful AI assistant with access to tools.
Use tools whenever they help you give a more accurate answer.
Be concise and clear in your responses."""


def run_agent(user_message: str, history: list[dict]) -> dict:
    """
    Run one turn of the agentic loop.

    OpenAI Tool-Use Flow:
    1. Send messages + tools to the model
    2. If model returns tool_calls → execute them, append results, loop
    3. If model returns a normal message → return it as final answer
    """
    settings = get_settings()
    client = OpenAI(api_key=settings.openai_api_key)

    # Build full message list
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += history
    messages.append({"role": "user", "content": user_message})

    tool_calls_log = []

    # Agentic loop
    while True:
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",  # let the model decide when to use tools
        )

        message = response.choices[0].message

        # Append assistant message to conversation
        messages.append(message)

        # No tool calls → final answer
        if not message.tool_calls:
            return {
                "reply": message.content,
                "tool_calls_log": tool_calls_log,
                "messages": messages[1:],  # strip system prompt before returning
            }

        # Execute each tool call
        for tool_call in message.tool_calls:
            name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)

            fn = TOOL_MAP.get(name)
            result = fn(**args) if fn else f"Unknown tool: {name}"

            tool_calls_log.append({
                "tool": name,
                "input": args,
                "result": result,
            })

            # Append tool result back into the conversation
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            })
