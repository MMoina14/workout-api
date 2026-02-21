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

application = Flask(__name__)
application.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
application.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

migrate = Migrate(application, db)
db.init_app(application)

# Keep 'app' as an alias so Flask CLI and imports both work
app = application


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------

def error_response(message, status=400):
    """Return a JSON error envelope with the given HTTP status code."""
    return make_response(jsonify({"error": message}), status)


def filter_none(data: dict) -> dict:
    """Remove keys whose value is None so models receive only supplied fields."""
    return {k: v for k, v in data.items() if v is not None}


# ---------------------------------------------------------------------------
# Workout Endpoints
# ---------------------------------------------------------------------------

@app.route("/workouts", methods=["GET"])
def get_workouts():
    """Return a list of all workouts."""
    workouts = Workout.query.all()
    return make_response(jsonify(workouts_schema.dump(workouts)), 200)


@app.route("/workouts/<int:id>", methods=["GET"])
def get_workout(id):
    """Return a single workout with its exercises and per-exercise reps/sets/duration."""
    workout = db.session.get(Workout, id)
    if not workout:
        return error_response("Workout not found.", 404)
    return make_response(jsonify(workout_schema.dump(workout)), 200)


@app.route("/workouts", methods=["POST"])
def create_workout():
    """Create a new workout. Requires: date, duration_minutes. Optional: notes."""
    data = request.get_json()
    if not data:
        return error_response("Request body must be JSON.", 400)

    try:
        validated = workout_schema.load(data)
    except ValidationError as e:
        return error_response(e.messages, 422)

    try:
        workout = Workout(**validated)
        db.session.add(workout)
        db.session.commit()
    except (ValueError, IntegrityError) as e:
        db.session.rollback()
        return error_response(str(e), 422)

    return make_response(jsonify(workout_schema.dump(workout)), 201)


@app.route("/workouts/<int:id>", methods=["DELETE"])
def delete_workout(id):
    """Delete a workout and its associated WorkoutExercise records (via cascade)."""
    workout = db.session.get(Workout, id)
    if not workout:
        return error_response("Workout not found.", 404)

    db.session.delete(workout)
    db.session.commit()
    return make_response(jsonify({"message": f"Workout {id} deleted successfully."}), 200)


# ---------------------------------------------------------------------------
# Exercise Endpoints
# ---------------------------------------------------------------------------

@app.route("/exercises", methods=["GET"])
def get_exercises():
    """Return a list of all exercises."""
    exercises = Exercise.query.all()
    return make_response(jsonify(exercises_schema.dump(exercises)), 200)


@app.route("/exercises/<int:id>", methods=["GET"])
def get_exercise(id):
    """Return a single exercise with its associated workouts."""
    exercise = db.session.get(Exercise, id)
    if not exercise:
        return error_response("Exercise not found.", 404)
    return make_response(jsonify(exercise_schema.dump(exercise)), 200)


@app.route("/exercises", methods=["POST"])
def create_exercise():
    """Create a new exercise. Requires: name, category. Optional: equipment_needed."""
    data = request.get_json()
    if not data:
        return error_response("Request body must be JSON.", 400)

    try:
        validated = exercise_schema.load(data)
    except ValidationError as e:
        return error_response(e.messages, 422)

    try:
        exercise = Exercise(**validated)
        db.session.add(exercise)
        db.session.commit()
    except (ValueError, IntegrityError) as e:
        db.session.rollback()
        return error_response(str(e), 422)

    return make_response(jsonify(exercise_schema.dump(exercise)), 201)


@app.route("/exercises/<int:id>", methods=["DELETE"])
def delete_exercise(id):
    """Delete an exercise and its associated WorkoutExercise records (via cascade)."""
    exercise = db.session.get(Exercise, id)
    if not exercise:
        return error_response("Exercise not found.", 404)

    db.session.delete(exercise)
    db.session.commit()
    return make_response(jsonify({"message": f"Exercise {id} deleted successfully."}), 200)


# ---------------------------------------------------------------------------
# WorkoutExercise Endpoint
# ---------------------------------------------------------------------------

@app.route(
    "/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises",
    methods=["POST"],
)
def create_workout_exercise(workout_id, exercise_id):
    """Add an exercise to a workout with optional reps, sets, and duration_seconds."""
    workout = db.session.get(Workout, workout_id)
    if not workout:
        return error_response("Workout not found.", 404)

    exercise = db.session.get(Exercise, exercise_id)
    if not exercise:
        return error_response("Exercise not found.", 404)

    existing = WorkoutExercise.query.filter_by(
        workout_id=workout_id, exercise_id=exercise_id
    ).first()
    if existing:
        return error_response("This exercise is already part of this workout.", 422)

    data = request.get_json() or {}

    try:
        validated = workout_exercise_schema.load(data)
    except ValidationError as e:
        return error_response(e.messages, 422)

    validated = filter_none(validated)

    try:
        we = WorkoutExercise(
            workout_id=workout_id,
            exercise_id=exercise_id,
            **validated,
        )
        db.session.add(we)
        db.session.commit()
    except (ValueError, IntegrityError) as e:
        db.session.rollback()
        return error_response(str(e), 422)

    return make_response(jsonify(workout_exercise_schema.dump(we)), 201)


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(port=5555, debug=True)