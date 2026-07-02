RULES = {

    # Mult prea rece (agresiv, dar nu brutal)
    ("too_cold", "very_cold"): (78, 95, 0),
    ("too_cold", "mild"):      (72, 85, 0),
    ("too_cold", "hot"):       (65, 70, 0),

    # Putin prea rece (incepe sa franeze, confort)
    ("slightly_cold", "very_cold"): (72, 90, 0),  # mai mult heat ca sa bata pierderile
    ("slightly_cold", "mild"):      (60, 65, 0),
    ("slightly_cold", "hot"):       (52, 50, 0),

    # Ok (stabilizare — minim de interventie)
    ("ok", "very_cold"): (50, 70, 0),  # mentinere pe ger puternic
    ("ok", "mild"):      (42, 25, 0),  # mentinere usoara
    ("ok", "hot"):       (48, 0,  15), # mentinere usoara pe cald (AC mic)

    # Putin prea cald (moderat, confort)
    ("slightly_hot", "very_cold"): (55, 0, 30),
    ("slightly_hot", "mild"):      (60, 0, 45),
    ("slightly_hot", "hot"):       (65, 0, 60),

    # Mult prea cald (agresiv, dar nu 100% all the time)
    ("too_hot", "very_cold"): (75, 0, 75),
    ("too_hot", "mild"):      (82, 0, 90),
    ("too_hot", "hot"):       (88, 0, 98),
}