import pytest
from datetime import date

from events.models import Point
from events.serializers import (
    EventCreateSerializer,
    EventVoteSerializer,
    EventResultSerializer
)


# --- Test Event Creation (Testing logic inside .create()) ---
@pytest.mark.django_db
@pytest.mark.parametrize("input_data, expected_date_count", [
    ({"name": "Party", "dates": ["2026-01-01", "2026-01-02"]}, 2),
    ({"name": "Meeting", "dates": ["2026-05-20"]}, 1),
])
def test_event_create_serializer(input_data, expected_date_count):
    serializer = EventCreateSerializer(data=input_data)
    assert serializer.is_valid(), serializer.errors
    event = serializer.save()

    assert event.name == input_data["name"]
    assert event.dates.count() == expected_date_count


# --- Test Event Voting (Testing URL context and Point creation) ---
@pytest.mark.django_db
def test_event_vote_serializer_logic(event_factory, possible_date_factory):
    # Setup: Create event and possible dates
    event = event_factory(name="Vote Event")
    d1 = possible_date_factory(event, date(2026, 1, 1))

    data = {"people": "Alice", "votes": ["2026-01-01"]}

    # Mocking the context view kwargs as requested by your Serializer
    class MockView:
        kwargs = {'pk': event.id}

    serializer = EventVoteSerializer(data=data, context={'view': MockView()})
    assert serializer.is_valid(), serializer.errors
    point = serializer.save()

    assert point.people == "Alice"
    assert point.possible_date == d1


# --- Test Event Results (Testing the "Everyone Voted" logic) ---
@pytest.mark.django_db
@pytest.mark.parametrize("votes_to_create, expected_suitable_count", [
    # Scenario 1: 2 people vote for the same date -> Suitable
    ([("Alice", "2026-01-01"), ("Bob", "2026-01-01")], 1),
    # Scenario 2: Alice votes for Jan 1, Bob votes for Jan 2 -> 0 Suitable
    ([("Alice", "2026-01-01"), ("Bob", "2026-01-02")], 0),
    # Scenario 3: No votes at all -> 0 Suitable (unless logic permits)
    ([], 0),
])
def test_event_result_logic(event_factory, possible_date_factory, votes_to_create, expected_suitable_count):
    event = event_factory()
    date1 = possible_date_factory(event, date(2026, 1, 1))
    date2 = possible_date_factory(event, date(2026, 1, 2))

    # Create the votes
    for person, d_str in votes_to_create:
        target_date = date1 if d_str == "2026-01-01" else date2
        Point.objects.create(people=person, possible_date=target_date)

    serializer = EventResultSerializer(instance=event)
    results = serializer.data['suitableDates']
    print(votes_to_create)

    assert len(results) == expected_suitable_count