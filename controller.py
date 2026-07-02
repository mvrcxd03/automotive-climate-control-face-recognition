from fuzzy_inputs import fuzzify_error, fuzzify_T_out
from rules import RULES


def sugeno_fine_control(T_in, T_out, T_set):
    """
    Inferenta fuzzy Sugeno (zero-order).
    Returneaza: fan_speed %, heat_power %, cool_power %
    """

    error = T_set - T_in

    # ----------------------
    # FUZZYFICARE
    # ----------------------

    mu_err = fuzzify_error(error)
    mu_out = fuzzify_T_out(T_out)

    num_fan = 0.0
    num_heat = 0.0
    num_cool = 0.0
    den = 0.0

    # ----------------------
    # INFERENTA + DEFUZZIFICARE (Weighted Average)
    # ----------------------

    for (label_e, label_out), (fan_val, heat_val, cool_val) in RULES.items():
        w = min(mu_err[label_e], mu_out[label_out])  # AND = min

        if w > 0:
            num_fan += w * fan_val
            num_heat += w * heat_val
            num_cool += w * cool_val
            den += w

    # Regim neutru daca nicio regula nu e activa
    if den == 0:
        return 50.0, 0.0, 0.0

    fan_speed = num_fan / den
    heat_power = num_heat / den
    cool_power = num_cool / den

    # ----------------------
    # Anti-offset (mentine incalzire minima daca e sub setpoint)
    # ----------------------

    if error > 0:
        heat_power = max(heat_power, 10.0)

    # ----------------------
    # Limitare fizica iesiri [0, 100]
    # ----------------------

    fan_speed = max(0.0, min(100.0, fan_speed))
    heat_power = max(0.0, min(100.0, heat_power))
    cool_power = max(0.0, min(100.0, cool_power))

    return fan_speed, heat_power, cool_power


def sugeno_inference(T_in, T_out, T_set):
    """
    Inferenta fuzzy Sugeno fara BOOST.
    Wrapper pentru compatibilitate cu simulation.py
    """
    return sugeno_fine_control(T_in, T_out, T_set)