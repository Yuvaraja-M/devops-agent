import asyncio
import json
from typing import Dict, List, Any
from langchain.agents import create_agent
from langchain.tools import tool
from config import supervisor_llm
from subagents import (
    create_code_analyst,
    create_log_investigator,
    create_security_scanner,
    create_remediation_drafter
)

# ============ ASYNC TASK MANAGEMENT ============
class AsyncTaskManager:
    def __init__(self):
        self.tasks: Dict[str, Dict[str, Any]] = {}
        self.task_counter = 0
    
    def create_task(self, agent_name: str, input_text: str) -> str:
        self.task_counter += 1
        task_id = f"task_{self.task_counter}"
        self.tasks[task_id] = {
            "agent": agent_name,
            "input": input_text,
            "status": "pending",
            "result": None
        }
        return task_id
    
    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        return self.tasks.get(task_id, {"error": "Task not found"})
    
    def update_task(self, task_id: str, status: str, result: Any = None):
        if task_id in self.tasks:
            self.tasks[task_id]["status"] = status
            if result:
                self.tasks[task_id]["result"] = result
    
    def list_all_tasks(self) -> Dict[str, Any]:
        return {
            "tasks": list(self.tasks.keys()),
            "total": len(self.tasks),
            "details": self.tasks
        }

task_manager = AsyncTaskManager()

# ============ SUPERVISOR TOOLS ============
@tool
def start_async_task(agent_name: str, input_text: str) -> str:
    """Start an async subagent task"""
    task_id = task_manager.create_task(agent_name, input_text)
    return json.dumps({"task_id": task_id, "status": "started", "agent": agent_name})

@tool
def check_async_task(task_id: str) -> str:
    """Check status of an async task"""
    return json.dumps(task_manager.get_task_status(task_id))

@tool
def list_async_tasks() -> str:
    """List all async tasks"""
    return json.dumps(task_manager.list_all_tasks())

# ============ SUPERVISOR AGENT ============
def create_supervisor():
    tools = [start_async_task, check_async_task, list_async_tasks]
    
    system_prompt_text = """You are the DevOps Incident Intelligence Supervisor. Your responsibilities:

1. ORCHESTRATE: Fire all 4 subagents in parallel:
   - code_analyst: Analyzes commits and diffs
   - log_investigator: Searches logs and metrics
   - security_scanner: Scans for vulnerabilities
   - remediation_drafter: Creates fixes and PRs

2. MONITOR: Poll task status until all complete

3. SYNTHESIZE: Combine findings into a comprehensive incident report

4. COMMUNICATE: Generate Slack message, Jira ticket, and PR summary

Always start all 4 subagents immediately, then monitor their progress."""

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt_text),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent_graph = create_agent(
        supervisor_llm,
        tools=tools,
        system_prompt=system_prompt_text,
        context_schema=None,
        debug=False,
    )

    return agent_graph

# ============ PARALLEL EXECUTION ============
async def run_subagents_parallel(incident_description: str) -> Dict[str, Any]:
    """Execute all 4 subagents in parallel"""
    
    code_analyst = create_code_analyst()
    log_investigator = create_log_investigator()
    security_scanner = create_security_scanner()
    remediation_drafter = create_remediation_drafter()
    
    print("\n🚀 Launching all 4 subagents in parallel...\n")
    
    # Run all in parallel
    results = await asyncio.gather(
        asyncio.to_thread(code_analyst.invoke, {"input": incident_description, "chat_history": []}),
        asyncio.to_thread(log_investigator.invoke, {"input": incident_description, "chat_history": []}),
        asyncio.to_thread(security_scanner.invoke, {"input": incident_description, "chat_history": []}),
        asyncio.to_thread(remediation_drafter.invoke, {"input": incident_description, "chat_history": []})
    )
    
    return {
        "code_analysis": results[0].get("output", str(results[0])),
        "log_analysis": results[1].get("output", str(results[1])),
        "security_scan": results[2].get("output", str(results[2])),
        "remediation": results[3].get("output", str(results[3]))
    }
