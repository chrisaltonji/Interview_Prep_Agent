from src.tools import score_fit
from src.models import ScoreFit, CategoryAssessment


def test_score_fit_basic():
    """Test that score_fit calculates a weighted average correctly."""
    result = score_fit(
        category_assessments=[
            {"category": "technical_match", "score": 8.0, "weighting": 0.5},
            {"category": "leadership", "score": 6.0, "weighting": 0.3},
            {"category": "ai_depth", "score": 4.0, "weighting": 0.2},
        ],
        strengths=["Strong technical background", "Leadership experience"],
        weaknesses=["Limited AI depth"],
        company_information="Fast-growing AI company",
        talking_points=["Led team of 20 engineers"],
        questions=["What does onboarding look like?"],
    )

    assert isinstance(result, ScoreFit)
    # Weighted average: (8*0.5 + 6*0.3 + 4*0.2) / (0.5+0.3+0.2) = 6.6
    # Scaled to 100: 66.0
    assert result.overall_score == 66.0
    assert len(result.category_assessments) == 3
    assert result.strengths == ["Strong technical background", "Leadership experience"]
    assert result.weaknesses == ["Limited AI depth"]
    assert result.talking_points == ["Led team of 20 engineers"]
    assert result.questions == ["What does onboarding look like?"]


def test_score_fit_default_weighting():
    """Test that missing weightings default to 1.0."""
    result = score_fit(
        category_assessments=[
            {"category": "technical_match", "score": 8.0},
            {"category": "leadership", "score": 6.0},
        ],
        strengths=["Good fit"],
        weaknesses=["Some gaps"],
        company_information="Test company",
        talking_points=["Point 1"],
        questions=["Question 1"],
    )

    # Both default to 1.0 weighting: (8*1.0 + 6*1.0) / (1.0+1.0) = 7.0
    # Scaled to 100: 70.0
    assert result.overall_score == 70.0


# TODO (Chris): Add a test case for an edge case.
# What happens if all scores are 10 with equal weighting?
# What should the overall_score be?
