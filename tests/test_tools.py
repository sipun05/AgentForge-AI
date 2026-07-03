from tools.brave_search_tool import BraveSearchTool
import json

def test_brave_search_fallback():
    tool = BraveSearchTool()
    res = tool._run(query="SaaS HR tools")
    parsed = json.loads(res)
    
    assert isinstance(parsed, list)
    assert len(parsed) > 0
    for item in parsed:
        assert isinstance(item, dict)
        assert "title" in item
        assert "url" in item
        assert "description" in item

