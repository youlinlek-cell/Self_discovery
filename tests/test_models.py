import numpy as np
from Self_discovery.engine.models import SpiritVector, User, PlanetState


def test_spirit_vector_to_array_and_back():
    sv = SpiritVector(
        values=np.ones(32),
        skills=np.full(32, 0.5),
        interests=np.zeros(32),
        personality=np.linspace(-1, 1, 32),
    )
    arr = sv.to_array()
    assert arr.shape == (128,)
    assert arr.dtype == np.float64

    restored = SpiritVector.from_array(arr)
    np.testing.assert_array_equal(restored.values, sv.values)
    np.testing.assert_array_equal(restored.skills, sv.skills)
    np.testing.assert_array_equal(restored.interests, sv.interests)
    np.testing.assert_array_equal(restored.personality, sv.personality)


def test_user_defaults():
    user = User(id="u1", name="测试用户")
    assert user.spirit_vector is None
    assert user.planet_state == PlanetState.DARK_STAR
    assert user.planet_activated is False


def test_user_with_vector():
    sv = SpiritVector(
        values=np.ones(32),
        skills=np.zeros(32),
        interests=np.full(32, -0.3),
        personality=np.zeros(32),
    )
    user = User(id="u1", name="测试用户", spirit_vector=sv, planet_state=PlanetState.ACTIVE)
    assert user.spirit_vector is not None
    assert user.planet_state == PlanetState.ACTIVE
    assert user.planet_activated is True
