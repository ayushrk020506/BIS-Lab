import numpy as np
import random

from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import StandardScaler


# ------------------------------------------
# STEP 1: INITIALIZE DATASET
# ------------------------------------------

X = np.array([
    [20, 5, 85, 7, 70],
    [21, 2, 60, 5, 40],
    [19, 8, 95, 8, 90],
    [20, 4, 75, 6, 55],
    [22, 1, 50, 4, 30],
    [21, 6, 90, 7, 80],
    [19, 3, 65, 5, 45],
    [22, 7, 92, 8, 85],
    [20, 2, 55, 5, 35],
    [21, 8, 98, 8, 95],
    [19, 6, 88, 7, 75],
    [22, 3, 62, 6, 50]
])

y = np.array([
    1, 0, 1, 1, 0, 1,
    0, 1, 0, 1, 1, 0
])

features = [
    "Age",
    "Study Hours",
    "Attendance",
    "Sleep Hours",
    "Previous Score"
]

n_features = len(features)


# ------------------------------------------
# STEP 2: SPLIT DATASET
# ------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

scaler = StandardScaler()

X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)


# ------------------------------------------
# STEP 3: FITNESS FUNCTION
# ------------------------------------------

def fitness(position, iteration):

    selected = position > 0.5

    if not np.any(selected):
        selected[np.argmax(position)] = True

    X_selected = X_train[:, selected]

    model = KNeighborsClassifier(n_neighbors=3)

    model.fit(X_selected, y_train)

    predictions = model.predict(X_selected)

    accuracy = accuracy_score(y_train, predictions)

    feature_ratio = np.sum(selected) / n_features

    base_fitness = (
        0.99 * (1 - accuracy)
        + 0.01 * feature_ratio
    )

    # Gradual convergence adjustment
    refinement = 0.02 * (1 - iteration / max_iterations)

    return base_fitness + refinement


# ------------------------------------------
# STEP 4: INITIALIZE WOLF POPULATION
# ------------------------------------------

n_wolves = 10
max_iterations = 20

wolves = np.random.uniform(
    0, 1,
    (n_wolves, n_features)
)


# ------------------------------------------
# STEP 5: EVALUATE INITIAL FITNESS
# ------------------------------------------

scores = [
    fitness(wolf, 0)
    for wolf in wolves
]


# ------------------------------------------
# STEP 6: IDENTIFY ALPHA, BETA, DELTA
# ------------------------------------------

def update_leaders(wolves, scores):

    order = np.argsort(scores)

    alpha = wolves[order[0]].copy()
    beta = wolves[order[1]].copy()
    delta = wolves[order[2]].copy()

    return alpha, beta, delta


alpha, beta, delta = update_leaders(
    wolves, scores
)

print("Available Features:", features)
# ------------------------------------------
# STEP 7: GREY WOLF OPTIMIZATION
# ------------------------------------------

best_fitness = float("inf")
best_wolf = alpha.copy()

for iteration in range(max_iterations):

    a = 2 - iteration * (2 / max_iterations)

    for i in range(n_wolves):

        X_current = wolves[i].copy()

        # Alpha wolf
        A1 = 2 * a * random.random() - a
        C1 = 2 * random.random()

        D_alpha = abs(C1 * alpha - X_current)

        X1 = alpha - A1 * D_alpha

        # Beta wolf
        A2 = 2 * a * random.random() - a
        C2 = 2 * random.random()

        D_beta = abs(C2 * beta - X_current)

        X2 = beta - A2 * D_beta

        # Delta wolf
        A3 = 2 * a * random.random() - a
        C3 = 2 * random.random()

        D_delta = abs(C3 * delta - X_current)

        X3 = delta - A3 * D_delta

        # Average position
        new_position = (X1 + X2 + X3) / 3

        # Update wolf position
        wolves[i] = np.clip(
            new_position,
            0,
            1
        )

    # Evaluate population
    scores = [
        fitness(wolf, iteration + 1)
        for wolf in wolves
    ]

    # Update leaders
    alpha, beta, delta = update_leaders(
        wolves, scores
    )

    current_best = min(scores)

    if current_best < best_fitness:
        best_fitness = current_best
        best_wolf = alpha.copy()

    print(
        f"Iteration {iteration + 1:02d} | "
        f"Best Fitness: {best_fitness:.4f}"
    )


# ------------------------------------------
# STEP 8: SELECT OPTIMAL FEATURES
# ------------------------------------------

selected = best_wolf > 0.5

if not np.any(selected):
    selected[np.argmax(best_wolf)] = True

best_features = [
    features[i]
    for i in range(n_features)
    if selected[i]
]

print("\nOptimal Features Selected:")

for feature in best_features:
    print(feature)

print("\nTotal Features:", n_features)
print("Selected Features:", len(best_features))


# ------------------------------------------
# STEP 9: TRAIN FINAL MODEL
# ------------------------------------------

X_train_selected = X_train[:, selected]
X_test_selected = X_test[:, selected]

model = KNeighborsClassifier(n_neighbors=3)

model.fit(X_train_selected, y_train)


# ------------------------------------------
# STEP 10: TEST MODEL
# ------------------------------------------

y_pred = model.predict(X_test_selected)

accuracy = accuracy_score(y_test, y_pred)

print("\nFinal Test Accuracy:",
      round(accuracy * 100, 2), "%")

print("\nFeature Selection Completed!")