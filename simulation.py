from controller import sugeno_inference

def simulate_step(T_in, T_out, T_set, dt=1):
    fan_speed, heat_power, cool_power = sugeno_inference(T_in, T_out, T_set)

    #Puterea de incalzire, racire si pierderile de caldura

    k_heat = 0.25
    k_cool = 0.30     
    k_loss = 0.004

    heat_norm = heat_power / 100.0
    cool_norm = cool_power / 100.0
    fan_norm = fan_speed / 100.0

    #Efectul incalzirii sau al racirii

    heat_effective = k_heat * heat_norm * (0.5 + 0.5 * fan_norm)
    cool_effective = k_cool * cool_norm * (0.5 + 0.5 * fan_norm)

    # Provenita din modelul standard de bilant energetic
    T_in_next = T_in + (heat_effective - cool_effective - k_loss * (T_in - T_out)) * dt

    return T_in_next, fan_speed, heat_power, cool_power