from ninja import NinjaAPI, Schema
from django.utils import timezone
from django.db import transaction
from .models import Animal, ScanEvent

api = NinjaAPI(title="RFID Scan API")

class ScanIn(Schema):
    tag_no: str
    scanned_at: int | None = None  # optional epoch ms from device
    device_id: str | None = None

class ScanOut(Schema):
    tag_no: str
    status: str
    last_seen: str

@api.post("/scan", response={200: ScanOut, 400: dict})
def scan(request, payload: ScanIn):
    tag = (payload.tag_no or "").strip()
    if not tag:
        return 400, {"detail": "tag_no is required"}

    # Choose scanned time
    if payload.scanned_at:
        scanned_dt = timezone.datetime.fromtimestamp(payload.scanned_at / 1000, tz=timezone.get_current_timezone())
    else:
        scanned_dt = timezone.now()

    with transaction.atomic():
        animal, _ = Animal.objects.select_for_update().get_or_create(tag_no=tag)

        animal.last_seen = scanned_dt
        # "everyday => alive" means: if it scanned today, it's alive.
        # We'll mark it alive right now since we just received a scan.
        animal.status = Animal.Status.ALIVE
        animal.save(update_fields=["last_seen", "status", "updated_at"])

        ScanEvent.objects.create(
            animal=animal,
            scanned_at=scanned_dt,
            raw_payload={"device_id": payload.device_id} if payload.device_id else None
        )

    return {
        "tag_no": animal.tag_no,
        "status": animal.status,
        "last_seen": animal.last_seen.isoformat(),
    }
