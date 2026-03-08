from django.db import models

class Event(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self) -> str:
        return self.name

class PossibleDate(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='dates')
    date = models.DateField()

class Point(models.Model):
    possible_date = models.ForeignKey(PossibleDate, on_delete=models.CASCADE, related_name='votes')
    people = models.CharField(max_length=200)