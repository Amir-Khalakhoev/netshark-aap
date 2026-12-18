import pytest

from netshark.achievements import ACHIEVEMENTS, unlock_for_artifact
from netshark.progression import (
    MISSIONS,
    complete_current_mission,
    current_mission,
)
from netshark.world import GameState


@pytest.mark.parametrize("stage", range(len(MISSIONS)))
def test_mission_advances_to_next_stage(stage):
    state = GameState(level=stage + 1, mission_stage=stage)
    mission = MISSIONS[stage]

    assert current_mission(state) == mission
    assert complete_current_mission(state) == mission
    assert state.mission_stage == stage + 1
    assert state.level == stage + 2
    assert state.notifications == [
        (f"Задание выполнено: {mission.title}", mission.reward),
    ]


def test_completion_after_final_mission_changes_nothing():
    state = GameState(mission_stage=len(MISSIONS))
    expected = GameState(mission_stage=len(MISSIONS))

    assert current_mission(state) is None
    assert complete_current_mission(state) is None
    assert state == expected


def test_mission_completion_preserves_higher_level():
    state = GameState(level=10)

    complete_current_mission(state)

    assert state.level == 10


def test_achievement_is_awarded_only_once():
    entry = max(ACHIEVEMENTS, key=lambda achievement: achievement.level)
    state = GameState()
    args = (state, entry.target, entry.field, entry.artifact)

    assert unlock_for_artifact(*args) == entry
    assert state.achievements == {entry.id}
    assert state.level == entry.level
    assert unlock_for_artifact(*args) is None
    assert len(state.notifications) == 1


@pytest.mark.parametrize("invalid_index", [0, 1, 2])
def test_achievement_requires_all_fields_to_match(invalid_index):
    entry = ACHIEVEMENTS[0]
    state = GameState()
    args = [entry.target, entry.field, entry.artifact]
    args[invalid_index] = ""

    assert unlock_for_artifact(state, *args) is None
    assert state == GameState()
