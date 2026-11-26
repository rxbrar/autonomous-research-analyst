"""Tool implementations and safety boundaries for Autonomous Research Analyst."""
from __future__ import annotations
import ast, html, json, operator, re, urllib.parse, urllib.request
from html.parser import HTMLParser
from typing import Any

class ToolError(RuntimeError): pass

class _PageParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.text=[]; self.skip=0
    def handle_starttag(self, tag, attrs):
        if tag in ("script","style","noscript","svg"): self.skip+=1
    def handle_endtag(self, tag):
        if tag in ("script","style","noscript","svg") and self.skip: self.skip-=1
    def handle_data(self, data):
        if not self.skip:
            value=" ".join(data.split())
            if value: self.text.append(value)

def _http_get(url: str, timeout=12) -> str:
    if not url.startswith(("https://","http://")): raise ToolError("Only http(s) URLs are allowed.")
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; AutonomousResearchAnalyst/1.0)"})
    try:
        with urllib.request.urlopen(req,timeout=timeout) as r:
            if r.status>=400: raise ToolError(f"HTTP status {r.status}")
            data=r.read(1_500_000)
            return data.decode("utf-8",errors="replace")
    except ToolError: raise
    except Exception as e: raise ToolError(f"HTTP request failed: {type(e).__name__}: {e}") from e

def web_search(query: str, max_results: int=5) -> dict:
    if not query.strip(): raise ToolError("Search query is empty.")
    limit=max(1,min(int(max_results),5))
    errors=[]
    try:
        from ddgs import DDGS
        rows=DDGS(timeout=12).text(query,max_results=limit)
        out=[{"title":r["title"],"url":r["href"],"snippet":r.get("body","")[:700]} for r in rows if r.get("href", "").startswith(("http://","https://")) and r.get("title")]
        if out: return {"query":query,"provider":"ddgs","results":out[:limit]}
    except Exception as e: errors.append(str(e))
    try:
        params=urllib.parse.urlencode({"action":"query","list":"search","srsearch":query,"srlimit":limit,"format":"json"})
        data=json.loads(_http_get("https://en.wikipedia.org/w/api.php?"+params))
        out=[{"title":r["title"],"url":"https://en.wikipedia.org/wiki/"+urllib.parse.quote(r["title"].replace(" ","_")),"snippet":html.unescape(re.sub(r"<[^>]+>","",r.get("snippet","")))} for r in data["query"]["search"]]
        if out: return {"query":query,"provider":"wikipedia_fallback","results":out[:limit]}
    except Exception as e: errors.append(str(e))
    raise ToolError("Search providers returned no results: "+"; ".join(errors))

def read_webpage(url: str, max_chars: int=6500) -> dict:
    raw=_http_get(url)
    parser=_PageParser()
    try: parser.feed(raw)
    except Exception: pass
    text=" ".join(parser.text)
    if not text: raise ToolError("Page text extraction returned empty content.")
    return {"url":url,"text":text[:max(1000,min(int(max_chars),9000))]}

_ALLOWED={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,
         ast.Div:operator.truediv,ast.Pow:operator.pow,ast.Mod:operator.mod,
         ast.USub:operator.neg,ast.UAdd:operator.pos}
def calculator(expression: str) -> dict:
    try:
        tree=ast.parse(expression,mode="eval")
        def walk(n):
            if isinstance(n,ast.Expression): return walk(n.body)
            if isinstance(n,ast.Constant) and type(n.value) in (int,float): return n.value
            if isinstance(n,ast.BinOp) and type(n.op) in _ALLOWED:
                a,b=walk(n.left),walk(n.right)
                if isinstance(n.op,ast.Pow) and abs(b)>8: raise ToolError("Exponent magnitude limited to 8.")
                value=_ALLOWED[type(n.op)](a,b)
                if not isinstance(value,(int,float)) or abs(value)>1e12: raise ToolError("Result exceeds safety limit.")
                return value
            if isinstance(n,ast.UnaryOp) and type(n.op) in _ALLOWED: return _ALLOWED[type(n.op)](walk(n.operand))
            raise ToolError("Only arithmetic expressions are allowed.")
        return {"expression":expression,"value":walk(tree)}
    except ToolError: raise
    except Exception as e: raise ToolError(f"Invalid arithmetic expression: {e}") from e

TOOL_SCHEMAS=[
 {"type":"function","function":{"name":"web_search","description":"Search public web for current information. Use this for source discovery.","parameters":{"type":"object","properties":{"query":{"type":"string"},"max_results":{"type":"integer","minimum":1,"maximum":5}},"required":["query"],"additionalProperties":False}}},
 {"type":"function","function":{"name":"read_webpage","description":"Fetch and extract readable text from a specific http(s) source URL discovered through search.","parameters":{"type":"object","properties":{"url":{"type":"string"},"max_chars":{"type":"integer","minimum":1000,"maximum":9000}},"required":["url"],"additionalProperties":False}}},
 {"type":"function","function":{"name":"calculator","description":"Calculate arithmetic only; use for numerical comparisons or percentages.","parameters":{"type":"object","properties":{"expression":{"type":"string"}},"required":["expression"],"additionalProperties":False}}}
]
def execute_tool(name: str,args: dict) -> dict:
    if name=="web_search": return web_search(str(args.get("query","")),int(args.get("max_results",5)))
    if name=="read_webpage": return read_webpage(str(args.get("url","")),int(args.get("max_chars",6500)))
    if name=="calculator": return calculator(str(args.get("expression","")))
    raise ToolError(f"Tool not registered: {name}")
