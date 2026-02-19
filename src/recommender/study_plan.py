import math


def estimate_weeks(total_topics, weekly_hours, hours_per_topic=6):
    """
    Basic estimation:
    each skill/topic needs ~6 hours for beginner
    """
    total_hours = total_topics * hours_per_topic
    weeks = math.ceil(total_hours / weekly_hours)
    return max(weeks, 1)


def generate_study_plan(role, role_skills, weekly_hours):
    core = role_skills["core"]
    optional = role_skills["optional"]

    # Beginner roadmap: core first, optional later
    roadmap = core + optional

    total_topics = len(roadmap)
    weeks = estimate_weeks(total_topics, weekly_hours)

    # Split topics across weeks
    plan = {}
    topics_per_week = math.ceil(total_topics / weeks)

    idx = 0
    for w in range(1, weeks + 1):
        plan[f"Week {w}"] = roadmap[idx: idx + topics_per_week]
        idx += topics_per_week

    return plan
