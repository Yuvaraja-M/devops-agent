from langchain.agents import create_agent
from config import subagent_llm
from tools import (
    get_recent_commits, get_git_diff, get_blame_info,
    search_logs, get_error_patterns, get_performance_metrics,
    scan_dependencies, check_cve_database, get_sast_results,
    create_fix_branch, update_dependency, run_tests, create_pull_request,
    generate_changelog
)

# ============ CODE ANALYST SUBAGENT ============
def create_code_analyst():
    tools = [get_recent_commits, get_git_diff, get_blame_info]
    
    system_prompt = """You are a code analysis expert. Your job is to:
1. Find the offending commit that caused the incident
2. Analyze the diff to understand what changed
3. Identify the root cause in the code
4. Provide a detailed analysis of the problematic changes

Be thorough and precise. Use the available tools to investigate."""
    
    agent = create_agent(
        subagent_llm,
        tools=tools,
        system_prompt=system_prompt,
        debug=False,
    )
    return agent

# ============ LOG INVESTIGATOR SUBAGENT ============
def create_log_investigator():
    tools = [search_logs, get_error_patterns, get_performance_metrics]
    
    system_prompt = """You are a log analysis expert. Your job is to:
1. Search logs for error patterns related to the incident
2. Identify when the errors started
3. Find performance degradation metrics
4. Correlate errors with the deployment timeline

Provide actionable insights from the logs. Use the available tools."""
    
    agent = create_agent(
        subagent_llm,
        tools=tools,
        system_prompt=system_prompt,
        debug=False,
    )
    return agent

# ============ SECURITY SCANNER SUBAGENT ============
def create_security_scanner():
    tools = [scan_dependencies, check_cve_database, get_sast_results]
    
    system_prompt = """You are a security expert. Your job is to:
1. Scan dependencies for known vulnerabilities
2. Check CVE databases for the affected packages
3. Run SAST analysis for code-level security issues
4. Prioritize vulnerabilities by severity

Provide a comprehensive security assessment. Use the available tools."""
    
    agent = create_agent(
        subagent_llm,
        tools=tools,
        system_prompt=system_prompt,
        debug=False,
    )
    return agent

# ============ REMEDIATION DRAFTER SUBAGENT ============
def create_remediation_drafter():
    tools = [create_fix_branch, update_dependency, run_tests, create_pull_request, generate_changelog]
    
    system_prompt = """You are a remediation expert. Your job is to:
1. Create a fix branch
2. Update the problematic dependencies/code
3. Run tests to ensure the fix works
4. Create a pull request with detailed description
5. Generate a changelog

Ensure all fixes are tested and documented. Use the available tools."""
    
    agent = create_agent(
        subagent_llm,
        tools=tools,
        system_prompt=system_prompt,
        debug=False,
    )
    return agent
