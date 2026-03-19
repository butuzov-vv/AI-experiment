from otree.api import *

doc = """
Post-Experimental Questionnaire: AI Perceptions
"""


class C(BaseConstants):
    NAME_IN_URL = 'post_exp_ai'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


# вспомогательная функция для шкалы 1–10
def likert_1_10(label):
    return models.IntegerField(
        label=label,
        choices=[(i, str(i)) for i in range(1, 11)],
        widget=widgets.RadioSelectHorizontal
    )


# функция для прогресс-бара
def progress_vars(current, total=6):
    percent = round(current / total * 100)
    return dict(current=current, total=total, percent=percent)


class Player(BasePlayer):

    # -------------------------
    # ATTENTION CHECK
    # -------------------------

    attn_1 = models.IntegerField(
        label='To confirm you are paying attention, please select number 7.',
        min=1, max=10
    )

    # флаг для inattentive
    attn_failed = models.BooleanField(initial=False)

    # -------------------------
    # AI USE / EXPERIENCE
    # -------------------------

    use_1 = likert_1_10(
        'How often do you use AI tools (e.g., ChatGPT or similar) in your daily life?'
    )

    use_2 = likert_1_10(
        'How skilled do you consider yourself at using AI tools effectively?'
    )

    use_3 = likert_1_10(
        'Overall, how useful have AI tools been for you when you have used them?'
    )

    # -------------------------
    # RELIANCE / DEFERENCE
    # -------------------------

    def_2 = likert_1_10(
        'How willing are you to change your initial decision after receiving advice from an AI?'
    )

    def_3 = likert_1_10(
        'If the AI’s recommendation conflicts with your intuition, how likely are you to follow the AI anyway?'
    )

    # -------------------------
    # VERIFICATION / SKEPTICISM
    # -------------------------

    ver_1 = likert_1_10(
        'How often do you verify an AI answer using another source?'
    )

    ver_3 = likert_1_10(
        'When an AI gives a confident-sounding answer, how often do you skip verification because it “sounds right”?'
    )

    # -------------------------
    # EPISTEMIC TRUST
    # -------------------------

    acc_1 = likert_1_10(
        'When an AI gives an answer, I generally assume it is correct.'
    )

    acc_3 = likert_1_10(
        'AI advice is reliable in tasks that require strategic reasoning (not just factual knowledge).'
    )

    # -------------------------
    # MENTAL MODEL OF AI
    # -------------------------

    mm_1 = likert_1_10(
        'I feel confident in my ability to predict how an AI will behave in an economic game.'
    )

    mm_2 = likert_1_10(
        'If you play the same game once with a human and once with an AI, whose behavior do you find easier to predict?'
    )

    mm_3 = likert_1_10(
        'Compared to a typical human, I expect an AI to behave more rationally in economic games.'
    )

    mm_4 = likert_1_10(
        'Compared to a typical human, I expect an AI to behave more fairly in economic games.'
    )

    mm_5 = likert_1_10(
        'Compared to a typical human, I expect an AI to behave more strategically in economic games.'
    )

    # -------------------------
    # ИНДЕКСЫ (считаются автоматически)
    # -------------------------

    dri = models.FloatField()
    vi = models.FloatField()
    eti = models.FloatField()

    def compute_indices(self):
        # reverse coding для ver_3
        ver_3_r = 11 - self.ver_3

        # индекс деференции (2 вопроса)
        self.dri = (self.def_2 + self.def_3) / 2

        # индекс проверки
        self.vi = (self.ver_1 + ver_3_r) / 2

        # индекс эпистемического доверия
        self.eti = (self.acc_1 + self.acc_3) / 2


# -----------------------
# PAGES
# -----------------------

class PageAttention(Page):
    form_model = 'player'
    form_fields = ['attn_1']

    @staticmethod
    def vars_for_template(player):
        return progress_vars(1)

    @staticmethod
    def error_message(player, values):
        if values.get('attn_1') != 7:
            return 'Please select number 7 to confirm attention.'

    @staticmethod
    def before_next_page(player, timeout_happened):
        player.attn_failed = (player.attn_1 != 7)


class PageUSE(Page):
    form_model = 'player'
    form_fields = ['use_1', 'use_2', 'use_3']

    @staticmethod
    def vars_for_template(player):
        return progress_vars(2)


class PageDEF(Page):
    form_model = 'player'
    form_fields = ['def_2', 'def_3']

    @staticmethod
    def vars_for_template(player):
        return progress_vars(3)


class PageVER(Page):
    form_model = 'player'
    form_fields = ['ver_1', 'ver_3']

    @staticmethod
    def vars_for_template(player):
        return progress_vars(4)


class PageACC(Page):
    form_model = 'player'
    form_fields = ['acc_1', 'acc_3']

    @staticmethod
    def vars_for_template(player):
        return progress_vars(5)


class PageMM(Page):
    form_model = 'player'
    form_fields = ['mm_1', 'mm_2', 'mm_3', 'mm_4', 'mm_5']

    @staticmethod
    def vars_for_template(player):
        return progress_vars(6)

    @staticmethod
    def before_next_page(player, timeout_happened):
        player.compute_indices()


class PageThankYou(Page):
    pass


page_sequence = [
    PageAttention,
    PageUSE,
    PageDEF,
    PageVER,
    PageACC,
    PageMM,
]
