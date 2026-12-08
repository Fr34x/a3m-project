import json
import random
from pathlib import Path


try:
    from .local_search import Powerplant, local_search
except ImportError:
    from local_search import Powerplant, local_search

def time_stamp(N):
    return [0 for _ in range(N)]

def parse_dat(filename):
    with open(filename, encoding="utf-8") as file:
        statements = file.read().split(";")

    data = {}
    for statement in statements:
        if not statement.strip():
            continue

        name, value = statement.split("=", 1)
        name = name.strip()
        value = value.strip()

        if name in ("P", "E"):
            if not (value.startswith("[") and value.endswith("]")):
                raise ValueError(f"{name} must be enclosed in brackets")
            data[name] = [int(number) for number in value[1:-1].split()]
        else:
            data[name] = int(value)

    if len(data["P"]) != data["N"] or len(data["E"]) != data["N"]:
        raise ValueError("P and E must each contain N values")

    return data["N"], data["L"], data["U"], data["P"], data["E"], data["T"]


class Problem:
    def _ratio_of_arrays(self):
        # Avoid division by zero and regularize individual scores.
        return [(i, p / (e + 0.5)) for i, (p, e) in enumerate(zip(self.P, self.E))]

    def __init__(self, time_stamps, L, U, P, E, T):
        self.time_stamp = time_stamps
        self.L = L
        self.U = U
        self.P = P
        self.E = E
        self.T = T
        self.ratios = self._ratio_of_arrays()
        self.sorted_ratios = sorted(
            self.ratios, key=lambda item: item[1], reverse=True
        )
        self.used_indexes = {}

    def _is_candidate(self, idx):
        stamp = self.time_stamp
        n = len(stamp)

        if not 0 <= idx < n or stamp[idx] == 1:
            return None, None, False

        left = right = idx

        while left > 0 and idx - left + 1 < self.U and stamp[left - 1] == 0:
            left -= 1

        while right < n - 1 and right - idx + 1 < self.U and stamp[right + 1] == 0:
            right += 1

        # Leave one zero between the new run and any existing run.
        if left > 0 and stamp[left - 1] == 1:
            left += 1
        if right < n - 1 and stamp[right + 1] == 1:
            right -= 1

        is_candidate = left <= idx <= right and right - left + 1 >= self.L
        return left, right, is_candidate

    def _possible_ranges(self, idx, left, right, is_candidate):
        if not is_candidate:
            return []

        ranges = []
        max_length = min(self.U, right - left + 1)

        for length in range(self.L, max_length + 1):
            first_start = max(left, idx - length + 1)
            last_start = min(idx, right - length + 1)

            for start in range(first_start, last_start + 1):
                end = start + length - 1
                ranges.append((start, end))

        return ranges

    def _moves_at(self, idx):
        stamp = self.time_stamp
        left_on = idx > 0 and stamp[idx - 1] == 1
        right_on = idx + 1 < len(stamp) and stamp[idx + 1] == 1

        # Keep the separator between two existing runs.
        if left_on and right_on:
            return []

        if left_on or right_on:
            # Walk along the existing run to count its length.
            step = -1 if left_on else 1
            length = 1  # Includes the slot we want to add.
            j = idx + step

            while 0 <= j < len(stamp) and stamp[j] == 1:
                length += 1
                j += step

            return [(idx, idx)] if length <= self.U else []

        # Neither neighbor is on, so try starting a new run as before.
        left, right, ok = self._is_candidate(idx)
        return self._possible_ranges(idx, left, right, ok)


    def iterate(self, alpha=0.3):
        # Count current profit.
        profit = sum(p for p, on in zip(self.P, self.time_stamp) if on == 1)

        while profit < self.T:
            # Collect all valid candidate moves across unused slots.
            candidates = set()
            for idx in range(len(self.time_stamp)):
                if self.time_stamp[idx] == 1:
                    continue

                for move in self._moves_at(idx):
                    candidates.add(move)

            if not candidates:
                raise ValueError(
                    f"No hay movimientos válidos. "
                    f"Beneficio {profit}, objetivo {self.T}."
                )

            # Score each candidate move q(c) and build the value-based RCL.
            scored_moves = []
            for start, end in sorted(candidates):
                range_profit = sum(self.P[start:end + 1])
                range_energy = sum(self.E[start:end + 1])
                score = range_profit / (range_energy + 0.1)
                scored_moves.append(((start, end), score))

            q_min = min(score for _, score in scored_moves)
            q_max = max(score for _, score in scored_moves)
            threshold = (1.0 - alpha) * q_max + alpha * q_min
            rcl = [move for move, score in scored_moves if score >= threshold]
            if not rcl:
                rcl = [move for move, score in scored_moves if score == q_max]

            # Pick one move at random from the RCL.
            start, end = random.choice(rcl)

            # Apply the selected range and update profit.
            for i in range(start, end + 1):
                self.time_stamp[i] = 1
                #print(self.time_stamp)
                self.used_indexes[i] = True
                profit += self.P[i]

        return profit


