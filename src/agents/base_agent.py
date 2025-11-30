"""Base agent class using Google ADK framework."""

import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Callable
from enum import Enum

import google.generativeai as genai
from google.generativeai.types import GenerationConfig, HarmCategory, HarmBlockThreshold

from src.config import get_config, AgentConfig


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AgentRole(Enum):
    """Agent role enumeration."""
    SCHEMA = "schema"
    DATA = "data"
    VALIDATION = "validation"
    QUERY = "query"
    ROUTER = "router"


class Tool:
    """Represents a tool/function that an agent can use."""
    
    def __init__(
        self,
        name: str,
        description: str,
        parameters: Dict[str, Any],
        function: Callable
    ):
        """Initialize a tool.
        
        Args:
            name: Tool name
            description: Tool description
            parameters: JSON schema for parameters
            function: Python function to execute
        """
        self.name = name
        self.description = description
        self.parameters = parameters
        self.function = function
    
    def to_function_declaration(self) -> Dict[str, Any]:
        """Convert tool to Gemini function declaration format.
        
        Returns:
            Function declaration dictionary
        """
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters
        }


class BaseAgent(ABC):
    """Abstract base class for all agents using Google ADK."""
    
    def __init__(
        self,
        role: AgentRole,
        agent_config: Optional[AgentConfig] = None,
        tools: Optional[List[Tool]] = None
    ):
        """Initialize base agent.
        
        Args:
            role: Agent role
            agent_config: Agent configuration (if None, loads from config)
            tools: List of tools available to the agent
        """
        self.role = role
        self.config = get_config()
        
        # Load agent-specific configuration
        if agent_config is None:
            agent_config = self.config.get_agent_config(f"{role.value}_agent")
        
        self.agent_config = agent_config
        self.tools = tools or []
        
        # Initialize Gemini model
        self._initialize_model()
        
        # Agent state
        self.conversation_history: List[Dict[str, str]] = []
        
        logger.info(f"Initialized {self.agent_config.name} with model {self.agent_config.model}")
    
    def _initialize_model(self) -> None:
        """Initialize the Gemini model."""
        # Configure Gemini API
        google_cloud_config = self.config.get_google_cloud_config()
        
        # Note: In production, you would use Vertex AI
        # For development, we'll use the Gemini API directly
        genai.configure(api_key=self._get_api_key())
        
        # Create generation config
        generation_config = GenerationConfig(
            temperature=self.agent_config.temperature,
            max_output_tokens=self.config.get_model_config().max_output_tokens,
            top_p=self.config.get_model_config().top_p,
            top_k=self.config.get_model_config().top_k
        )
        
        # Safety settings
        safety_settings = {
            HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
        }
        
        # Prepare tools for function calling
        function_declarations = None
        if self.tools:
            function_declarations = [tool.to_function_declaration() for tool in self.tools]
        
        # Initialize model
        self.model = genai.GenerativeModel(
            model_name=self.agent_config.model,
            generation_config=generation_config,
            safety_settings=safety_settings,
            system_instruction=self.agent_config.system_instruction,
            tools=function_declarations
        )
        
        # Start chat session
        self.chat = self.model.start_chat(history=[])
    
    def _get_api_key(self) -> str:
        """Get Gemini API key from environment.
        
        Returns:
            API key
            
        Raises:
            ValueError: If API key not found
        """
        import os
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError(
                "Gemini API key not found. Set GEMINI_API_KEY or GOOGLE_API_KEY environment variable."
            )
        return api_key
    
    def add_tool(self, tool: Tool) -> None:
        """Add a tool to the agent.
        
        Args:
            tool: Tool to add
        """
        self.tools.append(tool)
        # Reinitialize model with new tools
        self._initialize_model()
    
    def call_llm(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Call the LLM with a prompt.
        
        Args:
            prompt: User prompt
            context: Optional context dictionary
            
        Returns:
            LLM response text
        """
        try:
            # Add context to prompt if provided
            if context:
                context_str = "\n".join([f"{k}: {v}" for k, v in context.items()])
                full_prompt = f"Context:\n{context_str}\n\nQuery:\n{prompt}"
            else:
                full_prompt = prompt
            
            # Send message
            response = self.chat.send_message(full_prompt)
            
            # Handle function calls if present
            if response.candidates[0].content.parts:
                for part in response.candidates[0].content.parts:
                    if hasattr(part, 'function_call') and part.function_call:
                        # Execute function call
                        function_name = part.function_call.name
                        function_args = dict(part.function_call.args)
                        
                        logger.info(f"Agent calling function: {function_name} with args: {function_args}")
                        
                        # Find and execute the tool
                        tool = next((t for t in self.tools if t.name == function_name), None)
                        if tool:
                            result = tool.function(**function_args)
                            
                            # Send function response back to model
                            response = self.chat.send_message(
                                genai.protos.Content(
                                    parts=[genai.protos.Part(
                                        function_response=genai.protos.FunctionResponse(
                                            name=function_name,
                                            response={"result": result}
                                        )
                                    )]
                                )
                            )
            
            # Extract text response
            response_text = response.text
            
            # Store in conversation history
            self.conversation_history.append({
                "role": "user",
                "content": full_prompt
            })
            self.conversation_history.append({
                "role": "assistant",
                "content": response_text
            })
            
            logger.debug(f"LLM response: {response_text[:200]}...")
            
            return response_text
            
        except Exception as e:
            logger.error(f"Error calling LLM: {str(e)}")
            raise
    
    def reset_conversation(self) -> None:
        """Reset conversation history and start a new chat session."""
        self.conversation_history = []
        self.chat = self.model.start_chat(history=[])
        logger.info(f"Reset conversation for {self.agent_config.name}")
    
    @abstractmethod
    def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process a task assigned to this agent.
        
        Args:
            task: Task dictionary with task details
            
        Returns:
            Result dictionary
        """
        pass
    
    def get_capabilities(self) -> List[str]:
        """Get list of agent capabilities.
        
        Returns:
            List of capability descriptions
        """
        return [tool.description for tool in self.tools]
    
    def __repr__(self) -> str:
        """String representation of the agent."""
        return f"{self.agent_config.name}(role={self.role.value}, model={self.agent_config.model})"
