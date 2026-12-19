"""
INTELLIGENT CAREER GUIDANCE AGENT
Educational prototype: transparent career-path matching and adaptive feedback.

Run:
    pip install pandas matplotlib
    python intelligent_career_guidance_agent.py

The core recommendation engine works offline. It is an educational aid, not a
professional assessment or a guarantee of career suitability.
"""

from __future__ import annotations

import csv
import os
from datetime import datetime
from typing import Dict, List, Tuple, Any

import pandas as pd
import matplotlib.pyplot as plt


LOG_FILE = "career_guidance_interaction_log.csv"

# Illustrative profiles only. Scores are matching indicators, not predictions.
CAREER_PROFILES = {
    "Software Developer": {
        "interests": ["technology", "problem solving", "building applications"],
        "skills": ["programming", "logical thinking", "debugging", "mathematics"],
        "subjects": ["computer science", "mathematics"],
        "work_styles": ["independent", "team-based", "creative"],
        "description": "Designs, builds, tests, and maintains software applications.",
        "learning": ["Python or Java", "Data Structures and Algorithms", "Git and GitHub",
                     "SQL", "Software development project"]
    },
    "Data Analyst": {
        "interests": ["data", "research", "problem solving", "business"],
        "skills": ["statistics", "spreadsheet analysis", "SQL", "logical thinking",
                   "communication"],
        "subjects": ["mathematics", "statistics", "computer science", "economics"],
        "work_styles": ["analytical", "independent", "team-based"],
        "description": "Uses data to identify patterns and communicate useful findings.",
        "learning": ["Excel or Google Sheets", "SQL", "Python with Pandas",
                     "Data visualization", "A small data-analysis portfolio"]
    },
    "AI / Machine Learning Engineer": {
        "interests": ["technology", "research", "mathematics", "problem solving"],
        "skills": ["programming", "mathematics", "statistics", "logical thinking",
                   "experimentation"],
        "subjects": ["computer science", "mathematics", "statistics"],
        "work_styles": ["analytical", "research-oriented", "creative"],
        "description": "Develops and evaluates systems that learn patterns from data.",
        "learning": ["Python", "Linear algebra and probability", "Machine learning basics",
                     "Data preparation", "Responsible AI mini-project"]
    },
    "Cybersecurity Analyst": {
        "interests": ["technology", "security", "investigation", "problem solving"],
        "skills": ["networking", "logical thinking", "attention to detail",
                   "programming", "communication"],
        "subjects": ["computer science", "information technology", "mathematics"],
        "work_styles": ["analytical", "independent", "team-based"],
        "description": "Helps protect digital systems by identifying and responding to risks.",
        "learning": ["Networking fundamentals", "Operating systems", "Python basics",
                     "Security principles", "Legal and ethical lab exercises"]
    },
    "UI/UX Designer": {
        "interests": ["design", "creativity", "technology", "understanding people"],
        "skills": ["visual design", "communication", "creativity", "research",
                   "problem solving"],
        "subjects": ["design", "computer science", "psychology"],
        "work_styles": ["creative", "collaborative", "user-focused"],
        "description": "Researches user needs and designs clear, usable digital experiences.",
        "learning": ["Design principles", "Figma or similar design tool", "User research",
                     "Wireframing and prototyping", "Usability case study"]
    },
    "Mechanical Engineer": {
        "interests": ["machines", "design", "building things", "problem solving"],
        "skills": ["mathematics", "physics", "CAD", "analytical thinking",
                   "practical problem solving"],
        "subjects": ["physics", "mathematics", "mechanical engineering"],
        "work_styles": ["hands-on", "analytical", "team-based"],
        "description": "Designs, analyses, tests, and improves mechanical systems.",
        "learning": ["Engineering mechanics", "CAD fundamentals", "Materials science",
                     "Manufacturing basics", "Prototype or design project"]
    },
    "Electronics Engineer": {
        "interests": ["electronics", "technology", "circuits", "building things"],
        "skills": ["circuit analysis", "programming", "mathematics", "debugging",
                   "logical thinking"],
        "subjects": ["physics", "mathematics", "electronics", "computer science"],
        "work_styles": ["hands-on", "analytical", "team-based"],
        "description": "Works with electronic circuits, devices, embedded systems, and hardware.",
        "learning": ["Basic electronics", "Digital logic", "Embedded C or Python",
                     "Microcontrollers", "Sensor-based prototype"]
    },
    "Product Manager": {
        "interests": ["business", "technology", "planning", "understanding people"],
        "skills": ["communication", "organization", "problem solving", "research",
                   "decision making"],
        "subjects": ["business", "economics", "computer science", "psychology"],
        "work_styles": ["collaborative", "user-focused", "leadership"],
        "description": "Coordinates teams to solve user problems and guide product development.",
        "learning": ["Product thinking", "User research", "Agile basics",
                     "Data-informed decisions", "Product case study"]
    },
    "Technical Writer": {
        "interests": ["writing", "technology", "research", "communication"],
        "skills": ["writing", "communication", "research", "organization",
                   "technical understanding"],
        "subjects": ["English", "computer science", "communication"],
        "work_styles": ["independent", "collaborative", "detail-oriented"],
        "description": "Creates clear technical documentation, guides, and learning materials.",
        "learning": ["Writing fundamentals", "Markdown", "Documentation tools",
                     "Technical concepts", "Sample documentation portfolio"]
    },
    "Business Analyst": {
        "interests": ["business", "data", "research", "problem solving"],
        "skills": ["communication", "logical thinking", "statistics", "research",
                   "organization"],
        "subjects": ["business", "economics", "mathematics", "computer science"],
        "work_styles": ["analytical", "collaborative", "user-focused"],
        "description": "Studies business needs and translates them into practical requirements.",
        "learning": ["Excel", "SQL basics", "Requirements analysis",
                     "Process mapping", "Business case study"]
    }
}


