
import inspect
from time import perf_counter

from kpi_engine import get_business_kpi
from ranking_engine import get_product_ranking
from growth_engine import get_yoy_growth
from trend_engine import get_monthly_trend
from root_cause_engine import get_root_cause_analysis


# Approved analytical tools
AVAILABLE_TOOLS = {

    "get_business_kpi": get_business_kpi,

    "get_product_ranking": get_product_ranking,

    "get_yoy_growth": get_yoy_growth,

    "get_monthly_trend": get_monthly_trend,

    "get_root_cause_analysis": get_root_cause_analysis

}


def execute_plan(plan):

    # Validate plan
    if not isinstance(plan, dict):
        return {"error": "Invalid plan"}

    if "error" in plan:
        return {"error": plan["error"]}

    tasks = plan.get("tasks")

    if not isinstance(tasks, list):
        return {"error": "Invalid task list"}

    if not tasks:
        return {"error": "No tasks to execute"}

    if len(tasks) > 6:
        return {"error": "Maximum 6 tasks allowed"}

    results = []

    successful_tasks = 0
    failed_tasks = 0

    start_time = perf_counter()

    # Execute tasks sequentially
    for index, task in enumerate(tasks, start=1):

        task_start = perf_counter()

        if not isinstance(task, dict):

            results.append({
                "Step": index,
                "Status": "Failed",
                "Error": "Invalid task format"
            })

            failed_tasks += 1
            continue

        tool_name = task.get("tool")

        arguments = task.get("arguments", {})

        description = task.get(
            "description",
            "Analytical task"
        )

        print(f"\n[Executing Task {index}]")
        print("Description:", description)
        print("Tool:", tool_name)
        print("Arguments:", arguments)

        task_result = {
            "Step": index,
            "Description": description,
            "Tool": tool_name,
            "Arguments": arguments
        }

        try:

            # Validate approved tool
            if (
                not isinstance(tool_name, str)
                or tool_name not in AVAILABLE_TOOLS
            ):
                raise ValueError("Unsupported tool")

            if not isinstance(arguments, dict):
                raise ValueError("Invalid arguments")

            function = AVAILABLE_TOOLS[tool_name]

            # Validate function arguments
            inspect.signature(function).bind(
                **arguments
            )

            # Execute analytical tool
            result = function(**arguments)

            # Validate tool response
            if not isinstance(result, dict):
                raise ValueError("Invalid tool response")

            if "error" in result:

                task_result["Status"] = "Failed"

                task_result["Error"] = result["error"]

                failed_tasks += 1

            else:

                task_result["Status"] = "Success"

                task_result["Result"] = result

                successful_tasks += 1

        except TypeError:

            task_result["Status"] = "Failed"

            task_result["Error"] = (
                "Invalid or missing tool arguments"
            )

            failed_tasks += 1

        except ValueError as error:

            task_result["Status"] = "Failed"

            task_result["Error"] = str(error)

            failed_tasks += 1

        except Exception as error:

            print("[Execution Error]:", error)

            task_result["Status"] = "Failed"

            task_result["Error"] = (
                "Unable to execute analytical task"
            )

            failed_tasks += 1

        task_result["ExecutionTimeSeconds"] = round(
            perf_counter() - task_start,
            3
        )

        results.append(task_result)

        print("Status:", task_result["Status"])

    # Overall execution status
    if failed_tasks == 0:

        status = "Success"

    elif successful_tasks == 0:

        status = "Failed"

    else:

        status = "Partial Success"

    return {
        "Objective": plan.get(
            "objective",
            "Business analysis"
        ),

        "Status": status,

        "TotalTasks": len(tasks),

        "SuccessfulTasks": successful_tasks,

        "FailedTasks": failed_tasks,

        "ExecutionTimeSeconds": round(
            perf_counter() - start_time,
            3
        ),

        "Results": results
    }
