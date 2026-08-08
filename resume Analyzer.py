
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import re
import csv


# ============================================================
# COLORS
# ============================================================

NAVY = "#17365D"
BLUE = "#2563EB"
LIGHT_BLUE = "#EAF2FF"
BG = "#F4F7FB"
WHITE = "#FFFFFF"
TEXT = "#1E293B"
GRAY = "#64748B"
GREEN = "#15803D"
RED = "#B91C1C"
ORANGE = "#D97706"
BORDER = "#D9E2EC"
LIGHT_GREEN = "#ECFDF5"
LIGHT_RED = "#FEF2F2"
LIGHT_ORANGE = "#FFF7ED"


# ============================================================
# GLOBAL DATA
# ============================================================

resume_files = []
results = []
requirements = []


# ============================================================
# BASIC FUNCTIONS
# ============================================================

def clean_value(value):
    value = re.sub(r"\s+", " ", value or "")
    return value.strip(" :-|,;")


def normalize(text):
    text = (text or "").lower()

    text = text.replace("c++", "cplusplus")
    text = text.replace("c#", "csharp")
    text = text.replace("node.js", "nodejs")
    text = text.replace("power bi", "powerbi")
    text = text.replace("machine learning", "machinelearning")
    text = text.replace("deep learning", "deeplearning")

    text = re.sub(r"[^a-z0-9+#./@\- ]", " ", text)

    return re.sub(r"\s+", " ", text).strip()


def unique(items):

    result = []
    seen = set()

    for item in items:

        key = normalize(item)

        if key and key not in seen:

            seen.add(key)
            result.append(item.strip())

    return result


# ============================================================
# READ RESUME
# ============================================================

def read_resume(file_path):

    try:

        with open(
            file_path,
            "r",
            encoding="utf-8",
            errors="ignore"
        ) as file:

            return file.read()

    except Exception as e:

        messagebox.showerror(
            "File Error",
            "Cannot read:\n\n" +
            file_path +
            "\n\n" +
            str(e)
        )

        return ""


# ============================================================
# SECTION DETECTION
# ============================================================

def get_section(text, section_name):

    lines = text.splitlines()

    start = -1

    target = section_name.lower().strip()

    for i, line in enumerate(lines):

        clean = line.strip().lower()

        if clean == target:

            start = i + 1
            break

        if clean.startswith(target + ":"):

            start = i + 1
            break

    if start == -1:

        return ""

    section_lines = []

    headings = [
        "education",
        "experience",
        "work experience",
        "professional experience",
        "employment",
        "skills",
        "technical skills",
        "projects",
        "certifications",
        "summary",
        "profile",
        "objective",
        "contact",
        "personal details",
        "achievements",
        "internship",
        "internships",
        "languages",
        "references"
    ]

    for i in range(start, len(lines)):

        line = lines[i].strip()

        low = line.lower()

        if low in headings:

            break

        if line:

            section_lines.append(line)

    return "\n".join(section_lines)


# ============================================================
# NAME
# ============================================================

def get_name(text, file_path):

    lines = text.splitlines()

    # Explicit Name field
    for line in lines:

        match = re.match(
            r"^\s*name\s*[:\-]\s*(.+)$",
            line,
            re.IGNORECASE
        )

        if match:

            name = clean_value(match.group(1))

            if name:
                return name

    # Candidate Name
    for line in lines:

        match = re.match(
            r"^\s*candidate\s+name\s*[:\-]\s*(.+)$",
            line,
            re.IGNORECASE
        )

        if match:

            name = clean_value(match.group(1))

            if name:
                return name

    # First suitable line
    for line in lines[:12]:

        line = clean_value(line)

        if not line:
            continue

        if "@" in line:
            continue

        if re.search(r"\d", line):
            continue

        if line.lower() in [
            "resume",
            "curriculum vitae",
            "cv",
            "profile",
            "resume profile"
        ]:
            continue

        words = line.split()

        if 2 <= len(words) <= 5:

            valid = True

            for word in words:

                if not re.fullmatch(
                    r"[A-Za-z.'\-]+",
                    word
                ):

                    valid = False
                    break

            if valid:
                return line

    # Filename fallback
    name = os.path.splitext(
        os.path.basename(file_path)
    )[0]

    name = re.sub(
        r"[_\-]+",
        " ",
        name
    )

    return clean_value(name)


# ============================================================
# EMAIL
# ============================================================

def get_email(text):

    matches = re.findall(
        r"\b[A-Za-z0-9._%+\-]+"
        r"@[A-Za-z0-9.\-]+\."
        r"[A-Za-z]{2,}\b",
        text
    )

    if matches:

        return matches[0]

    return "Not Found"


# ============================================================
# PHONE
# ============================================================

def normalize_phone(value):

    value = clean_value(value)

    digits = re.sub(
        r"\D",
        "",
        value
    )

    if digits.startswith("0091") and len(digits) == 14:

        digits = digits[4:]

    elif digits.startswith("91") and len(digits) == 12:

        digits = digits[2:]

    if (
        len(digits) == 10
        and digits[0] in "6789"
    ):

        return "+91 " + digits

    return "Not Found"


def get_phone(text):

    # First look only near phone labels
    phone_patterns = [

        r"(?:phone|mobile|contact|telephone)"
        r"(?:\s*(?:number|no\.?))?"
        r"\s*[:\-]?\s*"
        r"(\+?\s*(?:91[\s\-]?)?"
        r"[6-9]\d{4}[\s\-]?\d{5})",

        r"(?:phone|mobile|contact|telephone)"
        r"(?:\s*(?:number|no\.?))?"
        r"\s*[:\-]?\s*"
        r"(\+?\s*(?:91[\s\-]?)?"
        r"[6-9]\d{2}[\s\-]?\d{3}[\s\-]?\d{4})"
    ]

    for pattern in phone_patterns:

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:

            phone = normalize_phone(
                match.group(1)
            )

            if phone != "Not Found":

                return phone

    # Search line-by-line only if phone-related word exists
    for line in text.splitlines():

        low = line.lower()

        if not any(
            word in low
            for word in [
                "phone",
                "mobile",
                "contact",
                "telephone"
            ]
        ):
            continue

        numbers = re.findall(
            r"(?:\+?\s*(?:91[\s\-]?)?)?"
            r"[6-9]\d(?:[\s\-]?\d){8}",
            line
        )

        for number in numbers:

            phone = normalize_phone(number)

            if phone != "Not Found":

                return phone

    # Finally look for a standalone Indian mobile number
    # but avoid numbers connected to years
    for match in re.finditer(
        r"(?<!\d)([6-9]\d{9})(?!\d)",
        text
    ):

        number = match.group(1)

        # Check surrounding text
        start = max(0, match.start() - 20)
        end = min(len(text), match.end() + 20)

        surrounding = text[start:end].lower()

        # Avoid obvious year/date cases
        if re.search(
            r"(19|20)\d{2}",
            surrounding
        ):
            continue

        return "+91 " + number

    return "Not Found"


# ============================================================
# LOCATION
# ============================================================

