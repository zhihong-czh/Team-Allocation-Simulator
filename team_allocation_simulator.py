import math
import sys

# Optional: matplotlib for evaluation and visualizations
try:
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

TEAM_SIZE = 5
MAX_TEAM_SIZE = 10


def float_precaution(student_cgpa, student_name, default=0.0):
    """Ensure CGPA is a valid float; on failure print warning and return default."""
    try:
        return float(student_cgpa)
    except (ValueError, TypeError):
        print(f"!!! Warning : Invalid CGPA value for student {student_name}. Using {default}!!!")
        return default


def load_file(filename):
    """Read CSV of student records; return list of dicts (Tutorial Group, Student ID, Name, School, Gender, CGPA)."""
    students = []
    with open(filename, mode="r") as file:
        lines = file.read().strip().splitlines()

    if len(lines) == 0:
        return students

    headers = [h.strip() for h in lines[0].split(",")]

    for line in lines[1:]:
        if line.strip() == "":
            continue
        cols = [c.strip() for c in line.split(",")]
        row_dict = dict(zip(headers, cols))
        student_cgpa = float_precaution(row_dict["CGPA"], row_dict["Name"], default=0.0)
        student_record = {
            "Tutorial Group": row_dict["Tutorial Group"],
            "Student ID": row_dict["Student ID"],
            "Name": row_dict["Name"],
            "School": row_dict["School"],
            "Gender": row_dict["Gender"],
            "CGPA": student_cgpa,
        }
        students.append(student_record)

    return students


def groupby_tutorial(students):
    """Group students by tutorial group; return dict mapping tutorial name -> list of student dicts."""
    tutorial_group = {}
    for student in students:
        tutorial = student["Tutorial Group"]
        if tutorial not in tutorial_group:
            tutorial_group[tutorial] = []
        tutorial_group[tutorial].append(student)
    return tutorial_group


def create_team():
    """Return an empty team structure with a 'Members' list."""
    return {"Members": []}


def team_available(team, team_size):
    """Return True if the team has fewer than team_size members."""
    return len(team["Members"]) < team_size


def add_student(team, student):
    """Append student to team['Members']."""
    team["Members"].append(student)


def count_same_school(team, school_name):
    """Return number of members in team from the given school."""
    return sum(1 for m in team["Members"] if m["School"] == school_name)


