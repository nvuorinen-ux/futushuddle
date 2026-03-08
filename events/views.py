from rest_framework import viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.response import Response

from events.models import Event
from events.serializers import EventListSerializer, EventCreateSerializer, EventDetailSerializer, EventVoteSerializer, \
    EventResultSerializer


class EventListViewset(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Event.objects.all()
    serializer_class = EventListSerializer

    def list(self, request, *args, **kwargs):
        queryset = Event.objects.all()
        serializer = EventListSerializer({"events": queryset})
        return Response(serializer.data)

class EventCreateViewset(mixins.CreateModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = Event.objects.all()
    serializer_class = EventCreateSerializer

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = EventDetailSerializer(instance)
        return Response(serializer.data)

    @action(methods=['post'], detail=True, serializer_class=EventVoteSerializer)
    def vote(self, request, pk=None):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    @action(methods=['get'], detail=True, serializer_class=EventResultSerializer)
    def results(self, request, pk=None):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
