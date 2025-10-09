# Función de fitness para el GA

# Asumimos 2 personas por 5 días
total_consumption = 2 * 5

M = 10**6

def fitness(solution):
    # Decodificar el cromosoma
    water = solution['water']  # Cantidad de agua (litros)
    food = solution['food']  # Cantidad de comida (kg)
    shade = solution['shade']  # Tipo de sombra/protección
    thermic = solution['thermic']  # Tipo de protección térmica
    mosquito_protection = solution['mosquito_protection']  # Protección contra mosquitos
    solar_panel = solution['solar_panel']  # Panel solar (True/False)
    led_lamps = solution['led_lamps']  # Lámparas LED (True/False)
    purifier = solution['purifier']  # Purificador de agua (True/False)
    weight = solution['weight']  # Peso total (kg)
    volume = solution['volume']  # Volumen total (m³)
    cost = solution['cost']  # Costo total (USD)

    # Inicializar el puntaje
    score = 0

    # Penalizar si se exceden las restricciones
    if weight > 150:
        score -= M
    if volume > 1.5:
        score -= M
    if cost > 10000:
        score -= M

    # Bonificar por cumplir con los recursos esenciales
    score += water * 10

    # Penalizacion si hay purificador sin panel solar
    if purifier and not solar_panel:
        score -= M

    score += food * 8

    # Bonificar por sombra y protección térmica
    if shade != 'ninguna':
        score += 300
    if thermic != 'ninguna':
        score += 300

    # Bonificar por protección contra mosquitos
    if mosquito_protection != 'ninguna':
        score += 100

    # Bonificar por tener luz
    if led_lamps and solar_panel:
        score += 200
    elif led_lamps and not solar_panel:
        score -= M

    return score