from marshmallow import Schema, fields, validates, ValidationError, post_load


class WorkoutExerciseSchema(Schema):
    """Schema for the WorkoutExercise join table."""

    id = fields.Int(dump_only=True)
    workout_id = fields.Int(dump_only=True)
    exercise_id = fields.Int(dump_only=True)
    reps = fields.Int(load_default=None)
    sets = fields.Int(load_default=None)
    duration_seconds = fields.Int(load_default=None)

    # Nested exercise info for display purposes (dump only)
    exercise = fields.Nested(
        lambda: ExerciseSchema(only=("id", "name", "category", "equipment_needed")),
        dump_only=True,
    )

    # Schema validations
    @validates("reps")
    def validate_reps(self, value):
        """Reps must be a positive integer when provided."""
        if value is not None and value < 1:
            raise ValidationError("Reps must be a positive integer.")

    @validates("sets")
    def validate_sets(self, value):
        """Sets must be a positive integer when provided."""
        if value is not None and value < 1:
            raise ValidationError("Sets must be a positive integer.")

    @validates("duration_seconds")
    def validate_duration_seconds(self, value):
        """Duration in seconds must be a positive integer when provided."""
        if value is not None and value < 1:
            raise ValidationError("Duration (seconds) must be a positive integer.")


class ExerciseSchema(Schema):
    """Schema for Exercise serialization and deserialization."""

    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    category = fields.Str(required=True)
    equipment_needed = fields.Bool(load_default=False)

    # Nested workouts for the detail view (dump only)
    workouts = fields.Nested(
        lambda: WorkoutSchema(only=("id", "date", "duration_minutes", "notes")),
        many=True,
        dump_only=True,
    )

    # Schema validations
    @validates("name")
    def validate_name(self, value):
        """Name must be a non-empty string with at least 2 characters."""
        if not value or not value.strip():
            raise ValidationError("Exercise name cannot be empty.")
        if len(value.strip()) < 2:
            raise ValidationError("Exercise name must be at least 2 characters.")

    @validates("category")
    def validate_category(self, value):
        """Category must be one of the predefined options."""
        allowed = {"Strength", "Cardio", "Flexibility", "Balance", "HIIT"}
        if value not in allowed:
            raise ValidationError(
                f"Category must be one of: {', '.join(sorted(allowed))}."
            )


class WorkoutSchema(Schema):
    """Schema for Workout serialization and deserialization."""

    id = fields.Int(dump_only=True)
    date = fields.Date(required=True)
    duration_minutes = fields.Int(required=True)
    notes = fields.Str(load_default=None)

    # Nested workout_exercises with exercise info for detail views
    workout_exercises = fields.Nested(
        WorkoutExerciseSchema, many=True, dump_only=True
    )
    exercises = fields.Nested(
        lambda: ExerciseSchema(only=("id", "name", "category", "equipment_needed")),
        many=True,
        dump_only=True,
    )

    # Schema validations
    @validates("duration_minutes")
    def validate_duration(self, value):
        """Duration must be between 1 and 1440 minutes."""
        if value <= 0:
            raise ValidationError("Duration must be a positive number of minutes.")
        if value > 1440:
            raise ValidationError("Duration cannot exceed 1440 minutes (24 hours).")

    @validates("date")
    def validate_date(self, value):
        """Date must be provided (implicitly enforced by required=True and Date field type)."""
        if value is None:
            raise ValidationError("Workout date is required.")


# Singleton schema instances for reuse
exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True, exclude=("workouts",))

workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True, exclude=("workout_exercises", "exercises"))

workout_exercise_schema = WorkoutExerciseSchema()