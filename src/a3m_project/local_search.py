from collections.abc import Iterator
from dataclasses import dataclass
import json
from pathlib import Path


@dataclass
class Powerplant:
    L: int
    U: int
    P: list[int]
    E: list[int]
    T: int

    def get_profit_from_solution(self,solution : list[int]) -> int:
        total_profit = 0
        for i in range(len(solution)):
            total_profit += solution[i]*self.P[i]
        return total_profit

    def get_energy_consumption_from_solution(self,solution : list[int]) -> int:
        total_consumption = 0
        for i in range(len(solution)):
            total_consumption += solution[i]*self.E[i]
        return total_consumption

    def is_feasable(self,solution : list[int]) -> bool: # runs in O(N)
        total_profit = 0
        run_counter = 0
        for i in range(len(solution)):
            total_profit += solution[i]*self.P[i]
            if(solution[i] == 1):
                run_counter += 1
                if(run_counter > self.U):
                    return False
            else: # 0
                if run_counter != 0 and run_counter < self.L:
                        return False
                run_counter = 0
        if run_counter != 0 and (run_counter > self.U or run_counter < self.L): # extra check is necessary in case the last entry was 1
            return False

        return total_profit >= self.T

def local_search(powerplant: Powerplant, solution: list[int], improvement_strategy: str = "best") -> list[int] :
    local_optima = solution.copy()
    optimas_profit = powerplant.get_profit_from_solution(local_optima)
    optimas_energy_consumption = powerplant.get_energy_consumption_from_solution(local_optima)

    improved = True;
    while improved:
        improved = False
        for neighbour in get_reassignment_neighbourhood(powerplant,local_optima,optimas_profit):
            if powerplant.get_energy_consumption_from_solution(neighbour) < optimas_energy_consumption:
                local_optima = neighbour
                optimas_profit = powerplant.get_profit_from_solution(local_optima)
                optimas_energy_consumption = powerplant.get_energy_consumption_from_solution(local_optima)
                improved = True
                if improvement_strategy == "first": break

        if not improved:
            for neighbour in get_exchange_neighbourhood(powerplant,local_optima,optimas_profit):
                if powerplant.get_energy_consumption_from_solution(neighbour) < optimas_energy_consumption:
                    local_optima = neighbour
                    optimas_profit = powerplant.get_profit_from_solution(local_optima)
                    optimas_energy_consumption = powerplant.get_energy_consumption_from_solution(local_optima)
                    improved = True
                    if improvement_strategy == "first": break

    return local_optima

# bit-flips from 0 to 1 dont need to be checked, since they cannot improve the solution (they only increase the energy-consumption)
def get_reassignment_neighbourhood(powerplant: Powerplant, solution : list[int], solutions_profit : int) -> Iterator[list[int]]: # in O(N+N)
    runs = _get_runs_from_solution(solution)
    #now we have a list of runs with their respective start and end indices
    for (start_index, end_index) in runs:
        if (end_index - start_index +1) <= powerplant.L:
            continue
        if(solutions_profit - powerplant.P[start_index] >= powerplant.T): #truncate run from the left
            left_truncated = solution.copy()
            left_truncated[start_index] = 0
            yield left_truncated
        if(solutions_profit - powerplant.P[end_index] >= powerplant.T): #truncate run from the right
            right_truncated = solution.copy()
            right_truncated[end_index] = 0
            yield right_truncated

        for cut_idx in range(start_index + powerplant.L, end_index - powerplant.L + 1):
            if solutions_profit - powerplant.P[cut_idx] >= powerplant.T:
                cut_run = solution.copy()
                cut_run[cut_idx] = 0
                yield cut_run


def get_exchange_neighbourhood(powerplant: Powerplant, solution : list[int], solutions_profit : int) -> Iterator[list[int]]:
    runs = _get_runs_from_solution(solution)
    n = len(solution)
    rem_positions = {idx for s, e in runs for idx in (s, e)}
    add_positions = {idx for s, e in runs for idx in (s - 1, e + 1) if 0 <= idx < n}

    for rem_idx in rem_positions:
        for add_idx in add_positions:
            if solutions_profit - powerplant.P[rem_idx] + powerplant.P[add_idx] < powerplant.T:
                continue
            neighbour = solution.copy()
            neighbour[rem_idx] = 0
            neighbour[add_idx] = 1
            if powerplant.is_feasable(neighbour):
                yield neighbour

def _get_runs_from_solution(solution : list[int]) -> list[tuple[int, int]]:
    run_counter = 0
    runs: list[tuple[int, int]] = [] #store all start/end indices of runs
    start_index = 0
    for i in range(len(solution)):
        if(solution[i] == 1):
            run_counter += 1
            if (run_counter == 1):
                start_index = i
        elif(solution[i] == 0):
            if(run_counter != 0):
                runs.append((start_index,i-1))
                run_counter = 0
    if run_counter != 0: # extra check is necessary in case the last entry was 1
        runs.append((start_index,len(solution)-1))
    return runs


if __name__ == "__main__":
    results_path = Path(__file__).resolve().parents[2] / "results.json"
    with open(results_path, encoding="utf-8") as file:
        greedy_results = json.load(file)

    for entry in greedy_results:
        powerplant = Powerplant(
            L=entry["L"],
            U=entry["U"],
            P=entry["P"],
            E=entry["E"],
            T=entry["T"],
        )
        greedy_solution = entry["solution"]
        greedy_profit = entry["profit"]
        greedy_energy = entry["energy"]

        ls_solution = local_search(powerplant, greedy_solution)
        ls_profit = powerplant.get_profit_from_solution(ls_solution)
        ls_energy = powerplant.get_energy_consumption_from_solution(ls_solution)
        feasible = powerplant.is_feasable(ls_solution)

        print(f"\n--- {entry['instance']} ---")
        print(f"GREEDY SOLUTION: {greedy_solution} (profit={greedy_profit}, energy={greedy_energy})")
        print(f"LOCAL SEARCH:    {ls_solution} (profit={ls_profit}, energy={ls_energy}, feasible={feasible})")
        print(f"ENERGY SAVED:    {greedy_energy - ls_energy}")
