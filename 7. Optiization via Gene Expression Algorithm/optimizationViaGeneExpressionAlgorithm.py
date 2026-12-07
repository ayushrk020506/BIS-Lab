
import random

# Get user input
# Get user input
n = int(input("Enter number of features: "))

features = []
importance = []

print("Enter feature name and importance score (name,score):")

for i in range(n):
    name, score = input().split(",")

    features.append(name.strip())
    importance.append(float(score.strip()))

max_features = int(input("Enter maximum number of features to select: "))
generations = int(input("Enter number of generations: "))

# Initialize GEA parameters
population_size = 10
mutation_rate = 0.1

# Generate random binary chromosomes
# 1 = Feature selected, 0 = Feature not selected
population = [
    [random.randint(0, 1) for j in range(n)]
    for i in range(population_size)
]

# Gene Expression: Decode chromosome into selected features
def gene_expression(chromosome):
    return [
        features[i]
        for i in range(n)
        if chromosome[i] == 1
    ]

# Fitness function
def fitness(chromosome):
    selected = sum(chromosome)

    if selected == 0 or selected > max_features:
        return 0

    return sum(
        importance[i] * chromosome[i]
        for i in range(n)
    )

# GEA Optimization
for generation in range(generations):

    # Evaluate fitness
    population.sort(key=fitness, reverse=True)

    # Selection
    new_population = [population[0][:]]

    while len(new_population) < population_size:

        parent1 = random.choice(population[:5])
        parent2 = random.choice(population[:5])

        # Crossover
        point = random.randint(1, n - 1) if n > 1 else 0

        child = parent1[:point] + parent2[point:]

        # Mutation
        for i in range(n):
            if random.random() < mutation_rate:
                child[i] = 1 - child[i]

        new_population.append(child)

    population = new_population
    if(generation + 1) % 10 == 0 or generation == generations - 1:
        print("Generation", generation + 1,
              "Best Fitness:", fitness(max(population, key=fitness)))

# Find best chromosome
best = max(population, key=fitness)

# Gene Expression
selected_features = gene_expression(best)

# Display optimized output
print("\n========== OPTIMIZED FEATURE SELECTION ==========")

print("Selected Features:", selected_features)
print("Total Features:", n)
print("Selected Features Count:", len(selected_features))
print("Best Fitness Score:", fitness(best))

print("\nFeature Selection Completed!")