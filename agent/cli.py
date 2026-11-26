import argparse,json
from .agent import ResearchAgent
def main():
    p=argparse.ArgumentParser(description="Autonomous Research Analyst")
    p.add_argument("--goal",help="Natural-language research goal")
    p.add_argument("--output",default="artifacts")
    p.add_argument("--max-tool-calls",type=int,default=10)
    p.add_argument("--inject-failure",action="store_true",help="Inject one synthetic transient failure for testing")
    a=p.parse_args(); goal=a.goal or input("Research goal: ")
    result=ResearchAgent(a.output,a.max_tool_calls,inject_failure=a.inject_failure).run(goal)
    print("\n=== FINAL RESULT ===\n"+json.dumps(result,indent=2,ensure_ascii=False))
    print(f"\nSaved report and trace to: {a.output}")
if __name__=="__main__": main()
