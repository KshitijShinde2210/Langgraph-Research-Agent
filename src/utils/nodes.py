from dotenv import load_dotenv
from .states import GenerateAnalystState
from .models import llm
from .objects import Analyst, Perspective
from .prompts import analyst_instructions
from langchain.messages import SystemMessage, HumanMessage
from langgraph.types import interrupt

#nodes

#create_analyst
def create_analyst(state: GenerateAnalystState):
    """Create analyst"""
    
    topic = state["topic"]
    max_analysts = state["max_analysts"]
    human_analyst_feedback = state.get("human_analyst_feedback", "None")
    
    
    # Enforce strcutred output
    structured_llm = llm.with_structured_output(Perspective)
    
    # System_message
    #message that llm will can be human or system message.
    system_message=analyst_instructions.format(topic=topic, human_analyst_feedback=human_analyst_feedback, max_analysts=max_analysts)
    
    #Generate analysts
    analysts = structured_llm.invoke([SystemMessage(content=system_message)]+[HumanMessage(content="Please generate the set of analysts")])
    
    return {"analysts": analysts.analysts}
