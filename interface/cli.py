"""
Command-Line Interface for the Autonomous Sales Agent
======================================================
Run with:
    python interface/cli.py

Or from the project root:
    python -m interface.cli
"""
import os
import sys
import readline  # noqa: F401  — enables arrow-key history in input()

# Allow running from any working directory
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent import SalesAgent

BANNER = """
╔══════════════════════════════════════════════════════════════╗
║          🚗  Autonomous Multi-Purpose Sales Agent  🚗         ║
║                Powered by OpenAI + Live Inventory            ║
╠══════════════════════════════════════════════════════════════╣
║  Commands:                                                   ║
║    /reset   — Start a new conversation                       ║
║    /help    — Show this help message                         ║
║    /quit    — Exit                                           ║
╚══════════════════════════════════════════════════════════════╝
"""

HELP_TEXT = """
Available commands:
  /reset   Start a fresh conversation
  /help    Display this help text
  /quit    Exit the application

Example questions you can ask:
  • Do you have any blue Honda Civics under $20,000?
  • Show me electric SUVs in California
  • What's the cheapest Toyota Camry you have?
  • I'm looking for a pickup truck, automatic, under $35k
  • What makes do you carry?
  • Tell me more about listing #7000000042
"""


def _print_agent(text: str):
    print(f"\n🤖 Agent: {text}\n")


def _print_user(text: str):
    # Already printed by input(); this is just for logs if needed
    pass


def run_cli():
    """Main CLI loop."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("❌  OPENAI_API_KEY environment variable is not set.")
        print("    Set it with:  export OPENAI_API_KEY=sk-...")
        sys.exit(1)

    print(BANNER)
    print("Type your message and press Enter. Type /quit to exit.\n")

    agent = SalesAgent(api_key=api_key)

    # Greeting
    greeting = agent.chat("Hello! Please greet me and briefly explain what you can help with.")
    _print_agent(greeting)

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n👋  Goodbye!")
            break

        if not user_input:
            continue

        # Handle commands
        if user_input.lower() in ("/quit", "/exit", "/q"):
            print("\n👋  Thank you for visiting! Drive safe!")
            break

        if user_input.lower() in ("/reset", "/new"):
            agent.reset()
            print("\n🔄  Conversation reset. Starting fresh!\n")
            greeting = agent.chat("Hello again! Please greet me and briefly explain what you can help with.")
            _print_agent(greeting)
            continue

        if user_input.lower() in ("/help", "/?"):
            print(HELP_TEXT)
            continue

        # Normal conversation turn
        try:
            reply = agent.chat(user_input)
            _print_agent(reply)
        except Exception as e:
            print(f"\n⚠️  Error: {e}\n")


if __name__ == "__main__":
    run_cli()
