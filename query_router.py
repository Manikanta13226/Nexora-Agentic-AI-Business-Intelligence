
from time import perf_counter

from fast_path_engine import create_fast_plan
from planner_engine import create_plan


def route_question(question, context=None):

    start_time = perf_counter()

    # Attempt deterministic planning first
    fast_plan = create_fast_plan(question)

    if fast_plan is not None:

        fast_plan["PlanningRoute"] = "FAST_PATH"

        fast_plan["PlanningTimeSeconds"] = round(
            perf_counter() - start_time,
            6
        )

        return fast_plan

    # Fall back to the LLM planner
    plan = create_plan(
        question,
        context=context
    )

    if "error" in plan:
        return plan

    plan["PlanningRoute"] = "LLM_PLANNER"

    plan["PlanningTimeSeconds"] = round(
        perf_counter() - start_time,
        6
    )

    return plan
