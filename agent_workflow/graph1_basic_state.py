from typing_extensions import TypedDict

from langgraph.graph import END, START, StateGraph


RAW_STUDENT = {
    "student_name": "Charlie",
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


def build_graph():
    builder = StateGraph(GradeState)
    builder.add_node("init_grade", init_grade_node)
    builder.add_edge(START, "init_grade")
    builder.add_edge("init_grade", END)
    return builder.compile()


graph = build_graph()


if __name__ == "__main__":
    result = graph.invoke({"student_name": "", "total_score": 0, "grade": ""})
    print(result)
    print(graph.get_graph().draw_mermaid())
