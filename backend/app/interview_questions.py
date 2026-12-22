from app.skill_extraction import TECHNICAL_SKILLS


QUESTION_TEMPLATES: dict[str, tuple[tuple[str, str], ...]] = {
    "Python": (("Explain Python memory management and garbage collection.", "Beginner"), ("How would you diagnose a performance bottleneck in a Python application?", "Intermediate"), ("Design a concurrent Python service and explain its synchronization choices.", "Advanced")),
    "Java": (("Explain Java object-oriented principles and common JVM memory areas.", "Beginner"), ("How do you diagnose and prevent memory leaks in Java applications?", "Intermediate"), ("Design a scalable Java service and explain concurrency and reliability choices.", "Advanced")),
    "JavaScript": (("Explain JavaScript scope, closures, and the event loop.", "Beginner"), ("How would you debug an asynchronous JavaScript application?", "Intermediate"), ("Design a resilient JavaScript architecture with clear state-management decisions.", "Advanced")),
    "C++": (("Explain C++ ownership, references, and pointers.", "Beginner"), ("How would you diagnose undefined behavior or a memory issue in C++?", "Intermediate"), ("Design a high-performance C++ component and discuss concurrency and safety.", "Advanced")),
    "C#": (("Explain C# type system, garbage collection, and key OOP concepts.", "Beginner"), ("How would you troubleshoot performance or async issues in C#?", "Intermediate"), ("Design a scalable C# service and justify its concurrency and reliability model.", "Advanced")),
    "SQL": (("Explain SQL joins, indexes, and transactions.", "Beginner"), ("How would you optimize a slow SQL query?", "Intermediate"), ("Design a normalized SQL schema for a high-volume domain and discuss consistency tradeoffs.", "Advanced")),
    "FastAPI": (("Explain FastAPI routing, dependency injection, and request validation.", "Beginner"), ("How would you structure and test a FastAPI application?", "Intermediate"), ("Design a secure, observable FastAPI service that scales horizontally.", "Advanced")),
    "Django": (("Explain Django models, views, templates, and the ORM.", "Beginner"), ("How would you troubleshoot N+1 queries in Django?", "Intermediate"), ("Design a scalable Django application and discuss caching, tenancy, and deployment.", "Advanced")),
    "Flask": (("Explain Flask routes, request handling, and application context.", "Beginner"), ("How would you organize and test a growing Flask application?", "Intermediate"), ("Design a production Flask service with secure authentication and horizontal scaling.", "Advanced")),
    "React": (("Explain React components, props, state, and hooks.", "Beginner"), ("How would you diagnose unnecessary React re-renders?", "Intermediate"), ("Design a large React application with clear state, routing, and testing boundaries.", "Advanced")),
    "MongoDB": (("Explain MongoDB documents, collections, and basic CRUD operations.", "Beginner"), ("How would you design MongoDB indexes for an access pattern?", "Intermediate"), ("Design a MongoDB data model and discuss consistency, sharding, and failure handling.", "Advanced")),
    "MySQL": (("Explain MySQL tables, joins, indexes, and transactions.", "Beginner"), ("How would you investigate slow MySQL queries?", "Intermediate"), ("Design a highly available MySQL architecture and explain replication tradeoffs.", "Advanced")),
    "PostgreSQL": (("Explain PostgreSQL tables, indexes, constraints, and transactions.", "Beginner"), ("How would you diagnose and optimize PostgreSQL query plans?", "Intermediate"), ("Design a PostgreSQL system for high concurrency and discuss partitioning and replication.", "Advanced")),
    "Machine Learning": (("Explain supervised learning, training data, and model evaluation.", "Beginner"), ("How would you detect leakage or bias in a machine-learning workflow?", "Intermediate"), ("Design an end-to-end machine-learning system with monitoring and retraining.", "Advanced")),
    "Deep Learning": (("Explain neurons, backpropagation, and common deep-learning layers.", "Beginner"), ("How would you diagnose overfitting or unstable training?", "Intermediate"), ("Design a deep-learning training and serving pipeline for scale and reliability.", "Advanced")),
    "NLP": (("Explain tokenization, embeddings, and common NLP tasks.", "Beginner"), ("How would you evaluate an NLP system beyond aggregate accuracy?", "Intermediate"), ("Design an NLP pipeline with preprocessing, deployment, and monitoring.", "Advanced")),
    "TensorFlow": (("Explain TensorFlow tensors, graphs or eager execution, and model layers.", "Beginner"), ("How would you diagnose TensorFlow training instability?", "Intermediate"), ("Design a TensorFlow training and serving system with reproducibility and scale.", "Advanced")),
    "PyTorch": (("Explain tensors, autograd, modules, and training loops in PyTorch.", "Beginner"), ("How would you debug incorrect gradients or overfitting in PyTorch?", "Intermediate"), ("Design a PyTorch training and inference system for distributed workloads.", "Advanced")),
    "Git": (("Explain commits, branches, merging, and rebasing.", "Beginner"), ("How would you recover from and prevent a problematic Git merge?", "Intermediate"), ("Design a Git branching and release strategy for a large team.", "Advanced")),
    "GitHub": (("Explain pull requests, reviews, issues, and repository permissions.", "Beginner"), ("How would you improve code-review and CI practices in GitHub?", "Intermediate"), ("Design a secure GitHub delivery workflow with approvals and protected environments.", "Advanced")),
    "Docker": (("Explain Docker images, containers, volumes, and networks.", "Beginner"), ("How would you troubleshoot a Docker container that fails in deployment?", "Intermediate"), ("Design a secure Docker-based deployment strategy for multiple services.", "Advanced")),
    "Linux": (("Explain Linux processes, permissions, and common shell utilities.", "Beginner"), ("How would you troubleshoot a Linux service with high resource usage?", "Intermediate"), ("Design a hardened Linux deployment and explain monitoring and recovery.", "Advanced")),
}


