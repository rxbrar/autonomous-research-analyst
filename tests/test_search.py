import unittest, sys, types, json
from unittest.mock import patch
from agent.tools import web_search, ToolError
class SearchTests(unittest.TestCase):
    def test_primary_limit(self):
        fake=types.SimpleNamespace(DDGS=lambda **kw: types.SimpleNamespace(text=lambda *a,**k:[{'title':'Example','href':'https://example.org','body':'Evidence'}]*4))
        with patch.dict(sys.modules,{'ddgs':fake}):
            self.assertEqual(len(web_search('test',2)['results']),2)
    def test_fallback(self):
        fake=types.SimpleNamespace(DDGS=lambda **kw: types.SimpleNamespace(text=lambda *a,**k:[]))
        with patch.dict(sys.modules,{'ddgs':fake}), patch('agent.tools._http_get',return_value=json.dumps({'query':{'search':[{'title':'Python','snippet':'Example'}]}})):
            self.assertEqual(web_search('Python')['provider'],'wikipedia_fallback')
    def test_no_results(self):
        fake=types.SimpleNamespace(DDGS=lambda **kw: types.SimpleNamespace(text=lambda *a,**k:[]))
        with patch.dict(sys.modules,{'ddgs':fake}), patch('agent.tools._http_get',return_value='{}'):
            with self.assertRaises(ToolError): web_search('test')
