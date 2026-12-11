from dotenv import load_dotenv
from .states import GenerateAnalystState, InterviewState
from .models import llm
from .objects import Analyst, Perspective, SearchQuery
from .prompts import analyst_instructions, question_instruction, search_instructions, answer_instructions
from langchain.messages import SystemMessage, HumanMessage
from langgraph.types import interrupt
from langchain_tavily import TavilySearch

load_dotenv()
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

#generate question
def generate_question(state: InterviewState):
    '''node to generate questions'''
    
    analyst = state['analyst']
    
    
    #converting dic to list 
    if isinstance(analyst, dict):
        analyst = Analyst.model_validate(analyst)
    
    messages = state['messages']
    
    
    
    
    #generate question - questions that analyst will ask industry expert.
    system_message = question_instruction.format(goals =analyst.persona)
    
    question = llm.invoke([SystemMessage(content=system_message)]+messages)
    
    return {"messages" : [question]}

#searching web for researching on topic ( returns serach_query)
def search_web(state: InterviewState):
    ''' Retrive docs from the web'''
    
    #Search query
    strcutured_llm = llm.with_structured_output(SearchQuery)
    
    tavily_search = TavilySearch(max_results=3)
    search_query = strcutured_llm.invoke([SystemMessage(content = search_instructions)]+ state['messages'])
    
    
    #search internet using query
    data = tavily_search.invoke({"query" : search_query.search_query})

    
    search_docs =  data.get("results", data)
    
    formatted_search_docs = "\n\n---\n\n".join(
        [
            f'<Document href="{doc["url"]}"/>\n{doc["content"]}\n</Document>'
            for doc in search_docs
        ]
    )  
    
    
    return {'context' : [formatted_search_docs]}


def search_web2(state: InterviewState):
    ''' Retrive docs from the web'''
    
    #Search query
    strcutured_llm = llm.with_structured_output(SearchQuery)
    
    tavily_search = TavilySearch(max_results=3)
    search_query = strcutured_llm.invoke([SystemMessage(content = search_instructions)]+ state['messages'])
    
    
    #search internet using query
    data = tavily_search.invoke({"query" : search_query.search_query})

    
    search_docs =  data.get("results", data)
    
    formatted_search_docs = "\n\n---\n\n".join(
        [
            f'<Document href="{doc["url"]}"/>\n{doc["content"]}\n</Document>'
            for doc in search_docs
        ]
    )  
    
    
    return {'context' : [formatted_search_docs]}


def generate_answer(state : InterviewState):
    ''' Note to answers a question'''
    
    #get state
    analyst = state["analyst"]
    messages = state["messages"]
    context = state['context']
    
    #converting dic to list 
    if isinstance(analyst, dict):
        analyst = Analyst.model_validate(analyst)
        
        
    #answer questions
    system_message = answer_instructions.format(goals=analyst.persona, context=context)
    
    answer = llm.invoke([SystemMessage(content=system_message)]+messages)
            
    # Name the message as coming from the expert
    answer.name = "expert"
    
    # Append it to state
    return {"messages": [answer]}

