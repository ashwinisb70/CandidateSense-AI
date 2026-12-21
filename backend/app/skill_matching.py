from app.skill_extraction import TECHNICAL_SKILLS


def _compact(value: str) -> str:
    return "".join(
        character
        for character in value.casefold()
        if character.isalnum() or character in "+#"
    )


def _canonical_skill(skill: object) -> str | None:
    if not isinstance(skill, str):
        return None
    for canonical_name, aliases in TECHNICAL_SKILLS:
        if any(
            _compact(skill) == _compact(alias)
            for alias in (canonical_name, *aliases)
        ):
            return canonical_name
    return None


def _ordered_canonical_skills(skills: list[str]) -> list[str]:
    canonical_names = {
        canonical
        for skill in skills
        if (canonical := _canonical_skill(skill)) is not None
    }
    return [
        canonical_name
        for canonical_name, _ in TECHNICAL_SKILLS
        if canonical_name in canonical_names
    ]


def match_skills(
    resume_skills: list[str],
    job_description_skills: list[str],
) -> dict[str, object]:
    resume = set(_ordered_canonical_skills(resume_skills))
    required = set(_ordered_canonical_skills(job_description_skills))

    matched = [
        canonical_name
        for canonical_name, _ in TECHNICAL_SKILLS
        if canonical_name in resume and canonical_name in required
    ]
    missing = [
        canonical_name
        for canonical_name, _ in TECHNICAL_SKILLS
        if canonical_name in required and canonical_name not in resume
    ]
    additional = [
        canonical_name
        for canonical_name, _ in TECHNICAL_SKILLS
        if canonical_name in resume and canonical_name not in required
    ]

    total_required = len(required)
    matched_count = len(matched)
    match_percentage = (
        round((matched_count / total_required) * 100, 1)
        if total_required
        else 0.0
    )

    return {
        "resume_skills": _ordered_canonical_skills(resume_skills),
        "matched_skills": matched,
        "missing_skills": missing,
        "additional_skills": additional,
        "match_percentage": match_percentage,
        "total_required_skills": total_required,
        "matched_skills_count": matched_count,
        "missing_skills_count": len(missing),
    }
