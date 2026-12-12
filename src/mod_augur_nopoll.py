# -*- coding: utf-8 -*-
import BigWorld
from debug_utils import LOG_NOTE

MOD_VERSION = '1.2.2'

def _notify(text):
    try:
        from gui import SystemMessages
        msg = '<font color="#D0D0D0"><b>[augur.nopoll]</b></font> {}'.format(text)
        SystemMessages.pushMessage(msg, type=SystemMessages.SM_TYPE.Information)
    except Exception as e:
        LOG_NOTE('[augur.nopoll v{}] Notify error: {}'.format(MOD_VERSION, e))

def _close_survey_safely(view):
    try:
        if view is None:
            return
        view._SurveyView__onWindowClose()
        LOG_NOTE('[augur.nopoll v{}] SurveyView canceled and closed safely.'.format(MOD_VERSION))
        _notify('Послебоевой опрос обнаружен и автоматически закрыт.')
    except Exception as e:
        LOG_NOTE('[augur.nopoll v{}] Safe close error: {}'.format(MOD_VERSION, e))
        try:
            view.destroyWindow()
        except Exception:
            pass

def _close_poll_safely(view):
    try:
        if view is None:
            return
        view._PollView__onWindowClose()
        LOG_NOTE('[augur.nopoll v{}] PollView canceled and closed safely.'.format(MOD_VERSION))
        _notify('Анкета-опрос обнаружена и автоматически закрыта.')
    except Exception as e:
        LOG_NOTE('[augur.nopoll v{}] Poll safe close error: {}'.format(MOD_VERSION, e))
        try:
            view.destroyWindow()
        except Exception:
            pass

def _hook_poll():
    try:
        # 1. Перехватываем окно оценки боя ("Насколько вам понравился бой?")
        try:
            from survey.gui.impl.lobby.survey.survey_view import SurveyView

            orig_survey_initialize = SurveyView._initialize

            def new_survey_initialize(self, *args, **kwargs):
                orig_survey_initialize(self, *args, **kwargs)
                LOG_NOTE('[augur.nopoll v{}] SurveyView detected, scheduling safe cancel...'.format(MOD_VERSION))
                BigWorld.callback(0.05, lambda: _close_survey_safely(self))

            SurveyView._initialize = new_survey_initialize
        except Exception as e:
            LOG_NOTE('[augur.nopoll v{}] SurveyView hook warning: {}'.format(MOD_VERSION, e))

        # 2. Перехватываем анкеты-опросники с переходом в браузер (PollView и уведомления)
        try:
            from gui.impl.lobby.poll.poll_view import PollView
            from gui.impl.lobby.poll.poll_notification import PollNotification

            orig_poll_onLoading = PollView._onLoading

            def new_poll_onLoading(self, *args, **kwargs):
                orig_poll_onLoading(self, *args, **kwargs)
                LOG_NOTE('[augur.nopoll v{}] PollView detected, scheduling safe cancel...'.format(MOD_VERSION))
                BigWorld.callback(0.05, lambda: _close_poll_safely(self))

            PollView._onLoading = new_poll_onLoading

            @classmethod
            def new_invoke(cls, **kwargs):
                LOG_NOTE('[augur.nopoll v{}] PollNotification blocked.'.format(MOD_VERSION))
                return

            PollNotification.invoke = new_invoke
        except Exception as e:
            LOG_NOTE('[augur.nopoll v{}] PollView hook warning: {}'.format(MOD_VERSION, e))

        LOG_NOTE('[augur.nopoll v{}] Successfully initialized!'.format(MOD_VERSION))
    except Exception as e:
        LOG_NOTE('[augur.nopoll v{}] Init error: {}'.format(MOD_VERSION, e))

BigWorld.callback(0.1, _hook_poll)
