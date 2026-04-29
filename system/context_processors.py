#coding=utf-8
from __future__ import unicode_literals

from .models import AlertRecord


def unread_alerts(request):
    if request.user.is_authenticated:
        unread_count = AlertRecord.objects.filter(user=request.user, is_read=False).count()
        return {'unread_alerts': unread_count}
    return {'unread_alerts': 0}
