from flask import Flask, make_response, request, jsonify
from flask_migrate import Migrate
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from models import db, Exercise, Workout, WorkoutExercise
from schemas import (
    exercise_schema,
    exercises_schema,
    workout_schema,
    workouts_schema,
    workout_exercise_schema,
)

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

migrate = Migrate(app, db)
db.init_app(app)


# ──────────────────────────────────────────────
# Helper
# ──────────────────────────────────────────────

def error_response(message, status=400):
    """Return a consistent JSON error payload."""
    return make_response(jsonify({"error": message}), status)


# ──────────────────────────────────────────────
# Workout Endpoints
# ──────────────────────────────────────────────

@app.route("/workouts", methods=["GET"])
def get_workouts():
    """Return a list of all workouts (without nested exercises)."""
    workouts = Workout.query.all()
    return make_response(jsonify(workouts_schema.dump(workouts)), 200)


@app.route("/workouts/<int:id>", methods=["GET"])
def get_workout(id):
    """Return a single workout with its associated exercises and set/rep/duration data."""
    workout = db.session.get(Workout, id)
    if not workout:
        return error_response(f"Workout {id} not found.", 404)
    return make_response(jsonify(workout_schema.dump(workout)), 200)


@app.route("/workouts", methods=["POST"])
def create_workout():
    """Create a new workout. Expects JSON: date, duration_minutes, notes (optional)."""
    data = request.get_json()
    if not data:
        return error_response("Request body must be JSON.")

    # Schema validation (deserialization)
    try:
        validated = workout_schema.load(data)
    except ValidationError as e:
        return error_response(e.messages)

    try:
        workout = Workout(**validated)
        db.session.add(workout)
        db.session.commit()
    except ValueError as e:
        db.session.rollback()
        return error_response(str(e))
    except IntegrityError:
        db.session.rollback()
        return error_response("Database constraint violation.")

    return make_response(jsonify(workout_schema.dump(workout)), 201)


@app.route("/workouts/<int:id>", methods=["DELETE"])
def delete_workout(id):
    """Delete a workout and its associated WorkoutExercises (cascade)."""
    workout = db.session.get(Workout, id)
    if not workout:
        return error_response(f"Workout {id} not found.", 404)

    db.session.delete(workout)
    db.session.commit()
    return make_response(jsonify({"message": f"Workout {id} deleted."}), 200)


# ──────────────────────────────────────────────
# Exercise Endpoints
# ──────────────────────────────────────────────

@app.route("/exercises", methods=["GET"])
def get_exercises():
    """Return a list of all exercises (without nested workouts)."""
    exercises = Exercise.query.all()
    return make_response(jsonify(exercises_schema.dump(exercises)), 200)


@app.route("/exercises/<int:id>", methods=["GET"])
def get_exercise(id):
    """Return a single exercise with its associated workouts."""
    exercise = db.session.get(Exercise, id)
    if not exercise:
        return error_response(f"Exercise {id} not found.", 404)
    return make_response(jsonify(exercise_schema.dump(exercise)), 200)


@app.route("/exercises", methods=["POST"])
def create_exercise():
    """Create a new exercise. Expects JSON: name, category, equipment_needed (optional)."""
    data = request.get_json()
    if not data:
        return error_response("Request body must be JSON.")

    try:
        validated = exercise_schema.load(data)
    except ValidationError as e:
        return error_response(e.messages)

    try:
        exercise = Exercise(**validated)
        db.session.add(exercise)
        db.session.commit()
    except ValueError as e:
        db.session.rollback()
        return error_response(str(e))
    except IntegrityError:
        db.session.rollback()
        return error_response("An exercise with that name already exists.")

    return make_response(jsonify(exercise_schema.dump(exercise)), 201)


@app.route("/exercises/<int:id>", methods=["DELETE"])
def delete_exercise(id):
    """Delete an exercise and its associated WorkoutExercises (cascade)."""
    exercise = db.session.get(Exercise, id)
    if not exercise:
        return error_response(f"Exercise {id} not found.", 404)

    db.session.delete(exercise)
    db.session.commit()
    return make_response(jsonify({"message": f"Exercise {id} deleted."}), 200)


# ──────────────────────────────────────────────
# WorkoutExercise Endpoint (Add Exercise to Workout)
# ──────────────────────────────────────────────

@app.route(
    "/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises",
    methods=["POST"],
)
def create_workout_exercise(workout_id, exercise_id):
    """
    Add an exercise to a workout.
    Expects optional JSON body: reps, sets, duration_seconds.
    """
    workout = db.session.get(Workout, workout_id)
    if not workout:
        return error_response(f"Workout {workout_id} not found.", 404)

    exercise = db.session.get(Exercise, exercise_id)
    if not exercise:
        return error_response(f"Exercise {exercise_id} not found.", 404)

    data = request.get_json() or {}

    try:
        validated = workout_exercise_schema.load(data)
    except ValidationError as e:
        return error_response(e.messages)

    try:
        workout_exercise = WorkoutExercise(
            workout_id=workout_id,
            exercise_id=exercise_id,
            reps=validated.get("reps"),
            sets=validated.get("sets"),
            duration_seconds=validated.get("duration_seconds"),
        )
        db.session.add(workout_exercise)
        db.session.commit()
    except ValueError as e:
        db.session.rollback()
        return error_response(str(e))
    except IntegrityError:
        db.session.rollback()
        return error_response("Database constraint violation.")

    return make_response(jsonify(workout_exercise_schema.dump(workout_exercise)), 201)


if __name__ == "__main__":
    app.run(port=5555, debug=True)