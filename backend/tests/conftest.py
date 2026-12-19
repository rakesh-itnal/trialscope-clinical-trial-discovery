import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from trialscope.core.config import Settings


@pytest.fixture
def settings() -> Settings:
    return Settings(
        _env_file=None,
        clinicaltrials_page_size=10,
        clinicaltrials_max_page_size=20,
        max_search_results=20,
        enable_semantic_ranking=False,
    )
