from dotenv import load_dotenv
from .states import GenerateAnalystState
from typing import Literal
from langgraph.graph import END
load_dotenv()


#conditional_edges

    
def should_continue(state: GenerateAnalystState) -> Literal["create_analysts", END]:
    ''' Return next node to execute'''
    
    human_analyst_feedback = state.get("human_analyst_feedback", None)
    
    #if feedback run create_analysts node again
    if human_analyst_feedback:
        return "create_analysts"
    
    #else just go to end node
    return END