import pytest
from events.models import Event, PossibleDate, Point

@pytest.fixture
def event_factory(db):
    def create_event(name="Test Event"):
        return Event.objects.create(name=name)
    return create_event

@pytest.fixture
def possible_date_factory(db):
    def create_date(event, date_val):
        return PossibleDate.objects.create(event=event, date=date_val)
    return create_date