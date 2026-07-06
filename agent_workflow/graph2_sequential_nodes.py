from typing_extensions import TypedDict

from langgraph.graph import END, START, StateGraph


RAW_STUDENT = {
    "student_name": "charlie",
    "mid_score": "85",
    "final_score": "92",
}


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


def build_graph():
    builder = StateGraph(GradeState)
    builder.add_node("init_grade", init_grade_node)
    builder.add_node("clean_name", clean_name_node)
    builder.add_node("calculate_score", calculate_score_node)

    builder.add_edge(START, "init_grade")
    builder.add_edge("init_grade", "clean_name")
    builder.add_edge("clean_name", "calculate_score")
    builder.add_edge("calculate_score", END)
    return builder.compile()


graph = build_graph()


if __name__ == "__main__":
    result = graph.invoke({"student_name": "", "total_score": 0, "grade": ""})
    print(result)
    print(graph.get_graph().draw_mermaid())
