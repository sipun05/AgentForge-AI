from typing import List, Dict, Any

def get_prospect_test_cases() -> List[Dict[str, Any]]:
    """Returns sample LLM test cases for evaluating lead quality."""
    return [
        {
            "input": "Find B2B SaaS companies with 50-500 employees that recently raised funding.",
            "actual_output": "TalentFlow AI has 120 employees and closed a $15M Series A funding round led by Sequoia.",
            "expected_output": "A business in the software industry within the 50-500 headcount range with a recent investment event.",
            "context": [
                "TalentFlow AI is a recruitment calendar sync tool founded in Boston.",
                "Sequoia led a $15M Series A for TalentFlow AI in June 2026.",
                "The current employee registry lists 120 staff members."
            ]
        },
        {
            "input": "Find cloud cost optimization tools in DevOps space.",
            "actual_output": "OpsHive Tech is a Kubernetes optimization startup with 80 employees that raised $18M Series A.",
            "expected_output": "A company offering cloud infrastructure or DevOps efficiency solutions.",
            "context": [
                "OpsHive uses eBPF agents to optimize Kubernetes cluster resources.",
                "They closed an $18M funding round to accelerate cloud billing analytics."
            ]
        }
    ]
