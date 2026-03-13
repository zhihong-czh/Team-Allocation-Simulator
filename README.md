# Team Allocation Simulator

**SC1003 Introduction to Computational Thinking and Programming**  

Automates the formation of diverse student teams for the Introduction to Data Science course. Given a CSV of student records, the program forms teams within each tutorial group while balancing **school**, **gender**, and **CGPA** diversity.

---

## What it does

- **Input:** A CSV file of student records (Tutorial Group, Student ID, Name, School, Gender, CGPA).
- **Output:** A CSV file with the same data plus a **Team Assigned** column (e.g. Team 1, Team 2, …).

Teams are formed **per tutorial group** and follow these rules (scaled by team size):

| Rule        | Limit per team                          |
|------------|------------------------------------------|
| School     | At most `team_size // 2` from one school |
| Gender     | At most `ceil(team_size / 2)` same gender |
| CGPA band  | At most `team_size // 2` in same band (high/mid/low) |

CGPA bands: **high** ≥ 4.14, **mid** 4.05–4.13, **low** ≤ 4.04.

---

## Requirements

- **Python 3.6+** (no extra packages required for basic use).
- **matplotlib** (optional): used only for evaluation bar chart and histograms. If not installed, the script still runs and prints diversity stats. To install: `pip install matplotlib`.

---

## How to run

### Command line

Default: read `records.csv`, write `new_records.csv`, team size **5**.

```bash
python team_allocation_simulator.py
```

Optional: set team size (2–10) as first argument:

```bash
python team_allocation_simulator.py 6
```

Custom input/output from code:

```python
from team_allocation_simulator import process_and_save_teams, evaluate_teams, TEAM_SIZE

all_teams = process_and_save_teams(
    input_filename="records.csv",
    output_filename="new_records.csv",
    team_size=TEAM_SIZE
)
evaluate_teams(all_teams, TEAM_SIZE)
```

---

## Input CSV format

First row must be a header. Each row is one student.

| Column         | Description        |
|----------------|--------------------|
| Tutorial Group | e.g. T01, T02      |
| Student ID     | Unique identifier  |
| Name           | Student name       |
| School         | e.g. SCSE, NBS     |
| Gender         | e.g. Male, Female  |
| CGPA           | Numeric (e.g. 3.8) |

---

## Output CSV format

Same columns as input, plus:

| Column        | Description              |
|---------------|--------------------------|
| Team Assigned | e.g. Team 1, Team 2, …   |

Column order in the file: Tutorial Group, Student ID, School, Name, Gender, CGPA, Team Assigned.

---

## Project structure

| Item                         | Description                                      |
|-----------------------------|--------------------------------------------------|
| `team_allocation_simulator.py` | Main script: CSV in → teams → CSV out + evaluation |
| `records.csv`                | Input data (create or use your own)             |
| `new_records.csv`            | Generated output (created when you run the script) |

---

## Algorithm overview

1. **Load** student records from CSV and **group by tutorial**.
2. **School diversity:** Build initial teams so no team has more than half its members from one school.
3. **Gender balance:** Assign leftover students so no team has more than half from one gender.
4. **Fill remaining** into existing or new teams up to the chosen team size.
5. **CGPA balance:** Swap members between teams to respect the CGPA-band limit per team.
6. **Save** the final assignment to CSV and (if matplotlib is available) **evaluate** with a bar chart and histograms.

Invalid or missing CGPA values are replaced with `0.0` and a warning is printed.