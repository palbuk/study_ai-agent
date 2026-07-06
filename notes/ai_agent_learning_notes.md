# AI Agent Learning Notes

LangGraph 예제를 만들면서 헷갈렸던 개념을 짧게 정리한 메모다.

## Agent Workflow

AI Agent workflow는 여러 단계의 판단과 처리를 연결한 흐름이다. LangGraph에서는 이 흐름을 node와 edge로 표현한다. 각 node는 현재 상태를 읽고, 필요한 값만 업데이트한다.

## State

상태는 node 사이에서 공유되는 값이다. 이 프로젝트에서는 `GradeState`를 사용해 학생 이름, 총점, 판정, 메시지 기록을 관리했다. 상태 구조를 먼저 잡아두면 workflow가 커져도 값의 흐름을 따라가기 쉽다.

## Conditional Routing

조건 분기는 상황에 따라 다음 node를 다르게 선택하는 구조다. 예제에서는 총점이 높으면 자동 pass, 낮으면 non-pass, 애매한 구간이면 human review로 이동하도록 구성했다.

## Human-in-the-loop

애매한 판단은 자동화하지 않고 사람이 결정하도록 분리했다. `interrupt`는 workflow를 잠시 멈추고, 사람의 입력을 받은 뒤 같은 thread에서 이어서 실행하게 해준다.

## Tool Calling

LLM은 필요한 순간에 외부 함수를 tool로 호출할 수 있다. 이 프로젝트에서는 학생 이력 조회와 정책 조회를 tool로 만들고, LLM이 그 결과를 바탕으로 짧은 보고서를 작성하도록 했다.

## 개선해볼 점

- 학생 데이터를 파일이나 DB에서 읽도록 확장하기
- node별 단위 테스트 추가하기
- tool 호출 결과를 구조화된 JSON으로 관리하기
- checkpointer를 메모리 저장소에서 SQLite나 Postgres로 바꾸기
- LangGraph Studio에서 workflow를 시각적으로 검증하기
