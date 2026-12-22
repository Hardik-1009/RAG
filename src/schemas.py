from pydantic import BaseModel, Field
from typing import List


class Project(BaseModel):
    title: str
    description: str
    technologies: List[str] = Field(default_factory=list)

class Experience(BaseModel):
    company: str
    role: str
    type: str
    description: str
    technologies: List[str] = Field(default_factory=list)

class CVProfile(BaseModel):
    education: List[str] = Field(default_factory=list)
    experience: List[Experience] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)
    projects: List[Project] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)


class JobDescription(BaseModel):
    responsibilities: List[str] = Field(default_factory=list)
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    qualifications: List[str] = Field(default_factory=list)


class MatchResult(BaseModel):
    requirement: str
    match_strength: str
    relevant_project: str
    reasoning: str
    skill_gap: str


class RequirementAnalysis(BaseModel):
    requirement: str
    match_strength: str
    relevant_evidence: str
    reasoning: str
    evidence: str
    skill_gap: str


class SkillGap(BaseModel):
    skill: str
    reasoning: str


class RecommendedProject(BaseModel):
    project: str
    match_strength: str
    reasoning: str


class CareerAnalysis(BaseModel):
    overall_match: int
    overall_reasoning: str
    requirement_analysis: List[RequirementAnalysis]
    skill_gaps: List[SkillGap]
    recommended_projects: List[RecommendedProject]
    experience: List[Experience] = Field(
        default_factory=list
    )


class RequirementAnalysisLLM(BaseModel):
    requirement: str
    match_strength: str
    relevant_evidence: str
    reasoning: str
    skill_gap: str


class CareerAnalysisLLM(BaseModel):
    overall_match: int = Field(ge=0, le=100)
    overall_reasoning: str
    requirement_analysis: List[RequirementAnalysisLLM]
    skill_gaps: List[SkillGap]
    recommended_projects: List[RecommendedProject]