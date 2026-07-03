from evals.deepeval_runner import ProspectIQEvaluator

def test_evaluator_metrics():
    evaluator = ProspectIQEvaluator()
    scores = evaluator.evaluate_agent_output(
        agent_name="Summary Agent",
        actual_output="TalentFlow raised Series A.",
        expected_output="Funded SaaS.",
        retrieval_context=["Text about Sequoia funding TalentFlow."]
    )
    
    assert scores["faithfulness"] > 0.0
    assert scores["overall"] > 0.0
    assert "reasoning" in scores
