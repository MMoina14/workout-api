#!/usr/bin/env python3

from datetime import date
from app import app
from models import db, Exercise, Workout, WorkoutExercise

with app.app_context():
    print("Clearing existing data...")
    WorkoutExercise.query.delete()
    Workout.query.delete()
    Exercise.query.delete()
    db.session.commit()

    print("Seeding exercises...")
    bench_press = Exercise(name="Bench Press", category="strength", equipment_needed=True)
    squat = Exercise(name="Barbell Squat", category="strength", equipment_needed=True)
    running = Exercise(name="Treadmill Run", category="cardio", equipment_needed=True)
    plank = Exercise(name="Plank Hold", category="balance", equipment_needed=False)
    burpees = Exercise(name="Burpees", category="hiit", equipment_needed=False)
    yoga_stretch = Exercise(name="Downward Dog", category="flexibility", equipment_needed=False)
    pull_ups = Exercise(name="Pull-Ups", category="strength", equipment_needed=False)

    db.session.add_all([bench_press, squat, running, plank, burpees, yoga_stretch, pull_ups])
    db.session.commit()

    print("Seeding workouts...")
    w1 = Workout(
        date=date(2025, 1, 10),
        duration_minutes=60,
        notes="Upper body push day. Felt strong.",
    )
    w2 = Workout(
        date=date(2025, 1, 12),
        duration_minutes=45,
        notes="Leg day. Focused on depth.",
    )
    w3 = Workout(
        date=date(2025, 1, 14),
        duration_minutes=30,
        notes="Quick cardio and core session.",
    )
    w4 = Workout(
        date=date(2025, 1, 16),
        duration_minutes=90,
        notes="Full body HIIT circuit.",
    )

    db.session.add_all([w1, w2, w3, w4])
    db.session.commit()

    print("Seeding workout exercises...")
    we_list = [
        # Workout 1: Upper push
        WorkoutExercise(workout_id=w1.id, exercise_id=bench_press.id, sets=4, reps=8),
        WorkoutExercise(workout_id=w1.id, exercise_id=pull_ups.id, sets=3, reps=10),
        # Workout 2: Legs
        WorkoutExercise(workout_id=w2.id, exercise_id=squat.id, sets=5, reps=5),
        WorkoutExercise(workout_id=w2.id, exercise_id=burpees.id, sets=3, reps=15),
        # Workout 3: Cardio & core
        WorkoutExercise(workout_id=w3.id, exercise_id=running.id, duration_seconds=1200),
        WorkoutExercise(workout_id=w3.id, exercise_id=plank.id, sets=3, duration_seconds=60),
        # Workout 4: HIIT
        WorkoutExercise(workout_id=w4.id, exercise_id=burpees.id, sets=5, reps=20),
        WorkoutExercise(workout_id=w4.id, exercise_id=squat.id, sets=4, reps=12),
        WorkoutExercise(workout_id=w4.id, exercise_id=yoga_stretch.id, duration_seconds=300),
    ]

    db.session.add_all(we_list)
    db.session.commit()

    print("Done! Seed data loaded successfully.")
    print(f"  {Exercise.query.count()} exercises")
    print(f"  {Workout.query.count()} workouts")
    print(f"  {WorkoutExercise.query.count()} workout-exercise links")