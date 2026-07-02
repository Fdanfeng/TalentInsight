from sqlalchemy import Boolean, Column, DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"

    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    sender_id = Column(
        String(36), ForeignKey("users.id"), nullable=False, index=True,
    )
    target_scope = Column(
        String(20), nullable=False, default="all",
    )  # "all" | "department" | "specific"
    target_department = Column(String(200), nullable=True)  # when scope = "department"

    sender = relationship("User")
    recipients = relationship(
        "NotificationRecipient", back_populates="notification",
        cascade="all, delete-orphan",
    )

    def __repr__(self):
        return f"<Notification {self.title}>"


class NotificationRecipient(Base, TimestampMixin):
    __tablename__ = "notification_recipients"

    notification_id = Column(
        String(36), ForeignKey("notifications.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    user_id = Column(
        String(36), ForeignKey("users.id"), nullable=False, index=True,
    )
    is_read = Column(Boolean, default=False, nullable=False)
    read_at = Column(DateTime, nullable=True)

    __table_args__ = (
        UniqueConstraint("notification_id", "user_id", name="uq_notification_recipient"),
    )

    notification = relationship("Notification", back_populates="recipients")
    user = relationship("User")

    def __repr__(self):
        return f"<NotificationRecipient notif={self.notification_id} user={self.user_id}>"
