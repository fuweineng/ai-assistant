"""CLI entry point for agent-core."""
import asyncio
from import MainAgent


async def main():
    agent = MainAgent()
    result = await agent.run("列出桌面上的文件")
    print(f"Intent: {result['intent']}")
    print(f"Agent: {result['agent']}")


if __name__ == "__main__":
    asyncio.run(main())
