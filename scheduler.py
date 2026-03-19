import random
from database import get_teachers, get_subjects, get_classrooms

# ─────────────────────────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────────────────────────
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

TIME_SLOTS = [
    "9:00 - 10:00",
    "10:00 - 11:00",
    "11:00 - 12:00",
    "12:00 - 1:00",
    "2:00 - 3:00",
    "3:00 - 4:00",
]

# ─────────────────────────────────────────────────────────────────
# MAIN GENERATOR
# ─────────────────────────────────────────────────────────────────
def generate_timetable():
    """
    Greedy heuristic + constraint satisfaction scheduler.
    Returns (schedule_list, error_message).
    schedule_list is None on error, error_message is None on success.
    """
    teachers   = get_teachers()
    subjects   = get_subjects()
    classrooms = get_classrooms()

    # ── Validate minimum data ──
    if not teachers:
        return None, "❌ No teachers found. Please add at least one teacher."
    if not subjects:
        return None, "❌ No subjects found. Please add at least one subject."
    if not classrooms:
        return None, "❌ No classrooms found. Please add at least one classroom."

    # ── Sort subjects by frequency descending (greedy: highest freq first) ──
    subject_list = sorted(
        [{"name": s["name"], "freq": s["frequency"]} for s in subjects],
        key=lambda x: x["freq"],
        reverse=True,
    )

    # ── Build teacher → subjects map ──
    teacher_map = {}
    for t in teachers:
        for subj in t["subjects"].split(","):
            subj = subj.strip()
            if subj not in teacher_map:
                teacher_map[subj] = []
            teacher_map[subj].append(t["name"])

    # ── Room list ──
    room_list = [r["room_name"] for r in classrooms]

    # ── Occupancy trackers: O(1) conflict lookup ──
    occupied_teacher = {d: {s: [] for s in TIME_SLOTS} for d in DAYS}
    occupied_room    = {d: {s: [] for s in TIME_SLOTS} for d in DAYS}

    schedule = []
    unassigned = []

    # ── Main scheduling loop ──
    for subj in subject_list:
        name = subj["name"]
        freq = subj["freq"]
        teachers_for_subj = teacher_map.get(name, [])

        if not teachers_for_subj:
            unassigned.append(name)
            continue

        slots_assigned = 0
        all_slots = [(d, s) for d in DAYS for s in TIME_SLOTS]
        random.shuffle(all_slots)

        for (day, slot) in all_slots:
            if slots_assigned >= freq:
                break

            assigned = False
            for teacher in teachers_for_subj:
                if teacher in occupied_teacher[day][slot]:
                    continue
                for room in room_list:
                    if room in occupied_room[day][slot]:
                        continue

                    # ✅ Valid slot found — assign
                    occupied_teacher[day][slot].append(teacher)
                    occupied_room[day][slot].append(room)
                    schedule.append({
                        "day":     day,
                        "slot":    slot,
                        "subject": name,
                        "teacher": teacher,
                        "room":    room,
                    })
                    slots_assigned += 1
                    assigned = True
                    break
                if assigned:
                    break

        if slots_assigned < freq:
            unassigned.append(f"{name} (only {slots_assigned}/{freq} slots assigned)")

    if not schedule:
        return None, "❌ Could not generate any schedule. Check teacher-subject assignments."

    warning = ""
    if unassigned:
        warning = f"⚠️ Partially scheduled: {', '.join(unassigned)}"

    return schedule, warning if warning else None


# ─────────────────────────────────────────────────────────────────
# STATS HELPER
# ─────────────────────────────────────────────────────────────────
def get_schedule_stats(schedule):
    """Return per-teacher and per-subject summary dicts."""
    teacher_load = {}
    subject_count = {}

    for entry in schedule:
        t = entry["teacher"]
        s = entry["subject"]
        teacher_load[t]   = teacher_load.get(t, 0) + 1
        subject_count[s]  = subject_count.get(s, 0) + 1

    return teacher_load, subject_count
