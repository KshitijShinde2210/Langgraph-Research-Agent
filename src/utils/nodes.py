from dotenv import load_dotenv
from .states import GenerateAnalystState
from .models import llm
from .objects import Analyst, Perspective
from .prompts import analyst_instructions
from langchain.messages import SystemMessage, HumanMessage
from langgraph.types import interrupt

#nodes

#create_analyst
def create_analysts(state: GenerateAnalystState):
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

#Human feedback
def human_feedback(state : GenerateAnalystState):
    ''' This is where the human gives feedback about the analyst'''
    
    feedback = interrupt({
        "question" : "Are these analyst okay for you ?",
        "analysts" : [
            analyst.model_dump() if hasattr(analyst, "model_dump") else analyst
                for analyst in state.get("analysts", [])
        ],
        "instructions" : "Return feedback to regenerate analysts"
        "or return empty/perfect/continue/okay to approve and continue the graph "
    })
    
    if feedback is None:
        return {'human_analyst_feedback': None}
    
    if isinstance(feedback , str):
        feedback  = feedback.strip()
        
        #if pressed space
        if feedback =="":
            return {'human_analyst_feedback': None}
        
        #if used certain words
        if feedback.lower() in {'perfect', "okay", "continue", "yes"}:
            return {'human_analyst_feedback': None}
        
        return {'human_analyst_feedback': feedback}
    
    return {'human_analyst_feedback': None}