from typing_extensions import TypedDict, NotRequired, Annotated
from typing import List, Optional
from .objects import Analyst
from langgraph.graph import MessagesState
import operator 


class GenerateAnalystState(TypedDict):
    """
    State for generating an analyst.
    """
    topic: str # Research topic for which the analyst is being generated.
    max_analysts: int # Maximum number of analysts to generate.
    human_analyst_feedback: NotRequired[Optional[str]] # HUman feedback for what is generated   
    analysts :  NotRequired[Optional[List[Analyst]]] # List of generated analysts   
    
class InterviewState(MessagesState):
       max_number_turns : int # number turns of conversation
       
       #source of documentation
       context: Annotated[list, operator.add] #adding context to exisitng one not replacing it 
       analyst : Analyst 
       
       interview : str #interview transcript
       sections : list #to send() api