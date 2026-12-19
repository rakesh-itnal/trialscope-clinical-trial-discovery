# Safety, privacy, and intended use

## Intended use

TrialScope is an informational search and research-navigation tool for public clinical-study registrations and literature metadata. It helps users discover records and inspect what those records say.

## Not intended for

- Diagnosing a disease or assessing symptoms.
- Recommending a treatment, medication, procedure, or clinical action.
- Determining whether a particular person is eligible, safe, or suitable for a study.
- Replacing a clinician, researcher, ethics committee, or trial-site coordinator.

## Required product safeguards

1. Always show the official registry record link and the source freshness timestamp when available.
2. Display the registry's original eligibility criteria instead of paraphrasing away the legal/clinical wording.
3. Label any future criteria extraction as an unverified navigation aid; do not output a definitive eligibility decision.
4. Avoid patient profiles and persistent storage of health-related user input in the initial version.
5. Never send identifiable health information to an LLM or third-party service.
6. Do not generate treatment recommendations or urgency assessments.
7. Make errors and missing source fields visible; absence of information is not evidence of ineligibility.
8. Direct users to the listed study contact and a qualified healthcare professional for confirmation.

## Incident response

If a future feature appears to make a diagnosis or eligibility decision, disable that feature, preserve only non-sensitive diagnostic logs, and review the safety boundary before re-enabling it.
