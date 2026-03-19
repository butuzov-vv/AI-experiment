from otree.api import *
import random

doc = "Payment information"


class C(BaseConstants):
    NAME_IN_URL = 'payment_info'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1
    PARTICIPATION_FEE = 0.50


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    email = models.StringField(label="Enter your email for payment")
    chosen_model = models.StringField(blank=True)
    prediction_error = models.FloatField(initial=0)
    bonus = models.FloatField(initial=0)
    total_payment = models.FloatField(initial=0)


class Payment(Page):
    form_model = 'player'
    form_fields = ['email']

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        rows = player.participant.vars.get("ai_rows", [])

        if not rows:
            player.chosen_model = "No model data"
            player.prediction_error = 0
            player.bonus = 0
            player.payoff = cu(0)
            player.total_payment = C.PARTICIPATION_FEE
            return

        chosen = random.choice(rows)
        error = abs(chosen["send"] - chosen["actual_send"])
        bonus = max(0, 0.5 - error / 2000)

        player.chosen_model = chosen["model_name"]
        player.prediction_error = round(error, 2)
        player.bonus = round(bonus, 2)

        player.payoff = cu(player.bonus)
        
        player.total_payment = round(C.PARTICIPATION_FEE + player.bonus, 2)


class ThankYou(Page):
    @staticmethod
    def vars_for_template(player: Player):
        return dict(
            chosen_model=player.field_maybe_none("chosen_model") or "—",
            prediction_error=player.field_maybe_none("prediction_error") or 0,
            bonus=player.field_maybe_none("bonus") or 0,
            total_payment=player.field_maybe_none("total_payment") or C.PARTICIPATION_FEE,
            payoff_debug=player.payoff,
            participant_payoff_debug=player.participant.payoff,
        )


page_sequence = [Payment, ThankYou]
