import random
import math

# ============================================================
# CUCKOO SEARCH ALGORITHM
# UNIVERSITY EXAMINATION TIMETABLE SCHEDULING
# ============================================================

# -------------------- INPUT SECTION -------------------------

print("\n===== UNIVERSITY EXAM TIMETABLE SCHEDULING =====")

# Subjects and student strengths
subject_names = input(
    "\nEnter subject codes (comma separated): "
).upper().split(",")

strengths = list(map(
    int,
    input("Enter respective student strengths: ").split(",")
))

if len(subject_names) != len(strengths):
    print("Error: Number of subjects and strengths must match.")
    exit()

subjects = {}

for i in range(len(subject_names)):
    subjects[subject_names[i].strip()] = strengths[i]


# Examination dates
exam_dates = input(
    "\nEnter exam dates (comma separated): "
).split(",")

exam_dates = [date.strip() for date in exam_dates]


# Halls and capacities
room_names = input(
    "\nEnter hall names (comma separated): "
).split(",")

capacities = list(map(
    int,
    input("Enter respective hall capacities: ").split(",")
))

if len(room_names) != len(capacities):
    print("Error: Number of halls and capacities must match.")
    exit()

rooms = {}

for i in range(len(room_names)):
    rooms[room_names[i].strip()] = capacities[i]


# Fixed examination slots
slots = [
    "10:00 AM - 11:30 AM",
    "02:00 PM - 03:30 PM"
]


# -------------------- VALIDATION ----------------------------

if not subjects:
    print("Error: No subjects entered.")
    exit()

if not exam_dates:
    print("Error: No examination dates entered.")
    exit()

if not rooms:
    print("Error: No halls entered.")
    exit()

if any(strength <= 0 for strength in subjects.values()):
    print("Error: Student strength must be positive.")
    exit()

if any(capacity <= 0 for capacity in rooms.values()):
    print("Error: Hall capacity must be positive.")
    exit()


# -------------------- CSA PARAMETERS ------------------------

NESTS = 25
MAX_ITERATIONS = 300
PA = 0.25

subject_list = list(subjects.keys())

all_time_slots = [
    (date, slot)
    for date in exam_dates
    for slot in slots
]


# -------------------- ROOM ALLOCATION -----------------------

def allocate_rooms(subject, occupied_rooms):
    """
    Allocate one or more halls for a subject.

    Halls already occupied in the same date and slot
    cannot be used again.
    """

    required_students = subjects[subject]

    available_rooms = [
        (name, capacity)
        for name, capacity in rooms.items()
        if name not in occupied_rooms
    ]

    # Largest capacity halls first
    available_rooms.sort(
        key=lambda x: x[1],
        reverse=True
    )

    allocated = []
    total_capacity = 0

    for room_name, capacity in available_rooms:
        allocated.append((room_name, capacity))
        total_capacity += capacity

        if total_capacity >= required_students:
            return allocated

    # Not enough capacity in available halls
    return None


# -------------------- TIMETABLE DECODING --------------------

def decode_timetable(nest):
    """
    Convert nest representation into a timetable.

    Each subject is assigned a date and slot.
    Halls are then allocated for each subject.
    """

    timetable = {}
    occupied = {}

    # Schedule larger subjects first
    ordered_subjects = sorted(
        subject_list,
        key=lambda s: subjects[s],
        reverse=True
    )

    for subject in ordered_subjects:

        slot_index = nest[subject]

        date, slot = all_time_slots[slot_index]

        key = (date, slot)

        if key not in occupied:
            occupied[key] = set()

        hall_allocation = allocate_rooms(
            subject,
            occupied[key]
        )

        if hall_allocation is None:
            return None

        timetable[subject] = {
            "date": date,
            "slot": slot,
            "halls": hall_allocation
        }

        for hall, capacity in hall_allocation:
            occupied[key].add(hall)

    return timetable


# -------------------- FITNESS FUNCTION ----------------------