def _compact(value: str) -> str:
    return "".join(character for character in value.casefold() if character.isalnum() or character in "+#")


def canonicalize_skills(skills: object) -> list[str]:
    if not isinstance(skills, list):
        return []
    requested = {
        _compact(skill)
        for skill in skills
        if isinstance(skill, str)
    }
    return [
        canonical
        for canonical, aliases in TECHNICAL_SKILLS
        if any(_compact(alias) in requested for alias in (canonical, *aliases))
    ]


def generate_interview_questions(
    resume_skills: object,
    job_description_skills: list[str],
    number_of_questions: int,
) -> tuple[list[dict[str, object]], list[str]]:
    required = canonicalize_skills(job_description_skills)
    resume = canonicalize_skills(resume_skills)
    additional = [skill for skill in resume if skill not in required]

    questions: list[dict[str, object]] = []
    used: set[str] = set()
    skill_counts: dict[str, int] = {}

    def add_question(skill: str) -> bool:
        template_index = skill_counts.get(skill, 0)
        templates = QUESTION_TEMPLATES.get(skill, ())
        if template_index < len(templates):
            text, difficulty = templates[template_index]
        else:
            sequence = template_index - len(templates) + 1
            text = (
                f"Describe a practical {skill} scenario (scenario {sequence}) "
                "and explain your implementation, tradeoffs, and validation approach."
            )
            difficulty = ("Beginner", "Intermediate", "Advanced")[template_index % 3]
        if text in used:
            return False
        questions.append({
            "skill": skill,
            "question": text,
            "difficulty": difficulty,
        })
        used.add(text)
        skill_counts[skill] = template_index + 1
        return True

    # Required skills receive their first question before resume-only skills.
    for skill in required:
        if len(questions) >= number_of_questions:
            break
        add_question(skill)

    # Once required skills have initial coverage, give resume-only skills
    # initial coverage before repeating any skill.
    if len(questions) < number_of_questions:
        for skill in additional:
            if len(questions) >= number_of_questions:
                break
            add_question(skill)

    # Continue in deterministic skill order until the requested count is reached.
    selected_skills = [*required, *additional]
    skill_index = 0
    while len(questions) < number_of_questions and selected_skills:
        skill = selected_skills[skill_index % len(selected_skills)]
        if add_question(skill):
            skill_index += 1
        else:
            skill_index += 1
            if skill_index > len(selected_skills) * 100:
                break

    for index, item in enumerate(questions, start=1):
        item["question_id"] = f"q{index}"

    # Return question_id in the documented field order.
    ordered = [
        {
            "question_id": item["question_id"],
            "skill": item["skill"],
            "question": item["question"],
            "difficulty": item["difficulty"],
        }
        for item in questions
    ]
    skills_covered = list(dict.fromkeys(item["skill"] for item in ordered))
    return ordered, skills_covered
