"""Merge of the faculty course file (42 courses: 17 ITM + 25 BIS) into the existing catalog.

Principles: match first, add only what is new, never duplicate. Idempotent at every startup.
- Courses: each file course is matched to existing catalog rows by Arabic title (all
  departments that share the title). No new course rows are created (the catalog follows
  the official bylaw tables). Same-meaning file courses (e.g. ITM Database + BIS Databases)
  are merged into one.
- Skills: file skills are unified with existing skills (synonym map), and only genuinely
  new skills are inserted. Links are stored per catalog course (catalog_skills).
- Jobs: file job titles are unified with existing tracks where they mean the same job;
  other titles are kept as plain labels; a few genuinely new tracks are added.
"""
import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))

# file course id -> Arabic catalog titles (matched in every department that has the title)
COURSE_MAP = {
    2: ["برمجة الذكاء الاصطناعي"], 3: ["تطبيقات الموبايل"], 4: ["انترنت الأشياء"],
    5: ["قواعد البيانات"], 33: ["قواعد البيانات"],
    6: ["مقدمة في علم البيانات"], 7: ["تطبيقات الخوارزميات"], 8: ["الرؤية بالحاسب"],
    9: ["شبكات الحاسب (1)"], 10: ["نظم التشغيل"], 24: ["نظم التشغيل"],
    11: ["التنقيب عن البيانات"], 12: ["معالجة اللغات الطبيعية"],
    13: ["إدارة الموارد البشرية"], 31: ["إدارة الموارد البشرية"],
    14: ["تعلم الآلة وتطبيقاتها"], 15: ["هياكل البيانات"], 16: ["هندسة البرمجيات وتطبيقاتها"],
    17: ["تطبيقات الحوسبة السحابية"], 18: ["أساسيات تكنولوجيا المعلومات"],
    19: ["حزم التطبيقات المكتبية"], 20: ["مبادئ الإدارة"], 21: ["مبادئ المحاسبة (1)"],
    22: ["مبادئ البرمجة للأعمال"], 23: ["نقود وبنوك"], 25: ["تحليل وتصميم نظم المعلومات"],
    26: ["نظم معلومات الأعمال"], 27: ["تطبيقات الإنترنت"],
    28: ["لغات البرمجة للأعمال (1)", "لغات البرمجة للأعمال (2)"],
    29: ["إدارة الإنتاج في بيئة التشغيل الإلكتروني"],
    30: ["محاسبة متوسطة", "محاسبة متوسطة (1)", "محاسبة متوسطة (2)"],
    32: ["أصول محاسبة التكاليف"], 34: ["الإدارة المالية"], 35: ["أمن بيانات الأعمال"],
    36: ["قواعد البيانات المتقدمة"], 37: ["نظم حفظ واسترجاع المعلومات"],
    38: ["تحليل بيانات الأعمال"], 39: ["مستودعات البيانات"], 40: ["تطبيقات الذكاء الاصطناعي"],
    41: ["إدارة مشروعات البرمجيات"], 42: ["نظم معلومات البنوك"],
}
# 1 (OOP) has no clear counterpart in the bylaw tables: left unmatched and reported.

