from django.db import models
from uuid6 import uuid7

from .mixins import TimeAuditModel


class BaseModel(TimeAuditModel):
    id = models.UUIDField(default=uuid7, editable=False, primary_key=True)

    class Meta:
        abstract = True
