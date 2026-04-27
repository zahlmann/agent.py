from openai import OpenAI
import subprocess
import json
import sys
client = OpenAI()

def api_call(messages):
    return client.chat.completions.create(
        model="gpt-5.5",
        messages=messages,
        tools=[{
            "type": "function",
            "function": {
                "name": "shell",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "command": {
                            "type": "string"
                        }
                    }
                }
            }
        }]
    ).choices[0]

def exec_shell(tool_calls):
    tool_messages = []
    for tool_call in tool_calls:
        tool_messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": subprocess.run(json.loads(tool_call.function.arguments)["command"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, shell=True, text=True).stdout
        })
    return tool_messages

if len(sys.argv) < 2:
    print("Usage: uv run agent.py 'prompt'") 
messages = [{"role": "user", "content": sys.argv[1]}]
response = api_call(messages)
while response.finish_reason == "tool_calls":
    for call in response.message.tool_calls:
        print(f"---------------\nTOOL CALLS\n{call.function.arguments}\n-----------------")
    tool_messages = exec_shell(response.message.tool_calls)
    for message in tool_messages:
        print(f"---------------\nTOOL RESULTS\n{message['content']}\n-----------------")
    messages.extend([response.message, *tool_messages])
    response = api_call(messages)
print(f"---------------\nFINAL MESSAGE\n{response.message.content}\n-----------------")
