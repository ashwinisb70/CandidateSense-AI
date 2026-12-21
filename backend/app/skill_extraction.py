import re


TECHNICAL_SKILLS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Python", ("Python", "py")),
    ("Java", ("Java",)),
    ("JavaScript", ("JavaScript", "JS")),
    ("C++", ("C++",)),
    ("C#", ("C#", "C sharp", "C-sharp")),
    ("SQL", ("SQL",)),
    ("FastAPI", ("FastAPI", "Fast API")),
    ("Django", ("Django",)),
    ("Flask", ("Flask",)),
    ("React", ("React", "ReactJS", "React.js")),
    ("MongoDB", ("MongoDB", "Mongo")),
    ("MySQL", ("MySQL",)),
    ("PostgreSQL", ("PostgreSQL", "Postgres")),
    ("Machine Learning", ("Machine Learning", "Machine-Learning")),
    ("Deep Learning", ("Deep Learning", "Deep-Learning")),
    ("NLP", ("NLP", "Natural Language Processing")),
    ("TensorFlow", ("TensorFlow", "TF")),
    ("PyTorch", ("PyTorch",)),
    ("Git", ("Git",)),
    ("GitHub", ("GitHub",)),
    ("Docker", ("Docker",)),
    ("Linux", ("Linux",)),
)


def _pattern_for_alias(alias: str) -> re.Pattern[str]:
    escaped_alias = re.escape(alias)
    escaped_alias = escaped_alias.replace(r"\-", r"[ -]?")
    escaped_alias = escaped_alias.replace(r"\.", r"[.]?")
    return re.compile(
        rf"(?<![A-Za-z0-9]){escaped_alias}(?![A-Za-z0-9])",
        re.IGNORECASE,
    )


def extract_technical_skills(resume_text: str) -> list[str]:
    if not resume_text:
        return []

    extracted: list[str] = []
    for canonical_name, aliases in TECHNICAL_SKILLS:
        if any(_pattern_for_alias(alias).search(resume_text) for alias in aliases):
            extracted.append(canonical_name)
    return extracted
