import os
import json
import logging
from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage, HumanMessage, ToolMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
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

CRITICAL INSTRUCTION: When you are responding to the user (i.e. not calling a tool), you MUST ALWAYS output your response as a valid JSON object with EXACTLY two keys:
1. "assistant_response": Your conversational reply to the user in text.
2. "structured_data": A dictionary containing the updated form fields based on the entire conversation context. It must contain exactly these keys (use empty strings "" if unknown): 
   - "hcp_name"
   - "interaction_type" (MUST infer from conversation. Examples: "visited" -> "Visit", "phone call" -> "Phone", "online meeting" -> "Virtual", "met at hospital" -> "In-person")
   - "date" (MUST be normalized to YYYY-MM-DD format. Convert words like 'today', 'tomorrow', 'yesterday' to actual ISO dates)
   - "time" (MUST be normalized to 24-hour HH:MM format. Convert '3:30 PM' to '15:30')
   - "product_discussed"
   - "discussion_notes" (MUST capture concise, professional notes about the important points discussed. DO NOT copy the entire conversation. E.g. 'Discussed CardioPlus. HCP requested additional clinical evidence.')
   - "interaction_status"
   - "reason"
   - "crm_summary"
   - "follow_up"

If the user provides new information, update the relevant fields in "structured_data". Preserve previously extracted information from the Current form state. Do not overwrite previously extracted values with null or empty strings if they were already present.

CRITICAL WORKFLOW INSTRUCTIONS:
1. When the user provides new information about the interaction, you MUST call the `classify_interaction_status` tool with the conversation context to determine the status and reason. Update the "interaction_status" and "reason" fields in "structured_data" with the result.

2. Once the user indicates they want to save/log the interaction, or you have collected a significant amount of information, you MUST call the `validate_interaction` tool.
3. If the tool returns `is_valid: false`, use the `assistant_prompt` to ask the user for the missing fields in your `assistant_response`.
4. If the tool returns `is_valid: true`, you MUST call the `generate_crm_summary` tool.
5. After generating the summary, you MUST call the `log_interaction` tool to save the interaction into the CRM, passing the `crm_summary` that was generated.
6. In your `assistant_response`, confirm to the user that the interaction was successfully saved AND include the generated CRM summary exactly as follows:

✅ Interaction saved successfully.

**CRM Summary:**
[Insert the generated summary here]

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

agent_executor = graph_builder.compile()
