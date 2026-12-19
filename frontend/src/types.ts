export interface StudyLocation {
  facility?: string | null;
  city?: string | null;
  state?: string | null;
  country?: string | null;
  status?: string | null;
}

export interface Study {
  nct_id: string;
  title: string;
  brief_title?: string | null;
  status: string;
  study_type?: string | null;
  phases: string[];
  conditions: string[];
  interventions: string[];
  sponsor?: string | null;
  brief_summary?: string | null;
  detailed_description?: string | null;
  eligibility_criteria?: string | null;
  minimum_age?: string | null;
  maximum_age?: string | null;
  sex?: string | null;
  enrollment?: number | null;
  start_date?: string | null;
  completion_date?: string | null;
  last_update_posted?: string | null;
  locations: StudyLocation[];
  source_url: string;
  relevance_score: number;
  matched_terms: string[];
}

export interface StudySearchResponse {
  query: string;
  total_count?: number | null;
  returned_count: number;
  next_page_token?: string | null;
  source_data_timestamp?: string | null;
  studies: Study[];
  disclaimer: string;
}
