import argparse,json
import sys
from .agent import ResearchAgent
from .llm import ModelError
def main():
    p=argparse.ArgumentParser(description="Autonomous Research Analyst")
    p.add_argument("--goal",help="Natural-language research goal")
    p.add_argument("--output",default="artifacts")
    p.add_argument("--max-tool-calls",type=int,default=10)
    p.add_argument("--inject-failure",action="store_true",help="Inject one synthetic transient failure for testing")
    a=p.parse_args(); goal=a.goal or input("Research goal: ")
    if a.max_tool_calls < 1:
        p.error("--max-tool-calls must be at least 1")
    try:
        result=ResearchAgent(a.output,a.max_tool_calls,inject_failure=a.inject_failure).run(goal)
    except (ModelError, ValueError) as error:
        print(f"Research could not start: {error}", file=sys.stderr)
        return 1
    print("\n=== FINAL RESULT ===\n"+json.dumps(result,indent=2,ensure_ascii=False))
    print(f"\nSaved report and trace to: {a.output}")
    return 1 if result["report"]["completion_status"] == "incomplete" else 0
if __name__=="__main__": raise SystemExit(main())
