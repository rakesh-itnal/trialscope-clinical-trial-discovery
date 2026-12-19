from trialscope.domain.study import StudySearchResponse


def test_search_response_includes_safety_boundary():
    response = StudySearchResponse(query="asthma", returned_count=0, studies=[])
    assert "does not determine" in response.disclaimer
    assert "qualified healthcare professional" in response.disclaimer
