from django.db import models
from django.utils import timezone

class Animal(models.Model):
    class Status(models.TextChoices):
        ALIVE = "alive", "Alive"
        DEATH = "death", "Death"

    tag_no = models.CharField(max_length=64, unique=True, db_index=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DEATH)
    last_seen = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def refresh_status(self, now=None, alive_window_days=0):
        """
        alive_window_days=0 means: must scan today to be ALIVE.
        alive_window_days=1 means: scanned within last 1 day considered ALIVE.
        """
        now = now or timezone.now()
        if not self.last_seen:
            self.status = self.Status.DEATH
            return

        cutoff = now - timezone.timedelta(days=alive_window_days)
        self.status = self.Status.ALIVE if self.last_seen >= cutoff else self.Status.DEATH


class ScanEvent(models.Model):
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name="scan_events")
    scanned_at = models.DateTimeField(default=timezone.now)
    raw_payload = models.JSONField(null=True, blank=True)  # optional: store extra device info

    class Meta:
        indexes = [models.Index(fields=["scanned_at"])]
