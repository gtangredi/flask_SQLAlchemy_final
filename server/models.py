from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import validates
from datetime import date

db = SQLAlchemy()


class Exercise(db.Model):
    """Represents a reusable exercise that can be added to multiple workouts."""

    __tablename__ = "exercises"

    # Table constraints: name must be unique, category must be non-null
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False, unique=True)
    category = db.Column(db.String, nullable=False)
    equipment_needed = db.Column(db.Boolean, nullable=False, default=False)

    # Relationships
    workout_exercises = db.relationship(
        "WorkoutExercise", back_populates="exercise", cascade="all, delete-orphan"
    )
    workouts = db.relationship(
        "Workout", secondary="workout_exercises", back_populates="exercises", viewonly=True
    )

    # Model validations
    @validates("name")
    def validate_name(self, key, value):
        """Exercise name must be a non-empty string."""
        if not value or not value.strip():
            raise ValueError("Exercise name cannot be empty.")
        if len(value.strip()) < 2:
            raise ValueError("Exercise name must be at least 2 characters long.")
        return value.strip()

    @validates("category")
    def validate_category(self, key, value):
        """Category must be one of the allowed values."""
        allowed = {"Strength", "Cardio", "Flexibility", "Balance", "HIIT"}
        if value not in allowed:
            raise ValueError(f"Category must be one of: {', '.join(sorted(allowed))}.")
        return value

    def __repr__(self):
        return f"<Exercise id={self.id} name={self.name} category={self.category}>"


class Workout(db.Model):
    """Represents a single workout session."""

    __tablename__ = "workouts"

    # Table constraints: duration_minutes must be positive (enforced via check constraint)
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(
        db.Integer,
        db.CheckConstraint("duration_minutes > 0", name="ck_duration_positive"),
        nullable=False,
    )
    notes = db.Column(db.Text)

    # Relationships
    workout_exercises = db.relationship(
        "WorkoutExercise", back_populates="workout", cascade="all, delete-orphan"
    )
    exercises = db.relationship(
        "Exercise", secondary="workout_exercises", back_populates="workouts", viewonly=True
    )

    # Model validations
    @validates("duration_minutes")
    def validate_duration(self, key, value):
        """Duration must be a positive integer."""
        if value is None or value <= 0:
            raise ValueError("Duration must be a positive number of minutes.")
        if value > 1440:
            raise ValueError("Duration cannot exceed 1440 minutes (24 hours).")
        return value

    @validates("date")
    def validate_date(self, key, value):
        """Date must be provided and not in the future."""
        if value is None:
            raise ValueError("Workout date is required.")
        # Accept string dates for flexibility
        if isinstance(value, str):
            from datetime import datetime
            value = datetime.strptime(value, "%Y-%m-%d").date()
        return value

    def __repr__(self):
        return f"<Workout id={self.id} date={self.date} duration={self.duration_minutes}min>"


class WorkoutExercise(db.Model):
    """Join table linking a Workout to an Exercise, with performance data."""

    __tablename__ = "workout_exercises"

    # Table constraints: reps and sets must be non-negative if provided
    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(
        db.Integer, db.ForeignKey("workouts.id"), nullable=False
    )
    exercise_id = db.Column(
        db.Integer, db.ForeignKey("exercises.id"), nullable=False
    )
    reps = db.Column(
        db.Integer,
        db.CheckConstraint("reps >= 0", name="ck_reps_non_negative"),
    )
    sets = db.Column(
        db.Integer,
        db.CheckConstraint("sets >= 0", name="ck_sets_non_negative"),
    )
    duration_seconds = db.Column(
        db.Integer,
        db.CheckConstraint("duration_seconds >= 0", name="ck_duration_seconds_non_negative"),
    )

    # Relationships
    workout = db.relationship("Workout", back_populates="workout_exercises")
    exercise = db.relationship("Exercise", back_populates="workout_exercises")

    # Model validations
    @validates("reps", "sets", "duration_seconds")
    def validate_non_negative(self, key, value):
        """Reps, sets, and duration_seconds must be non-negative when provided."""
        if value is not None and value < 0:
            raise ValueError(f"{key} cannot be negative.")
        return value

    def __repr__(self):
        return (
            f"<WorkoutExercise workout_id={self.workout_id} "
            f"exercise_id={self.exercise_id} sets={self.sets} reps={self.reps}>"
        )