"""Tests unitarios de las habilidades complejas (`app/agent/skills/`)."""

import asyncio

import pytest

from app.agent.skills.base_skill import BaseSkill

pytestmark = pytest.mark.unit


class GreetSkill(BaseSkill):
    """Habilidad de ejemplo para verificar el contrato `BaseSkill`."""

    name = "greet"
    description = "Devuelve un saludo personalizado."

    async def execute(self, name: str) -> str:
        return f"Hola, {name}!"


def test_skill_execution() -> None:
    """`execute` debe devolver el resultado esperado de la habilidad."""
    skill = GreetSkill()
    assert asyncio.run(skill.execute("Ana")) == "Hola, Ana!"


def test_skill_metadata() -> None:
    """La habilidad debe exponer nombre y descripción y cumplir el contrato base."""
    skill = GreetSkill()
    assert isinstance(skill, BaseSkill)
    assert skill.name == "greet"
    assert skill.description