def clean_list(values: Any) -> List[str]:
    """Normalize a comma-separated string or list into lowercase non-empty values."""
    if isinstance(values, str):
        values = values.split(",")
    if not isinstance(values, (list, tuple, set)):
        return []
    return [str(item).strip().lower() for item in values if str(item).strip()]


def collect_student_profile(
    interests: Any,
    skills: Any,
    subjects: Any,
    work_styles: Any,
    goals: str = ""
) -> Dict[str, Any]:
    """Validate and normalize the student's profile."""
    profile = {
        "interests": clean_list(interests),
        "skills": clean_list(skills),
        "subjects": clean_list(subjects),
        "work_styles": clean_list(work_styles),
        "goals": str(goals).strip()
    }

    if not any(profile[key] for key in ("interests", "skills", "subjects", "work_styles")):
        return {"status": "error", "message": "Enter at least one interest, skill, subject, or work style."}

    return {"status": "success", "profile": profile}


def score_career(profile: Dict[str, Any], career: Dict[str, Any]) -> Dict[str, Any]:
    """
    Weighted transparent matching:
    interests 35%, skills 35%, subjects 20%, work style 10%.
    A category with no student input is excluded from the denominator.
    """
    weights = {
        "interests": 0.35,
        "skills": 0.35,
        "subjects": 0.20,
        "work_styles": 0.10
    }

    weighted_total = 0.0
    active_weight = 0.0
    matched = {}
    missing = {}

    for category, weight in weights.items():
        student_values = set(profile.get(category, []))
        career_values = set(career.get(category, []))

        if not student_values:
            matched[category] = []
            missing[category] = []
            continue

        overlap = sorted(student_values.intersection(career_values))
        matched[category] = overlap
        missing[category] = sorted(student_values.difference(career_values))

        category_score = len(overlap) / max(1, len(student_values))
        weighted_total += category_score * weight
        active_weight += weight

    score = (weighted_total / active_weight) * 100 if active_weight else 0.0

    return {
        "score": round(score, 2),
        "matched": matched,
        "unmatched_profile_items": missing
    }


def recommend_careers(profile: Dict[str, Any], top_n: int = 5) -> Dict[str, Any]:
    """Rank career profiles by transparent weighted matching score."""
    try:
        top_n = int(top_n)
        if top_n < 1:
            return {"status": "error", "message": "top_n must be at least 1."}

        results = []
        for career_name, career_data in CAREER_PROFILES.items():
            scored = score_career(profile, career_data)
            results.append({
                "career": career_name,
                "score": scored["score"],
                "matched": scored["matched"],
                "description": career_data["description"],
                "learning_path": career_data["learning"]
            })

        results.sort(key=lambda item: (-item["score"], item["career"]))
        return {
            "status": "success",
            "recommendations": results[:top_n],
            "all_results": results
        }

    except (TypeError, ValueError) as exc:
        return {"status": "error", "message": f"Invalid recommendation setting: {exc}"}


def explain_recommendation(item: Dict[str, Any]) -> str:
    """Create an explanation from the matching evidence."""
    matched_items = []
    for category, values in item.get("matched", {}).items():
        if values:
            matched_items.extend(values)

    if matched_items:
        return "Matched profile factors: " + ", ".join(sorted(set(matched_items))) + "."
    return "No direct profile factors matched this career in the current sample dataset."


