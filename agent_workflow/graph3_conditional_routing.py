from typing_extensions import TypedDict

from langgraph.graph import END, START, StateGraph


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


def pass_grade_node(state: GradeState) -> dict:
    return {"grade": GRADE_PASS}


def fail_grade_node(state: GradeState) -> dict:
    return {"grade": GRADE_FAIL}


def grade_check_router(state: GradeState) -> str:
    if state["total_score"] >= 90:
        return "is_pass"
    return "is_fail"


def build_graph():
    builder = StateGraph(GradeState)
    builder.add_node("init_grade", init_grade_node)
    builder.add_node("clean_name", clean_name_node)
    builder.add_node("calculate_score", calculate_score_node)
    builder.add_node("pass_grade", pass_grade_node)
    builder.add_node("fail_grade", fail_grade_node)

    builder.add_edge(START, "init_grade")
    builder.add_edge("init_grade", "clean_name")
    builder.add_edge("clean_name", "calculate_score")
    builder.add_conditional_edges(
        "calculate_score",
        grade_check_router,
        {
            "is_pass": "pass_grade",
            "is_fail": "fail_grade",
        },
    )
    builder.add_edge("pass_grade", END)
    builder.add_edge("fail_grade", END)
    return builder.compile()


graph = build_graph()


if __name__ == "__main__":
    result = graph.invoke({"student_name": "", "total_score": 0, "grade": ""})
    print(result)
    print(graph.get_graph().draw_mermaid())
