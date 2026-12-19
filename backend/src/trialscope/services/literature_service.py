from trialscope.domain.study import PubMedArticle
from trialscope.external.pubmed_client import PubMedClient


class LiteratureSearchService:
    def __init__(self, client: PubMedClient) -> None:
        self._client = client

    async def search(self, query: str, limit: int = 10) -> list[PubMedArticle]:
        return await self._client.search(query, limit)
