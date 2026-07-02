from membership import trapmf, trimf

def clamp_error(error, min_val=-9.9, max_val=9.9):
    return max(min_val, min(max_val, error))

#Fuzzyficarea erorri

def fuzzify_error(error):

    e = clamp_error(error)

    return {
        "too_cold":      trapmf(e,  2,  4, 10, 10),   # mult prea rece
        "slightly_cold": trimf(e,  0,  2,  4),        # putin prea rece
        "ok":            trimf(e, -1,  0,  1),        # aproape de setpoint
        "slightly_hot":  trimf(e, -4, -2,  0),        # putin prea cald
        "too_hot":       trapmf(e, -10, -10, -4, -2)  # mult prea cald
    }


#Fuzzyficarea iesirii

def fuzzify_T_out(T_out):
   
    return {
        "very_cold": trapmf(T_out, -10, -10, 0, 8),
        "mild":      trimf(T_out, 5, 15, 25),
        "hot":       trapmf(T_out, 20, 28, 40, 40)
    }