def groupby_school(students_by_tutorial, team_size):
    """Form initial teams by school diversity (at most team_size//2 from same school). Returns (teams, leftovers)."""
    max_teams = math.ceil(50 / team_size) if team_size > 0 else MAX_TEAM_SIZE
    school_groups = {}
    for student in students_by_tutorial:
        school = student["School"]
        if school not in school_groups:
            school_groups[school] = []
        school_groups[school].append(student)

    teams = []
    teamed_list = []

    for school_name, students_list in school_groups.items():
        for student in students_list:
            placed = False
            for team in teams:
                if team_available(team, team_size):
                    if count_same_school(team, school_name) < max(1, team_size // 2):
                        add_student(team, student)
                        teamed_list.append(student["Student ID"])
                        placed = True
                        break
            if not placed and len(teams) < max_teams:
                new_team = create_team()
                add_student(new_team, student)
                teams.append(new_team)
                teamed_list.append(student["Student ID"])

    leftovers = [s for s in students_by_tutorial if s["Student ID"] not in teamed_list]
    return teams, leftovers


def count_same_gender(team, gender):
    """Return number of members in team with the given gender."""
    return sum(1 for m in team["Members"] if m["Gender"] == gender)


def groupby_gender(teams, leftovers, team_size):
    """Place leftover students into teams while respecting gender balance (at most ceil(team_size/2) same gender). Returns remaining leftovers."""
    max_teams = math.ceil(50 / team_size) if team_size > 0 else MAX_TEAM_SIZE
    gender_group = {}
    for student in leftovers:
        g = student["Gender"]
        if g not in gender_group:
            gender_group[g] = []
        gender_group[g].append(student)

    genders = list(gender_group.keys())
    gender_index = 0
    teamed_list = []

    while True:
        if all(len(gender_group[g]) == 0 for g in genders):
            break
        current_gender = genders[gender_index % len(genders)]
        if len(gender_group[current_gender]) == 0:
            gender_index += 1
            continue

        student = gender_group[current_gender].pop(0)
        placed = False
        max_same_gender = math.ceil(team_size / 2)

        for team in teams:
            if team_available(team, team_size) and count_same_gender(team, current_gender) < max_same_gender:
                add_student(team, student)
                teamed_list.append(student["Student ID"])
                placed = True
                break

        if not placed:
            if len(teams) < max_teams:
                new_team = create_team()
                add_student(new_team, student)
                teams.append(new_team)
                teamed_list.append(student["Student ID"])
            else:
                best_team = min(teams, key=lambda t: len(t["Members"]))
                add_student(best_team, student)
                teamed_list.append(student["Student ID"])

        gender_index += 1

    leftovers2 = []
    for g in gender_group:
        for student in gender_group[g]:
            if student["Student ID"] not in teamed_list:
                leftovers2.append(student)
    return leftovers2


def cgpa_band(cgpa):
    """Return 'high' (>=4.14), 'mid' (4.05-4.13), or 'low' (<=4.04)."""
    if cgpa >= 4.14:
        return "high"
    if cgpa > 4.04:
        return "mid"
    return "low"


def cgpa_counts(team):
    """Return counts of members in each CGPA band for the team."""
    counts = {"high": 0, "mid": 0, "low": 0}
    for member in team["Members"]:
        counts[cgpa_band(member["CGPA"])] += 1
    return counts


def groupby_cgpa(teams, team_size):
    """Balance CGPA bands across teams by swapping; at most team_size//2 in same band per team."""
    max_per_band = max(1, team_size // 2)
    improved = True
    while improved:
        improved = False
        for index in range(len(teams)):
            counts_index = cgpa_counts(teams[index])
            over_band = None
            for band in ["high", "mid", "low"]:
                if counts_index[band] > max_per_band:
                    over_band = band
                    break
            if over_band is None:
                continue

            swap_out = next((m for m in teams[index]["Members"] if cgpa_band(m["CGPA"]) == over_band), None)
            if swap_out is None:
                continue

            swapped = False
            for j in range(len(teams)):
                if j == index:
                    continue
                counts_j = cgpa_counts(teams[j])
                if counts_j[over_band] >= max_per_band:
                    continue
                swap_in = next((m for m in teams[j]["Members"] if cgpa_band(m["CGPA"]) != over_band), None)
                if swap_in is None:
                    continue

                teams[index]["Members"].remove(swap_out)
                teams[j]["Members"].append(swap_out)
                teams[j]["Members"].remove(swap_in)
                teams[index]["Members"].append(swap_in)
                improved = True
                swapped = True
                break
            if swapped:
                break


def form_teams(tutorial_students, team_size):
    """Form diverse teams: school -> gender -> fill remaining -> balance CGPA. Returns list of teams."""
    teams, leftovers = groupby_school(tutorial_students, team_size)
    leftovers2 = groupby_gender(teams, leftovers, team_size)

    max_teams = math.ceil(50 / team_size) if team_size > 0 else MAX_TEAM_SIZE

    for student in leftovers2:
        placed = False
        for team in teams:
            if team_available(team, team_size):
                add_student(team, student)
                placed = True
                break
        if not placed:
            if len(teams) < max_teams:
                new_team = create_team()
                add_student(new_team, student)
                teams.append(new_team)
            else:
                best_team = min(teams, key=lambda t: len(t["Members"]))
                add_student(best_team, student)

    groupby_cgpa(teams, team_size)
    return teams


def group_inrows(tutorial_group_name, teams, index):
    """Convert teams into flat rows for CSV: each row has student fields + 'Team Assigned'. Returns (rows, next_team_index)."""
    rows = []
    team_index = index
    for team in teams:
        team_label = "Team " + str(team_index)
        for member in team["Members"]:
            rows.append({
                "Tutorial Group": member["Tutorial Group"],
                "Student ID": member["Student ID"],
                "Name": member["Name"],
                "School": member["School"],
                "Gender": member["Gender"],
                "CGPA": member["CGPA"],
                "Team Assigned": team_label,
            })
        team_index += 1
    return rows, team_index


def save_file(students_in_teams, filename):
    """Write list of student dicts (with Team Assigned) to CSV."""
    header_cols = ["Tutorial Group", "Student ID", "School", "Name", "Gender", "CGPA", "Team Assigned"]
    with open(filename, mode="w") as file:
        file.write(",".join(header_cols) + "\n")
        for student in students_in_teams:
            row_values = [
                str(student["Tutorial Group"]),
                str(student["Student ID"]),
                str(student["School"]),
                str(student["Name"]),
                str(student["Gender"]),
                str(student["CGPA"]),
                str(student["Team Assigned"]),
            ]
            file.write(",".join(row_values) + "\n")


def process_and_save_teams(input_filename="records.csv", output_filename="new_records.csv", team_size=None):
    """Load records, form teams per tutorial, save to CSV. Returns all_teams for evaluation."""
    if team_size is None:
        team_size = TEAM_SIZE
    student_records = load_file(input_filename)
    tutorial_groups = groupby_tutorial(student_records)
    final_record = []
    all_teams = []
    team_index = 1

    for tutorial_name in sorted(tutorial_groups.keys()):
        tutorial_students = tutorial_groups[tutorial_name]
        print(f"Processing tutorial group {tutorial_name} ...")
        teams = form_teams(tutorial_students, team_size)
        new_rows, team_index = group_inrows(tutorial_name, teams, team_index)
        final_record.extend(new_rows)
        all_teams.extend(teams)

    save_file(final_record, output_filename)
    print(f"\nDone! File saved as: {output_filename}")
    return all_teams


def evaluate_teams(all_teams, team_size):
    """Print diversity stats and, if matplotlib is available, show bar chart and histograms."""
    total_teams = len(all_teams)
    print("\n===== TEAM DIVERSITY EVALUATION =====")
    print(f"Total number of teams formed: {total_teams}\n")

    school_ok = gender_ok = cgpa_ok = 0
    school_counts = []
    gender_counts = []
    cgpa_band_counts = []

    max_school = team_size // 2
    max_gender = math.ceil(team_size / 2)
    max_cgpa = team_size // 2

    for team in all_teams:
        school_dict = {}
        gender_dict = {}
        cgpa_dict = {"high": 0, "mid": 0, "low": 0}
        for member in team["Members"]:
            school_dict[member["School"]] = school_dict.get(member["School"], 0) + 1
            gender_dict[member["Gender"]] = gender_dict.get(member["Gender"], 0) + 1
            cgpa_dict[cgpa_band(member["CGPA"])] += 1

        ms = max(school_dict.values())
        mg = max(gender_dict.values())
        mc = max(cgpa_dict.values())
        school_counts.append(ms)
        gender_counts.append(mg)
        cgpa_band_counts.append(mc)

        if ms <= max_school:
            school_ok += 1
        if mg <= max_gender:
            gender_ok += 1
        if mc <= max_cgpa:
            cgpa_ok += 1

    print(f"Teams following school rule (≤{max_school} per school): {school_ok}/{total_teams}")
    print(f"Teams following gender rule (≤{max_gender} same gender): {gender_ok}/{total_teams}")
    print(f"Teams following CGPA-band rule (≤{max_cgpa} same band): {cgpa_ok}/{total_teams}")

    if HAS_MATPLOTLIB:
        labels = ["School rule", "Gender rule", "CGPA-band rule"]
        plt.bar(labels, [school_ok, gender_ok, cgpa_ok], color=["skyblue", "lightgreen", "salmon"])
        plt.title("Number of Teams Meeting Each Rule")
        plt.ylabel("Teams")
        plt.show()

        bins = [i + 0.5 for i in range(team_size + 2)]
        plt.hist(school_counts, bins=bins, color="skyblue", rwidth=0.8)
        plt.title("Teams by Max Same-School Count")
        plt.xlabel("Max number from same School")
        plt.ylabel("Teams")
        plt.show()

        plt.hist(gender_counts, bins=bins, color="lightgreen", rwidth=0.8)
        plt.title("Teams by Max Same-Gender Count")
        plt.xlabel("Max number of same Gender")
        plt.ylabel("Teams")
        plt.show()

        plt.hist(cgpa_band_counts, bins=bins, color="salmon", rwidth=0.8)
        plt.title("Teams by Max Same-CGPA-Band Count")
        plt.xlabel("Max number in same CGPA Band")
        plt.ylabel("Teams")
        plt.show()


def main():
    input_file = "records.csv"
    output_file = "new_records.csv"
    team_size = TEAM_SIZE

    if len(sys.argv) > 1:
        try:
            team_size = int(sys.argv[1])
            if team_size < 2 or team_size > 10:
                team_size = TEAM_SIZE
        except ValueError:
            pass

    all_teams = process_and_save_teams(input_file, output_file, team_size=team_size)
    evaluate_teams(all_teams, team_size)


if __name__ == "__main__":
    main()
