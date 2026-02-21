from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import validates

db = SQLAlchemy()


# ---------------------------------------------------------------------------
# Exercise Model
# ---------------------------------------------------------------------------

class Exercise(db.Model):
    __tablename__ = "exercises"

    id               = db.Column(db.Integer, primary_key=True)
    # Table constraint: name must be non-null and unique across all exercises
    name             = db.Column(db.String(100), nullable=False, unique=True)
    # Table constraint: category must be non-null
    category         = db.Column(db.String(50), nullable=False)
    equipment_needed = db.Column(db.Boolean, nullable=False, default=False)

    # Relationships
    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="exercise",
        cascade="all, delete-orphan",
    )
    workouts = db.relationship(
        "Workout",
        secondary="workout_exercises",
        back_populates="exercises",
        viewonly=True,
    )

    VALID_CATEGORIES = ["strength", "cardio", "flexibility", "balance", "hiit", "other"]

    # Model validation: name must be at least 2 characters
    @validates("name")
    def validate_name(self, key, value):
        if not value or len(value.strip()) < 2:
            raise ValueError("Exercise name must be at least 2 characters.")
        return value.strip()

    # Model validation: category must be from allowed list
    @validates("category")
    def validate_category(self, key, value):
        if not value or value.lower() not in self.VALID_CATEGORIES:
            raise ValueError(
                f"Category must be one of: {', '.join(self.VALID_CATEGORIES)}"
            )
        return value.lower()

    def __repr__(self):
        return f"<Exercise id={self.id} name={self.name}>"


# ---------------------------------------------------------------------------
# Workout Model
# ---------------------------------------------------------------------------

class Workout(db.Model):
    __tablename__ = "workouts"

    id               = db.Column(db.Integer, primary_key=True)
    # Table constraint: date must be non-null
    date             = db.Column(db.Date, nullable=False)
    # Table constraint: duration_minutes must be non-null
    duration_minutes = db.Column(db.Integer, nullable=False)
    notes            = db.Column(db.Text)

    # Relationships
    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="workout",
        cascade="all, delete-orphan",
    )
    exercises = db.relationship(
        "Exercise",
        secondary="workout_exercises",
        back_populates="workouts",
        viewonly=True,
    )

    # Model validation: duration must be between 1 and 600 minutes
    @validates("duration_minutes")
    def validate_duration(self, key, value):
        if value is None or value <= 0:
            raise ValueError("Duration must be a positive integer.")
        if value > 600:
            raise ValueError("Duration cannot exceed 600 minutes.")
        return value

    # Model validation: date cannot be None
    @validates("date")
    def validate_date(self, key, value):
        if value is None:
            raise ValueError("Date is required.")
        return value

    def __repr__(self):
        return f"<Workout id={self.id} date={self.date}>"


# ---------------------------------------------------------------------------
# WorkoutExercise Join Table Model
# ---------------------------------------------------------------------------

class WorkoutExercise(db.Model):
    __tablename__ = "workout_exercises"

    id               = db.Column(db.Integer, primary_key=True)
    workout_id       = db.Column(db.Integer, db.ForeignKey("workouts.id"), nullable=False)
    exercise_id      = db.Column(db.Integer, db.ForeignKey("exercises.id"), nullable=False)
    reps             = db.Column(db.Integer)
    sets             = db.Column(db.Integer)
    duration_seconds = db.Column(db.Integer)

    __table_args__ = (
        # Table constraint: each exercise can only appear once per workout
        db.UniqueConstraint("workout_id", "exercise_id", name="uq_workout_exercise"),
        # Table constraints: numeric fields must be positive when provided
        db.CheckConstraint("reps IS NULL OR reps > 0",                         name="ck_reps_positive"),
        db.CheckConstraint("sets IS NULL OR sets > 0",                         name="ck_sets_positive"),
        db.CheckConstraint("duration_seconds IS NULL OR duration_seconds > 0", name="ck_duration_seconds_positive"),
    )

    # Relationships
    workout  = db.relationship("Workout",  back_populates="workout_exercises")
    exercise = db.relationship("Exercise", back_populates="workout_exercises")

    # Model validation: reps must be positive if provided
    @validates("reps")
    def validate_reps(self, key, value):
        if value is not None and value <= 0:
            raise ValueError("Reps must be a positive integer.")
        return value

    # Model validation: sets must be positive if provided
    @validates("sets")
    def validate_sets(self, key, value):
        if value is not None and value <= 0:
            raise ValueError("Sets must be a positive integer.")
        return value

    # Model validation: duration_seconds must be positive if provided
    @validates("duration_seconds")
    def validate_duration_seconds(self, key, value):
        if value is not None and value <= 0:
            raise ValueError("Duration in seconds must be a positive integer.")
        return value

    def __repr__(self):
        return f"<WorkoutExercise workout_id={self.workout_id} exercise_id={self.exercise_id}>"