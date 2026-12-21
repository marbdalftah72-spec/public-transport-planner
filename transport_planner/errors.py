"""Typed errors for the planner."""
class PlannerError(Exception):
    """Base error."""
class ValidationError(PlannerError, ValueError):
    pass
class NotFoundError(PlannerError, KeyError):
    pass
class NoRouteError(PlannerError):
    pass
class PersistenceError(PlannerError):
    pass
