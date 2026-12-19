import type { Study } from "../types";

type Props = { study: Study; onOpen: (study: Study) => void };

function formatLocation(study: Study): string {
  const first = study.locations[0];
  if (!first) return "No site location listed";
  return [first.city, first.state, first.country].filter(Boolean).join(", ") || "Location details unavailable";
}

export default function StudyCard({ study, onOpen }: Props) {
  return (
    <article className="study-card">
      <div className="card-topline">
        <span className={`status status-${study.status.toLowerCase().replaceAll("_", "-")}`}>
          {study.status.replaceAll("_", " ")}
        </span>
        <span className="nct-id">{study.nct_id}</span>
      </div>
      <h3>{study.brief_title ?? study.title}</h3>
      <p className="summary">{study.brief_summary || "No brief summary is available in the registry record."}</p>
      <div className="metadata-grid">
        <div><span>Phase</span><strong>{study.phases.join(", ") || "Not specified"}</strong></div>
        <div><span>Study type</span><strong>{study.study_type ?? "Not specified"}</strong></div>
        <div><span>Location</span><strong>{formatLocation(study)}</strong></div>
        <div><span>Sponsor</span><strong>{study.sponsor ?? "Not listed"}</strong></div>
      </div>
      <div className="card-actions">
        <a href={study.source_url} target="_blank" rel="noreferrer">Official registry <span aria-hidden="true">↗</span></a>
        <button type="button" onClick={() => onOpen(study)}>View study details</button>
      </div>
    </article>
  );
}
