from typing import Dict, List

from sentence_transformers import SentenceTransformer, util

from app.config import settings
from app.models import JobOpportunity, UserProfile


_MODEL = None


def _get_model() -> SentenceTransformer:
    global _MODEL
    if _MODEL is None:
        cache_folder = settings.transformers_cache
        cache_folder.mkdir(parents=True, exist_ok=True)
        _MODEL = SentenceTransformer(
            settings.model_name,
            cache_folder=str(cache_folder),
        )
    return _MODEL


def encode_text(text: str) -> List[float]:
    model = _get_model()
    raw_embedding = model.encode(text or "", convert_to_numpy=True)
    normalized_embedding = util.normalize_embeddings(raw_embedding.reshape(1, -1))[0]
    return normalized_embedding.tolist()


def _normalize_text(value: str) -> str:
    return value.strip().lower()


def _normalize_skills(skills: List[str]) -> List[str]:
    return [
        _normalize_text(skill).replace("-", " ").replace(".", "")
        for skill in skills
        if skill and isinstance(skill, str)
    ]


def _get_matched_skills(user: UserProfile, job: JobOpportunity) -> List[str]:
    normalized_user_skills = set(_normalize_skills(user.skills))
    normalized_job_skills = {skill: skill for skill in _normalize_skills(job.required_skills)}
    return [normalized_job_skills[skill] for skill in normalized_user_skills if skill in normalized_job_skills]


def _compute_semantic_score(user: UserProfile, job: JobOpportunity) -> float:
    model = _get_model()
    emb1 = model.encode(user.bio or "", convert_to_tensor=True)
    emb2 = model.encode(job.description or "", convert_to_tensor=True)
    similarity = util.cos_sim(emb1, emb2).item()
    return max(0.0, min(1.0, similarity))


def _compute_skill_score(user: UserProfile, job: JobOpportunity) -> float:
    user_skills = set(_normalize_skills(user.skills))
    job_skills = set(_normalize_skills(job.required_skills))
    if not job_skills:
        return 0.0
    return len(user_skills.intersection(job_skills)) / max(len(job_skills), 1)


def _compute_location_score(user: UserProfile, job: JobOpportunity) -> float:
    return 1.0 if _normalize_text(user.location) == _normalize_text(job.location) else 0.0


def _build_reason(final_score_pct: float, matched_skills: List[str]) -> str:
    if final_score_pct >= 80:
        skills_text = ", ".join(matched_skills[:3]) if matched_skills else "vos comp�tences cl�s"
        return f"? Excellent match ! Votre profil correspond tr�s bien aux attentes ({skills_text})."
    if final_score_pct >= 50:
        skills_text = ", ".join(matched_skills[:2]) if matched_skills else "votre profil"
        return f"? Bon potentiel de match. Vos comp�tences comme {skills_text} sont pertinentes pour ce poste."
    return "?? Match faible. Le descriptif et les comp�tences demand�es s'�loignent de votre profil actuel."


def calculate_hybrid_match(user: UserProfile, job: JobOpportunity) -> Dict[str, object]:
    semantic_score = _compute_semantic_score(user, job)
    skill_score = _compute_skill_score(user, job)
    location_score = _compute_location_score(user, job)
    matched_skills = _get_matched_skills(user, job)

    final_score = (
        semantic_score * settings.semantic_weight
        + skill_score * settings.skill_weight
        + location_score * settings.location_weight
    )

    final_score_pct = round(max(0.0, min(1.0, final_score)) * 100, 1)

    return {
        "score": final_score_pct,
        "semantic": round(semantic_score * 100, 1),
        "skills": round(skill_score * 100, 1),
        "location": round(location_score * 100, 1),
        "matched_skills": matched_skills,
        "reason": _build_reason(final_score_pct, matched_skills),
    }
