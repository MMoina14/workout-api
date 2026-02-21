from marshmallow import (
    Schema, fields, validate, validates, ValidationError, EXCLUDE
)

# ---------------------------------------------------------------------------
# WorkoutExercise Schema
# Defined first so Exercise/Workout schemas can reference it.
# Forward references to ExerciseSchema and WorkoutSchema use lambdas so that
# Python resolves the names after all classes are defined.
# ---------------------------------------------------------------------------

class WorkoutExerciseSchema(Schema):
    id               = fields.Int(dump_only=True)
    workout_id       = fields.Int(dump_only=True)
    exercise_id      = fields.Int(dump_only=True)

    # Optional fields — omitted from load result when not supplied
    reps             = fields.Int(load_default=None, allow_none=True)
    sets             = fields.Int(load_default=None, allow_none=True)
    duration_seconds = fields.Int(load_default=None, allow_none=True)

    # Nested read-only representations
    exercise = fields.Nested(
        lambda: ExerciseSchema(only=("id", "name", "category", "equipment_needed")),
        dump_only=True,
    )
    workout = fields.Nested(
        lambda: WorkoutSchema(only=("id", "date", "duration_minutes")),
        dump_only=True,
    )

    @validates("reps")
    def validate_reps(self, value):
        if value is not None and value <= 0:
            raise ValidationError("Reps must be a positive integer.")

    @validates("sets")
    def validate_sets(self, value):
        if value is not None and value <= 0:
            raise ValidationError("Sets must be a positive integer.")

    @validates("duration_seconds")
    def validate_duration_seconds(self, value):
        if value is not None and value <= 0:
            raise ValidationError("Duration in seconds must be a positive integer.")


# ---------------------------------------------------------------------------
# Exercise Schema
# ---------------------------------------------------------------------------

VALID_CATEGORIES = ["strength", "cardio", "flexibility", "balance", "hiit", "other"]


class ExerciseSchema(Schema):
    id               = fields.Int(dump_only=True)
    name             = fields.Str(required=True, validate=validate.Length(min=2, max=100))
    category         = fields.Str(
        required=True,
        validate=validate.OneOf(
            VALID_CATEGORIES,
            error="Category must be one of: strength, cardio, flexibility, balance, hiit, other.",
        ),
    )
    equipment_needed = fields.Bool(load_default=False)

    # Dump-only nested fields
    workout_exercises = fields.List(
        fields.Nested(lambda: WorkoutExerciseSchema(exclude=("exercise",))),
        dump_only=True,
    )
    workouts = fields.List(
        fields.Nested(lambda: WorkoutSchema(only=("id", "date", "duration_minutes"))),
        dump_only=True,
    )

    @validates("name")
    def validate_name(self, value):
        if not value or not value.strip():
            raise ValidationError("Name cannot be blank.")


# ---------------------------------------------------------------------------
# Workout Schema
# ---------------------------------------------------------------------------

class WorkoutSchema(Schema):
    id               = fields.Int(dump_only=True)
    date             = fields.Date(required=True)
    duration_minutes = fields.Int(
        required=True,
        validate=validate.Range(
            min=1, max=600,
            error="Duration must be between 1 and 600 minutes.",
        ),
    )
    notes = fields.Str(load_default=None, allow_none=True)

    # Dump-only nested fields
    workout_exercises = fields.List(
        fields.Nested(lambda: WorkoutExerciseSchema(exclude=("workout",))),
        dump_only=True,
    )
    exercises = fields.List(
        fields.Nested(
            lambda: ExerciseSchema(only=("id", "name", "category", "equipment_needed"))
        ),
        dump_only=True,
    )


# ---------------------------------------------------------------------------
# Reusable schema instances
# ---------------------------------------------------------------------------

exercise_schema        = ExerciseSchema()
exercises_schema       = ExerciseSchema(many=True)

workout_schema         = WorkoutSchema()
workouts_schema        = WorkoutSchema(many=True)

workout_exercise_schema  = WorkoutExerciseSchema()
workout_exercises_schema = WorkoutExerciseSchema(many=True)