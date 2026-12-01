
class ContextMemory:

    def __init__(self):

        self.context = {}

    def update(self, result):

        if not isinstance(result, dict):
            return

        if "error" in result:
            return

        evaluation = result.get(
            "Evaluation", {}
        )

        verified = evaluation.get(
            "VerifiedResults", []
        )

        # Multiple tasks may have different scopes.
        # Do not guess which task the user refers to.
        if len(verified) != 1:
            self.clear()
            return

        task = verified[0]

        arguments = task.get(
            "Arguments", {}
        )

        self.context = {
            "tool": task.get("Tool"),
            "metric": arguments.get("metric"),
            "year": arguments.get("year"),
            "country": arguments.get("country"),
            "category": arguments.get("category"),
            "limit": arguments.get("limit"),
            "ranking": arguments.get("ranking")
        }

        self.context = {
            key: value
            for key, value in self.context.items()
            if value is not None
        }

    def get_context(self):

        return self.context.copy()

    def has_context(self):

        return bool(self.context)

    def clear(self):

        self.context = {}
