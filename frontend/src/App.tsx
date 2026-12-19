import { useState, type FormEvent } from "react";
import { API_DOCS_URL, searchStudies } from "./api/client";
import StudyCard from "./components/StudyCard";
import StudyDetails from "./components/StudyDetails";
import type { Study, StudySearchResponse } from "./types";

const statusOptions = [
  { value: "", label: "Any recruitment status" },
  { value: "RECRUITING", label: "Recruiting" },
  { value: "NOT_YET_RECRUITING", label: "Not yet recruiting" },
  { value: "ACTIVE_NOT_RECRUITING", label: "Active, not recruiting" },
  { value: "ENROLLING_BY_INVITATION", label: "Enrolling by invitation" },
];

export default function App() {
  const [query, setQuery] = useState("");
  const [location, setLocation] = useState("");
  const [status, setStatus] = useState("");
  const [pages, setPages] = useState<StudySearchResponse[]>([]);
  const [pageIndex, setPageIndex] = useState(0);
  const [activeSearch, setActiveSearch] = useState<{ query: string; location: string; status: string } | null>(null);
  const [selected, setSelected] = useState<Study | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (query.trim().length < 2) return;
    setLoading(true);
    setError(null);
    setPages([]);
    setPageIndex(0);
    const search = { query: query.trim(), location: location.trim(), status };
    setActiveSearch(search);
    try {
      const response = await searchStudies(search.query, { location: search.location, status: search.status });
      setPages([response]);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "An unexpected error occurred.");
    } finally {
      setLoading(false);
    }
  }

  async function handleNextPage() {
    const currentPage = pages[pageIndex];
    if (!activeSearch || !currentPage?.next_page_token || loading) return;
    setLoading(true);
    setError(null);
    try {
      const nextPage = await searchStudies(activeSearch.query, {
        location: activeSearch.location,
        status: activeSearch.status,
        pageToken: currentPage.next_page_token,
      });
      setPages((existing) => [...existing.slice(0, pageIndex + 1), nextPage]);
      setPageIndex((index) => index + 1);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "An unexpected error occurred.");
    } finally {
      setLoading(false);
    }
  }

  const result = pages[pageIndex] ?? null;

  return (
    <main className="app-shell">
      <header className="site-header">
        <a className="brand" href="/" aria-label="TrialScope home"><span className="brand-mark">T</span><span>TrialScope</span></a>
        <nav><a href="#how-it-works">How it works</a><a href="#safety">Safety</a><a href={API_DOCS_URL} target="_blank" rel="noreferrer">API docs ↗</a></nav>
      </header>

      <section className="hero">
        <div className="hero-copy">
          <span className="eyebrow">PUBLIC CLINICAL RESEARCH DATA</span>
          <h1>Find clinical studies.<br /><em>Follow the evidence.</em></h1>
          <p>Explore registered studies using public registry data. Inspect study design, recruitment status, locations, and the original eligibility criteria.</p>
          <div className="hero-pills"><span>Registry-linked</span><span>Explainable search</span><span>Research discovery</span></div>
        </div>
        <div className="hero-visual" aria-hidden="true"><div className="orb orb-one" /><div className="orb orb-two" /><div className="signal-card"><span>Evidence first</span><strong>Every study links<br />to its source.</strong><div className="signal-line" /></div></div>
      </section>

      <section className="search-section" aria-labelledby="search-heading">
        <div className="section-heading"><div><span className="eyebrow">STUDY EXPLORER</span><h2 id="search-heading">What are you researching?</h2></div><p>Search public clinical trial registrations.</p></div>
        <form className="search-form" onSubmit={handleSearch}>
          <label className="query-field"><span>Condition, intervention, or research topic</span><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="e.g. asthma, immunotherapy, type 2 diabetes" minLength={2} maxLength={300} required /></label>
          <label><span>Location (optional)</span><input value={location} onChange={(event) => setLocation(event.target.value)} placeholder="City, region, or country" maxLength={120} /></label>
          <label><span>Recruitment status</span><select value={status} onChange={(event) => setStatus(event.target.value)}>{statusOptions.map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}</select></label>
          <button className="search-button" type="submit" disabled={loading}>{loading ? "Searching…" : "Search studies"}<span aria-hidden="true">→</span></button>
        </form>
        <p className="search-helper">Try a condition such as “lung cancer” or an intervention such as “immunotherapy”.</p>
      </section>

      <section className="results-section" aria-live="polite">
        {loading && <div className="empty-state"><div className="loader" /><h3>Searching the public registry</h3><p>Retrieving records and ranking the returned studies.</p></div>}
        {error && <div className="error-state"><strong>Search unavailable</strong><p>{error}</p><span>Check your connection and try again. The upstream registry may be temporarily unavailable.</span></div>}
        {result && <>
          <div className="results-heading"><div><span className="eyebrow">SEARCH RESULTS</span><h2>{result.total_count?.toLocaleString() ?? result.returned_count} studies found</h2><p>Showing {result.returned_count} records for “{result.query}”.</p></div><span className="source-chip">ClinicalTrials.gov API v2{result.source_data_timestamp ? ` · Data updated ${new Date(result.source_data_timestamp).toLocaleString()}` : ""}</span></div>
          {result.studies.length ? <div className="study-grid">{result.studies.map((study) => <StudyCard key={study.nct_id} study={study} onOpen={setSelected} />)}</div> : <div className="empty-state"><h3>No matching records in this result page</h3><p>Try a broader search term or remove a filter.</p></div>}
          <div className="pagination-controls">
            <button type="button" onClick={() => setPageIndex((index) => Math.max(0, index - 1))} disabled={pageIndex === 0 || loading}>Previous</button>
            <span>Page {pageIndex + 1} · {result.returned_count} studies on this page</span>
            <button type="button" onClick={handleNextPage} disabled={!result.next_page_token || loading}>Next page</button>
          </div>
          <p className="results-disclaimer">{result.disclaimer}</p>
        </>}
      </section>

      <section className="how-section" id="how-it-works"><span className="eyebrow">BUILT FOR TRACEABILITY</span><h2>Search is the beginning.<br /><em>Source verification is the standard.</em></h2><div className="process-grid"><article><span>01</span><h3>Search public records</h3><p>Query the registry by topic, location, and recruiting status.</p></article><article><span>02</span><h3>Inspect the study</h3><p>Review study design, sponsor, interventions, and original criteria.</p></article><article><span>03</span><h3>Verify at source</h3><p>Open the official record and contact the listed study team for confirmation.</p></article></div></section>

      <section className="safety-banner" id="safety"><div className="safety-icon">i</div><div><strong>Research discovery, not medical advice</strong><p>TrialScope does not diagnose conditions, recommend treatment, or confirm personal eligibility. Study information can change. Review the official record and consult a qualified healthcare professional or study team.</p></div></section>

      <footer className="site-footer"><span>TrialScope · Evidence-linked clinical research discovery</span><span>Public data · Human review required</span></footer>
      {selected && <StudyDetails study={selected} onClose={() => setSelected(null)} />}
    </main>
  );
}