# file skill (lowercase) -> existing skill name, or "" = too generic, not stored as a skill
SKILL_MAP = {
    "oop": "OOP", "object-oriented programming": "OOP", "inheritance": "OOP", "polymorphism": "OOP",
    "java": "Java", "java or c#": "Java", "c++": "C++", "python": "Python", "sql": "SQL",
    "advanced sql": "SQL", "sql connectivity": "SQL", "data querying": "SQL", "mysql": "MySQL",
    "query optimization": "Database Administration", "stored procedures": "Database Administration",
    "transactions": "Database Administration", "nosql basics": "MongoDB",
    "er diagram": "Database Design", "er modeling": "Database Design", "normalization": "Database Design",
    "relational databases": "Database Design",
    "ai": "Artificial Intelligence", "agents": "Artificial Intelligence",
    "search algorithms": "Algorithms", "algorithms": "Algorithms", "complexity": "Algorithms",
    "dynamic programming": "Algorithms", "graph": "Data Structures", "graphs": "Data Structures",
    "trees": "Data Structures", "data structures": "Data Structures",
    "android": "Mobile Development", "kotlin": "Kotlin", "firebase": "Firebase",
    "mobile development": "Mobile Development", "iot": "IoT", "arduino": "Embedded Systems",
    "raspberry pi": "IoT", "sensors": "IoT", "mqtt": "IoT",
    "pandas": "Pandas", "numpy": "NumPy", "data analysis": "Data Analysis", "visualization": "Data Visualization",
    "data visualization": "Data Visualization", "opencv": "Computer Vision", "image processing": "Image Processing",
    "object detection": "Computer Vision", "networking": "Networking", "tcp/ip": "Networking",
    "osi model": "Networking", "routing": "Networking", "cisco": "Cisco (CCNA)", "networking basics": "Networking",
    "operating systems": "Operating Systems", "linux": "Linux", "process management": "Operating Systems",
    "process and memory management": "Operating Systems", "file systems": "Operating Systems",
    "windows and linux administration": "Windows", "command line": "Bash",
    "data mining": "Data Mining", "classification": "Data Mining", "clustering": "Data Mining", "weka": "Data Mining",
    "nlp": "NLP", "nlp basics": "NLP", "nltk": "NLP", "tokenization": "NLP", "sentiment analysis": "NLP",
    "machine learning": "Machine Learning", "machine learning basics": "Machine Learning",
    "scikit-learn": "Scikit-learn", "neural networks": "Deep Learning", "data preparation": "Data Cleaning",
    "model evaluation": "Machine Learning",
    "hr management": "Human Resources", "recruitment": "Human Resources", "hris": "Human Resources",
    "hr information systems": "Human Resources", "performance management": "Human Resources",
    "labor regulations": "Human Resources", "communication": "Communication",
    "stakeholder communication": "Communication",
    "sdlc": "Software Engineering", "agile": "Agile/Scrum", "agile and scrum": "Agile/Scrum", "jira": "Agile/Scrum",
    "uml": "UML & Systems Analysis", "requirements analysis": "UML & Systems Analysis",
    "process modeling": "UML & Systems Analysis", "process analysis": "UML & Systems Analysis",
    "testing": "Testing", "project management": "Project Management", "project planning": "Project Management",
    "planning": "Project Management", "organizing": "Management", "leadership": "Management",
    "decision making": "Management", "teamwork": "Teamwork", "documentation": "Technical Writing",
    "cloud computing": "Cloud Computing", "aws": "AWS", "azure": "Azure", "docker": "Docker", "devops": "DevOps",
    "it literacy": "IT Fundamentals", "hardware and software basics": "IT Fundamentals", "troubleshooting": "Technical Support",
    "microsoft excel": "Excel", "excel": "Excel", "excel modeling": "Financial Analysis", "word": "Office Applications",
    "powerpoint": "Office Applications", "access": "Office Applications", "data entry and formatting": "Office Applications",
    "reporting": "Report Writing", "problem solving": "Problem Solving", "debugging": "Problem Solving",
    "programming logic": "Programming Fundamentals", "basic coding": "Programming Fundamentals",
    "bookkeeping": "Accounting", "financial statements": "Accounting", "journal entries": "Accounting",
    "accounting equation": "Accounting", "financial reporting": "Accounting", "ifrs basics": "Accounting",
    "asset and liability valuation": "Accounting", "reconciliation": "Accounting",
    "cost analysis": "Cost Accounting", "variance analysis": "Cost Accounting", "pricing support": "Cost Accounting",
    "budgeting": "Financial Analysis", "financial analysis": "Financial Analysis", "capital budgeting": "Financial Analysis",
    "ratio analysis": "Financial Analysis", "valuation": "Financial Analysis", "economic analysis": "Economics",
    "banking fundamentals": "Banking", "monetary policy": "Banking", "financial markets": "Banking",
    "core banking concepts": "Banking", "payment systems": "Banking", "banking regulations": "Banking",
    "html": "HTML/CSS", "css": "HTML/CSS", "javascript basics": "JavaScript", "web services": "REST APIs",
    "client-server concepts": "REST APIs", "application development": "Software Engineering",
    "erp and cRM concepts".lower(): "ERP", "erp modules": "ERP", "mis": "Business Analysis",
    "business process understanding": "Business Analysis", "it-business alignment": "Business Analysis",
    "operations planning": "Supply Chain", "inventory control": "Supply Chain", "supply chain systems": "Supply Chain",
    "quality management": "Supply Chain",
    "information security basics": "Cybersecurity", "data security": "Cybersecurity", "access control": "Identity & Access Management",
    "encryption": "Cryptography", "risk assessment": "Risk Management", "risk management": "Risk Management",
    "compliance": "Security Frameworks",
    "olap": "Data Warehousing", "star schema": "Data Warehousing", "dimensional modeling": "Data Warehousing",
    "etl": "ETL", "power bi or tableau": "Power BI", "statistics": "Statistics", "power bi": "Power BI",
    "indexing": "Information Retrieval", "search techniques": "Information Retrieval", "metadata": "Information Retrieval",
    "document management": "Information Retrieval", "information organization": "Information Retrieval",
    "attention to detail": "",
}

