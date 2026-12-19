from typing import Any
from trialscope.domain.study import RecruitmentStatus, Study, StudyLocation


def _get(mapping: dict[str, Any], *keys: str, default: Any = None) -> Any:
    current: Any = mapping
    for key in keys:
        if not isinstance(current, dict):
            return default
        current = current.get(key)
    return current if current is not None else default


def normalize_study(payload: dict[str, Any]) -> Study | None:
    protocol = payload.get("protocolSection", {})
    if not isinstance(protocol, dict):
        return None
    identification = protocol.get("identificationModule", {})
    status_module = protocol.get("statusModule", {})
    design = protocol.get("designModule", {})
    conditions_module = protocol.get("conditionsModule", {})
    arms_module = protocol.get("armsInterventionsModule", {})
    eligibility = protocol.get("eligibilityModule", {})
    description = protocol.get("descriptionModule", {})
    sponsor_module = protocol.get("sponsorCollaboratorsModule", {})
    locations_module = protocol.get("contactsLocationsModule", {})

    nct_id = identification.get("nctId")
    brief_title = identification.get("briefTitle")
    if not nct_id or not brief_title:
        return None

    raw_status = str(status_module.get("overallStatus", "UNKNOWN")).upper()
    try:
        status = RecruitmentStatus(raw_status)
    except ValueError:
        status = RecruitmentStatus.UNKNOWN

    locations = []
    for location in locations_module.get("locations", []) or []:
        if not isinstance(location, dict):
            continue
        locations.append(StudyLocation(
            facility=location.get("facility"),
            city=location.get("city"),
            state=location.get("state"),
            country=location.get("country"),
            status=location.get("status"),
        ))

    intervention_names = [
        str(item.get("name")) for item in (arms_module.get("interventions", []) or [])
        if isinstance(item, dict) and item.get("name")
    ]
    phases = [str(item) for item in (design.get("phases", []) or [])]
    enrollment_info = design.get("enrollmentInfo", {}) or {}
    enrollment = enrollment_info.get("count") if isinstance(enrollment_info, dict) else None

    return Study(
        nct_id=nct_id,
        title=identification.get("officialTitle") or brief_title,
        brief_title=brief_title,
        status=status,
        study_type=design.get("studyType"),
        phases=phases,
        conditions=[str(item) for item in (conditions_module.get("conditions", []) or [])],
        interventions=intervention_names,
        sponsor=_get(sponsor_module, "leadSponsor", "name"),
        brief_summary=description.get("briefSummary"),
        detailed_description=description.get("detailedDescription"),
        eligibility_criteria=eligibility.get("eligibilityCriteria"),
        minimum_age=eligibility.get("minimumAge"),
        maximum_age=eligibility.get("maximumAge"),
        sex=eligibility.get("sex"),
        enrollment=enrollment if isinstance(enrollment, int) else None,
        start_date=_get(status_module, "studyStartDateStruct", "date"),
        completion_date=_get(status_module, "completionDateStruct", "date"),
        last_update_posted=(
            _get(status_module, "studyLastUpdatePostDateStruct", "date")
            or _get(status_module, "lastUpdatePostDateStruct", "date")
        ),
        locations=locations,
        source_url=f"https://clinicaltrials.gov/study/{nct_id}",
    )