def grasp(N, L, U, P, E, T, alpha=0.3, max_iterations=100):
    powerplant = Powerplant(L=L, U=U, P=P, E=E, T=T)
    best_solution = None
    best_profit = None
    best_energy = None

    for _ in range(max_iterations):
        problema = Problem(time_stamp(N), L, U, P, E, T)
        try:
            problema.iterate(alpha=alpha)
        except ValueError:
            continue
        
        solution = problema.time_stamp
        #solution = local_search(powerplant, problema.time_stamp)
        if not powerplant.is_feasable(solution):
            continue

        energy = powerplant.get_energy_consumption_from_solution(solution)
        if best_energy is None or energy < best_energy:
            best_solution = solution
            best_profit = powerplant.get_profit_from_solution(solution)
            best_energy = energy

    if best_solution is None:
        raise ValueError("GRASP no encontró ninguna solución factible.")

    return best_solution, best_profit, best_energy


if __name__ == "__main__":

    random.seed(42)

    min_alpha = 0.00
    alpha = min_alpha
    max_alpha = 1
    increase_factor = 0.05

    results = {}

    while alpha <= max_alpha:


        folder = Path("instances/instances_10_to_500_difficult_L_half_N")
        files = [path for path in folder.glob("instance_N_*.dat")]
        solutions = {}

        for path in sorted(files, key=lambda p: int(p.stem.split("_")[-1])):
            N, L, U, P, E, T = parse_dat(path)

            print(f"\n--- {path.name} ---")

            try:
                solution, profit, energy = grasp(N, L, U, P, E, T, alpha=alpha, max_iterations=100)

            except ValueError as error:
                print(error)
                continue

            print("RESULTADO:", solution)
            print("PROFIT:", profit)
            print("ENERGY:", energy)

            solutions[path.name] = {
                    "instance": path.name,
                    "N": N,
                    "L": L,
                    "U": U,
                    "P": P,
                    "E": E,
                    "T": T,
                    "solution": solution,
                    "profit": profit,
                    "energy": energy,
                }

        results[alpha] = solutions
        alpha += increase_factor

    results_path = folder / "grasp_results.json"
    with open(results_path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2)


# now we count the total energy for each alpha, targeting the alphas that have the least energy total 
    import json

    with open("instances/instances_10_to_500_difficult_L_half_N/grasp_results.json") as f:
        results = json.load(f)

    instance_names = set()
    for solutions in results.values():
        instance_names.update(solutions.keys())

    totals = {}
    for alpha, solutions in results.items():
        if solutions and solutions.keys() == instance_names:
            totals[alpha] = sum(s["energy"] for s in solutions.values())

    if totals:
        print(totals)
        best_energy = min(totals.values())
        print("Lowest total energy:", best_energy)

        for alpha, energy in totals.items():
            if energy == best_energy:
                print(f"Best alpha: {float(alpha):.2f}")
    else:
        print("No alpha solved all instances recorded")