from typing_extensions import TypedDict, NotRequired
from typing import List, Optional
from .objects import Analyst


class GenerateAnalystState(TypedDict):
    """
    State for generating an analyst.
    """
    topic: str # Research topic for which the analyst is being generated.
    max_analysts: int # Maximum number of analysts to generate.
    human_analyst_feedback: NotRequired[Optional[str]] # HUman feedback for what is generated   
    analysts :  NotRequired[Optional[List[Analyst]]] # List of generated analysts   