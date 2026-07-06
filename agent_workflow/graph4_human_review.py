from typing_extensions import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


RAW_STUDENT = {
    "student_name": "charlie",
    "mid_score": "85",
    "final_score": "92",
}

GRADE_PASS = "pass"
GRADE_FAIL = "non-pass"


class GradeState(TypedDict):
    student_name: str
    total_score: int
    grade: str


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


def build_graph():
    builder = StateGraph(GradeState)
    builder.add_node("init_grade", init_grade_node)
    builder.add_node("clean_name", clean_name_node)
    builder.add_node("calculate_score", calculate_score_node)
    builder.add_node("pass_grade", pass_grade_node)
    builder.add_node("fail_grade", fail_grade_node)
    builder.add_node("human_review", human_review_node)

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
    builder.add_edge("pass_grade", END)
    builder.add_edge("fail_grade", END)
    builder.add_edge("human_review", END)

    return builder.compile(checkpointer=InMemorySaver())


graph = build_graph()


if __name__ == "__main__":
    thread_config = {"configurable": {"thread_id": "grade-review-demo"}}
    result = graph.invoke(
        {"student_name": "", "total_score": 0, "grade": ""},
        config=thread_config,
    )

    if result.get("__interrupt__"):
        print(result["__interrupt__"])
        decision = input("Decision (pass/non-pass): ").strip()
        result = graph.invoke(Command(resume=decision), config=thread_config)

    print(result)