def get_location(text):

    patterns = [

        r"^\s*location\s*[:\-]\s*(.+)$",

        r"^\s*city\s*[:\-]\s*(.+)$",

        r"^\s*address\s*[:\-]\s*(.+)$",

        r"^\s*residing\s+in\s*[:\-]?\s*(.+)$",

        r"^\s*based\s+in\s*[:\-]?\s*(.+)$",

        r"^\s*place\s*[:\-]\s*(.+)$"
    ]

    for line in text.splitlines():

        for pattern in patterns:

            match = re.match(
                pattern,
                line,
                re.IGNORECASE
            )

            if match:

                value = clean_value(
                    match.group(1)
                )

                if value:

                    return value

    return "Not Found"


# ============================================================
# EDUCATION
# ============================================================

def get_education(text):

    education = get_section(
        text,
        "Education"
    )

    if education:

        lines = []

        for line in education.splitlines():

            line = clean_value(line)

            if line:

                lines.append(line)

        if lines:

            return " | ".join(lines[:5])

    # Other possible headings
    for heading in [
        "Academic Qualifications",
        "Qualification"
    ]:

        education = get_section(
            text,
            heading
        )

        if education:

            lines = [
                clean_value(x)
                for x in education.splitlines()
                if clean_value(x)
            ]

            if lines:

                return " | ".join(lines[:5])

    # Explicit qualification
    for line in text.splitlines():

        match = re.match(
            r"^\s*(degree|qualification)"
            r"\s*[:\-]\s*(.+)$",
            line,
            re.IGNORECASE
        )

        if match:

            return clean_value(
                match.group(2)
            )

    return "Not Found"


# ============================================================
# EXPERIENCE
# ============================================================

