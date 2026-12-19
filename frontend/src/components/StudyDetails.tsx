import type { Study } from "../types";

type Props = { study: Study; onClose: () => void };

export default function StudyDetails({ study, onClose }: Props) {
  return (
    <div className="modal-backdrop" role="presentation" onClick={onClose}>
      <section className="details-panel" role="dialog" aria-modal="true" aria-labelledby="details-title" onClick={(event) => event.stopPropagation()}>
        <div className="details-header">
          <div><span className="eyebrow">{study.nct_id}</span><h2 id="details-title">{study.brief_title ?? study.title}</h2></div>
          <button className="icon-button" type="button" aria-label="Close details" onClick={onClose}>×</button>
        </div>
        <div className="details-section"><h3>Study overview</h3><p>{study.brief_summary || "No summary supplied."}</p>{study.detailed_description && <p>{study.detailed_description}</p>}</div>
        <div className="details-section"><h3>Conditions and interventions</h3><p><strong>Conditions:</strong> {study.conditions.join(", ") || "Not listed"}</p><p><strong>Interventions:</strong> {study.interventions.join(", ") || "Not listed"}</p></div>
        <div className="details-section"><h3>Eligibility criteria (original registry text)</h3><p className="muted">This text is displayed as published by the registry. TrialScope does not determine whether a person is eligible.</p><pre>{study.eligibility_criteria || "No eligibility text supplied."}</pre><p><strong>Age:</strong> {[study.minimum_age, study.maximum_age].filter(Boolean).join(" to ") || "Not specified"} · <strong>Sex:</strong> {study.sex ?? "Not specified"}</p></div>
        <div className="details-section"><h3>Locations</h3>{study.locations.length ? <ul>{study.locations.map((location, index) => <li key={`${location.facility ?? "site"}-${index}`}>{[location.facility, location.city, location.state, location.country].filter(Boolean).join(", ")}</li>)}</ul> : <p>No locations listed.</p>}</div>
        <a className="primary-link" href={study.source_url} target="_blank" rel="noreferrer">Verify on ClinicalTrials.gov ↗</a>
      </section>
    </div>
  );
}
