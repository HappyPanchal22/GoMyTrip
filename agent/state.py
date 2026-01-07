# agent/state.py
import operator
from typing import Annotated, TypedDict, List
from langchain_core.messages import BaseMessage

class AgentState(TypedDict):
    """
    The state of our travel agent.
    
    Attributes:
        messages: A list of all messages (User, AI, System, Tool outputs).
                  'Annotated' with 'operator.add' means: when a node returns a new message,
                  don't overwrite the list; APPEND it to the list.
    """
    messages: Annotated[List[BaseMessage], operator.add]
    user_preferences: dict