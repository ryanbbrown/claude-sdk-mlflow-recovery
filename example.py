import asyncio
from pathlib import Path

import mlflow.anthropic
from claude_agent_sdk import ClaudeSDKClient, ClaudeAgentOptions
from claude_agent_sdk.types import SystemMessage

from recover_trace import recover_trace_from_session

# Enable autologging
mlflow.anthropic.autolog()

EXPERIMENT_NAME = "automatic_test"
mlflow.set_experiment(EXPERIMENT_NAME)

# prompt
PROMPT = """
You are a world-class travel planner with tool access for scratchpads and document writing.

Your job is to plan a 2-day visit to Paris. Follow these steps internally:
1. Brainstorm trip goals and list any open questions.
2. Draft a JSON plan that includes daytime activities. Keep it pretty brief. Save the plan to a Json file.
3. Generate a packing list and save to a .txt file.
4. Summarize next actions for the traveler.

Make sure to write files one at a time; do NOT do it in batch. Save files to the tmp folder within your cwd.
"""

async def main():
    options = ClaudeAgentOptions(
        allowed_tools=["Write", "Read"],
        max_turns=20,
        cwd=str(Path(__file__).resolve().parent),
    )

    async with ClaudeSDKClient(options) as client:
        await client.query(PROMPT)

        session_id = None
        try:
            async for message in client.receive_response():
                if session_id is None and isinstance(message, SystemMessage):
                    session_id = message.data.get("session_id")
                print(message)
        except BaseException:
            if session_id:
                recover_trace_from_session(session_id, experiment_name=EXPERIMENT_NAME)
            raise


if __name__ == "__main__":
    asyncio.run(main())
