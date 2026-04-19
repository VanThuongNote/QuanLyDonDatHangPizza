from apps.orders.models import Notification

# Messages displayed to users for each notification type
NOTIFICATION_MESSAGES = {
    'order_placed': {
        'customer': '🛒 Đơn hàng #{order_id} của bạn đã được đặt thành công! Vui lòng chờ xác nhận.',
        'service': '🔔 Có đơn hàng mới #{order_id} cần xác nhận.',
        'kitchen': '🔔 Đơn hàng mới #{order_id} đã được đặt.',
        'delivery': '🔔 Đơn hàng mới #{order_id} đã được đặt.',
        'manager': '📊 Đơn hàng mới #{order_id} vừa được tạo.',
    },
    'order_confirmed': {
        'customer': '✅ Đơn hàng #{order_id} đã được xác nhận. Bếp đang chuẩn bị!',
        'kitchen': '👨‍🍳 Đơn hàng #{order_id} đã xác nhận - hãy bắt đầu chế biến.',
        'delivery': '🚴 Chuẩn bị cho đơn hàng #{order_id} sắp sẵn sàng giao.',
        'service': '✅ Đơn hàng #{order_id} đã được xác nhận.',
        'manager': '✅ Đơn hàng #{order_id} đã được xác nhận.',
    },
    'order_preparing': {
        'customer': '👨‍🍳 Bếp đang chuẩn bị đơn hàng #{order_id} của bạn!',
        'delivery': '🚴 Đơn hàng #{order_id} đang được chuẩn bị, sắp sẵn sàng để giao.',
        'service': '👨‍🍳 Đơn hàng #{order_id} đang được bếp chế biến.',
        'manager': '👨‍🍳 Đơn hàng #{order_id} đang được bếp chế biến.',
    },
    'order_ready': {
        'customer': '🎉 Đơn hàng #{order_id} đã sẵn sàng!',
        'delivery': '📦 Đơn hàng #{order_id} đã sẵn sàng — hãy đến lấy hàng và bắt đầu giao.',
        'service': '📦 Đơn hàng #{order_id} đã hoàn tất, sẵn sàng giao.',
        'manager': '📦 Đơn hàng #{order_id} đã sẵn sàng.',
    },
    'order_served': {
        'customer': '🍽️ Đơn hàng #{order_id} đã được phục vụ tại bàn!',
        'service': '🍽️ Đơn hàng #{order_id} đã được phục vụ.',
        'manager': '🍽️ Đơn hàng #{order_id} đã được phục vụ.',
    },
    'order_shipping': {
        'customer': '🚴 Đơn hàng #{order_id} đang trên đường giao đến bạn!',
        'service': '🚴 Đơn hàng #{order_id} đang được giao.',
        'delivery': '🚴 Bạn đang giao đơn hàng #{order_id}.',
        'manager': '🚴 Đơn hàng #{order_id} đang được giao.',
    },
    'order_completed': {
        'customer': '🎊 Đơn hàng #{order_id} đã giao thành công! Cảm ơn bạn.',
        'delivery': '✅ Đã giao thành công đơn hàng #{order_id}.',
        'service': '✅ Đơn hàng #{order_id} đã hoàn tất.',
        'manager': '💰 Đơn hàng #{order_id} đã hoàn tất.',
    },
    'order_cancelled': {
        'customer': '❌ Đơn hàng #{order_id} đã bị hủy.',
        'kitchen': '❌ Đơn hàng #{order_id} đã bị hủy - dừng chế biến.',
        'delivery': '❌ Đơn hàng #{order_id} đã bị hủy.',
        'service': '❌ Đơn hàng #{order_id} đã bị hủy.',
        'manager': '❌ Đơn hàng #{order_id} đã bị hủy.',
    },
}


class NotificationService:
    @staticmethod
    def send_notification(order, notification_type, notify_roles=None, user=None, message=None):
        """
        Tạo thông báo cho các user có liên quan đến đơn hàng.

        Args:
            order: Order instance
            notification_type: loại thông báo (vd: 'order_placed')
            notify_roles: list các role cần nhận thông báo (vd: ['customer', 'kitchen'])
            user: (legacy) user cụ thể — bỏ qua nếu notify_roles được cung cấp
            message: (legacy) nội dung thông báo tùy chỉnh — nếu None thì dùng template mặc định
        """
        from apps.users.models import User

        notifications_created = []

        # Backward compat: nếu gọi kiểu cũ với user + message
        if user is not None and notify_roles is None:
            msg = message or f'Thông báo về đơn hàng #{order.id if order else "N/A"}'
            try:
                notif = Notification.objects.create(
                    user=user,
                    order=order,
                    message=msg,
                    notification_type=notification_type
                )
                notifications_created.append(notif)
            except Exception:
                pass
            return notifications_created

        # Tạo thông báo theo roles
        if notify_roles is None:
            notify_roles = []

        role_messages = NOTIFICATION_MESSAGES.get(notification_type, {})

        for role in notify_roles:
            # Tạo message cho role này
            role_msg_template = role_messages.get(role, f'Cập nhật đơn hàng #{order.id}')
            role_msg = role_msg_template.format(order_id=order.id)

            if role == 'customer':
                # Gửi cho khách hàng của đơn
                try:
                    Notification.objects.create(
                        user=order.customer,
                        order=order,
                        message=role_msg,
                        notification_type=notification_type
                    )
                except Exception:
                    pass
            else:
                # Gửi cho tất cả nhân viên có role đó
                staff_users = User.objects.filter(role=role, is_active=True)
                for staff in staff_users:
                    try:
                        Notification.objects.create(
                            user=staff,
                            order=order,
                            message=role_msg,
                            notification_type=notification_type
                        )
                    except Exception:
                        pass

        return notifications_created

    @staticmethod
    def get_unread_count(user):
        """
        Lấy số lượng thông báo chưa đọc của người dùng.
        """
        if not user.is_authenticated:
            return 0
        return Notification.objects.filter(user=user, is_read=False).count()

    @staticmethod
    def get_user_notifications(user, limit=10):
        """
        Lấy danh sách thông báo gần nhất của người dùng.
        """
        if not user.is_authenticated:
            return Notification.objects.none()
        return Notification.objects.filter(user=user).order_by('-created_at')[:limit]

    @staticmethod
    def mark_as_read(notification_id, user):
        """
        Đánh dấu một thông báo là đã đọc.
        """
        try:
            notification = Notification.objects.get(id=notification_id, user=user)
            notification.is_read = True
            notification.save()
            return True
        except Notification.DoesNotExist:
            return False

    @staticmethod
    def mark_all_as_read(user):
        """
        Đánh dấu tất cả thông báo của người dùng là đã đọc.
        """
        return Notification.objects.filter(user=user, is_read=False).update(is_read=True)

    @staticmethod
    def clear_all(user):
        """
        Xóa tất cả thông báo của người dùng.
        """
        return Notification.objects.filter(user=user).delete()