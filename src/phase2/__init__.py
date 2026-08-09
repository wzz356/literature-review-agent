"""Content extraction, synthesis, review, and workflow components.

``phase2_cli.py`` is the supported command-line entry point for a new topic.
"""

from .workflow import create_phase2_graph, run_phase2

__all__ = ["create_phase2_graph", "run_phase2"]
