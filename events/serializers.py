from django.db.models.aggregates import Count
from rest_framework import serializers

from events.models import Event, Point, PossibleDate


class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ('id', 'name',)


class EventListSerializer(serializers.Serializer):
    events = EventSerializer(many=True, read_only=True)

    class Meta:
        fields = ('events',)


class EventCreateSerializer(serializers.ModelSerializer):
    dates = serializers.ListField(child=serializers.DateField())

    class Meta:
        model = Event
        fields = ('name', 'dates')

    def create(self, validated_data):
        dates_data = validated_data.pop('dates')
        event = Event.objects.create(**validated_data)

        for date_obj in dates_data:
            PossibleDate.objects.create(event=event, date=date_obj)
        return event

    def to_representation(self, instance):
        return {
            'id': instance.id,
        }


class EventRepresentationView:
    def to_representation(self, instance):
        dates = instance.dates.all()
        date_list = [date.date for date in dates]
        vote_list = list()

        for date_obj in dates:
            if not date_obj.votes.exists():
                continue
            votes = date_obj.votes.all()
            vote_list.append({
                "date": date_obj.date,
                "people": [vote.people for vote in votes]
            })
        return {
            'id': instance.id,
            'name': instance.name,
            'dates': date_list,
            'votes': vote_list,
        }


class EventDetailSerializer(EventRepresentationView, serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ('id', 'name', 'dates', 'votes')


class EventVoteSerializer(EventRepresentationView, serializers.ModelSerializer):
    votes = serializers.ListField(child=serializers.DateField())

    class Meta:
        model = Point
        fields = ('votes', 'people',)

    def create(self, validated_data):
        votes_data = validated_data.pop('votes')
        for vote in votes_data:
            point = Point.objects.create(
                people=validated_data.get('people'),
                possible_date=PossibleDate.objects.get(date=vote, event=self.context['view'].kwargs['pk'])
            )

        return point

    def to_representation(self, instance):
        event = Event.objects.get(id=instance.possible_date.event.id)
        return super().to_representation(event)


class EventResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ('id', 'name', 'suitableDates',)

    def to_representation(self, instance):
        total_voters_count = Point.objects.filter(
            possible_date__event=instance
        ).values('people').distinct().count()

        if total_voters_count == 0:
            return {
                'id': instance.id,
                'name': instance.name,
                'suitableDates': [
                ],
            }

        suitable_dates_qs = instance.dates.annotate(
            num_votes=Count('votes')
        ).filter(
            num_votes=total_voters_count
        )

        all_voters = list(Point.objects.filter(
            possible_date__event=instance
        ).values_list('people', flat=True).distinct())

        return {
            'id': instance.id,
            'name': instance.name,
            'suitableDates': [
                {
                    'date': date_obj.date,
                    'people': all_voters
                } for date_obj in suitable_dates_qs
            ],
        }