# genuinely new skills: (name, name_ar, category, aliases)
NEW_SKILLS = [
    ("Artificial Intelligence", "الذكاء الاصطناعي", "ai", ["artificial intelligence", "ai programming", "intelligent agents", "الذكاء الاصطناعي"]),
    ("DevOps", "ديف أوبس (DevOps)", "devops", ["devops", "ci/cd", "continuous integration", "ديف اوبس"]),
    ("Banking", "الخدمات المصرفية", "finance", ["banking", "core banking", "banking systems", "payment systems", "monetary policy", "الخدمات المصرفية", "نظم البنوك"]),
    ("Office Applications", "برامج الأوفيس", "it", ["microsoft office", "ms office", "word processing", "powerpoint", "برامج الأوفيس", "الأوفيس"]),
    ("IT Fundamentals", "أساسيات تكنولوجيا المعلومات", "it", ["it fundamentals", "computer fundamentals", "it literacy", "أساسيات الحاسب", "أساسيات تكنولوجيا المعلومات"]),
    ("Programming Fundamentals", "أساسيات البرمجة", "software", ["programming fundamentals", "programming logic", "basic coding", "programming basics", "أساسيات البرمجة", "منطق البرمجة"]),
]

# file job title -> existing track title (same job, unified). Others stay as plain labels.
JOB_MAP = {
    "Backend Developer": "Backend Developer", "Software Developer": "Backend Developer",
    "Java Developer": "Backend Developer", "C++ Developer": "Backend Developer",
    "Application Developer": "Backend Developer", "Junior Backend Developer": "Backend Developer",
    "Business Software Programmer": "Backend Developer", "Software Engineer": "Backend Developer",
    "Python Developer": "Python Developer", "AI Engineer": "AI Engineer", "AI Developer": "AI Engineer",
    "AI Application Developer": "AI Engineer", "Mobile App Developer": "Mobile App Developer (Flutter)",
    "Android Developer": "Mobile App Developer (Flutter)", "Flutter Developer": "Mobile App Developer (Flutter)",
    "IoT Engineer": "IoT Engineer", "Embedded Systems Engineer": "IoT Engineer", "Smart Systems Engineer": "IoT Engineer",
    "Database Administrator": "Database Administrator", "Junior Database Administrator": "Database Administrator",
    "SQL Developer": "Backend Developer", "Database Developer": "Database Administrator",
    "Data Analyst": "Data Analyst", "Junior Data Analyst": "Data Analyst", "Reporting Analyst": "Data Analyst",
    "Data Scientist": "Data Scientist", "Data Scientist Trainee": "Data Scientist", "AI/ML Trainee": "Machine Learning Engineer",
    "Business Analyst": "Business Analyst", "IT Business Analyst": "Business Analyst",
    "Business Systems Analyst": "Business Analyst", "Requirements Engineer": "Systems Analyst",
    "Systems Analyst": "Systems Analyst", "Business Intelligence Analyst": "BI Developer", "BI Analyst": "BI Developer",
    "BI Developer": "BI Developer", "Data Warehouse Developer": "BI Developer", "ETL Developer": "Data Engineer",
    "Data Engineer Trainee": "Data Engineer",
    "Computer Vision Engineer": "Computer Vision Engineer", "Machine Learning Engineer": "Machine Learning Engineer",
    "Network Engineer": "Network Engineer", "Network Administrator": "Network Engineer", "IT Support Engineer": "IT Support Engineer",
    "IT Support Specialist": "IT Support Engineer", "Help Desk Technician": "IT Support Engineer",
    "Technical Support Specialist": "IT Support Engineer", "Junior Systems Administrator": "System Administrator",
    "System Administrator": "System Administrator", "Linux Administrator": "System Administrator", "DevOps Engineer": "DevOps Engineer",
    "Cloud Engineer": "Cloud Engineer", "Cloud Architect": "Cloud Engineer", "HR Specialist": "HR Specialist",
    "HR Coordinator": "HR Specialist", "Recruiter": "HR Specialist", "HR Assistant": "HR Specialist",
    "Recruitment Coordinator": "HR Specialist", "Talent Acquisition Trainee": "HR Specialist",
    "HR Information Systems Specialist": "HR Specialist", "QA Engineer": "QA / Test Automation Engineer",
    "Product Manager": "Product Manager", "Web Developer": "Frontend Developer", "Front-End Developer Trainee": "Frontend Developer",
    "E-commerce Specialist": "E-commerce Specialist", "ERP Support Specialist": "ERP Functional Consultant",
    "Information Security Analyst": "Cybersecurity Analyst", "Cybersecurity Analyst Trainee": "Cybersecurity Analyst",
    "Security Compliance Officer": "GRC / Compliance Analyst", "IT Risk Officer": "GRC / Compliance Analyst",
    "Junior Accountant": "Accountant", "Accounting Assistant": "Accountant", "Bookkeeper": "Accountant",
    "Accounts Analyst": "Accountant", "Financial Reporting Assistant": "Accountant", "Auditor Trainee": "Auditor",
    "Cost Accountant": "Cost Accountant", "Management Accounting Assistant": "Cost Accountant", "Budget Analyst": "Financial Analyst",
    "Financial Analyst": "Financial Analyst", "Financial Analyst Trainee": "Financial Analyst",
    "Investment Analyst Trainee": "Financial Analyst", "Corporate Finance Associate": "Financial Analyst",
    "Operations Analyst": "Supply Chain Analyst", "Supply Chain Coordinator": "Supply Chain Analyst",
    "Logistics Analyst": "Supply Chain Analyst", "Production Planner": "Supply Chain Analyst",
    "Project Manager": "Project Manager / Scrum Master", "Junior Project Manager": "Project Manager / Scrum Master",
    "Scrum Master": "Project Manager / Scrum Master", "Project Coordinator": "Project Manager / Scrum Master",
    "IT Project Analyst": "Project Manager / Scrum Master",
    "Banking Systems Analyst": "Banking Systems Analyst", "Banking IT Officer": "Banking Systems Analyst",
    "Core Banking Support Specialist": "Banking Systems Analyst", "Digital Banking Analyst": "Banking Systems Analyst",
    "NLP Engineer": "NLP Engineer", "Chatbot Developer": "NLP Engineer",
    "Information Management Specialist": "Information Management Specialist",
    "Document Management Officer": "Information Management Specialist", "Knowledge Management Assistant": "Information Management Specialist",
    "Search Analyst": "Information Management Specialist",
}
# titles intentionally not turned into tracks or labels (not a job role for our students)
JOB_SKIP = {"Competitive Programmer"}

