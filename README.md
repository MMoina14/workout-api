# Workout Tracker API

## Description

A RESTful backend API for a personal trainer's workout tracking application. Built with **Flask**, **SQLAlchemy**, and **Marshmallow**, the API lets trainers create reusable exercises, build dated workouts, and attach exercises to those workouts along with sets, reps, and duration data. All data is validated at three levels: the database (table constraints), the ORM (model validations), and the API boundary (schema validations).

---

## Installation

### Prerequisites
- Python 3.8.13+
- [Pipenv](https://pipenv.pypa.io/en/latest/)

### Steps

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd workout-api

# 2. Install Python dependencies
pipenv install

# 3. Activate the virtual environment
pipenv shell

# 4. Move into the server directory — all Flask commands run from here
cd server

# 5. Initialize the database migrations folder
flask db init

# 6. Generate the first migration from your models
flask db migrate -m "initial schema"

# 7. Apply the migration to create the tables
flask db upgrade head

# 8. Seed the database with sample data
python seed.py
```

---

## Running the Server

```bash
# From the server/ directory, with the pipenv shell active:
python app.py
# Server starts at http://localhost:5555

# Alternatively:
flask run --port=5555
```

---

## API Endpoints

### Workouts

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/workouts` | List every workout. Each workout includes its associated exercises (id, name, category, equipment_needed) and the full `workout_exercises` details (reps, sets, duration_seconds). |
| `GET` | `/workouts/<id>` | Fetch a single workout by ID, including all nested exercise and workout_exercise data. Returns `404` if not found. |
| `POST` | `/workouts` | Create a new workout. Returns the created workout as JSON with status `201`. |
| `DELETE` | `/workouts/<id>` | Delete a workout by ID. Associated `WorkoutExercise` records are removed automatically via cascade. Returns `404` if not found. |

**POST `/workouts` — Request Body**
```json
{
  "date": "2025-03-01",
  "duration_minutes": 45,
  "notes": "Optional free-text notes"
}
```

---

### Exercises

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/exercises` | List every exercise, including nested workout_exercise data. |
| `GET` | `/exercises/<id>` | Fetch a single exercise by ID, including all workouts it belongs to. Returns `404` if not found. |
| `POST` | `/exercises` | Create a new exercise. Returns the created exercise as JSON with status `201`. |
| `DELETE` | `/exercises/<id>` | Delete an exercise by ID. Associated `WorkoutExercise` records are removed automatically via cascade. Returns `404` if not found. |

**POST `/exercises` — Request Body**
```json
{
  "name": "Deadlift",
  "category": "strength",
  "equipment_needed": true
}
```

Valid `category` values: `strength`, `cardio`, `flexibility`, `balance`, `hiit`, `other`

---

### WorkoutExercises (Join Table)

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` | Add an exercise to a workout. Supply optional `reps`, `sets`, and/or `duration_seconds`. The same exercise cannot be added to the same workout twice (returns `422`). Returns `404` if either resource is not found. |

**POST Body (all fields optional)**
```json
{
  "reps": 10,
  "sets": 3,
  "duration_seconds": null
}
```

---

## Validations

### Table Constraints (Database Level)
| Model | Constraint | Detail |
|-------|-----------|--------|
| `Exercise` | `NOT NULL` on `name` | Name is always required |
| `Exercise` | `UNIQUE` on `name` | No two exercises can share the same name |
| `Exercise` | `NOT NULL` on `category` | Category is always required |
| `Workout` | `NOT NULL` on `date` | Date is always required |
| `Workout` | `NOT NULL` on `duration_minutes` | Duration is always required |
| `WorkoutExercise` | `UNIQUE(workout_id, exercise_id)` | An exercise can appear only once per workout |
| `WorkoutExercise` | `CHECK reps > 0` | Reps must be positive if provided |
| `WorkoutExercise` | `CHECK sets > 0` | Sets must be positive if provided |
| `WorkoutExercise` | `CHECK duration_seconds > 0` | Duration must be positive if provided |

### Model Validations (SQLAlchemy `@validates`)
- **Exercise.name** — must be ≥ 2 characters after stripping whitespace
- **Exercise.category** — must be one of the allowed category strings
- **Workout.duration_minutes** — must be between 1 and 600
- **Workout.date** — cannot be None
- **WorkoutExercise.reps / sets / duration_seconds** — must be positive integers when provided

### Schema Validations (Marshmallow)
- **ExerciseSchema.name** — required, length 2–100
- **ExerciseSchema.category** — required, must be one of the six allowed values
- **WorkoutSchema.date** — required, must be a valid date string
- **WorkoutSchema.duration_minutes** — required, range 1–600
- **WorkoutExerciseSchema.reps / sets / duration_seconds** — must be positive integers when provided

---

## Flask Shell — Verifying Relationships

```bash
cd server
flask shell

>>> from models import *
>>> Workout.query.first().exercises          # exercises via association
>>> Workout.query.first().workout_exercises  # join records with reps/sets
>>> Exercise.query.first().workouts          # workouts via association
>>> Exercise.query.first().workout_exercises # join records
```