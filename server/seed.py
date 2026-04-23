#!/usr/bin/env python3
"""
Seed script: clears existing data and populates the database with
sample Exercises, Workouts, and WorkoutExercises.
Run from the server/ directory:  python seed.py
"""
from datetime import date
from app import app
from models import db, Exercise, Workout, WorkoutExercise

with app.app_context():
    # ── Clear existing data (order matters for FK constraints) ──
    print("Clearing existing data...")
    WorkoutExercise.query.delete()
    Workout.query.delete()
    Exercise.query.delete()
    db.session.commit()

    # ── Exercises ──
    print("Seeding exercises...")
    exercises = [
        Exercise(name="Barbell Squat",      category="Strength",    equipment_needed=True),
        Exercise(name="Push-Up",            category="Strength",    equipment_needed=False),
        Exercise(name="Running",            category="Cardio",      equipment_needed=False),
        Exercise(name="Dumbbell Curl",      category="Strength",    equipment_needed=True),
        Exercise(name="Yoga Flow",          category="Flexibility", equipment_needed=False),
        Exercise(name="Jump Rope",          category="Cardio",      equipment_needed=True),
        Exercise(name="Plank",              category="Balance",     equipment_needed=False),
        Exercise(name="Burpees",            category="HIIT",        equipment_needed=False),
    ]
    db.session.add_all(exercises)
    db.session.commit()

    # ── Workouts ──
    print("Seeding workouts...")
    workouts = [
        Workout(date=date(2026, 4, 1),  duration_minutes=45,  notes="Morning strength session"),
        Workout(date=date(2026, 4, 8),  duration_minutes=30,  notes="Quick cardio"),
        Workout(date=date(2026, 4, 15), duration_minutes=60,  notes="Full body HIIT"),
        Workout(date=date(2026, 4, 20), duration_minutes=20,  notes="Active recovery"),
    ]
    db.session.add_all(workouts)
    db.session.commit()

    # ── WorkoutExercises ──
    print("Seeding workout exercises...")
    workout_exercises = [
        # Workout 1 – strength
        WorkoutExercise(workout_id=workouts[0].id, exercise_id=exercises[0].id, sets=4, reps=8,  duration_seconds=None),
        WorkoutExercise(workout_id=workouts[0].id, exercise_id=exercises[1].id, sets=3, reps=15, duration_seconds=None),
        WorkoutExercise(workout_id=workouts[0].id, exercise_id=exercises[3].id, sets=3, reps=12, duration_seconds=None),

        # Workout 2 – cardio
        WorkoutExercise(workout_id=workouts[1].id, exercise_id=exercises[2].id, sets=1, reps=None, duration_seconds=1800),
        WorkoutExercise(workout_id=workouts[1].id, exercise_id=exercises[5].id, sets=5, reps=None, duration_seconds=60),

        # Workout 3 – HIIT
        WorkoutExercise(workout_id=workouts[2].id, exercise_id=exercises[7].id, sets=4, reps=20, duration_seconds=None),
        WorkoutExercise(workout_id=workouts[2].id, exercise_id=exercises[6].id, sets=3, reps=None, duration_seconds=60),
        WorkoutExercise(workout_id=workouts[2].id, exercise_id=exercises[1].id, sets=4, reps=15, duration_seconds=None),

        # Workout 4 – recovery
        WorkoutExercise(workout_id=workouts[3].id, exercise_id=exercises[4].id, sets=1, reps=None, duration_seconds=1200),
        WorkoutExercise(workout_id=workouts[3].id, exercise_id=exercises[6].id, sets=3, reps=None, duration_seconds=30),
    ]
    db.session.add_all(workout_exercises)
    db.session.commit()

    print("Done! Database seeded successfully.")
    print(f"  Exercises:        {Exercise.query.count()}")
    print(f"  Workouts:         {Workout.query.count()}")
    print(f"  WorkoutExercises: {WorkoutExercise.query.count()}")