# genuinely new tracks: (title, title_ar, category, description, [(skill, importance)])
NEW_TRACKS = [
    ("Project Manager / Scrum Master", "مدير مشروع / سكرم ماستر", "management",
     "إدارة مشاريع البرمجيات بالـ Agile والـ Scrum: التخطيط، المخاطر، والتواصل مع أصحاب المصلحة (من ملف مواد الكلية).",
     [("Project Management", 3), ("Agile/Scrum", 3), ("Risk Management", 2), ("Communication", 2), ("Management", 2)]),
    ("Banking Systems Analyst", "محلل نظم بنكية", "finance",
     "تحليل وتشغيل نظم البنوك والدفع الإلكتروني وربطها بالعمليات والأمن (من ملف مواد الكلية).",
     [("Banking", 3), ("Business Analysis", 3), ("UML & Systems Analysis", 2), ("SQL", 2), ("Cybersecurity", 1)]),
    ("NLP Engineer", "مهندس معالجة اللغات الطبيعية", "ai",
     "بناء نماذج معالجة اللغة والشات بوت وتحليل المشاعر (من ملف مواد الكلية).",
     [("NLP", 3), ("Python", 3), ("Machine Learning", 2), ("Data Cleaning", 1)]),
    ("Information Management Specialist", "أخصائي إدارة المعلومات والمعرفة", "data",
     "تنظيم المعلومات والمستندات والبحث والفهرسة وإدارة المعرفة (من ملف مواد الكلية).",
     [("Information Retrieval", 3), ("Database Design", 2), ("Office Applications", 2), ("Data Analysis", 1)]),
]

