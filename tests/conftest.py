import pytest
from app import app


@pytest.fixture
def client():

    app.config.update({
        "TESTING": True,
        "DEBUG": False,
        "SESSION_COOKIE_SECURE": False
    })

    with app.test_client() as test_client:
        yield test_client