def fitness(nest):
    """
    Lower fitness is better.

    Penalties:
    1. Number of halls used
    2. Unused seating capacity
    3. Imbalanced examination distribution
    """

    timetable = decode_timetable(nest)

    if timetable is None:
        return 100000

    penalty = 0

    date_count = {date: 0 for date in exam_dates}
    slot_count = {slot: 0 for slot in slots}

    for subject, details in timetable.items():

        date = details["date"]
        slot = details["slot"]
        halls = details["halls"]

        date_count[date] += 1
        slot_count[slot] += 1

        total_capacity = sum(
            capacity for hall, capacity in halls
        )

        total_students = subjects[subject]

        unused_capacity = total_capacity - total_students

        # Penalize excessive unused seating
        penalty += unused_capacity * 0.2

        # Penalize using too many halls for one subject
        penalty += len(halls) * 10

    # Encourage balanced distribution across dates
    date_values = list(date_count.values())

    if date_values:
        average = sum(date_values) / len(date_values)

        for value in date_values:
            penalty += abs(value - average) * 5

    # Encourage balanced distribution across slots
    slot_values = list(slot_count.values())

    if slot_values:
        average = sum(slot_values) / len(slot_values)

        for value in slot_values:
            penalty += abs(value - average) * 3

    return penalty


# -------------------- INITIAL NEST GENERATION ---------------

def generate_nest():
    """
    Each subject gets a random date and time slot.
    """

    nest = {}

    for subject in subject_list:
        nest[subject] = random.randint(
            0,
            len(all_time_slots) - 1
        )

    return nest


# -------------------- LEVY FLIGHT ---------------------------

def levy_flight(nest):
    """
    Generate a new solution by modifying
    some subject examination slots.
    """

    new_nest = nest.copy()

    step_size = random.randint(1, 3)

    for subject in subject_list:

        if random.random() < 0.5:

            current = nest[subject]

            new_position = (
                current + random.randint(-step_size, step_size)
            ) % len(all_time_slots)

            new_nest[subject] = new_position

    return new_nest


# -------------------- CUCKOO SEARCH -------------------------

def cuckoo_search():

    nests = [
        generate_nest()
        for _ in range(NESTS)
    ]

    best_nest = min(
        nests,
        key=fitness
    )

    best_fitness = fitness(best_nest)

    print("\nRunning Cuckoo Search...\n")

    for iteration in range(MAX_ITERATIONS):

        # Generate a new solution using Levy flight
        new_nest = levy_flight(
            random.choice(nests)
        )

        # Select a random nest
        random_index = random.randint(
            0,
            NESTS - 1
        )

        # Replace nest if the new solution is better
        if fitness(new_nest) < fitness(nests[random_index]):
            nests[random_index] = new_nest

        # Abandon a fraction of the worst nests
        nests.sort(key=fitness)

        abandon_count = int(PA * NESTS)

        for i in range(
            NESTS - abandon_count,
            NESTS
        ):
            nests[i] = generate_nest()

        # Update best solution
        current_best = min(
            nests,
            key=fitness
        )

        current_fitness = fitness(current_best)

        if current_fitness < best_fitness:
            best_nest = current_best.copy()
            best_fitness = current_fitness

    return best_nest


# -------------------- DISPLAY TIMETABLE ---------------------

def display_timetable(best_nest):

    timetable = decode_timetable(best_nest)

    if timetable is None:
        print("\nNo feasible timetable could be generated.")
        print("Try adding more halls or examination slots.")
        return

    print("\n\n========== FINAL EXAMINATION TIMETABLE ==========")

    for date in exam_dates:

        print("\nDate:", date)
        print("-" * 60)

        for slot in slots:

            print("\nTime:", slot)

            scheduled = False

            for subject, details in timetable.items():

                if details["date"] == date and details["slot"] == slot:

                    scheduled = True

                    print(
                        "\nSubject:",
                        subject,
                        "| Students:",
                        subjects[subject]
                    )

                    print("Halls:")

                    for hall, capacity in details["halls"]:

                        print(
                            "  Hall:",
                            hall,
                            "| Capacity:",
                            capacity
                        )

            if not scheduled:
                print("  No examination scheduled.")

    print("\n=================================================")
    print("Best Fitness:", fitness(best_nest))


# -------------------- MAIN PROGRAM --------------------------

best_solution = cuckoo_search()

display_timetable(best_solution)