NEW_TRACK_SOURCES = {
    "Project Manager / Scrum Master": [
        ("PMI: What is a project manager?", "https://www.pmi.org/about/what-is-a-project-manager"),
        ("Atlassian: What is a Scrum Master? Role and skills", "https://www.atlassian.com/agile/scrum/scrum-master")],
    "Banking Systems Analyst": [
        ("European Finance Observatory: Business analyst (banking)", "https://www.europeanfinanceobservatory.com/roles/business-analyst-banking/"),
        ("BANCOS: Core banking systems guide", "https://bancos.com/en/resources/core-banking-systems-the-guide/")],
    "NLP Engineer": [
        ("Workable: NLP engineer job description", "https://resources.workable.com/natural-language-processing-engineer-job-description"),
        ("Deel: NLP engineer job description template", "https://www.deel.com/job-description-templates/nlp-engineer/")],
    "Information Management Specialist": [
        ("Queensland Government: Information management specialist (SFIA)", "https://www.forgov.qld.gov.au/recruitment-performance-and-career/career-development/develop-digital-and-ict-capabilities/skills-framework-for-the-information-age-sfia-role-profiles/information-management-specialist"),
        ("APQC: Knowledge management specialist job description", "https://www.apqc.org/resource-library/resource-listing/knowledge-management-specialist-km-core-team-job-description")],
}

SCHEMA_EXTRA = """
CREATE TABLE IF NOT EXISTS catalog_skills (
    catalog_id INTEGER NOT NULL REFERENCES course_catalog(id) ON DELETE CASCADE,
    skill_id INTEGER NOT NULL REFERENCES skills(id),
    PRIMARY KEY (catalog_id, skill_id)
);
CREATE TABLE IF NOT EXISTS catalog_jobs (
    catalog_id INTEGER NOT NULL REFERENCES course_catalog(id) ON DELETE CASCADE,
    label TEXT NOT NULL,
    job_id INTEGER,
    PRIMARY KEY (catalog_id, label)
);
"""


def load_file():
    with open(os.path.join(_HERE, "faculty_file.json"), encoding="utf-8") as f:
        return json.load(f)


