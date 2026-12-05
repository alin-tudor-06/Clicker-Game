from django.db import models
from django.utils import timezone

class Player(models.Model):
    name = models.CharField(max_length=100, default='Jucător 1')
    score = models.BigIntegerField(default=0)
    click_power = models.IntegerField(default=1)
    passive_power = models.IntegerField(default=0)
    click_counter = models.IntegerField(default=0)
    last_updated = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.name}: {self.score} puncte"

class Upgrade(models.Model):
    name = models.CharField(max_length=100)
    cost = models.IntegerField()
    click_increment = models.IntegerField(default=0)
    passive_increment = models.IntegerField(default=0)
    level = models.IntegerField(default=0)

    def get_current_cost(self):
        return int(self.cost * (1.15 ** self.level))

    def __str__(self):
        return f"{self.name} (Nivel {self.level})"