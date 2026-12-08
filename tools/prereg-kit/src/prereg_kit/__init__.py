"""prereg-kit: check from git history that analysis plans were frozen before the results that cite them, and that
every number in a manuscript occurs in a reference document or result file."""
from .plans import check_plans, PlanRow, DEFAULT_MARKER
from .numbers import check as check_numbers

__version__ = "0.1.0"
__all__ = ["check_plans", "PlanRow", "DEFAULT_MARKER", "check_numbers"]
