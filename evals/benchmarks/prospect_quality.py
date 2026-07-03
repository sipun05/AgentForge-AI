from typing import Dict, Any

def calculate_icp_fit_rating(
    employee_count: int,
    industry: str,
    geography: str,
    funding_stage: str,
    tech_stack: str
) -> Dict[str, Any]:
    """Computes a heuristic score (0-100) based on targeted ICP alignments."""
    score = 0
    breakdown = {}
    
    # 1. Headcount fit (25 pts)
    if 50 <= employee_count <= 500:
        score += 25
        breakdown["headcount"] = 25
    elif 10 <= employee_count < 50 or 500 < employee_count <= 1000:
        score += 15
        breakdown["headcount"] = 15
    else:
        score += 5
        breakdown["headcount"] = 5
        
    # 2. Sector fit (25 pts)
    ind = industry.lower()
    if any(k in ind for k in ["saas", "fintech", "cyber", "devops", "cloud"]):
        score += 25
        breakdown["industry"] = 25
    else:
        score += 10
        breakdown["industry"] = 10
        
    # 3. Geography fit (20 pts)
    geo = geography.upper()
    if any(k in geo for k in ["US", "USA", "UK", "ENGLAND", "CANADA"]):
        score += 20
        breakdown["geography"] = 20
    else:
        score += 10
        breakdown["geography"] = 10
        
    # 4. Investment fit (15 pts)
    stage = funding_stage.lower()
    if any(k in stage for k in ["seed", "series a", "series b"]):
        score += 15
        breakdown["funding"] = 15
    else:
        score += 5
        breakdown["funding"] = 5
        
    # 5. Stack fit (15 pts)
    stack = tech_stack.lower()
    if any(k in stack for k in ["react", "node", "python", "aws", "postgresql"]):
        score += 15
        breakdown["stack"] = 15
    else:
        score += 5
        breakdown["stack"] = 5
        
    return {
        "score": score,
        "breakdown": breakdown
    }
