import json
import operator
from typing import Annotated, TypedDict, Union, List, Dict, Any

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, BaseMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.graph import StateGraph, END
from app.settings import get_settings
from app.schemas import AdventureData, LlmResponse as AppLlmResponse

# Define the Agent State
class AgentState(TypedDict):
    system_instruction: str
    user_briefing: str
    # Context for revision
    current_canon: str
    previous_adventure: str # JSON string or empty
    revision_instruction: str # User input for change
    
    # Output
    final_response: Annotated[str, "The raw output from LLM"]
    parsed_output: Dict[str, Any]

# Define the Graph Logic
class LangGraphAdventureAgent:
    def __init__(self):
        self.settings = get_settings()
        
        # Initialize Chat Model with OpenRouter Config
        # Prioritize STUDIO_MODEL_NAME -> OPENAI_MODEL
        model_name = self.settings.STUDIO_MODEL_NAME or self.settings.OPENAI_MODEL
        
        self.llm = ChatOpenAI(
            api_key=self.settings.OPENROUTER_API_KEY,
            base_url=self.settings.OPENROUTER_BASE_URL,
            model=model_name,
            temperature=0.7,
            model_kwargs={"response_format": {"type": "json_object"}} 
        )

    def _generate_node(self, state: AgentState):
        """
        Node responsible for generating the adventure from scratch.
        """
        system_text = state["system_instruction"]
        
        # Construct the prompt
        # We can use LangChain prompts, but since we have a pre-built string builder 
        # in the Service/Prompts, we might receive the full formatted prompt in 'user_briefing'.
        # However, to be more "LangChain-y", we could reconstruct it here.
        # For MVP refactor, let's assume 'user_briefing' contains the constructed prompt context.
        
        messages = [
            SystemMessage(content=system_text),
            HumanMessage(content=state["user_briefing"])
        ]
        
        response = self.llm.invoke(messages)
        return {"final_response": response.content}

    def _revise_node(self, state: AgentState):
        """
        Node responsible for revising an existing adventure.
        """
        system_text = state["system_instruction"]
        
        # Build a specific revision prompt context
        # In a complex graph, this might be a separate chain.
        # Here we rely on the caller to have formatted the Revision Prompt into 'user_briefing' 
        # OR we build it here if we want more separation.
        # Let's trust the 'user_briefing' input for now to keep it compatible with existing prompt logic,
        # but technically this node is identical to generate in this simple pass-through design.
        
        messages = [
            SystemMessage(content=system_text),
            HumanMessage(content=state["user_briefing"])
        ]
        
        response = self.llm.invoke(messages)
        return {"final_response": response.content}

    def compile_graph(self):
        workflow = StateGraph(AgentState)
        
        # Add Nodes
        workflow.add_node("generate", self._generate_node)
        # We could add a 'validate' node here to parse JSON and retry if failed
        
        # Edges
        workflow.set_entry_point("generate")
        workflow.add_edge("generate", END)
        
        return workflow.compile()

    def run_generation(self, system_prompt: str, full_user_prompt: str) -> AppLlmResponse:
        """
        Public interface to run the graph.
        """
        app = self.compile_graph()
        
        inputs = {
            "system_instruction": system_prompt,
            "user_briefing": full_user_prompt,
            "current_canon": "",
            "previous_adventure": "",
            "revision_instruction": "",
            "final_response": "",
            "parsed_output": {}
        }
        
        result = app.invoke(inputs)
        raw_content = result["final_response"]
        
        # Parse logic (reusing the robustness from before)
        try:
            raw_json = json.loads(raw_content)
        except json.JSONDecodeError:
            start = raw_content.find('{')
            end = raw_content.rfind('}') + 1
            if start != -1 and end != -1:
                raw_json = json.loads(raw_content[start:end])
            else:
                raise ValueError(f"Could not extract JSON from response: {raw_content[:100]}...")

        guide = raw_json.get("guide_md", "")
        data_dict = raw_json.get("data_json", {})
        
        # Validate w/ Pydantic
        validated_data = AdventureData(**data_dict)
        
        return AppLlmResponse(guide_md=guide, data_json=validated_data)