def plan(db):
    """Pure computation of the merge (also used for the report). Returns dict of counts + rows."""
    data = load_file()
    cat = {}
    for r in db.execute("SELECT id, title, department FROM course_catalog").fetchall():
        cat.setdefault(r["title"], []).append(r["id"])
    by_title = {}  # arabic title -> merged record
    unmatched = []
    for c in data:
        titles = COURSE_MAP.get(c["id"])
        if not titles:
            unmatched.append(c["course_name"])
            continue
        for t in titles:
            m = by_title.setdefault(t, {"files": [], "skills": [], "jobs": [], "en": [], "desc": []})
            m["files"].append(c["id"])
            if c["course_name"] not in m["en"]:
                m["en"].append(c["course_name"])
            if c["description"] not in m["desc"]:
                m["desc"].append(c["description"])
            for s in c["skills"]:
                n = SKILL_MAP.get(s.lower())
                if n and n not in m["skills"]:
                    m["skills"].append(n)
            for j in c["suitable_jobs"]:
                if j in JOB_SKIP:
                    continue
                lab = JOB_MAP.get(j, j)
                if lab not in m["jobs"]:
                    m["jobs"].append(lab)
    return {"by_title": by_title, "cat": cat, "unmatched": unmatched, "data": data}


def apply_faculty_merge(db):
    """Idempotent: safe at every startup, never touches user data."""
    db.executescript(SCHEMA_EXTRA)
    for name, name_ar, category, aliases in NEW_SKILLS:
        db.execute("INSERT OR IGNORE INTO skills (name, name_ar, category) VALUES (?, ?, ?)", (name, name_ar, category))
        sid = db.execute("SELECT id FROM skills WHERE name = ?", (name,)).fetchone()["id"]
        for alias in set(aliases + [name]):
            db.execute("INSERT OR IGNORE INTO skill_aliases (alias, skill_id) VALUES (?, ?)", (alias, sid))
    sid = {r["name"]: r["id"] for r in db.execute("SELECT id, name FROM skills").fetchall()}

    def job_id(title):
        r = db.execute("SELECT id FROM jobs WHERE title = ?", (title,)).fetchone()
        return r["id"] if r else None

    for title, title_ar, category, desc, reqs in NEW_TRACKS:
        if not all(n in sid for n, _ in reqs):
            continue
        jid = job_id(title)
        if jid is None:
            jid = db.execute("INSERT INTO jobs (title, title_ar, category, description) VALUES (?, ?, ?, ?)",
                             (title, title_ar, category, desc)).lastrowid
            for n, imp in reqs:
                db.execute("INSERT OR IGNORE INTO job_skills (job_id, skill_id, importance) VALUES (?, ?, ?)",
                           (jid, sid[n], imp))
    jobs = {r["title"]: r["id"] for r in db.execute("SELECT id, title FROM jobs").fetchall()}
    for title, srcs in NEW_TRACK_SOURCES.items():
        if title in jobs:
            for label, url in srcs:
                db.execute("INSERT OR IGNORE INTO job_sources (job_id, label, url) VALUES (?, ?, ?)", (jobs[title], label, url))

    p = plan(db)
    for t, m in p["by_title"].items():
        for cid in p["cat"].get(t, []):
            row = db.execute("SELECT title_en, description FROM course_catalog WHERE id = ?", (cid,)).fetchone()
            if not (row["title_en"] or ""):
                desc = row["description"] or ""
                extra = " ".join(d for d in m["desc"] if d not in desc)
                db.execute("UPDATE course_catalog SET title_en = ?, description = ? WHERE id = ?",
                           (" / ".join(m["en"]), (desc + " " + extra).strip(), cid))
            for n in m["skills"]:
                if n in sid:
                    db.execute("INSERT OR IGNORE INTO catalog_skills (catalog_id, skill_id) VALUES (?, ?)", (cid, sid[n]))
            for lab in m["jobs"]:
                db.execute("INSERT OR IGNORE INTO catalog_jobs (catalog_id, label, job_id) VALUES (?, ?, ?)",
                           (cid, lab, jobs.get(lab)))