def get_experience(text):

    experience = get_section(
        text,
        "Experience"
    )

    if not experience:

        experience = get_section(
            text,
            "Work Experience"
        )

    if not experience:

        experience = get_section(
            text,
            "Professional Experience"
        )

    if not experience:

        experience = get_section(
            text,
            "Employment"
        )

    if experience:

        match = re.search(
            r"\b\d+(?:\.\d+)?\s*\+?"
            r"\s*(?:years?|yrs?)\b",
            experience,
            re.IGNORECASE
        )

        if match:

            return match.group(0)

        lines = [
            clean_value(x)
            for x in experience.splitlines()
            if clean_value(x)
        ]

        if lines:

            return " | ".join(
                lines[:2]
            )[:200]

    # Search entire resume
    patterns = [

        r"\b\d+(?:\.\d+)?\s*\+?"
        r"\s*(?:years?|yrs?)"
        r"(?:\s+of)?"
        r"\s+(?:relevant\s+)?experience\b",

        r"\b\d+(?:\.\d+)?\s*\+?"
        r"\s*(?:years?|yrs?)\b"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:

            return match.group(0)

    # Fresher detection
    if re.search(
        r"\bfresher\b|\bfresh graduate\b|\bentry level\b",
        text,
        re.IGNORECASE
    ):

        return "Fresher"

    return "Not Found"


# ============================================================
# SKILLS
# ============================================================

def get_skills(text):

    skills = get_section(
        text,
        "Skills"
    )

    if not skills:

        skills = get_section(
            text,
            "Technical Skills"
        )

    if not skills:

        skills = get_section(
            text,
            "Core Skills"
        )

    if not skills:

        return "Not Found"

    lines = []

    for line in skills.splitlines():

        line = clean_value(line)

        if line:

            lines.append(line)

    return " | ".join(lines[:10])


# ============================================================
# SUMMARY
# ============================================================

def get_summary(text):

    summary = get_section(
        text,
        "Summary"
    )

    if not summary:

        summary = get_section(
            text,
            "Profile"
        )

    if not summary:

        summary = get_section(
            text,
            "Objective"
        )

    if summary:

        return clean_value(summary)[:500]

    return "Not Found"


# ============================================================
# REQUIREMENT EXTRACTION
# ============================================================

def extract_requirements(jd):

    normalized = normalize(jd)

    found = []

    # Degree requirements
    degree_patterns = [

        r"\bbachelor(?:'s)?\s+degree\b",

        r"\bmaster(?:'s)?\s+degree\b",

        r"\bb\.?\s*tech\b",

        r"\bb\.?\s*e\b",

        r"\bm\.?\s*tech\b",

        r"\bm\.?\s*e\b",

        r"\bbca\b",

        r"\bmca\b",

        r"\bmba\b",

        r"\bbsc\b",

        r"\bmsc\b"
    ]

    for pattern in degree_patterns:

        matches = re.findall(
            pattern,
            normalized,
            re.IGNORECASE
        )

        for item in matches:

            found.append(item)

    # Experience
    matches = re.findall(
        r"\b\d+(?:\.\d+)?\s*\+?"
        r"\s*years?\s+(?:of\s+)?experience\b",
        normalized
    )

    for item in matches:

        found.append(item)

    # Important technology dictionary
    known_skills = [

        "python",
        "java",
        "c",
        "c++",
        "c#",
        "javascript",
        "typescript",
        "html",
        "css",
        "react",
        "reactjs",
        "angular",
        "vue",
        "node.js",
        "nodejs",
        "express",
        "django",
        "flask",
        "spring",
        "spring boot",
        "sql",
        "mysql",
        "postgresql",
        "mongodb",
        "oracle",
        "firebase",
        "git",
        "github",
        "docker",
        "kubernetes",
        "aws",
        "azure",
        "gcp",
        "machine learning",
        "deep learning",
        "artificial intelligence",
        "data science",
        "data analytics",
        "pandas",
        "numpy",
        "scikit-learn",
        "tensorflow",
        "pytorch",
        "keras",
        "power bi",
        "tableau",
        "excel",
        "hadoop",
        "spark",
        "kafka",
        "linux",
        "rest api",
        "api",
        "oop",
        "object oriented programming"
    ]

    jd_lower = jd.lower()

    for skill in known_skills:

        if skill.lower() in jd_lower:

            found.append(skill)

    # Generic keywords
    keywords = re.findall(
        r"\b[A-Za-z][A-Za-z0-9+#./\-]{2,}\b",
        normalized
    )

    ignored = {

        "the",
        "and",
        "for",
        "with",
        "from",
        "that",
        "this",
        "will",
        "have",
        "has",
        "are",
        "you",
        "your",
        "our",
        "their",
        "they",
        "candidate",
        "candidates",
        "experience",
        "years",
        "skills",
        "skill",
        "required",
        "requirements",
        "responsibilities",
        "responsibility",
        "knowledge",
        "ability",
        "strong",
        "good",
        "work",
        "working",
        "team",
        "role",
        "position",
        "job",
        "company",
        "using",
        "used",
        "use",
        "should",
        "must",
        "preferred",
        "looking",
        "seeking",
        "developer",
        "development",
        "candidate",
        "description",
        "qualification",
        "qualifications"
    }

    for word in keywords:

        if word in ignored:
            continue

        if len(word) < 3:
            continue

        # Don't add numbers
        if word.isdigit():
            continue

        found.append(word)

    return unique(found)


# ============================================================
# ALTERNATIVES
# ============================================================

ALTERNATIVES = {

    "javascript": [
        "javascript",
        "java script"
    ],

    "typescript": [
        "typescript",
        "type script"
    ],

    "cplusplus": [
        "c++",
        "cplusplus"
    ],

    "csharp": [
        "c#",
        "csharp"
    ],

    "mysql": [
        "mysql",
        "my sql"
    ],

    "mongodb": [
        "mongodb",
        "mongo db"
    ],

    "react": [
        "react",
        "reactjs",
        "react js"
    ],

    "nodejs": [
        "node.js",
        "nodejs",
        "node js"
    ],

    "powerbi": [
        "power bi",
        "powerbi"
    ],

    "machinelearning": [
        "machine learning",
        "machinelearning"
    ],

    "deeplearning": [
        "deep learning",
        "deeplearning"
    ],

    "artificialintelligence": [
        "artificial intelligence",
        "artificialintelligence",
        "ai"
    ]
}


# ============================================================
# REQUIREMENT MATCHING
# ============================================================

def requirement_exists(requirement, resume):

    req = normalize(requirement)
    res = normalize(resume)

    if not req:

        return False

    # Direct phrase
    if " " in req:

        if req in res:

            return True

    else:

        if re.search(
            rf"(?<![a-z0-9])"
            rf"{re.escape(req)}"
            rf"(?![a-z0-9])",
            res
        ):

            return True

    # Alternatives
    alternatives = ALTERNATIVES.get(
        req,
        []
    )

    for alt in alternatives:

        alt = normalize(alt)

        if " " in alt:

            if alt in res:
                return True

        else:

            if re.search(
                rf"(?<![a-z0-9])"
                rf"{re.escape(alt)}"
                rf"(?![a-z0-9])",
                res
            ):

                return True

    # Special handling for degree
    if req in [
        "b tech",
        "btech",
        "b tech degree"
    ]:

        if any(
            x in res
            for x in [
                "btech",
                "b tech",
                "bachelor of technology"
            ]
        ):

            return True

    if req in [
        "b e",
        "be"
    ]:

        if any(
            x in res
            for x in [
                "b.e",
                "b e",
                "bachelor of engineering"
            ]
        ):

            return True

    if req in [
        "m tech",
        "mtech"
    ]:

        if any(
            x in res
            for x in [
                "mtech",
                "m tech",
                "master of technology"
            ]
        ):

            return True

    # Experience requirement
    experience_match = re.search(
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?",
        req
    )

    if experience_match:

        required_years = float(
            experience_match.group(1)
        )

        resume_match = re.search(
            r"(\d+(?:\.\d+)?)\s*\+?\s*"
            r"(?:years?|yrs?)",
            res
        )

        if resume_match:

            resume_years = float(
                resume_match.group(1)
            )

            if resume_years >= required_years:

                return True

    return False


# ============================================================
# ANALYZE ONE RESUME
# ============================================================

def analyze_one_resume(
    resume_text,
    reqs
):

    matched = []
    missing = []

    for requirement in reqs:

        if requirement_exists(
            requirement,
            resume_text
        ):

            matched.append(requirement)

        else:

            missing.append(requirement)

    if not reqs:

        score = 0

    else:

        score = (
            len(matched)
            /
            len(reqs)
        ) * 100

    if score >= 70:

        status = "SHORTLISTED"

    elif score >= 40:

        status = "REVIEW"

    else:

        status = "REJECTED"

    return (
        matched,
        missing,
        score,
        status
    )


# ============================================================
# UPLOAD RESUMES
# ============================================================

def upload_resumes():

    global resume_files

    files = filedialog.askopenfilenames(

        title="Select Text Resumes",

        filetypes=[
            (
                "Text Resume Files",
                "*.txt"
            )
        ]
    )

    for path in files:

        if path not in resume_files:

            resume_files.append(path)

    update_file_table()

    upload_status.config(

        text=
        str(len(resume_files))
        +
        " resume(s) selected",

        fg=
        GREEN
        if resume_files
        else GRAY
    )

    update_dashboard()


# ============================================================
# CLEAR RESUMES
# ============================================================

def clear_resumes():

    global resume_files
    global results
    global requirements

    resume_files = []
    results = []
    requirements = []

    update_file_table()
    update_results()
    update_dashboard()

    upload_status.config(
        text="No resumes selected",
        fg=GRAY
    )


# ============================================================
# FILE TABLE
# ============================================================

def update_file_table():

    for item in file_table.get_children():

        file_table.delete(item)

    for number, path in enumerate(
        resume_files,
        1
    ):

        file_table.insert(

            "",
            tk.END,

            values=(

                number,

                os.path.basename(path)

            )
        )


# ============================================================
# ANALYZE RESUMES
# ============================================================

def analyze_resumes():

    global results
    global requirements

    jd = jd_box.get(
        "1.0",
        tk.END
    ).strip()

    if not jd:

        messagebox.showwarning(
            "Job Description Required",
            "Please enter a Job Description."
        )

        return

    if not resume_files:

        messagebox.showwarning(
            "Resume Required",
            "Please upload at least one TXT resume."
        )

        return

    requirements = extract_requirements(jd)

    if not requirements:

        messagebox.showwarning(
            "Requirements Not Found",
            "Please enter a meaningful Job Description."
        )

        return

    progress = tk.Toplevel(root)

    progress.title(
        "Analyzing Resumes"
    )

    progress.geometry(
        "520x240"
    )

    progress.resizable(
        False,
        False
    )

    progress.configure(
        bg=WHITE
    )

    progress.transient(root)

    progress.grab_set()

    tk.Label(

        progress,

        text="RESUME ANALYSIS",

        font=(
            "Arial",
            18,
            "bold"
        ),

        bg=WHITE,

        fg=NAVY

    ).pack(
        pady=(30, 8)
    )

    progress_label = tk.Label(

        progress,

        text="Preparing...",

        font=(
            "Arial",
            10
        ),

        bg=WHITE,

        fg=GRAY
    )

    progress_label.pack()

    bar = ttk.Progressbar(

        progress,

        length=420,

        maximum=len(resume_files),

        mode="determinate"
    )

    bar.pack(
        pady=20
    )

    results = []

    for index, path in enumerate(
        resume_files,
        1
    ):

        filename = os.path.basename(path)

        progress_label.config(

            text=
            "Analyzing "
            +
            str(index)
            +
            " / "
            +
            str(len(resume_files))
            +
            "\n"
            +
            filename
        )

        progress.update_idletasks()

        resume_text = read_resume(path)

        if len(
            resume_text.strip()
        ) < 10:

            results.append({

                "name":
                    os.path.splitext(filename)[0],

                "email":
                    "Not Found",

                "phone":
                    "Not Found",

                "location":
                    "Not Found",

                "education":
                    "Not Found",

                "experience":
                    "Not Found",

                "skills":
                    "Not Found",

                "summary":
                    "Not Found",

                "score":
                    None,

                "status":
                    "FILE EMPTY",

                "matched":
                    [],

                "missing":
                    requirements,

                "file":
                    path,

                "text":
                    ""
            })

            bar["value"] = index

            progress.update_idletasks()

            continue

        (
            matched,
            missing,
            score,
            status
        ) = analyze_one_resume(

            resume_text,
            requirements
        )

        results.append({

            "name":
                get_name(
                    resume_text,
                    path
                ),

            "email":
                get_email(
                    resume_text
                ),

            "phone":
                get_phone(
                    resume_text
                ),

            "location":
                get_location(
                    resume_text
                ),

            "education":
                get_education(
                    resume_text
                ),

            "experience":
                get_experience(
                    resume_text
                ),

            "skills":
                get_skills(
                    resume_text
                ),

            "summary":
                get_summary(
                    resume_text
                ),

            "score":
                score,

            "status":
                status,

            "matched":
                matched,

            "missing":
                missing,

            "file":
                path,

            "text":
                resume_text
        })

        bar["value"] = index

        progress.update_idletasks()

    progress.grab_release()
    progress.destroy()

    results.sort(
        key=lambda candidate:
        -1
        if candidate["score"] is None
        else candidate["score"],
        reverse=True
    )

    update_results()
    update_dashboard()

    show_results()


# ============================================================
# FILTER + SEARCH
# ============================================================

def filter_results():

    search_text = (
        search_entry.get()
        .lower()
        .strip()
    )

    selected_status = status_filter.get()

    for item in result_table.get_children():

        result_table.delete(item)

    displayed = 0

    for rank, candidate in enumerate(
        results,
        1
    ):

        searchable = (

            candidate["name"] + " " +

            candidate["email"] + " " +

            candidate["phone"] + " " +

            candidate["location"] + " " +

            candidate["education"] + " " +

            candidate["experience"] + " " +

            candidate["skills"]
        ).lower()

        if search_text not in searchable:

            continue

        if (
            selected_status != "All"
            and
            candidate["status"] != selected_status
        ):

            continue

        score = (

            "N/A"

            if candidate["score"] is None

            else
            f'{candidate["score"]:.1f}%'
        )

        result_table.insert(

            "",

            tk.END,

            values=(

                rank,

                candidate["name"],

                candidate["email"],

                candidate["phone"],

                candidate["location"],

                candidate["education"],

                candidate["experience"],

                score,

                candidate["status"]
            )
        )

        displayed += 1

    result_count_label.config(
        text=
        str(displayed)
        +
        " candidate(s)"
    )


# ============================================================
# UPDATE RESULTS
# ============================================================

def update_results():

    search_entry.delete(
        0,
        tk.END
    )

    status_filter.set(
        "All"
    )

    filter_results()


# ============================================================
# SORT HIGH TO LOW
# ============================================================

def sort_by_score():

    global results

    results.sort(

        key=lambda candidate:
        -1
        if candidate["score"] is None
        else candidate["score"],

        reverse=True
    )

    filter_results()


# ============================================================
# SORT LOW TO HIGH
# ============================================================

def sort_low_to_high():

    global results

    results.sort(

        key=lambda candidate:
        999
        if candidate["score"] is None
        else candidate["score"]
    )

    filter_results()


# ============================================================
# EXPORT CSV
# ============================================================

def export_csv():

    if not results:

        messagebox.showwarning(
            "No Results",
            "Please analyze resumes first."
        )

        return

    path = filedialog.asksaveasfilename(

        title="Save Candidate Report",

        defaultextension=".csv",

        filetypes=[
            (
                "CSV Files",
                "*.csv"
            )
        ]
    )

    if not path:

        return

    try:

        with open(
            path,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([

                "Rank",
                "Candidate",
                "Email",
                "Phone",
                "Location",
                "Education",
                "Experience",
                "Skills",
                "Score",
                "Status",
                "Matched Requirements",
                "Missing Requirements"

            ])

            for rank, candidate in enumerate(
                results,
                1
            ):

                score = (

                    ""

                    if candidate["score"] is None

                    else
                    f'{candidate["score"]:.1f}%'
                )

                writer.writerow([

                    rank,

                    candidate["name"],

                    candidate["email"],

                    candidate["phone"],

                    candidate["location"],

                    candidate["education"],

                    candidate["experience"],

                    candidate["skills"],

                    score,

                    candidate["status"],

                    ", ".join(
                        candidate["matched"]
                    ),

                    ", ".join(
                        candidate["missing"]
                    )
                ])

        messagebox.showinfo(
            "Export Successful",
            "Candidate report saved successfully."
        )

    except Exception as e:

        messagebox.showerror(
            "Export Error",
            str(e)
        )


# ============================================================
# EXPORT CANDIDATE REPORT
# ============================================================

def export_candidate_report():

    selected = result_table.selection()

    if not selected:

        messagebox.showwarning(
            "Select Candidate",
            "Please select a candidate first."
        )

        return

    values = result_table.item(
        selected[0],
        "values"
    )

    rank = int(values[0])

    candidate = results[rank - 1]

    path = filedialog.asksaveasfilename(

        title="Save Candidate Report",

        initialfile=
        candidate["name"] +
        "_report.txt",

        defaultextension=".txt",

        filetypes=[
            (
                "Text Files",
                "*.txt"
            )
        ]
    )

    if not path:

        return

    try:

        with open(
            path,
            "w",
            encoding="utf-8"
        ) as file:

            file.write(
                "RESUME AI - CANDIDATE REPORT\n"
            )

            file.write(
                "=" * 55 +
                "\n\n"
            )

            file.write(
                "Candidate: " +
                candidate["name"] +
                "\n"
            )

            file.write(
                "Email: " +
                candidate["email"] +
                "\n"
            )

            file.write(
                "Phone: " +
                candidate["phone"] +
                "\n"
            )

            file.write(
                "Location: " +
                candidate["location"] +
                "\n"
            )

            file.write(
                "Education: " +
                candidate["education"] +
                "\n"
            )

            file.write(
                "Experience: " +
                candidate["experience"] +
                "\n"
            )

            file.write(
                "Skills: " +
                candidate["skills"] +
                "\n"
            )

            file.write(
                "Summary: " +
                candidate["summary"] +
                "\n\n"
            )

            if candidate["score"] is not None:

                file.write(
                    "Matching Score: " +
                    f'{candidate["score"]:.1f}%\n'
                )

            else:

                file.write(
                    "Matching Score: N/A\n"
                )

            file.write(
                "Status: " +
                candidate["status"] +
                "\n\n"
            )

            file.write(
                "MATCHED REQUIREMENTS\n"
            )

            file.write(
                "-" * 35 +
                "\n"
            )

            for item in candidate["matched"]:

                file.write(
                    "[MATCHED] " +
                    item +
                    "\n"
                )

            if not candidate["matched"]:

                file.write(
                    "None\n"
                )

            file.write(
                "\nMISSING REQUIREMENTS\n"
            )

            file.write(
                "-" * 35 +
                "\n"
            )

            for item in candidate["missing"]:

                file.write(
                    "[MISSING] " +
                    item +
                    "\n"
                )

            if not candidate["missing"]:

                file.write(
                    "None\n"
                )

            file.write(
                "\nRESUME TEXT\n"
            )

            file.write(
                "-" * 35 +
                "\n"
            )

            file.write(
                candidate["text"]
            )

        messagebox.showinfo(
            "Report Saved",
            "Candidate report saved successfully."
        )

    except Exception as e:

        messagebox.showerror(
            "Save Error",
            str(e)
        )


# ============================================================
# SHOW CANDIDATE
# ============================================================

def show_candidate(event=None):

    selected = result_table.selection()

    if not selected:

        return

    values = result_table.item(
        selected[0],
        "values"
    )

    rank = int(values[0])

    candidate = results[rank - 1]

    window = tk.Toplevel(root)

    window.title(
        "Candidate Analysis"
    )

    window.geometry(
        "1100x800"
    )

    window.configure(
        bg=BG
    )

    # Header
    header = tk.Frame(
        window,
        bg=NAVY,
        height=75
    )

    header.pack(
        fill="x"
    )

    header.pack_propagate(False)

    tk.Label(

        header,

        text="CANDIDATE ANALYSIS",

        font=(
            "Arial",
            22,
            "bold"
        ),

        bg=NAVY,

        fg=WHITE

    ).pack(
        side="left",
        padx=30
    )

    # Canvas
    canvas = tk.Canvas(

        window,

        bg=BG,

        highlightthickness=0
    )

    scrollbar = ttk.Scrollbar(

        window,

        orient="vertical",

        command=canvas.yview
    )

    canvas.configure(
        yscrollcommand=scrollbar.set
    )

    scrollbar.pack(
        side="right",
        fill="y"
    )

    canvas.pack(
        side="left",
        fill="both",
        expand=True
    )

    body = tk.Frame(
        canvas,
        bg=BG
    )

    canvas_window = canvas.create_window(

        (0, 0),

        window=body,

        anchor="nw"
    )

    body.bind(

        "<Configure>",

        lambda event:
        canvas.configure(
            scrollregion=
            canvas.bbox("all")
        )
    )

    canvas.bind(

        "<Configure>",

        lambda event:
        canvas.itemconfigure(
            canvas_window,
            width=event.width
        )
    )

    # Candidate name
    tk.Label(

        body,

        text=candidate["name"],

        font=(
            "Arial",
            24,
            "bold"
        ),

        bg=BG,

        fg=NAVY

    ).pack(

        anchor="w",

        padx=30,

        pady=(25, 2)
    )

    tk.Label(

        body,

        text="Rank #" + str(rank),

        font=(
            "Arial",
            10
        ),

        bg=BG,

        fg=GRAY

    ).pack(

        anchor="w",

        padx=30,

        pady=(0, 18)
    )

    # Basic information
    basic = tk.Frame(

        body,

        bg=WHITE,

        highlightbackground=BORDER,

        highlightthickness=1
    )

    basic.pack(

        fill="x",

        padx=30
    )

    tk.Label(

        basic,

        text="BASIC INFORMATION",

        font=(
            "Arial",
            13,
            "bold"
        ),

        bg=WHITE,

        fg=NAVY

    ).pack(

        anchor="w",

        padx=20,

        pady=15
    )

    fields = [

        ("Name", candidate["name"]),

        ("Email", candidate["email"]),

        ("Phone", candidate["phone"]),

        ("Location", candidate["location"]),

        ("Education", candidate["education"]),

        ("Experience", candidate["experience"]),

        ("Skills", candidate["skills"]),

        ("Summary", candidate["summary"])
    ]

    for label, value in fields:

        row = tk.Frame(
            basic,
            bg=WHITE
        )

        row.pack(

            fill="x",

            padx=20,

            pady=5
        )

        tk.Label(

            row,

            text=label,

            width=14,

            anchor="w",

            font=(
                "Arial",
                10,
                "bold"
            ),

            bg=WHITE,

            fg=GRAY

        ).pack(
            side="left"
        )

        tk.Label(

            row,

            text=value,

            anchor="w",

            justify="left",

            wraplength=850,

            font=(
                "Arial",
                10
            ),

            bg=WHITE,

            fg=TEXT

        ).pack(

            side="left",

            fill="x",

            expand=True
        )

    # Score
    score_box = tk.Frame(

        body,

        bg=LIGHT_BLUE
    )

    score_box.pack(

        fill="x",

        padx=30,

        pady=18
    )

    score_text = (

        "N/A"

        if candidate["score"] is None

        else
        f'{candidate["score"]:.1f}%'
    )

    status_color = {

        "SHORTLISTED":
            GREEN,

        "REVIEW":
            ORANGE,

        "REJECTED":
            RED

    }.get(

        candidate["status"],

        GRAY
    )

    tk.Label(

        score_box,

        text="MATCHING SCORE",

        font=(
            "Arial",
            11,
            "bold"
        ),

        bg=LIGHT_BLUE,

        fg=GRAY

    ).pack(
        pady=(14, 2)
    )

    tk.Label(

        score_box,

        text=score_text,

        font=(
            "Arial",
            28,
            "bold"
        ),

        bg=LIGHT_BLUE,

        fg=BLUE

    ).pack()

    tk.Label(

        score_box,

        text=candidate["status"],

        font=(
            "Arial",
            11,
            "bold"
        ),

        bg=LIGHT_BLUE,

        fg=status_color

    ).pack(
        pady=(0, 14)
    )

    # Analysis
    analysis = tk.Frame(

        body,

        bg=WHITE,

        highlightbackground=BORDER,

        highlightthickness=1
    )

    analysis.pack(

        fill="both",

        expand=True,

        padx=30,

        pady=(0, 30)
    )

    tk.Label(

        analysis,

        text="MATCHING ANALYSIS",

        font=(
            "Arial",
            13,
            "bold"
        ),

        bg=WHITE,

        fg=NAVY

    ).pack(

        anchor="w",

        padx=20,

        pady=15
    )

    details = tk.Text(

        analysis,

        height=24,

        wrap="word",

        font=(
            "Arial",
            10
        ),

        bg=WHITE,

        fg=TEXT,

        relief="flat"
    )

    details.pack(

        fill="both",

        expand=True,

        padx=20,

        pady=(0, 20)
    )

    details.insert(

        tk.END,

        "MATCHED REQUIREMENTS\n",

        "heading"
    )

    details.insert(

        tk.END,

        "-" * 35 +
        "\n\n"
    )

    if candidate["matched"]:

        for item in candidate["matched"]:

            details.insert(
                tk.END,
                "✓ " + item + "\n"
            )

    else:

        details.insert(
            tk.END,
            "No matching requirements found.\n"
        )

    details.insert(

        tk.END,

        "\nMISSING REQUIREMENTS\n",

        "heading"
    )

    details.insert(

        tk.END,

        "-" * 35 +
        "\n\n"
    )

    if candidate["missing"]:

        for item in candidate["missing"]:

            details.insert(
                tk.END,
                "✗ " + item + "\n"
            )

    else:

        details.insert(
            tk.END,
            "No missing requirements.\n"
        )

    details.insert(

        tk.END,

        "\nRESUME TEXT\n",

        "heading"
    )

    details.insert(

        tk.END,

        "-" * 35 +
        "\n\n"
    )

    details.insert(
        tk.END,
        candidate["text"]
    )

    details.tag_config(

        "heading",

        font=(
            "Arial",
            11,
            "bold"
        ),

        foreground=NAVY
    )

    details.config(
        state="disabled"
    )


# ============================================================
# PAGE SWITCHING
# ============================================================

def show_page(page):

    dashboard_page.pack_forget()

    screening_page.pack_forget()

    results_page.pack_forget()

    page.pack(
        fill="both",
        expand=True
    )


def show_dashboard():

    show_page(
        dashboard_page
    )


def show_screening():

    show_page(
        screening_page
    )


def show_results():

    show_page(
        results_page
    )

    filter_results()


# ============================================================
# DASHBOARD UPDATE
# ============================================================

def update_dashboard():

    # Uploaded resumes
    dashboard_resume_count.config(
        text=str(
            len(resume_files)
        )
    )

    # Analyzed
    dashboard_analyzed.config(
        text=str(
            len(results)
        )
    )

    # Shortlisted
    shortlisted = sum(

        1
        for candidate in results
        if candidate["status"] == "SHORTLISTED"
    )

    dashboard_shortlisted.config(
        text=str(shortlisted)
    )

    # Review
    review_count = sum(

        1
        for candidate in results
        if candidate["status"] == "REVIEW"
    )

    dashboard_review.config(
        text=str(review_count)
    )

    # Rejected
    rejected_count = sum(

        1
        for candidate in results
        if candidate["status"] == "REJECTED"
    )

    dashboard_rejected.config(
        text=str(rejected_count)
    )

    # Average score
    valid_scores = [

        candidate["score"]

        for candidate in results

        if candidate["score"] is not None
    ]

    if valid_scores:

        average = (

            sum(valid_scores)
            /
            len(valid_scores)
        )

        dashboard_average.config(
            text=f"{average:.1f}%"
        )

    else:

        dashboard_average.config(
            text="0%"
        )

    # IMPORTANT:
    # This variable is now properly defined below.
    dashboard_skill_requirements.config(
        text=str(
            len(requirements)
        )
    )

    # Matched requirements
    total_matched = sum(

        len(candidate["matched"])

        for candidate in results
    )

    dashboard_matched_requirements.config(
        text=str(total_matched)
    )


# ============================================================
# MAIN WINDOW
# ============================================================

root = tk.Tk()

root.title(
    "Resume AI - Candidate Screening System"
)

root.geometry(
    "1500x900"
)

root.minsize(
    1150,
    700
)

root.configure(
    bg=BG
)


# ============================================================
# STYLE
# ============================================================

style = ttk.Style()

try:

    style.theme_use(
        "clam"
    )

except Exception:

    pass


style.configure(

    "Treeview",

    rowheight=38,

    font=(
        "Arial",
        10
    ),

    background=WHITE,

    fieldbackground=WHITE,

    foreground=TEXT
)


style.configure(

    "Treeview.Heading",

    font=(
        "Arial",
        10,
        "bold"
    ),

    background=NAVY,

    foreground=WHITE
)


style.map(

    "Treeview",

    background=[
        ("selected", LIGHT_BLUE)
    ],

    foreground=[
        ("selected", NAVY)
    ]
)


# ============================================================
# HEADER
# ============================================================

header = tk.Frame(

    root,

    bg=NAVY,

    height=80
)

header.pack(
    fill="x"
)

header.pack_propagate(
    False
)


tk.Label(

    header,

    text="RESUME AI",

    font=(
        "Arial",
        25,
        "bold"
    ),

    bg=NAVY,

    fg=WHITE

).pack(

    side="left",

    padx=(35, 25)
)


tk.Label(

    header,

    text="AI-Powered Text Resume Candidate Screening",

    font=(
        "Arial",
        12
    ),

    bg=NAVY,

    fg="#BFDBFE"

).pack(
    side="left"
)


# ============================================================
# MAIN AREA
# ============================================================

main_area = tk.Frame(
    root,
    bg=BG
)

main_area.pack(
    fill="both",
    expand=True
)


# ============================================================
# SIDEBAR
# ============================================================

sidebar = tk.Frame(

    main_area,

    bg=WHITE,

    width=230
)

sidebar.pack(

    side="left",

    fill="y"
)

sidebar.pack_propagate(
    False
)


tk.Label(

    sidebar,

    text="MAIN MENU",

    font=(
        "Arial",
        11,
        "bold"
    ),

    bg=WHITE,

    fg=GRAY

).pack(

    anchor="w",

    padx=30,

    pady=(35, 20)
)


def create_menu_button(
    text,
    command
):

    button = tk.Button(

        sidebar,

        text=text,

        command=command,

        font=(
            "Arial",
            11,
            "bold"
        ),

        bg=WHITE,

        fg=TEXT,

        activebackground=LIGHT_BLUE,

        activeforeground=BLUE,

        relief="flat",

        bd=0,

        anchor="w",

        padx=30,

        pady=15,

        cursor="hand2"
    )

    button.pack(
        fill="x"
    )


# ============================================================
# CONTENT
# ============================================================

content = tk.Frame(
    main_area,
    bg=BG
)

content.pack(

    side="left",

    fill="both",

    expand=True
)


dashboard_page = tk.Frame(
    content,
    bg=BG
)

screening_page = tk.Frame(
    content,
    bg=BG
)

results_page = tk.Frame(
    content,
    bg=BG
)


create_menu_button(
    "Dashboard",
    show_dashboard
)

create_menu_button(
    "Resume Screening",
    show_screening
)

create_menu_button(
    "Candidate Results",
    show_results
)


# ============================================================
# DASHBOARD PAGE
# ============================================================

tk.Label(

    dashboard_page,

    text="Dashboard",

    font=(
        "Arial",
        26,
        "bold"
    ),

    bg=BG,

    fg=NAVY

).pack(

    anchor="w",

    padx=35,

    pady=(30, 5)
)


tk.Label(

    dashboard_page,

    text="Resume screening analytics and candidate insights",

    font=(
        "Arial",
        11
    ),

    bg=BG,

    fg=GRAY

).pack(

    anchor="w",

    padx=35
)


card_area = tk.Frame(

    dashboard_page,

    bg=BG
)

card_area.pack(

    fill="x",

    padx=25,

    pady=25
)


def create_card(
    title,
    value,
    color
):

    frame = tk.Frame(

        card_area,

        bg=WHITE,

        height=125
    )

    frame.pack(

        side="left",

        fill="x",

        expand=True,

        padx=5
    )

    frame.pack_propagate(
        False
    )

    tk.Label(

        frame,

        text=title,

        font=(
            "Arial",
            9,
            "bold"
        ),

        bg=WHITE,

        fg=GRAY

    ).pack(

        anchor="w",

        padx=15,

        pady=(18, 3)
    )

    label = tk.Label(

        frame,

        text=value,

        font=(
            "Arial",
            24,
            "bold"
        ),

        bg=WHITE,

        fg=color
    )

    label.pack(

        anchor="w",

        padx=15
    )

    return label


dashboard_resume_count = create_card(
    "RESUMES UPLOADED",
    "0",
    BLUE
)

dashboard_analyzed = create_card(
    "ANALYZED",
    "0",
    GREEN
)

dashboard_shortlisted = create_card(
    "SHORTLISTED",
    "0",
    GREEN
)

dashboard_review = create_card(
    "REVIEW",
    "0",
    ORANGE
)

dashboard_rejected = create_card(
    "REJECTED",
    "0",
    RED
)

dashboard_average = create_card(
    "AVERAGE SCORE",
    "0%",
    BLUE
)


# Second row of cards
card_area_2 = tk.Frame(

    dashboard_page,

    bg=BG
)

card_area_2.pack(

    fill="x",

    padx=25,

    pady=(0, 20)
)


def create_second_card(
    title,
    value,
    color
):

    frame = tk.Frame(

        card_area_2,

        bg=WHITE,

        height=100
    )

    frame.pack(

        side="left",

        fill="x",

        expand=True,

        padx=5
    )

    frame.pack_propagate(
        False
    )

    tk.Label(

        frame,

        text=title,

        font=(
            "Arial",
            9,
            "bold"
        ),

        bg=WHITE,

        fg=GRAY

    ).pack(

        anchor="w",

        padx=15,

        pady=(15, 3)
    )

    label = tk.Label(

        frame,

        text=value,

        font=(
            "Arial",
            22,
            "bold"
        ),

        bg=WHITE,

        fg=color
    )

    label.pack(

        anchor="w",

        padx=15
    )

    return label


# IMPORTANT:
# This variable was missing in the previous version.
dashboard_skill_requirements = create_second_card(
    "JD REQUIREMENTS",
    "0",
    BLUE
)


dashboard_matched_requirements = create_second_card(
    "TOTAL MATCHES",
    "0",
    GREEN
)


dashboard_info = tk.Frame(

    dashboard_page,

    bg=WHITE
)

dashboard_info.pack(

    fill="both",

    expand=True,

    padx=35,

    pady=(0, 30)
)


tk.Label(

    dashboard_info,

    text="Resume Screening Workflow",

    font=(
        "Arial",
        16,
        "bold"
    ),

    bg=WHITE,

    fg=NAVY

).pack(

    anchor="w",

    padx=25,

    pady=(25, 15)
)


workflow_text = (

    "1. Enter the Job Description\n\n"

    "2. Upload multiple TXT resumes\n\n"

    "3. Extract candidate information automatically\n\n"

    "4. Identify job requirements\n\n"

    "5. Match each resume against the requirements\n\n"

    "6. Calculate the candidate matching score\n\n"

    "7. Classify candidates as Shortlisted, Review or Rejected\n\n"

    "8. Search and filter candidates\n\n"

    "9. Open detailed candidate analysis\n\n"

    "10. Export CSV and individual candidate reports"
)


tk.Label(

    dashboard_info,

    text=workflow_text,

    justify="left",

    font=(
        "Arial",
        11
    ),

    bg=WHITE,

    fg=TEXT

).pack(

    anchor="w",

    padx=25
)


# ============================================================
# SCREENING PAGE
# ============================================================

tk.Label(

    screening_page,

    text="Resume Screening",

    font=(
        "Arial",
        26,
        "bold"
    ),

    bg=BG,

    fg=NAVY

).pack(

    anchor="w",

    padx=35,

    pady=(25, 3)
)


tk.Label(

    screening_page,

    text="Enter Job Description → Upload Resumes → Analyze Candidates",

    font=(
        "Arial",
        11
    ),

    bg=BG,

    fg=GRAY

).pack(

    anchor="w",

    padx=35
)


# ============================================================
# JOB DESCRIPTION
# ============================================================

jd_frame = tk.Frame(

    screening_page,

    bg=WHITE,

    height=190
)

jd_frame.pack(

    fill="x",

    padx=35,

    pady=12
)

jd_frame.pack_propagate(
    False
)


tk.Label(

    jd_frame,

    text="JOB DESCRIPTION",

    font=(
        "Arial",
        12,
        "bold"
    ),

    bg=WHITE,

    fg=NAVY

).pack(

    anchor="w",

    padx=20,

    pady=(15, 7)
)


jd_box = tk.Text(

    jd_frame,

    height=5,

    wrap="word",

    font=(
        "Arial",
        11
    ),

    bg="#FAFAFA",

    fg=TEXT,

    relief="solid",

    bd=1
)

jd_box.pack(

    fill="both",

    expand=True,

    padx=20,

    pady=(0, 15)
)


# ============================================================
# UPLOAD AREA
# ============================================================

upload_frame = tk.Frame(

    screening_page,

    bg=WHITE,

    height=290
)

upload_frame.pack(

    fill="x",

    padx=35,

    pady=(0, 8)
)

upload_frame.pack_propagate(
    False
)


upload_top = tk.Frame(

    upload_frame,

    bg=WHITE,

    height=65
)

upload_top.pack(
    fill="x"
)

upload_top.pack_propagate(
    False
)


tk.Label(

    upload_top,

    text="UPLOAD TEXT RESUMES",

    font=(
        "Arial",
        12,
        "bold"
    ),

    bg=WHITE,

    fg=NAVY

).pack(

    side="left",

    padx=(20, 15)
)


tk.Button(

    upload_top,

    text="+ Upload TXT Resumes",

    command=upload_resumes,

    font=(
        "Arial",
        10,
        "bold"
    ),

    bg=BLUE,

    fg=WHITE,

    activebackground="#1D4ED8",

    relief="flat",

    padx=15,

    pady=8,

    cursor="hand2"

).pack(
    side="left"
)


tk.Button(

    upload_top,

    text="Clear",

    command=clear_resumes,

    font=(
        "Arial",
        10,
        "bold"
    ),

    bg="#E2E8F0",

    fg=TEXT,

    relief="flat",

    padx=20,

    pady=8,

    cursor="hand2"

).pack(

    side="left",

    padx=10
)


upload_status = tk.Label(

    upload_top,

    text="No resumes selected",

    font=(
        "Arial",
        10
    ),

    bg=WHITE,

    fg=GRAY
)

upload_status.pack(

    side="left",

    padx=10
)


file_container = tk.Frame(

    upload_frame,

    bg=WHITE
)

file_container.pack(

    fill="both",

    expand=True,

    padx=20,

    pady=(0, 12)
)


file_table = ttk.Treeview(

    file_container,

    columns=(
        "No",
        "File"
    ),

    show="headings"
)


file_table.heading(
    "No",
    text="No."
)

file_table.heading(
    "File",
    text="Selected Resume"
)


file_table.column(
    "No",
    width=60,
    anchor="center"
)

file_table.column(
    "File",
    width=900,
    anchor="w"
)


file_scroll = ttk.Scrollbar(

    file_container,

    orient="vertical",

    command=file_table.yview
)


file_table.configure(

    yscrollcommand=file_scroll.set
)


file_table.pack(

    side="left",

    fill="both",

    expand=True
)


file_scroll.pack(

    side="right",

    fill="y"
)


# ============================================================
# ANALYZE BUTTON
# ============================================================

analyze_frame = tk.Frame(

    screening_page,

    bg=BG,

    height=75
)

analyze_frame.pack(

    fill="x",

    padx=35,

    pady=(0, 15)
)

analyze_frame.pack_propagate(
    False
)


tk.Label(

    analyze_frame,

    text="Text-based extraction. No external packages required.",

    font=(
        "Arial",
        10
    ),

    bg=BG,

    fg=GRAY

).pack(

    side="left",

    pady=10
)


tk.Button(

    analyze_frame,

    text="ANALYZE RESUMES",

    command=analyze_resumes,

    font=(
        "Arial",
        13,
        "bold"
    ),

    bg=NAVY,

    fg=WHITE,

    activebackground="#0F172A",

    relief="flat",

    padx=40,

    pady=12,

    cursor="hand2"

).pack(

    side="right",

    pady=5
)


# ============================================================
# RESULTS PAGE
# ============================================================

tk.Label(

    results_page,

    text="Candidate Results",

    font=(
        "Arial",
        26,
        "bold"
    ),

    bg=BG,

    fg=NAVY

).pack(

    anchor="w",

    padx=35,

    pady=(25, 3)
)


tk.Label(

    results_page,

    text="Search, filter, sort and export candidate analytics.",

    font=(
        "Arial",
        11
    ),

    bg=BG,

    fg=GRAY

).pack(

    anchor="w",

    padx=35
)


# ============================================================
# TOOLBAR
# ============================================================

toolbar = tk.Frame(

    results_page,

    bg=BG
)

toolbar.pack(

    fill="x",

    padx=35,

    pady=(15, 5)
)


tk.Label(

    toolbar,

    text="Search:",

    font=(
        "Arial",
        10,
        "bold"
    ),

    bg=BG,

    fg=TEXT

).pack(
    side="left"
)


search_entry = tk.Entry(

    toolbar,

    font=(
        "Arial",
        10
    ),

    width=30
)

search_entry.pack(

    side="left",

    padx=8,

    ipady=5
)


search_entry.bind(
    "<KeyRelease>",
    lambda event:
    filter_results()
)


tk.Label(

    toolbar,

    text="Status:",

    font=(
        "Arial",
        10,
        "bold"
    ),

    bg=BG,

    fg=TEXT

).pack(

    side="left",

    padx=(20, 5)
)


status_filter = ttk.Combobox(

    toolbar,

    values=[
        "All",
        "SHORTLISTED",
        "REVIEW",
        "REJECTED"
    ],

    state="readonly",

    width=15
)

status_filter.set(
    "All"
)

status_filter.pack(
    side="left"
)


status_filter.bind(
    "<<ComboboxSelected>>",
    lambda event:
    filter_results()
)


tk.Button(

    toolbar,

    text="Score ↓",

    command=sort_by_score,

    font=(
        "Arial",
        9,
        "bold"
    ),

    bg=WHITE,

    fg=TEXT,

    relief="solid",

    bd=1,

    padx=12,

    pady=6

).pack(

    side="left",

    padx=(20, 5)
)


tk.Button(

    toolbar,

    text="Score ↑",

    command=sort_low_to_high,

    font=(
        "Arial",
        9,
        "bold"
    ),

    bg=WHITE,

    fg=TEXT,

    relief="solid",

    bd=1,

    padx=12,

    pady=6

).pack(

    side="left",

    padx=5
)


tk.Button(

    toolbar,

    text="Export CSV",

    command=export_csv,

    font=(
        "Arial",
        9,
        "bold"
    ),

    bg=GREEN,

    fg=WHITE,

    relief="flat",

    padx=12,

    pady=7

).pack(

    side="right",

    padx=5
)


tk.Button(

    toolbar,

    text="Export Candidate",

    command=export_candidate_report,

    font=(
        "Arial",
        9,
        "bold"
    ),

    bg=BLUE,

    fg=WHITE,

    relief="flat",

    padx=12,

    pady=7

).pack(

    side="right",

    padx=5
)


result_count_label = tk.Label(

    toolbar,

    text="0 candidate(s)",

    font=(
        "Arial",
        9
    ),

    bg=BG,

    fg=GRAY
)

result_count_label.pack(

    side="right",

    padx=10
)


# ============================================================
# RESULT TABLE
# ============================================================

result_frame = tk.Frame(

    results_page,

    bg=WHITE
)

result_frame.pack(

    fill="both",

    expand=True,

    padx=35,

    pady=10
)


table_container = tk.Frame(

    result_frame,

    bg=WHITE
)

table_container.pack(

    fill="both",

    expand=True,

    padx=15,

    pady=15
)


columns = (

    "Rank",
    "Candidate",
    "Email",
    "Phone",
    "Location",
    "Education",
    "Experience",
    "Score",
    "Status"
)


result_table = ttk.Treeview(

    table_container,

    columns=columns,

    show="headings"
)


for column in columns:

    result_table.heading(
        column,
        text=column
    )


result_table.column(
    "Rank",
    width=60,
    anchor="center"
)

result_table.column(
    "Candidate",
    width=180
)

result_table.column(
    "Email",
    width=230
)

result_table.column(
    "Phone",
    width=140
)

result_table.column(
    "Location",
    width=160
)

result_table.column(
    "Education",
    width=240
)

result_table.column(
    "Experience",
    width=130,
    anchor="center"
)

result_table.column(
    "Score",
    width=90,
    anchor="center"
)

result_table.column(
    "Status",
    width=150,
    anchor="center"
)


result_y_scroll = ttk.Scrollbar(

    table_container,

    orient="vertical",

    command=result_table.yview
)


result_x_scroll = ttk.Scrollbar(

    table_container,

    orient="horizontal",

    command=result_table.xview
)


result_table.configure(

    yscrollcommand=result_y_scroll.set,

    xscrollcommand=result_x_scroll.set
)


result_table.grid(

    row=0,

    column=0,

    sticky="nsew"
)


result_y_scroll.grid(

    row=0,

    column=1,

    sticky="ns"
)


result_x_scroll.grid(

    row=1,

    column=0,

    sticky="ew"
)


table_container.grid_rowconfigure(
    0,
    weight=1
)

table_container.grid_columnconfigure(
    0,
    weight=1
)


# Correct double-click event
result_table.bind(
    "<Double-1>",
    show_candidate
)


# ============================================================
# START
# ============================================================

update_file_table()

update_dashboard()

show_dashboard()

root.mainloop()