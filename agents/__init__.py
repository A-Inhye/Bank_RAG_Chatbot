from .base import BaseAgent
from .student import StudentAgent
from .young_professional import YoungProfessionalAgent
from .professional import ProfessionalAgent
from .military import MilitaryAgent
from .retiree import RetireeAgent

__all__ = [
    "BaseAgent",
    "StudentAgent",
    "YoungProfessionalAgent",
    "ProfessionalAgent",
    "MilitaryAgent",
    "RetireeAgent",
]


def get_agent(생애주기: str) -> BaseAgent:
    agents = {
        "대학생": StudentAgent,
        "사회초년생": YoungProfessionalAgent,
        "직장인": ProfessionalAgent,
        "군인": MilitaryAgent,
        "은퇴자": RetireeAgent,
    }
    agent_class = agents.get(생애주기, YoungProfessionalAgent)
    return agent_class()
