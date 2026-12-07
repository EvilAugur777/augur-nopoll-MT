# -*- coding: utf-8 -*-
import BigWorld
from debug_utils import LOG_NOTE

def _hook_poll():
    try:
        from gui.impl.lobby.poll.poll_view import PollView
        from gui.impl.lobby.poll.poll_notification import PollNotification

        # 1. Перехватываем загрузку окна опроса и сразу вызываем штатное закрытие
        orig_onLoading = PollView._onLoading

        def new_onLoading(self, *args, **kwargs):
            orig_onLoading(self, *args, **kwargs)
            LOG_NOTE('[mod_no_poll] PollView blocked and closed automatically.')
            try:
                self._PollView__onWindowClose()
            except Exception:
                self.destroy()

        PollView._onLoading = new_onLoading

        # 2. Блокируем создание уведомления об опросе в системном канале
        @classmethod
        def new_invoke(cls, **kwargs):
            LOG_NOTE('[mod_no_poll] PollNotification blocked.')
            return

        PollNotification.invoke = new_invoke

        LOG_NOTE('[mod_no_poll] Successfully initialized!')
    except Exception as e:
        LOG_NOTE('[mod_no_poll] Init error: {}'.format(e))

BigWorld.callback(0.1, _hook_poll)
