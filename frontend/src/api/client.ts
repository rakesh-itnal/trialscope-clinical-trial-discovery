import type { Study, StudySearchResponse } from "../types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";
export const API_DOCS_URL = new URL("/docs", new URL(API_BASE_URL, window.location.origin)).toString();

async function request<T>(path: string, signal?: AbortSignal): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "GET",
    headers: { Accept: "application/json" },
    signal,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail ?? `Request failed (${response.status})`);
  }
  return (await response.json()) as T;
}

export function searchStudies(
  query: string,
  filters: { location?: string; status?: string; pageToken?: string },
  signal?: AbortSignal,
): Promise<StudySearchResponse> {
  const params = new URLSearchParams({ q: query });
  if (filters.location) params.set("location", filters.location);
  if (filters.status) params.set("status", filters.status);
  if (filters.pageToken) params.set("page_token", filters.pageToken);
  return request<StudySearchResponse>(`/studies/search?${params.toString()}`, signal);
}

export function getStudy(nctId: string, signal?: AbortSignal): Promise<Study> {
  return request<Study>(`/studies/${encodeURIComponent(nctId)}`, signal);
}
