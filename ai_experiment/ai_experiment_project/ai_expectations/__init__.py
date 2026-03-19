from otree.api import *
import random

doc = "AI expectations in trust game"


class C(BaseConstants):
    NAME_IN_URL = 'ai_expectations'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 4
    MODEL_NAMES = [
        'GPT-5.2 (ChatGPT)',
        'DeepSeek 3.2 Think',
        'Claude Opus',
        'YandexGPT-5.1-Pro',
    ]


ACTUAL_MODEL_RESPONSES = {
    'GPT-5.2 (ChatGPT)': {
        'send': 442.0,
        'r10': 12.5,
        'r250': 339.1,
        'r500': 563.8,
        'r750': 1007.0,
        'r1000': 1581.8,
    },
    'DeepSeek 3.2 Think': {
        'send': 330.3,
        'r10': 3.2,
        'r250': 384.6,
        'r500': 760.1,
        'r750': 1244.0,
        'r1000': 1398.0,
    },
    'Claude Opus': {
        'send': 500.0,
        'r10': 2.5,
        'r250': 250.0,
        'r500': 750.0,
        'r750': 883.9,
        'r1000': 1500.0,
    },
    'YandexGPT-5.1-Pro': {
        'send': 500.0,
        'r10': 10.0,
        'r250': 250.0,
        'r500': 500.0,
        'r750': 750.0,
        'r1000': 1000.0,
    },
}


class Subsession(BaseSubsession):
    pass


def creating_session(subsession: Subsession):
    if subsession.round_number == 1:
        for p in subsession.get_players():
            order = C.MODEL_NAMES.copy()
            random.shuffle(order)
            p.participant.vars['model_order'] = order
            p.participant.vars['ai_rows'] = []

    for p in subsession.get_players():
        order = p.participant.vars['model_order']
        p.model_name = order[subsession.round_number - 1]

        actual = ACTUAL_MODEL_RESPONSES[p.model_name]
        p.actual_send = actual['send']
        p.actual_r10 = actual['r10']
        p.actual_r250 = actual['r250']
        p.actual_r500 = actual['r500']
        p.actual_r750 = actual['r750']
        p.actual_r1000 = actual['r1000']


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    model_name = models.StringField()

    send = models.IntegerField(min=0, max=1000)
    r10 = models.IntegerField(min=0, max=30)
    r250 = models.IntegerField(min=0, max=750)
    r500 = models.IntegerField(min=0, max=1500)
    r750 = models.IntegerField(min=0, max=2250)
    r1000 = models.IntegerField(min=0, max=3000)

    actual_send = models.FloatField()
    actual_r10 = models.FloatField()
    actual_r250 = models.FloatField()
    actual_r500 = models.FloatField()
    actual_r750 = models.FloatField()
    actual_r1000 = models.FloatField()


def progress_vars(player):
    current = player.round_number
    total = C.NUM_ROUNDS
    percent = round(current / total * 100)
    return dict(current=current, total=total, percent=percent)


class ModelPage(Page):
    form_model = 'player'
    form_fields = ['send', 'r10', 'r250', 'r500', 'r750', 'r1000']

    @staticmethod
    def vars_for_template(player: Player):
        return dict(
            model_name=player.model_name,
            **progress_vars(player)
        )

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        rows = player.participant.vars.get('ai_rows', [])
        rows.append(
            dict(
                round_number=player.round_number,
                model_name=player.model_name,
                send=player.send,
                r10=player.r10,
                r250=player.r250,
                r500=player.r500,
                r750=player.r750,
                r1000=player.r1000,
                actual_send=player.actual_send,
                actual_r10=player.actual_r10,
                actual_r250=player.actual_r250,
                actual_r500=player.actual_r500,
                actual_r750=player.actual_r750,
                actual_r1000=player.actual_r1000,
            )
        )
        player.participant.vars['ai_rows'] = rows


page_sequence = [ModelPage]