def generate_guidance_report(profile: Dict[str, Any], recommendations: List[Dict[str, Any]]) -> str:
    """Generate a structured report without allowing user text to alter scores."""
    lines = [
        "=" * 62,
        "             INTELLIGENT CAREER GUIDANCE REPORT",
        "=" * 62,
        "PROFILE SUMMARY",
        f"Interests   : {', '.join(profile.get('interests', [])) or 'Not supplied'}",
        f"Skills      : {', '.join(profile.get('skills', [])) or 'Not supplied'}",
        f"Subjects    : {', '.join(profile.get('subjects', [])) or 'Not supplied'}",
        f"Work styles : {', '.join(profile.get('work_styles', [])) or 'Not supplied'}",
        f"Goal        : {profile.get('goals') or 'Not supplied'}",
        "-" * 62,
        "SUGGESTED CAREER PATHS"
    ]

    for index, item in enumerate(recommendations, start=1):
        lines.extend([
            f"{index}. {item['career']} — Matching score: {item['score']}%",
            f"   Description: {item['description']}",
            f"   Explanation: {explain_recommendation(item)}",
            "   Suggested learning steps:"
        ])
        lines.extend([f"      - {step}" for step in item["learning_path"]])

    lines.extend([
        "-" * 62,
        "IMPORTANT NOTE",
        "This educational matching result is a starting point for exploration.",
        "It is not a psychometric test, admission decision, or guarantee of success.",
        "Discuss options with teachers, mentors, and qualified career counsellors.",
        "=" * 62
    ])
    return "\n".join(lines)


def log_interaction(profile: Dict[str, Any], result: Dict[str, Any], feedback: str = "") -> None:
    """Append successful or unsuccessful interactions to a CSV audit log."""
    file_exists = os.path.exists(LOG_FILE)
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow([
                "Timestamp", "Interests", "Skills", "Subjects", "Work Styles",
                "Top Recommendation", "Top Score", "Feedback", "Status"
            ])

        if result.get("status") == "success" and result.get("recommendations"):
            top = result["recommendations"][0]
            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "; ".join(profile.get("interests", [])),
                "; ".join(profile.get("skills", [])),
                "; ".join(profile.get("subjects", [])),
                "; ".join(profile.get("work_styles", [])),
                top["career"], top["score"], feedback, "success"
            ])
        else:
            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "; ".join(profile.get("interests", [])),
                "; ".join(profile.get("skills", [])),
                "; ".join(profile.get("subjects", [])),
                "; ".join(profile.get("work_styles", [])),
                "", "", feedback, result.get("status", "error")
            ])


def show_recommendation_chart(recommendations: List[Dict[str, Any]]) -> None:
    """Display a bar chart of the top career matching scores."""
    if not recommendations:
        print("No recommendations available to visualize.")
        return

    names = [item["career"] for item in recommendations]
    scores = [item["score"] for item in recommendations]

    plt.figure(figsize=(10, 5))
    plt.barh(names[::-1], scores[::-1])
    plt.xlabel("Profile matching score (%)")
    plt.title("Career Guidance — Matching Scores")
    plt.xlim(0, 100)
    plt.grid(axis="x", alpha=0.3)
    plt.tight_layout()
    plt.show()


def adapt_profile(profile: Dict[str, Any], feedback: str) -> Dict[str, Any]:
    """
    Simple preference adaptation.
    Feedback syntax: 'add interest: robotics' or 'remove skill: writing'.
    The profile is copied; the original remains unchanged.
    """
    updated = {key: (value.copy() if isinstance(value, list) else value)
               for key, value in profile.items()}

    feedback = str(feedback).strip()
    if ":" not in feedback:
        return {"status": "error", "message": "Use 'add interest: robotics' or 'remove skill: writing'."}

    action, value = feedback.split(":", 1)
    parts = action.strip().lower().split()
    value = value.strip().lower()

    if len(parts) != 2 or parts[0] not in {"add", "remove"}:
        return {"status": "error", "message": "Feedback action must be add or remove followed by a profile category."}

    operation, category = parts
    category_aliases = {
        "interest": "interests", "interests": "interests",
        "skill": "skills", "skills": "skills",
        "subject": "subjects", "subjects": "subjects",
        "work style": "work_styles", "work styles": "work_styles",
        "work_style": "work_styles", "work_styles": "work_styles"
    }
    category = category_aliases.get(category, category.replace(" ", "_"))

    if category not in {"interests", "skills", "subjects", "work_styles"} or not value:
        return {"status": "error", "message": "Use a valid category and a non-empty value."}

    if operation == "add" and value not in updated[category]:
        updated[category].append(value)
    elif operation == "remove" and value in updated[category]:
        updated[category].remove(value)

    return {"status": "success", "profile": updated}


