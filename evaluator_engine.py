
def evaluate_results(execution):

    if not isinstance(execution, dict):
        return {"error": "Invalid execution result"}

    if "error" in execution:
        return {"error": execution["error"]}

    results = execution.get("Results")

    if not isinstance(results, list):
        return {"error": "Invalid results"}

    if not results:
        return {"error": "No analytical results"}

    verified_results = []
    warnings = []
    failed_tasks = []
    unavailable_tasks = []

    for task in results:

        step = task.get("Step")

        if task.get("Status") != "Success":

            failed_tasks.append({
                "Step": step,
                "Tool": task.get("Tool"),
                "Error": task.get("Error")
            })

            continue

        data = task.get("Result", {})

        # Check data availability
        if (
            data.get("DataAvailable") is False
            or (
                "Value" in data
                and data["Value"] is None
            )
        ):

            unavailable_tasks.append({
                "Step": step,
                "Tool": task.get("Tool"),
                "Reason": "No usable data"
            })

            continue

        # Check partial-year data
        if data.get("PartialYear") is True:

            warnings.append(
                f"Task {step}: 2021 contains "
                "partial data through February 20."
            )

        # Check monthly data
        for month in data.get("MonthlyData", []):

            if month.get("PartialMonth") is True:

                warnings.append(
                    f"Task {step}: "
                    f"{month.get('Month')} "
                    "is an incomplete month."
                )

            if month.get("Value") is None:

                warnings.append(
                    f"Task {step}: Missing data for "
                    f"{month.get('Month')}."
                )

        # Check undefined growth
        if (
            "GrowthPercentage" in data
            and data["GrowthPercentage"] is None
        ):

            warnings.append(
                f"Task {step}: "
                "Growth percentage is undefined."
            )

        verified_results.append({
            "Step": step,
            "Tool": task.get("Tool"),
            "Arguments": task.get("Arguments"),
            "Data": data
        })

    total_tasks = len(results)

    usable_tasks = len(verified_results)

    coverage = round(
        usable_tasks / total_tasks * 100,
        2
    )

    if usable_tasks == 0:

        status = "Insufficient Data"

    elif usable_tasks < total_tasks:

        status = "Partial Evidence"

    else:

        status = "Ready for Analysis"

    return {
        "Objective": execution.get("Objective"),
        "EvaluationStatus": status,
        "TotalTasks": total_tasks,
        "UsableTasks": usable_tasks,
        "FailedTasks": len(failed_tasks),
        "UnavailableTasks": len(unavailable_tasks),
        "EvidenceCoverage": coverage,
        "Warnings": list(dict.fromkeys(warnings)),
        "FailedTaskDetails": failed_tasks,
        "UnavailableTaskDetails": unavailable_tasks,
        "VerifiedResults": verified_results
    }
