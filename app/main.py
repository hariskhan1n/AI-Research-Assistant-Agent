
from uuid import uuid4

from langgraph.types import Command

from app.graph import research_agent


def main():

    print("\n===================================")
    print("     AI RESEARCH ASSISTANT")
    print("===================================\n")

    # 1. Get research question
    user_request = input("Enter your research question: ").strip()

    if not user_request:
        print("Research question cannot be empty.")
        return

    # 2. Create a unique thread ID
    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    print("\nStarting research...\n")

    # 3. Start the agent
    result = research_agent.invoke(
        {
            "user_request": user_request
        },
        config=config
    )

    # 4. Handle human review interruptions
    while result.get("__interrupt__"):

        interruptions = result["__interrupt__"]

        for interruption in interruptions:
            print("\n===================================")
            print("       HUMAN RESEARCH REVIEW")
            print("===================================")

            print(interruption.value)

        decision = ""

        while decision not in ["approve", "revise"]:
            decision = input(
                "\nEnter decision (approve/revise): "
            ).strip().lower()

        feedback = ""

        if decision == "revise":
            feedback = input(
                "Enter your research feedback: "
            ).strip()

        print("\nResuming research agent...\n")

        # 5. Resume the same graph thread
        result = research_agent.invoke(
            Command(
                resume={
                    "decision": decision,
                    "feedback": feedback
                }
            ),
            config=config
        )

    # 6. Display final report
    print("\n===================================")
    print("          FINAL RESEARCH REPORT")
    print("===================================\n")

    print(result.get("final_report", "No report generated."))

    print("\n===================================")
    print("Research completed successfully.")
    print("===================================")


if __name__ == "__main__":
    main()
