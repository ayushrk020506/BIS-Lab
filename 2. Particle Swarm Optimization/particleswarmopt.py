import random

# Cloud resource types
print("\n\nAyush R Kallingal\n1WN24CS057\n")
resources = [
    {"name": "Small",  "cpu": 2,  "ram": 4,  "storage": 50,  "cost": 10},
    {"name": "Medium", "cpu": 4,  "ram": 8,  "storage": 100, "cost": 18},
    {"name": "Large",  "cpu": 8,  "ram": 16, "storage": 200, "cost": 32}
]

# Minimum performance requirements
REQ_CPU = int(input("Enter required CPU: ")) #16
REQ_RAM = int(input("Enter required RAM: ")) #32
REQ_STORAGE = int(input("Enter required Storage: ")) #300

SWARM_SIZE = int(input("Enter Swarm Size: ")) #20
MAX_ITER = int(input("Enter Maximum iterations: ")) #50

w = 0.5
c1 = 1.5
c2 = 1.5


# Fitness function
def fitness(x):
    cpu = sum(x[i] * resources[i]["cpu"] for i in range(3))
    ram = sum(x[i] * resources[i]["ram"] for i in range(3))
    storage = sum(x[i] * resources[i]["storage"] for i in range(3))
    cost = sum(x[i] * resources[i]["cost"] for i in range(3))

    # Penalty for violating requirements
    penalty = 0

    if cpu < REQ_CPU:
        penalty += (REQ_CPU - cpu) * 100

    if ram < REQ_RAM:
        penalty += (REQ_RAM - ram) * 100

    if storage < REQ_STORAGE:
        penalty += (REQ_STORAGE - storage) * 10

    return cost + penalty


# Initialize particles
particles = [
    [random.randint(0, 10) for _ in range(3)]
    for _ in range(SWARM_SIZE)
]

velocities = [
    [random.uniform(-1, 1) for _ in range(3)]
    for _ in range(SWARM_SIZE)
]

pbest = [p[:] for p in particles]
pbest_fitness = [fitness(p) for p in particles]

gbest_index = pbest_fitness.index(min(pbest_fitness))
gbest = pbest[gbest_index][:]


# PSO
for iteration in range(MAX_ITER):

    for i in range(SWARM_SIZE):

        for j in range(3):

            r1 = random.random()
            r2 = random.random()

            velocities[i][j] = (
                w * velocities[i][j]
                + c1 * r1 * (pbest[i][j] - particles[i][j])
                + c2 * r2 * (gbest[j] - particles[i][j])
            )

            particles[i][j] += velocities[i][j]

            # Convert to valid integer resource count
            particles[i][j] = max(0, round(particles[i][j]))

        # Update personal best
        current_fitness = fitness(particles[i])

        if current_fitness < pbest_fitness[i]:
            pbest[i] = particles[i][:]
            pbest_fitness[i] = current_fitness

    # Update global best
    best_index = pbest_fitness.index(min(pbest_fitness))

    if pbest_fitness[best_index] < fitness(gbest):
        gbest = pbest[best_index][:]


# Final allocation
cpu = sum(gbest[i] * resources[i]["cpu"] for i in range(3))
ram = sum(gbest[i] * resources[i]["ram"] for i in range(3))
storage = sum(gbest[i] * resources[i]["storage"] for i in range(3))
cost = sum(gbest[i] * resources[i]["cost"] for i in range(3))


print("\nOptimal Cloud Resource Allocation")
print("---------------------------------")

for i in range(3):
    print(f"{resources[i]['name']} instances : {gbest[i]}")

print("\nTotal Resources:")
print("CPU     :", cpu, "cores")
print("RAM     :", ram, "GB")
print("Storage :", storage, "GB")

print("\nTotal Cost: $", cost)

print("\nPerformance Requirements:")
print("CPU     :", REQ_CPU, "cores")
print("RAM     :", REQ_RAM, "GB")
print("Storage :", REQ_STORAGE, "GB")

if cpu >= REQ_CPU and ram >= REQ_RAM and storage >= REQ_STORAGE:
    print("\nStatus: Requirements Satisfied\n\n")
else:
    print("\nStatus: Requirements Not Satisfied\n\n")