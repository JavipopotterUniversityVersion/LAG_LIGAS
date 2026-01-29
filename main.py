import csv
import json
import itertools
import random
import os
import sys

def load_config(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)["games"]

REGISTRY_FILE = "registry.json"
GAME_CONFIGS = load_config("config.json")

def load_players(csv_path):
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [row["nombre"] for row in reader]

def load_registry():
    if not os.path.exists(REGISTRY_FILE):
        return set()

    with open(REGISTRY_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
        return {tuple(match) for match in data.get("played_matches", [])}


def save_registry(played_matches):
    with open(REGISTRY_FILE, "w", encoding="utf-8") as f:
        json.dump(
            {"played_matches": [list(m) for m in sorted(played_matches)]},
            f,
            indent=2,
            ensure_ascii=False,
        )


def save_matches(game, matches, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "game": game,
                "matches": [list(m) for m in matches],
            },
            f,
            indent=2,
            ensure_ascii=False,
        )


def generate_unique_matches(players, match_size, registry):
    remaining_players = players.copy()
    random.shuffle(remaining_players)

    matches = []

    while remaining_players:
        if len(remaining_players) >= match_size:
            candidate_players = remaining_players[:match_size]
        else:
            candidate_players = remaining_players[:]

        match = tuple(sorted(candidate_players))

        if match in registry:
            random.shuffle(remaining_players)
            if len(remaining_players) < match_size:
                break
            continue

        matches.append(match)

        for p in candidate_players:
            remaining_players.remove(p)

    return matches


def elegir_juego():
    print("\n[>] Juegos disponibles:")
    juegos = list(GAME_CONFIGS.keys())

    for i, j in enumerate(juegos, 1):
        print(f"{i}. {j}")

    idx = int(input("Elige juego: ")) - 1
    return juegos[idx]


def random_game_option():
    juego = random.choice(list(GAME_CONFIGS.keys()))
    print(f"\n[*] Juego aleatorio: {juego}")
    return juego


def generate_matches_option():
    juego = elegir_juego()
    config = GAME_CONFIGS[juego]

    players = load_players(config["players_file"])
    registry = load_registry()

    matches = generate_unique_matches(
        players,
        config["n_players"],
        registry,
    )

    if not matches:
        print("[X] No quedan encuentros únicos posibles :-(")
        return

    save_matches(juego, matches, config["matches_file"])

    for m in matches:
        registry.add(m)

    save_registry(registry)

    print("\n[OK] Encuentros creados:")
    for m in matches:
        print(" ", m)


def view_game_matches_option():
    juego = elegir_juego()
    path = GAME_CONFIGS[juego]["matches_file"]

    if not os.path.exists(path):
        print("[ ] Aún no hay encuentros para este juego")
        return

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"\n[LIST] Encuentros de {juego}:")
    for m in data["matches"]:
        print(" ", m)


def main():
    while True:
        print("\n========================")
        print("Gestor de partidas ¿;")
        print("========================")
        print("1. Elegir juego aleatorio")
        print("2. Generar encuentros únicos")
        print("3. Ver encuentros por juego")
        print("4. Salir")

        opcion = input("Selecciona opción: ")

        if opcion == "1":
            random_game_option()
        elif opcion == "2":
            generate_matches_option()
        elif opcion == "3":
            view_game_matches_option()
        elif opcion == "4":
            print("Bye bye :-P")
            break
        else:
            print("[!] Eso no vale, gatita >:3")


if __name__ == "__main__":
    main()