def analyze_multiple_profiles(profiles: List[Dict[str, Any]], top_n: int = 3) -> pd.DataFrame:
    """Compare the top career match for multiple student profiles."""
    rows = []
    for index, profile in enumerate(profiles, start=1):
        result = recommend_careers(profile, top_n=top_n)
        if result["status"] == "success" and result["recommendations"]:
            top = result["recommendations"][0]
            rows.append({
                "Profile": f"Student {index}",
                "Top Career": top["career"],
                "Matching Score (%)": top["score"]
            })
        else:
            rows.append({
                "Profile": f"Student {index}",
                "Top Career": "Unavailable",
                "Matching Score (%)": 0
            })
    return pd.DataFrame(rows)


def run_tests() -> None:
    """Run input, scoring, adaptation, and deterministic-consistency tests."""
    print("\n" + "=" * 62)
    print("              CAREER AGENT TEST SUMMARY")
    print("=" * 62)

    valid = collect_student_profile(
        "technology, problem solving",
        "programming, logical thinking",
        "computer science, mathematics",
        "analytical, independent",
        "Explore software and AI careers"
    )
    tests = []

    tests.append(("Valid profile", valid["status"] == "success"))
    empty = collect_student_profile("", "", "", "")
    tests.append(("Empty profile", empty["status"] == "error"))

    if valid["status"] == "success":
        profile = valid["profile"]
        result1 = recommend_careers(profile, top_n=5)
        result2 = recommend_careers(profile, top_n=5)
        tests.append(("Recommendation generation", result1["status"] == "success"))
        tests.append(("Deterministic consistency",
                      result1["recommendations"] == result2["recommendations"]))

        adapted = adapt_profile(profile, "add interest: robotics")
        tests.append(("Preference adaptation",
                      adapted["status"] == "success" and "robotics" in adapted["profile"]["interests"]))

        invalid_feedback = adapt_profile(profile, "change something")
        tests.append(("Invalid feedback handling", invalid_feedback["status"] == "error"))

        bad_top_n = recommend_careers(profile, top_n=0)
        tests.append(("Invalid top_n handling", bad_top_n["status"] == "error"))

    passed = sum(1 for _, ok in tests if ok)
    for name, ok in tests:
        print(f"{name:<32} : {'PASS' if ok else 'FAIL'}")

    print("-" * 62)
    print(f"Tests passed: {passed}/{len(tests)}")
    print("=" * 62)


def main() -> None:
    print("=" * 62)
    print("             INTELLIGENT CAREER GUIDANCE AGENT")
    print("=" * 62)
    print("Enter comma-separated profile details.")
    interests = input("Interests: ")
    skills = input("Skills: ")
    subjects = input("Favourite subjects: ")
    work_styles = input("Preferred work styles: ")
    goals = input("Career goals (optional): ")

    profile_result = collect_student_profile(
        interests, skills, subjects, work_styles, goals
    )

    if profile_result["status"] != "success":
        print("\nERROR:", profile_result["message"])
        log_interaction({}, profile_result)
        return

    profile = profile_result["profile"]
    result = recommend_careers(profile, top_n=5)

    if result["status"] != "success":
        print("\nERROR:", result["message"])
        log_interaction(profile, result)
        return

    print("\n" + generate_guidance_report(profile, result["recommendations"]))
    log_interaction(profile, result)

    print("\nWould you like to refine the profile? (yes/no)")
    choice = input("Choice: ").strip().lower()
    if choice == "yes":
        feedback = input("Feedback (example: add interest: robotics): ")
        adapted = adapt_profile(profile, feedback)
        if adapted["status"] == "success":
            profile = adapted["profile"]
            revised = recommend_careers(profile, top_n=5)
            print("\nUPDATED RECOMMENDATIONS")
            print(generate_guidance_report(profile, revised["recommendations"]))
            log_interaction(profile, revised, feedback)
        else:
            print("Feedback error:", adapted["message"])

    show_recommendation_chart(result["recommendations"])

    try:
        log_data = pd.read_csv(LOG_FILE)
        print("\nTotal interactions logged:", len(log_data))
    except (FileNotFoundError, pd.errors.EmptyDataError):
        print("\nNo interaction log available yet.")

    run_tests()


if __name__ == "__main__":
    main()
