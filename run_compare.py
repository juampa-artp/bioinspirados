import random
import matplotlib.pyplot as plt
from genetic_funcs import (
    generacion,
    fitness,
    torneo_gen,
    cruce,
    mutacion,
    elitismo,
    decode_chromosome,
)
import parameters as params

# Datos de ítems (1-based index) según `genetic_algo.ipynb`
x = {
    1: (10, 0.10, 3000, "solar_panel"),
    2: (7, 0.05, 1200, "purifier"),
    3: (2, 0.01, 300, "filters"),
    4: (1, 0.01, 200, "potable_pills"),
    5: (1, 0.01, 700, "gps"),
    6: (2, 0.01, 400, "radio"),
    7: (5, 0.05, 800, "thermic"),
    8: (12, 0.30, 1500, "tent"),
    9: (3, 0.05, 600, "led_lamps"),
    10: (5, 0.10, 700, "sleeping_bag"),
    11: (3, 0.05, 200, "mosquito_net"),
    12: (10, 0.05, 400, "food"),
    13: (10, 0.01, 100, "water"),
    14: (7, 0.15, 500, "shade"),
    15: (5, 0.05, 900, "boots"),
    16: (20, 0.30, 1500, "construction_kit"),
    17: (15, 0.25, 1000, "tools"),
    18: (0.5, 0.005, 50, "num_purifier_pills"),
    19: (8, 0.20, 1000, "num_tents"),
    20: (1.5, 0.01, 300, "num_radios"),
}

# Restricciones globales
W_MAX = 150
V_MAX = 1.5
B_MAX = 10_000

PERSONAS = 2
DIAS = 5


def run_ga(config, seed=0):
    random.seed(seed)
    POP = config["POPULATION_SIZE"]
    NUM_GEN = config["NUM_GENERATIONS"]
    TOURN = config["TOURNAMENT_SIZE"]
    PMUT = config["MUTATION_RATE"]
    ELIT = config["ELITISM_SIZE"]
    NUM_GENES = config["NUM_GENES"]

    poblacion = generacion(POP, NUM_GENES)
    fitness_values = [fitness(ind, x) for ind in poblacion]

    best_history = []
    for gen in range(NUM_GEN):
        # Selección por torneo
        padres = [torneo_gen(poblacion, fitness_values, TOURN) for _ in range(POP)]

        # Cruce
        hijos = []
        while len(padres) >= 2:
            p1, p2 = random.sample(padres, 2)
            hijos.append(cruce(p1, p2))
            padres.remove(p1)
            padres.remove(p2)

        # Mutación
        hijos_mutados = [mutacion(h, PMUT) for h in hijos]

        # Elitismo y reemplazo
        poblacion = elitismo(poblacion, hijos_mutados, fitness_values, x, ELIT)
        fitness_values = [fitness(ind, x) for ind in poblacion]

        # registrar mejor de la generación
        best_idx = max(range(len(poblacion)), key=lambda i: fitness_values[i])
        best_history.append(fitness_values[best_idx])

    # Resultado final
    best_idx = max(range(len(poblacion)), key=lambda i: fitness_values[i])
    best_crom = poblacion[best_idx]
    best_fit = fitness_values[best_idx]
    best_sol = decode_chromosome(best_crom, x)

    # métricas de recursos
    weight = best_sol["weight"]
    volume = best_sol["volume"]
    cost = best_sol["cost"]

    min_agua = PERSONAS * DIAS * 3 // 10
    min_comida = PERSONAS * DIAS * 2 // 10

    water = best_sol["water"]
    food = best_sol["food"]

    res = {
        "best_fitness": best_fit,
        "weight": weight,
        "volume": volume,
        "cost": cost,
        "weight_pct": weight / W_MAX * 100,
        "volume_pct": volume / V_MAX * 100,
        "cost_pct": cost / B_MAX * 100,
        "water": water,
        "food": food,
        "water_pct_of_min": min(100, water / (min_agua if min_agua > 0 else 1) * 100),
        "food_pct_of_min": min(100, food / (min_comida if min_comida > 0 else 1) * 100),
        "best_solution": best_sol,
        "best_history": best_history,
    }
    return res


def save_convergence(history, filename, title="Convergencia de fitness"):
    plt.figure()
    plt.plot(range(1, len(history) + 1), history, marker="o")
    plt.title(title)
    plt.xlabel("Generación")
    plt.ylabel("Mejor fitness")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(filename)
    plt.close()


def summarize_side_by_side(r1, r2):
    # Print simple comparison
    metrics = [
        ("Mejor fitness", "best_fitness"),
        ("Peso (kg)", "weight"),
        ("Volumen (m3)", "volume"),
        ("Costo (USD)", "cost"),
        ("% Peso usado", "weight_pct"),
        ("% Volumen usado", "volume_pct"),
        ("% Presupuesto usado", "cost_pct"),
        ("Agua (u)", "water"),
        ("Comida (u)", "food"),
        ("% Agua vs min", "water_pct_of_min"),
        ("% Comida vs min", "food_pct_of_min"),
    ]

    print("\nComparación lado a lado:\n")
    print(f"{'Metric':<25}{'Set1':>12}{'Set2':>12}")
    print("-" * 50)
    for label, key in metrics:
        v1 = r1.get(key)
        v2 = r2.get(key)
        if isinstance(v1, float):
            print(f"{label:<25}{v1:12.3f}{v2:12.3f}")
        else:
            print(f"{label:<25}{str(v1):>12}{str(v2):>12}")

    # mostrar ítems llevados (nombrar los que valen 1 o cantidades)
    def items_list(sol):
        items = []
        for k, v in sol.items():
            if k in ["weight", "volume", "cost"]:
                continue
            if v == 1:
                items.append(k)
            if k in ["water", "food"] and v > 1:
                items.append(f"{k}={v}")
        return items

    print("\nItems Set1:", ", ".join(items_list(r1["best_solution"])))
    print("Items Set2:", ", ".join(items_list(r2["best_solution"])))


if __name__ == "__main__":
    cfg1 = {
        "POPULATION_SIZE": params.POPULATION_SIZE_1,
        "NUM_GENERATIONS": params.NUM_GENERATIONS_1,
        "TOURNAMENT_SIZE": params.TOURNAMENT_SIZE_1,
        "MUTATION_RATE": params.MUTATION_RATE_1,
        "ELITISM_SIZE": params.ELITISM_SIZE_1,
        "NUM_GENES": params.NUM_GENES_1,
    }

    cfg2 = {
        "POPULATION_SIZE": params.POPULATION_SIZE_2,
        "NUM_GENERATIONS": params.NUM_GENERATIONS_2,
        "TOURNAMENT_SIZE": params.TOURNAMENT_SIZE_2,
        "MUTATION_RATE": params.MUTATION_RATE_2,
        "ELITISM_SIZE": params.ELITISM_SIZE_2,
        "NUM_GENES": params.NUM_GENES_2,
    }

    print("Ejecutando Set 1...")
    r1 = run_ga(cfg1, seed=42)
    print("Ejecutando Set 2...")
    r2 = run_ga(cfg2, seed=99)

    summarize_side_by_side(r1, r2)
    # guardar gráficas
    save_convergence(r1["best_history"], "convergence_set1.png", "Convergencia Set 1")
    save_convergence(r2["best_history"], "convergence_set2.png", "Convergencia Set 2")
    print("Gráficas guardadas: convergence_set1.png, convergence_set2.png")
