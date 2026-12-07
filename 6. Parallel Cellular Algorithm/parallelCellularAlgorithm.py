# Parallel Cellular Algorithm for Traffic Signal Optimization

# Get user input
n = int(input("Enter number of intersections: "))

traffic = list(map(int, input("Enter traffic densities (comma separated): ").split(",")))

# Initialize signal durations
signals = [30] * n

iterations = int(input("Enter number of iterations: "))

print("\nInitial Traffic Density:", traffic)
print("Initial Signal Durations:", signals)

# Parallel Cellular Algorithm
for iteration in range(iterations):

    new_signals = signals.copy()

    for i in range(n):

        # Identify neighboring cells
        neighbors = []

        if i > 0:
            neighbors.append(traffic[i-1])

        if i < n-1:
            neighbors.append(traffic[i+1])

        # Calculate average neighboring traffic
        if neighbors:
            avg = sum(neighbors) / len(neighbors)
        else:
            avg = traffic[i]

        # Calculate traffic pressure
        pressure = (traffic[i] + avg) / 2

        # Update signal duration
        new_signals[i] = max(10, min(90, int(pressure * 0.6)))

    # Update all cells simultaneously
    signals = new_signals

    print(f"\nIteration {iteration+1}")
    print("Traffic Density:", traffic)
    print("Signal Durations:", signals)

    # Simulate reduction in traffic
    traffic = [
        max(0, traffic[i] - signals[i] // 5)
        for i in range(n)
    ]

# Display final result
# Display final result
print("\n========== FINAL RESULT ==========")

print("Intersection | Remaining Traffic | Green Signal")
for i in range(n):
    print(f"{i+1}\t\t{traffic[i]}\t\t{signals[i]} sec")