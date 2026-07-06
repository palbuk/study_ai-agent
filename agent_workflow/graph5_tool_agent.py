import os
from typing import Annotated

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from typing_extensions import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.types import Command, interrupt


load_dotenv()

RAW_STUDENT = {
    "student_name": "charlie",
    "mid_score": "85",
    "final_score": "92",
}

GRADE_PASS = "pass"
GRADE_FAIL = "non-pass"


@tool
def lookup_student_history(name: str) -> str:
    """Look up previous grade history for a student."""
    history = {
        "charlie": "2025 spring: Pass, 2025 fall: Pass",
    }
    return history.get(name.lower(), "No history found for the student.")


@tool
def get_grade_policy(grade: str) -> str:
    """Look up the policy connected to a grade decision."""
    policies = {
        GRADE_PASS: "The student satisfies the graduation requirement.",
        GRADE_FAIL: "The student should retake the course.",
    }
    return policies.get(grade, "No policy found for the grade.")


TOOLS = [lookup_student_history, get_grade_policy]


class GradeState(TypedDict):
    student_name: str
    total_score: int
    grade: str
    messages: Annotated[list, add_messages]


def init_grade_node(state: GradeState) -> dict:
    return {
        "student_name": RAW_STUDENT["student_name"],
        "total_score": 0,
        "grade": "undecided",
    }


def clean_name_node(state: GradeState) -> dict:
    return {"student_name": state["student_name"].capitalize()}


def calculate_score_node(state: GradeState) -> dict:
    mid_score = int(RAW_STUDENT["mid_score"])
    final_score = int(RAW_STUDENT["final_score"])
    return {"total_score": (mid_score + final_score) // 2}


def human_review_node(state: GradeState) -> dict:
    decision = interrupt("Manual review required. Enter pass or non-pass.")
    valid_options = {GRADE_PASS, GRADE_FAIL}
    return {"grade": decision if decision in valid_options else "invalid"}


def pass_grade_node(state: GradeState) -> dict:
    return {"grade": GRADE_PASS}


def fail_grade_node(state: GradeState) -> dict:
    return {"grade": GRADE_FAIL}


def grade_check_router(state: GradeState) -> str:
    if state["total_score"] >= 90:
        return "is_pass"
    if state["total_score"] >= 70:
        return "needs_review"
    return "is_fail"


def build_llm_with_tools():
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    base_url = os.getenv("OPENAI_BASE_URL")

    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is required for graph5_tool_agent.py. "
            "Copy .env.example to .env and set your API key."
        )

    llm_options = {"model": model, "api_key": api_key}
    if base_url:
        llm_options["base_url"] = base_url

    return ChatOpenAI(**llm_options).bind_tools(TOOLS)


def report_agent_node(state: GradeState) -> dict:
    messages = state.get("messages", [])
    if not messages:
        prompt = (
            f"Student name: {state['student_name']}\n"
            f"Total score: {state['total_score']}\n"
            f"Grade decision: {state['grade']}\n\n"
            "Use lookup_student_history and get_grade_policy. "
            "Write a concise 5-line review report."
        )
        messages = [HumanMessage(content=prompt)]

    response = build_llm_with_tools().invoke(messages)
    return {"messages": [response]}


def build_graph():
    builder = StateGraph(GradeState)
    builder.add_node("init_grade", init_grade_node)
    builder.add_node("clean_name", clean_name_node)
    builder.add_node("calculate_score", calculate_score_node)
    builder.add_node("pass_grade", pass_grade_node)
    builder.add_node("fail_grade", fail_grade_node)
    builder.add_node("human_review", human_review_node)
    builder.add_node("report_agent", report_agent_node)
    builder.add_node("tools", ToolNode(tools=TOOLS))

    builder.add_edge(START, "init_grade")
    builder.add_edge("init_grade", "clean_name")
    builder.add_edge("clean_name", "calculate_score")
    builder.add_conditional_edges(
        "calculate_score",
        grade_check_router,
        {
            "is_pass": "pass_grade",
            "needs_review": "human_review",
            "is_fail": "fail_grade",
        },
    )
    builder.add_edge("pass_grade", "report_agent")
    builder.add_edge("fail_grade", "report_agent")
    builder.add_edge("human_review", "report_agent")
    builder.add_conditional_edges("report_agent", tools_condition)
    builder.add_edge("tools", "report_agent")
    builder.add_edge("report_agent", END)

    return builder.compile(checkpointer=InMemorySaver())


graph = build_graph()


if __name__ == "__main__":
    thread_config = {"configurable": {"thread_id": "grade-agent-demo"}}
    result = graph.invoke(
        {"student_name": "", "total_score": 0, "grade": "", "messages": []},
        config=thread_config,
    )

    if result.get("__interrupt__"):
        print(result["__interrupt__"])
        decision = input("Decision (pass/non-pass): ").strip()
        result = graph.invoke(Command(resume=decision), config=thread_config)

    print(result)
    if result.get("messages"):
        result["messages"][-1].pretty_print()
