# AI Agent Study

LangGraph와 LangChain으로 간단한 AI Agent workflow를 단계별로 구현한 연습 프로젝트.

학생 성적 판정 흐름을 예제로 잡았다. 처음에는 하나의 node만 가진 작은 그래프에서 시작하고, 이후 순차 처리, 조건 분기, 사람 검토, tool calling agent까지 조금씩 확장했다.

## 정리한 내용

- `StateGraph`로 node와 edge 기반 workflow 구성
- 공유 상태(`TypedDict`)를 사용한 단계별 데이터 전달
- 조건 분기를 통한 pass/non-pass routing
- `interrupt`와 `Command(resume=...)` 기반 human-in-the-loop
- LangChain `tool`, LangGraph `ToolNode`를 사용한 tool calling agent
- LangGraph Studio에서 실행할 수 있는 graph entrypoint 구성

## 폴더 구조

```text
ai-agent-study/
├── README.md
├── .gitignore
├── .env.example
├── requirements.txt
├── langgraph.json
├── agent_workflow/
│   ├── graph1_basic_state.py
│   ├── graph2_sequential_nodes.py
│   ├── graph3_conditional_routing.py
│   ├── graph4_human_review.py
│   └── graph5_tool_agent.py
└── notes/
    └── ai_agent_learning_notes.md
```

## 예제 흐름

| Step | File | Focus |
| --- | --- | --- |
| 1 | `graph1_basic_state.py` | 가장 작은 LangGraph workflow 구성 |
| 2 | `graph2_sequential_nodes.py` | 여러 node를 순차적으로 연결 |
| 3 | `graph3_conditional_routing.py` | 점수에 따라 workflow 분기 |
| 4 | `graph4_human_review.py` | 애매한 케이스에서 사람의 판단으로 재개 |
| 5 | `graph5_tool_agent.py` | LLM이 tool을 호출해 보고서 작성 |

## 설치

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

`graph5_tool_agent.py`는 LLM API를 사용한다. `.env.example`을 참고해서 `.env` 파일을 만든 뒤 실행한다.

## 실행

```powershell
python agent_workflow/graph1_basic_state.py
python agent_workflow/graph2_sequential_nodes.py
python agent_workflow/graph3_conditional_routing.py
python agent_workflow/graph4_human_review.py
python agent_workflow/graph5_tool_agent.py
```

## LangGraph Studio

`langgraph.json`은 `graph5_tool_agent.py`의 `graph` 객체를 바라보도록 설정했다.

```powershell
langgraph dev
```

## 메모

- 예제 데이터는 코드 안에 고정된 작은 샘플이다.
- 현재는 예제라 학생 정보, 판정 문구, 프롬프트를 코드 안에 직접 넣었다.
- 나중에 확장한다면 이 값들을 파일이나 DB로 분리해 여러 케이스를 테스트해볼 수 있다.
- `notes/ai_agent_learning_notes.md`에는 구현하면서 정리한 개념 메모를 남겼다.
