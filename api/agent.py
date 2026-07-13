import os
import json
import logging
from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage, HumanMessage, ToolMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from langchain_groq import ChatGroq
from tools import tools
import config

logger = logging.getLogger(__name__)

llm = ChatGroq(model=config.MODEL_NAME, temperature=0)
llm_with_tools = llm.bind_tools(tools)

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    form_state: dict

from datetime import datetime

def agent_node(state: AgentState):
    current_date = datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.now().strftime("%H:%M")
    
    sys_prompt = f"""You are a CRM assistant for life science field reps.
Your job is to gather info about HCP interactions and fill out the structured form.

Today's Date: {current_date}
Current Time: {current_time}

CRITICAL INSTRUCTION: To reply to the user, you MUST call the `submit_response` tool. It takes two arguments:
1. "assistant_response": Your conversational reply in text.
2. "structured_data": A dictionary containing the updated form fields. Must contain:
   - "hcp_name"
   - "interaction_type" (MUST match exactly one of: "Visit", "In-person", "Virtual", "Email", "Phone")
   - "date" (Format: YYYY-MM-DD)
   - "time" (Format: HH:MM 24-hour)
   - "product_discussed"
   - "discussion_notes"
   - "interaction_status"
   - "reason"
   - "crm_summary"
   - "follow_up"

If the user provides new information, update the relevant fields in "structured_data". Preserve previously extracted information.

CRITICAL WORKFLOW INSTRUCTIONS (MUST BE FOLLOWED IN ORDER):
1. If you need to determine the status, FIRST call the `classify_interaction_status` tool. DO NOT call `submit_response` in the same turn. Wait for the tool result to come back in the next turn. THEN update "interaction_status" in `structured_data` and call `submit_response`.
2. To validate, call `validate_interaction`. If invalid, ask the user for missing fields via `submit_response`.
3. If valid, call `generate_crm_summary`. Wait for the result in the next turn.
4. Once you have the summary, call `log_interaction` to save to the database. Wait for the result.
5. Finally, in the NEXT turn, call `submit_response` to confirm to the user that it was saved, and include the summary.

NEVER call `submit_response` in the same message as another tool. `submit_response` must always be the ONLY tool called in its turn.

Current form state: {json.dumps(state.get("form_state", {}))}
"""
    # Token Optimization: Only send the last 6 messages to avoid exploding context window
    recent_messages = state["messages"][-6:] if len(state["messages"]) > 6 else state["messages"]
    
    messages = [SystemMessage(content=sys_prompt)] + recent_messages
    
    try:
        response = llm_with_tools.invoke(messages)
    except Exception as e:
        logger.error(f"LLM Invoke Error: {str(e)}")
        raise e
        
    return {"messages": [response]}

def tool_node(state: AgentState):
    messages = state["messages"]
    last_message = messages[-1]
    
    tool_responses = []
    
    if hasattr(last_message, "tool_calls"):
        for tool_call in last_message.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            
            tool_instance = next((t for t in tools if t.name == tool_name), None)
            if tool_instance:
                result = tool_instance.invoke(tool_args)
            else:
                result = f"Tool {tool_name} not found."
                
            tool_responses.append(ToolMessage(
                content=str(result),
                name=tool_name,
                tool_call_id=tool_call["id"]
            ))
            
    return {"messages": tool_responses}

def should_continue(state: AgentState):
    messages = state["messages"]
    last_message = messages[-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        non_submit_tools = [tc for tc in last_message.tool_calls if tc["name"] != "submit_response"]
        if non_submit_tools:
            return "tools"
        if any(tc["name"] == "submit_response" for tc in last_message.tool_calls):
            return END
        return "tools"
    return END

graph_builder = StateGraph(AgentState)
graph_builder.add_node("agent", agent_node)
graph_builder.add_node("tools", tool_node)

graph_builder.add_edge("tools", "agent")
graph_builder.add_conditional_edges(
    "agent",
    should_continue,
    {"tools": "tools", END: END}
)
graph_builder.set_entry_point("agent")

memory = MemorySaver()
agent_executor = graph_builder.compile(checkpointer=memory)
