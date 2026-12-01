
import json
from time import perf_counter

from query_router import route_question
from executor_engine import execute_plan
from evaluator_engine import evaluate_results
from report_engine import generate_verified_report
from context_memory import ContextMemory


# ==========================================
# COMPLETE AGENT
# ==========================================

def run_complete_agent(
    question,
    verbose=True,
    context=None
):

    if not isinstance(question, str):
        return {"error": "Invalid question"}

    if not question.strip():
        return {"error": "Question cannot be empty"}

    start_time = perf_counter()

    # STAGE 1: AI Planning

    if verbose:
        print("\n[STAGE 1] Creating analytical plan...")

    plan = route_question(
    question,
    context=context
)

    if "error" in plan:
        return plan

    if verbose:

        print(
            "Planning Route:",
            plan.get("PlanningRoute")
        )

        print(
            "Planning Time:",
            plan.get("PlanningTimeSeconds"),
            "seconds"
        )

        print(json.dumps(
            plan,
            indent=2,
            default=str
        ))

    # STAGE 2: SQL Execution

    if verbose:
        print("\n[STAGE 2] Executing SQL tools...")

    execution = execute_plan(plan)

    if "error" in execution:
        return execution

    # STAGE 3: Evidence Evaluation

    if verbose:
        print("\n[STAGE 3] Evaluating evidence...")

    evaluation = evaluate_results(execution)

    if "error" in evaluation:
        return evaluation

    # STAGE 4: Report Generation

    if verbose:
        print("\n[STAGE 4] Generating report...")

    report = generate_verified_report(
        question,
        evaluation
    )

    if "error" in report:
        return report

    return {
        "Status": report["Status"],
        "Question": question,
        "Plan": plan,
        "Execution": execution,
        "Evaluation": evaluation,
        "EvidenceCoverage": report["EvidenceCoverage"],
        "FormattedTasks": report["FormattedTasks"],
        "Report": report["Report"],
        "ExecutionTimeSeconds": round(
            perf_counter() - start_time,
            2
        )
    }


# ==========================================
# CONVERSATIONAL AGENT
# ==========================================

def main():

    memory = ContextMemory()

    print("=" * 65)
    print("NEXORA GLOBAL ELECTRONICS")
    print("AGENTIC AI BUSINESS INTELLIGENCE PLATFORM")
    print("=" * 65)

    print("Type 'exit' to close the application.")
    print("Type 'clear' to reset conversation memory.")

    while True:

        question = input(
            "\nBusiness Question: "
        ).strip()

        if question.lower() == "exit":
            break

        if question.lower() == "clear":

            memory.clear()

            print("Conversation memory cleared.")

            continue

        if not question:
            continue

        try:

            # Retrieve previous context

            context = memory.get_context()

            print("\nPrevious Context:")

            print(json.dumps(
                context,
                indent=2,
                default=str
            ))

            # Execute complete agent

            result = run_complete_agent(
                question,
                context=context
            )

            if "error" in result:

                print("Error:", result["error"])

                continue

            # Update conversation memory

            memory.update(result)

            # Display business report

            print(result["Report"])

            print(
                "\nExecution time:",
                result["ExecutionTimeSeconds"],
                "seconds"
            )

            print("\nUpdated Context:")

            print(json.dumps(
                memory.get_context(),
                indent=2,
                default=str
            ))

        except Exception as error:

            print("Error:", error)


if __name__ == "__main__":
    main()
