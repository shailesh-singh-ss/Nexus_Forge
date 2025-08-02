"""
Base agent classes and utilities for the Nexus Forge multi-agent system.
"""
import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from datetime import datetime

from langchain.agents import AgentExecutor, create_react_agent
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

from nexus_forge.config import settings
from nexus_forge.models import AgentResponse, TaskPlan
from nexus_forge.tools import AVAILABLE_TOOLS

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Abstract base class for all agents in the system."""
    
    def __init__(self, name: str, description: str, llm_provider: str = "gemini"):
        self.name = name
        self.description = description
        self.reasoning_log: List[str] = []
        
        # Initialize LLM based on provider preference
        if llm_provider == "openai":
            self.llm = ChatOpenAI(
                model="gpt-4",
                temperature=0.7,
                api_key=settings.OPENAI_API_KEY
            )
        elif llm_provider == "anthropic":
            self.llm = ChatAnthropic(
                model_name="claude-3-sonnet-20240229",
                temperature=0.7,
                api_key=settings.ANTHROPIC_API_KEY,
                timeout=30,
                stop=["\n\n"]
            )
        elif llm_provider == "gemini":
            self.llm = ChatGoogleGenerativeAI(
                model="gemini-1.5-pro",
                temperature=0.7,
                api_key=settings.GOOGLE_API_KEY
            )
        elif llm_provider == "deepseek":
            self.llm = ChatGroq(
                model="deepseek-r1-distill-llama-70b",
                temperature=0.7,
                api_key=settings.GROQ_API_KEY
            )
        elif llm_provider == "llama":
            self.llm = ChatGroq(
                model="meta-llama/llama-4-maverick-17b-128e-instruct",
                temperature=0.7,
                api_key=settings.GROQ_API_KEY
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {llm_provider}")
    
    def log_reasoning(self, thought: str) -> None:
        """Add a reasoning step to the log."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.reasoning_log.append(f"[{timestamp}] {self.name}: {thought}")
        logger.info(f"{self.name} - {thought}")
    
    @abstractmethod
    def execute_task(self, task: str, context: Dict[str, Any] ) -> AgentResponse:
        """Execute a task and return the response."""
        pass
    
    def get_available_tools(self) -> List:
        """Get tools available to this agent."""
        return AVAILABLE_TOOLS


class ReactAgent(BaseAgent):
    """Agent that uses the ReAct (Reason + Act) pattern."""
    
    def __init__(self, name: str, description: str, system_prompt: str, llm_provider: str = "gemini"):
        super().__init__(name, description, llm_provider)
        self.system_prompt = system_prompt
        self.agent_executor = self._create_agent_executor()
    
    def _create_agent_executor(self) -> AgentExecutor:
        """Create the ReAct agent executor."""
        react_prompt = PromptTemplate.from_template("""
{system_prompt}

You have access to the following tools:
{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Question: {input}
Thought: {agent_scratchpad}
""")
        
        tools = self.get_available_tools()
        agent = create_react_agent(
            llm=self.llm,
            tools=tools,
            prompt=react_prompt.partial(system_prompt=self.system_prompt)
        )
        
        return AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=10
        )
    
    def execute_task(self, task: str, context: Dict[str, Any] ) -> AgentResponse:
        """Execute a task using the ReAct pattern."""
        self.log_reasoning(f"Starting task: {task}")
        
        try:
            # Prepare input with context
            input_data = {
                "input": task,
                "context": context or {}
            }
            
            # Execute the agent
            result = self.agent_executor.invoke(input_data)
            
            # Parse the output
            response = AgentResponse(
                agent_name=self.name,
                content=result.get("output", ""),
                reasoning_log=self.reasoning_log.copy()
            )
            
            self.log_reasoning("Task completed successfully")
            return response
            
        except Exception as e:
            self.log_reasoning(f"Task failed: {str(e)}")
            return AgentResponse(
                agent_name=self.name,
                content=f"Error executing task: {str(e)}",
                reasoning_log=self.reasoning_log.copy()
            )


# class PlanExecuteAgent(BaseAgent):
#     """Agent that uses the Plan-and-Execute pattern."""
    
#     def __init__(self, name: str, description: str, planning_prompt: str, llm_provider: str = "gemini"):
#         super().__init__(name, description, llm_provider)
#         self.planning_prompt = planning_prompt

#     def create_plan(self, goal: str, context: Dict[str, Any]) -> TaskPlan:
#         """Create a plan to achieve the given goal."""
#         self.log_reasoning(f"Creating plan for goal: {goal}")
        
#         planning_input = f"""
#         {self.planning_prompt}
        
#         Goal: {goal}
#         Context: {context or {}}
        
#         Create a detailed plan with specific tasks that can be assigned to specialized agents.
#         """
        
