from random import randint, sample, random, choice

"""
    Archivo con las funciones necesarias para
    ejecutar la solucion
"""


# convierte un cromosoma binario en un diccionario 'solution' para fx()
def decode_chromosome(crom, x):
    weight = 0
    volume = 0
    cost = 0

    for i, gene in enumerate(crom):
        item = x[i + 1]
        w, v, c, _ = item

        weight += w * gene
        volume += v * gene
        cost += c * gene

        solution = {
            "solar_panel": crom[0],
            "purifier": crom[1],
            "filters": crom[2],
            "potable_pills": crom[3],
            "gps": crom[4],
            "radio": crom[5],
            "thermic": crom[6],
            "tent": crom[7],
            "led_lamps": crom[8],
            "sleeping_bag": crom[9],
            "mosquito_net": crom[10],
            "food": crom[11],
            "water": crom[12],
            "shade": crom[13],
            "boots": crom[14],
            "construction_kit": crom[15],
            "tools": crom[16],
            "num_purifier_pills": crom[17],
            "num_tents": crom[18],
            "num_radios": crom[19],
            "weight": weight,
            "volume": volume,
            "cost": cost,
        }

    return solution


# Función objetivo
def fx(solution):
    M = 10**6

    # leemos las variables
    water = solution["water"]
    food = solution["food"]
    weight = solution["weight"]
    volume = solution["volume"]
    cost = solution["cost"]

    # declaramos lo min que se tiene que llevar
    personas = 2
    dias = 5
    min_agua = personas * dias * 3 // 10
    min_comida = personas * dias * 2 // 10

    score = 0

    # Penalizar si se exceden las restricciones
    if weight > 150:
        score -= M
    if volume > 1.5:
        score -= M
    if cost > 10_000:
        score -= M

    score -= M * max(0, min_agua - water)
    score -= M * max(0, min_comida - food)

    # Bonificar por cumplir con los recursos esenciales
    score += water * 90
    score += food * 100

    # Purificador y lámparas requieren panel solar
    if solution["purifier"] and not solution["solar_panel"]:
        score -= M
    if solution["led_lamps"] and not solution["solar_panel"]:
        score -= M

    # Bonificar por sombra y protección térmica
    if solution["shade"] == 1:
        score += 300
    if solution["thermic"] == 1:
        score += 300

    # Bonificar por protección contra mosquitos
    if solution["mosquito_net"] == 1:
        score += 200

    # Bonificar por tener luz
    if solution["led_lamps"] and solution["solar_panel"]:
        score += 250

    # Recompensar por llevar mas objetos
    for key, val in solution.items():
        if key not in [
            "weight",
            "volume",
            "cost",
            "food",
            "water",
            "num_purifier_pills",
            "num_tents",
            "num_radios",
        ]:
            if val == 1:
                score += 50  # +50 por cada objeto llevado

    # Bonificar por tener pastillas purificadoras
    if solution["num_purifier_pills"] > 0:
        score += solution["num_purifier_pills"] * 20

    # Bonificar por tener tiendas de campaña
    if solution["num_tents"] > 0:
        score += solution["num_tents"] * 100

    # Bonificar por tener radios
    if solution["num_radios"] > 0:
        score += solution["num_radios"] * 75

    return score


def fitness(crom, x):
    solution = decode_chromosome(crom, x)
    return fx(solution)


def torneo_gen(poblacion, fitness_values, k=3):
    # se eligen k indices de la poblacion aleatoriamente
    candidatos = sample(range(len(poblacion)), k)
    # se toma el que tiene mayor fitness
    best = max(candidatos, key=lambda i: fitness_values[i])
    return poblacion[best]


def cruce(padre1, padre2):
    punto = randint(1, len(padre1) - 1)
    hijo1 = padre1[:punto] + padre2[punto:]
    hijo2 = padre2[:punto] + padre1[punto:]
    return choice([hijo1, hijo2])  # devolvemos uno al azar


def mutacion(individuo, pmut=0.05):
    hijo = individuo[:]
    for i in range(len(hijo)):
        if random() < pmut:
            if i + 1 in [12, 13]:  # comida y agua
                hijo[i] = max(0, min(30, hijo[i] + choice([-2, -1, 0, 1, 2])))
            elif i + 1 in [18, 19, 20]:  # num_purifier_pills, num_tents, num_radios
                hijo[i] = max(0, min(5, hijo[i] + choice([-1, 0, 1])))
            else:
                hijo[i] = 1 - hijo[i]
    return hijo


def elitismo(poblacion, hijos, fv, data, n=3):
    # se escoge a los cromosomas con la objetivo mas alta (fitness)
    best_idx = sorted(range(len(poblacion)), key=lambda i: fv[i], reverse=True)[:n]
    best_croms = [poblacion[i] for i in best_idx]

    # se calcula el fitness a la generacion actual
    fv_hijos = [fitness(ind, data) for ind in hijos]

    # se reemplaza a los peores n hijos por los mejores
    worst_indices = sorted(range(len(hijos)), key=lambda i: fv_hijos[i])[:n]
    for i, wi in enumerate(worst_indices):
        hijos[wi] = best_croms[i]

    return hijos


def generacion(N: int, num_genes=20):
    P = []
    for _ in range(N):
        crom = []
        for i in range(1, num_genes + 1):
            if i in [12, 13]:  # comida y agua
                crom.append(randint(0, 8))  # cantidad entera
            elif i in [18, 19, 20]:  # num_purifier_pills, num_tents, num_radios
                crom.append(randint(0, 5))  # cantidad entera (0-5)
            else:
                crom.append(randint(0, 1))  # binario
        P.append(crom)
    return P
