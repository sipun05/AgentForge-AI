from backend.main import app

def test_api_root():
    # Test endpoint registration directly, avoiding HTTP libraries dependencies
    routes = [r.path for r in app.routes]
    
    assert "/" in routes
    assert "/api/auth/register" in routes
    assert "/api/auth/login" in routes
    assert "/api/runs/" in routes
    assert "/api/prospects/approved" in routes