#         try:
#             response = self.llm.invoke(planning_input)
#             plan_content = response.content
            
#             # Parse the plan (simplified - in practice, you'd want more robust parsing)
#             plan = TaskPlan(
#                 task_id=f"plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
#                 description=goal,
#                 agent_assignments=[
#                     {"agent": "lore_master", "task": "Generate world lore"},
#                     {"agent": "visualizer", "task": "Create visual content"}
#                 ]
#             )
            
#             self.log_reasoning(f"Plan created with {len(plan.agent_assignments)} tasks")
#             return plan
            
#         except Exception as e:
#             self.log_reasoning(f"Planning failed: {str(e)}")
#             raise

#     def execute_task(self, task: str, context: Dict[str, Any]) -> AgentResponse:
#         """Execute a task by creating and following a plan."""
#         plan = self.create_plan(task, context)
        
#         # For now, return the plan as the response
#         # In a full implementation, this would coordinate other agents
#         return AgentResponse(
#             agent_name=self.name,
#             content=f"Created plan: {plan.description}",
#             reasoning_log=self.reasoning_log.copy()
#         )



class PlanExecuteAgent(BaseAgent):
    """Agent that uses the Plan-and-Execute pattern."""
    
    def __init__(self, name: str, description: str, planning_prompt: str, llm_provider: str = "gemini"):
        super().__init__(name, description, llm_provider)
        self.planning_prompt = planning_prompt

    def _parse_plan_content(self, plan_content: str, goal: str) -> TaskPlan:
        """Parse the LLM response into a structured TaskPlan."""
        try:
            # Simple parsing - look for numbered tasks or bullet points
            lines = plan_content.strip().split('\n')
            agent_assignments = []
            
            for line in lines:
                line = line.strip()
                if line and (line.startswith(('1.', '2.', '3.', '4.', '5.', '-', '*')) or 
                        'task' in line.lower() or 'step' in line.lower()):
                    # Extract task description
                    task_desc = line.split('.', 1)[-1].strip() if '.' in line else line.lstrip('-*').strip()
                    
                    # Determine agent based on task content
                    agent_name = self._determine_agent_for_task(task_desc)
                    
                    if task_desc:
                        agent_assignments.append({
                            "agent": agent_name,
                            "task": task_desc
                        })
            
            return TaskPlan(
                task_id=f"plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                description=goal,
                agent_assignments=agent_assignments,
                raw_plan=plan_content  # Store the original LLM response
            )
            
        except Exception as e:
            self.log_reasoning(f"Error parsing plan: {str(e)}")
            # Fallback to basic plan structure
            return TaskPlan(
                task_id=f"plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                description=goal,
                agent_assignments=[{"agent": "general", "task": goal}],
                raw_plan=plan_content
            )

    def _determine_agent_for_task(self, task_desc: str) -> str:
        """Determine which agent should handle a specific task."""
        task_lower = task_desc.lower()
        
        if any(word in task_lower for word in ['lore', 'story', 'narrative', 'world', 'background']):
            return "lore_master"
        elif any(word in task_lower for word in ['image', 'visual', 'picture', 'art', 'draw']):
            return "visualizer"
        elif any(word in task_lower for word in ['research', 'search', 'find', 'investigate']):
            return "researcher"
        else:
            return "general"

    def create_plan(self, goal: str, context: Dict[str, Any]) -> TaskPlan:
        """Create a plan to achieve the given goal."""
        self.log_reasoning(f"Creating plan for goal: {goal}")
        
        planning_input = f"""
        {self.planning_prompt}
        
        Goal: {goal}
        Context: {context or {}}
        
        Create a detailed plan with specific tasks that can be assigned to specialized agents.
        Format your response as a numbered list of tasks.
        """
        
        try:
            response = self.llm.invoke(planning_input)
            plan_content = response.content
            
            # Actually use the plan_content to create a structured plan
            plan = self._parse_plan_content(str(plan_content), goal)
            
            self.log_reasoning(f"Plan created with {len(plan.agent_assignments)} tasks")
            return plan
            
        except Exception as e:
            self.log_reasoning(f"Planning failed: {str(e)}")
            raise

    def execute_task(self, task: str, context: Dict[str, Any]) -> AgentResponse:
        """Execute a task by creating and following a plan."""
        plan = self.create_plan(task, context)
        
        # Return detailed plan information
        plan_summary = f"Created plan: {plan.description}\n\nTasks:\n"
        for i, assignment in enumerate(plan.agent_assignments, 1):
            plan_summary += f"{i}. [{assignment['agent']}] {assignment['task']}\n"
        
        return AgentResponse(
            agent_name=self.name,
            content=plan_summary,
            reasoning_log=self.reasoning_log.copy(),
            metadata={"plan": plan}  # Include the full plan in metadata
        )
