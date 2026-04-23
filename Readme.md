# Workout Tracker API

A RESTful backend API for a workout tracking application used by personal trainers. Built with Flask, SQLAlchemy, and Marshmallow.

## Description

This API allows trainers to manage reusable exercises and workout sessions. Each workout can include multiple exercises with associated sets, reps, and duration data tracked via a join table (`WorkoutExercises`).

## Installation

**Prerequisites:** Python 3.8.13+, Pipenv, Git

```bash
# 1. Clone the repository
git clone repo
cd workout-tracker-api

# 2. Install dependencies
pipenv install

# 3. Activate the virtual environment
pipenv shell

# 4. Navigate to the server directory
cd server

# 5. Initialize and migrate the database
flask db init
flask db migrate -m "initial migration"
flask db upgrade head

# 6. Seed the database with sample data
python seed.py
```

## Running the App

```bash
# From the server/ directory with pipenv shell active:
flask run --port 5555

# Or:
python app.py
```

The API will be available at `http://localhost:5555`.

## API Endpoints

### Workouts

| Method | Endpoint           | Description                                                       |
| ------ | ------------------ | ----------------------------------------------------------------- |
| GET    | `/workouts`      | List all workouts                                                 |
| GET    | `/workouts/<id>` | Get a single workout with its exercises and set/rep/duration data |
| POST   | `/workouts`      | Create a new workout                                              |
| DELETE | `/workouts/<id>` | Delete a workout (cascades to WorkoutExercises)                   |

**POST /workouts — request body:**

```json
{
  "date": "2026-04-22",
  "duration_minutes": 45,
  "notes": "Optional notes"
}
```

### Exercises

| Method | Endpoint            | Description                                        |
| ------ | ------------------- | -------------------------------------------------- |
| GET    | `/exercises`      | List all exercises                                 |
| GET    | `/exercises/<id>` | Get a single exercise with its associated workouts |
| POST   | `/exercises`      | Create a new exercise                              |
| DELETE | `/exercises/<id>` | Delete an exercise (cascades to WorkoutExercises)  |

**POST /exercises — request body:**

```json
{
  "name": "Barbell Squat",
  "category": "Strength",
  "equipment_needed": true
}
```

Valid categories: `Strength`, `Cardio`, `Flexibility`, `Balance`, `HIIT`

### WorkoutExercises

| Method | Endpoint                                                             | Description                                                 |
| ------ | -------------------------------------------------------------------- | ----------------------------------------------------------- |
| POST   | `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` | Add an exercise to a workout with optional performance data |

**POST body (all fields optional):**

```json
{
  "sets": 3,
  "reps": 12,
  "duration_seconds": 60
}
```

## Validations

### Table Constraints (Database Level)

* `exercises.name` — `UNIQUE`, `NOT NULL`
* `exercises.category` — `NOT NULL`
* `workouts.duration_minutes` — `CHECK duration_minutes > 0`, `NOT NULL`
* `workouts.date` — `NOT NULL`
* `workout_exercises.reps` — `CHECK reps >= 0`
* `workout_exercises.sets` — `CHECK sets >= 0`
* `workout_exercises.duration_seconds` — `CHECK duration_seconds >= 0`

### Model Validations (SQLAlchemy `@validates`)

* Exercise `name`: non-empty, minimum 2 characters
* Exercise `category`: must be one of the allowed values
* Workout `duration_minutes`: positive, ≤ 1440
* Workout `date`: required, auto-parses string dates
* WorkoutExercise `reps`, `sets`, `duration_seconds`: non-negative

### Schema Validations (Marshmallow)

* Exercise `name`: non-empty, minimum 2 characters
* Exercise `category`: must be one of the allowed values
* Workout `duration_minutes`: positive, ≤ 1440
* WorkoutExercise `reps`, `sets`, `duration_seconds`: positive integers when provided
