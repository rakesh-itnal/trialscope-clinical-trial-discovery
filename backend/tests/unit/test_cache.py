from trialscope.core.cache import TTLCache


def test_cache_round_trip_and_clear():
    cache: TTLCache[str] = TTLCache(ttl_seconds=30, max_entries=2)
    cache.set("query", "result")
    assert cache.get("query") == "result"
    cache.clear()
    assert cache.get("query") is None


def test_zero_ttl_disables_cache():
    cache: TTLCache[str] = TTLCache(ttl_seconds=0)
    cache.set("query", "result")
    assert cache.get("query") is None
