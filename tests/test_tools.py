import unittest
from agent.tools import calculator,ToolError,execute_tool
class ToolTests(unittest.TestCase):
 def test_basic_arithmetic(self): self.assertEqual(calculator("(15-10)*4")["value"],20)
 def test_percentage(self): self.assertAlmostEqual(calculator("25/200*100")["value"],12.5)
 def test_blocks_code(self):
  with self.assertRaises(ToolError): calculator("__import__('os').system('whoami')")
 def test_unknown_tool(self):
  with self.assertRaises(ToolError): execute_tool("not_registered",{})
 def test_reject_non_http_url(self):
  from agent.tools import read_webpage
  with self.assertRaises(ToolError): read_webpage("file:///etc/passwd")
if __name__=="__main__": unittest.main()
