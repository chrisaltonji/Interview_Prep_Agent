import sys
import json
import argparse
import anthropic
from dotenv import load_dotenv

sys.stdout.reconfigure(encoding="utf-8")
from src.tools import ALL_TOOL_SCHEMAS, run_tool
from src.prompts import get_system_prompt_with_caching

load_dotenv()
client = anthropic.Anthropic()


def build_initial_message(resume_path: str, posting_path: str) -> str:
    with open(resume_path, "r") as f:
        resume_data = json.load(f)
    with open(posting_path, "r") as f:
        posting_data = json.load(f)

    return f"""Please analyze this resume against this job posting and prepare an interview prep brief.

RESUME:
{json.dumps(resume_data, indent=2)}

JOB POSTING:
{json.dumps(posting_data, indent=2)}"""


def run_agent(user_message: str):
    messages = [{"role": "user", "content": user_message}]

    while True:
        print("\nCalling Claude API...")
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=4096,
            system=get_system_prompt_with_caching(),
            tools=ALL_TOOL_SCHEMAS,
            messages=messages,
        )

        if response.stop_reason == "end_turn":
            reply = response.content[0].text
            print(reply)
            break
        # If stop_reason is "tool_use", Claude wants to call tools — handle them
        elif response.stop_reason == "tool_use":
            blocks = response.content
            tool_results = []
            for block in blocks:
                if block.type == "tool_use":
                    tool_name = block.name
                    tool_input = block.input
                    tool_output = run_tool(tool_name,tool_input)
                    reply = {
                        "type":"tool_result",
                        "tool_use_id":block.id,
                        "content":tool_output
                    }
                    tool_results.append(reply)
            messages.append({
                "role":"assistant",
                "content":response.content
            })
            messages.append({"role": "user", "content": tool_results})
    # Multi-turn: after the prep brief, allow follow-up questions
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() in ["quit", "exit", "q"]:
            print("Goodbye!")
            break

        messages.append({"role": "user", "content": user_input})

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=4096,
            system=get_system_prompt_with_caching(),
            tools=ALL_TOOL_SCHEMAS,
            messages=messages,
        )

        # For follow-ups, Claude usually responds with text (no tool calls)
        for block in response.content:
            if block.type == "text":
                print(f"\n{block.text}")

        messages.append({"role": "assistant", "content": response.content})


def main():
    parser = argparse.ArgumentParser(description="Interview Prep Agent")
    parser.add_argument("--resume", required=True, help="Path to resume JSON file")
    parser.add_argument("--posting", required=True, help="Path to job posting JSON file")
    args = parser.parse_args()

    print("Interview Prep Agent")
    print("=" * 40)

    user_message = build_initial_message(args.resume, args.posting)
    run_agent(user_message)


if __name__ == "__main__":
    main()
