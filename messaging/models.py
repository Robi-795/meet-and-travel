from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models

from matching.models import JoinRequest


class Message(models.Model):
    join_request = models.ForeignKey(
        JoinRequest,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="sent_messages",
    )
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="received_messages",
    )
    body = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.sender} to {self.recipient}: {self.body[:32]}"

    def clean(self):
        if self.join_request_id and self.join_request.status != "accepted":
            raise ValidationError("Messages can only be sent after a request is accepted.")
        if self.sender_id == self.recipient_id:
            raise ValidationError("Sender and recipient must be different users.")
        allowed_users = {self.join_request.requester_id, self.join_request.travel_plan.user_id}
        if self.sender_id not in allowed_users or self.recipient_id not in allowed_users:
            raise ValidationError("Messages must stay between the trip owner and accepted requester.")
