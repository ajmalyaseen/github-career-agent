import asyncio

from app.agent import ask_agent, open_agent
from app.core.messages import get_messages


async def main():
    # Reuse the same conversation across CLI runs.
    thread_id = "github-chat-1"

    print("GitHub AI Chatbot")
    print("Type 'exit' to quit")

    async with open_agent() as agent:
        while True:
            user_input = input("\nYOU: ").strip()
            if user_input.lower() == "exit":
                for msg in await get_messages(thread_id):
                    print(f"{msg['role']}: {msg['content']}")
                break

            try:
                reply = await ask_agent(user_input, thread_id, agent=agent)
                print("\nAI:", reply)
            except Exception as e:
                print("Error:", e)


if __name__ == "__main__":
    asyncio.run(main())
