import math
import random
import sys
from pathlib import Path


def generate_instance(N, directory, name):
    
    L = random.randint(1, math.ceil(N/2))
    U = random.randint(L, N)
    P = [random.randint(0, 10) for _ in range(N)]
    E = [random.randint(0, 10) for _ in range(N)]


# to calculate a feasible min p, we iterate over N making possible runs of 1s (leaving a 0 between them, 
# this is the length +1)
# then count its profit, and use a 60% of the final profit
    profit = 0
    i = 0
    while N - i >= L:
        length = random.randint(L, min(U, N - i)) 
        profit += sum(P[i:i+length])
        i += length + 1
    #T = math.ceil(0.6 * profit)
    T = math.ceil(0.8 * (profit*1.2))


    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / (name if name.endswith(".dat") else name + ".dat")
    with path.open("w", encoding="utf-8") as f:
        f.write(f"N = {N};\nL = {L};\nU = {U};\nT = {T};\n\n")
        f.write("P = [ " + " ".join(map(str, P)) + " ];\n")
        f.write("E = [ " + " ".join(map(str, E)) + " ];\n")
    return path



if __name__ == "__main__":

    #print(generate_instance(10, "/Users/antonio/upc/ammm/a3m-project/src/a3m_project", "instance_N_10"))

    #if we want ingreasing size

    def increasing_size_generator(min_size, max_size, increase_factor, directory, name):
        i = min_size
        while i <= max_size:
            generate_instance(i, directory, name+f"{i}")
            i += increase_factor
            

    min_size = 50
    max_size = 500
    increase_factor = 50
    directory = "instances/instances_10_to_500_difficult_L_half_N/"
    name = "instance_N_"

    increasing_size_generator(min_size, max_size, increase_factor, directory, name)

