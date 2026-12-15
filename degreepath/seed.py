"""Seed data: skills taxonomy, jobs with required skills, free learning resources."""

from .skills_data import SKILLS

# job title, Arabic title, category, description, [(skill name, importance 1-3)]
JOBS = [
    (
        "Data Analyst", "محلل بيانات", "data",
        "Collect, clean and analyze data to help the business make decisions. "
        "Build dashboards and reports, write SQL queries, and present insights "
        "using Excel, Power BI and Python.",
        [
            ("SQL", 3), ("Excel", 3), ("Data Analysis", 3), ("Data Visualization", 3),
            ("Power BI", 2), ("Python", 2), ("Statistics", 2), ("Pandas", 2),
            ("Data Cleaning", 2), ("Communication", 1), ("Report Writing", 1),
        ],
    ),
    (
        "Python Developer", "مطور بايثون", "software",
        "Build backend services and scripts in Python. Work with REST APIs, "
        "databases and testing frameworks, using Git for version control.",
        [
            ("Python", 3), ("OOP", 3), ("Data Structures", 2), ("Algorithms", 2),
            ("REST APIs", 2), ("Flask", 2), ("SQL", 2), ("Git", 2),
            ("Testing", 2), ("Linux", 1), ("Docker", 1),
        ],
    ),
    (
        "Database Administrator", "مسؤول قواعد بيانات", "databases",
        "Design, secure and maintain databases. Own backups, performance tuning "
        "and user access for MySQL/PostgreSQL/Oracle systems.",
        [
            ("SQL", 3), ("Database Administration", 3), ("Database Design", 3),
            ("MySQL", 2), ("PostgreSQL", 2), ("Oracle", 2), ("Linux", 2),
            ("ETL", 1), ("Problem Solving", 1),
        ],
    ),
    (
        "Frontend Developer", "مطور واجهات", "web",
        "Build responsive user interfaces with HTML, CSS, JavaScript and React. "
        "Consume REST APIs and care about UI/UX quality.",
        [
            ("HTML/CSS", 3), ("JavaScript", 3), ("React", 3), ("UI/UX Design", 2),
            ("REST APIs", 2), ("Git", 2), ("TypeScript", 1), ("Testing", 1),
        ],
    ),
    (
        "Backend Developer", "مطور باك إند", "web",
        "Design and build server-side applications, REST APIs and database "
        "layers. Care about testing, security and deployment with Docker/Linux.",
        [
            ("REST APIs", 3), ("SQL", 3), ("OOP", 2), ("Python", 2),
            ("JavaScript", 1), ("Node.js", 2), ("Django", 1), ("Flask", 1),
            ("Database Design", 2), ("Git", 2), ("Testing", 2), ("Docker", 1), ("Linux", 1),
        ],
    ),
    (
        "Data Scientist", "عالم بيانات", "data",
        "Build statistical and machine learning models on real datasets. "
        "Strong Python, statistics and data wrangling; communicate findings clearly.",
        [
            ("Python", 3), ("Statistics", 3), ("Machine Learning", 3), ("Pandas", 2),
            ("NumPy", 2), ("Data Analysis", 2), ("Scikit-learn", 2), ("SQL", 2),
            ("Data Visualization", 1), ("Communication", 1), ("Research", 1),
        ],
    ),
    (
        "Machine Learning Engineer", "مهندس تعلم آلة", "ai",
        "Train, evaluate and deploy ML models in production. Strong Python, ML "
        "frameworks, data pipelines and software engineering basics.",
        [
            ("Machine Learning", 3), ("Python", 3), ("Deep Learning", 2),
            ("Scikit-learn", 2), ("TensorFlow", 2), ("PyTorch", 1), ("Statistics", 2),
            ("Data Structures", 2), ("Algorithms", 2), ("Docker", 1), ("Git", 2),
            ("SQL", 1),
        ],
    ),
    (
        "Business Analyst", "محلل أعمال", "business",
        "Bridge business and tech: gather requirements, analyze processes and "
        "data, and write clear reports for stakeholders.",
        [
            ("Business Analysis", 3), ("Communication", 3), ("Excel", 2),
            ("Data Analysis", 2), ("Report Writing", 2), ("SQL", 1),
            ("Power BI", 1), ("Project Management", 1), ("English", 1),
        ],
    ),
    (
        "UI/UX Designer", "مصمم واجهات وتجربة مستخدم", "design",
        "Design user flows, wireframes and prototypes in Figma. Run usability "
        "reviews and hand off clean specs to developers.",
        [
            ("UI/UX Design", 3), ("Communication", 2), ("Research", 2),
            ("HTML/CSS", 1), ("Teamwork", 2), ("Problem Solving", 1),
        ],
    ),
    (
        "DevOps Engineer", "مهندس ديف أوبس", "it",
        "Automate build/deploy pipelines, manage cloud infrastructure and keep "
        "systems reliable with Linux, Docker and CI/CD.",
        [
            ("Linux", 3), ("Docker", 3), ("Cloud Computing", 2), ("AWS", 2),
            ("Git", 2), ("Networking", 1), ("Python", 1), ("Testing", 1),
            ("Problem Solving", 2),
        ],
    ),
]


NEW_JOBS = [
    (
        "Full-Stack Developer", "مطور فول ستاك", "web",
        "Build complete web applications end to end: responsive frontends, "
        "REST APIs and database layers, shipped with Git and Docker.",
        [
            ("HTML/CSS", 3), ("JavaScript", 3), ("REST APIs", 3), ("React", 2),
            ("Node.js", 2), ("SQL", 2), ("Git", 2), ("Testing", 2),
            ("TypeScript", 1), ("Docker", 1), ("UI/UX Design", 1),
        ],
    ),
    (
        "Mobile App Developer (Flutter)", "مطور تطبيقات موبايل", "mobile",
        "Design and ship Android and iOS apps from one codebase with Flutter "
        "and Dart. Work with REST APIs, Firebase and clean app architecture.",
        [
            ("Mobile Development", 3), ("Flutter", 3), ("Dart", 2), ("Firebase", 2),
            ("REST APIs", 2), ("OOP", 2), ("Git", 2), ("UI/UX Design", 1),
            ("Testing", 1), ("Problem Solving", 1),
        ],
    ),
    (
        "Cybersecurity Analyst", "محلل أمن سيبراني", "security",
        "Monitor systems for threats, investigate incidents and test defenses. "
        "Strong networking, Linux and security fundamentals with clear reporting.",
        [
            ("Cybersecurity", 3), ("Networking", 3), ("Linux", 2), ("Python", 2),
            ("Problem Solving", 2), ("English", 2), ("Report Writing", 1),
            ("Testing", 1),
        ],
    ),
    (
        "Data Engineer", "مهندس بيانات", "data",
        "Build and maintain data pipelines and warehouses so analysts and ML "
        "models get clean, reliable data. Strong SQL, Python and ETL on cloud.",
        [
            ("SQL", 3), ("Python", 3), ("ETL", 3), ("Data Warehousing", 2),
            ("Big Data", 2), ("Database Design", 2), ("Data Cleaning", 2),
            ("Cloud Computing", 2), ("Docker", 1), ("Git", 1),
        ],
    ),
    (
        "Cloud Engineer", "مهندس حوسبة سحابية", "cloud",
        "Design and run infrastructure on AWS/Azure, automate deployments with "
        "Terraform and containers, and keep systems reliable and cost-efficient.",
        [
            ("Cloud Computing", 3), ("AWS", 2), ("Azure", 2), ("Linux", 2),
            ("Docker", 2), ("Kubernetes", 2), ("Terraform", 2), ("Networking", 2),
            ("Git", 1), ("Problem Solving", 1),
        ],
    ),
    (
        "QA / Test Automation Engineer", "مهندس ضمان جودة", "software",
        "Own product quality: design test plans, automate regression suites "
        "with Selenium/Cypress and track bugs so releases ship with confidence.",
        [
            ("Testing", 3), ("Test Automation", 3), ("Problem Solving", 2),
            ("Git", 2), ("Communication", 2), ("Python", 1), ("SQL", 1),
            ("REST APIs", 1), ("Report Writing", 1),
        ],
    ),
    (
        "Digital Marketing Specialist", "أخصائي تسويق رقمي", "business",
        "Plan and run online campaigns across search and social, measure "
        "results with analytics and turn data into growth decisions.",
        [
            ("Digital Marketing", 3), ("Social Media Marketing", 3), ("SEO", 2),
            ("Content Marketing", 2), ("Google Analytics", 2), ("Communication", 2),
            ("English", 2), ("Data Analysis", 1), ("Report Writing", 1),
        ],
    ),
    (
        "AI Engineer", "مهندس ذكاء اصطناعي", "ai",
        "Build products on top of large language models and ML: prompts, "
        "evaluation, fine-tuning and integration into real applications.",
        [
            ("Generative AI", 3), ("Machine Learning", 3), ("Python", 3),
            ("Prompt Engineering", 2), ("NLP", 2), ("Deep Learning", 2),
            ("REST APIs", 1), ("Data Analysis", 1), ("Git", 1),
        ],
    ),
    (
        "ERP Developer (Odoo)", "مطور أنظمة ERP", "software",
        "Customize and develop ERP modules (Odoo/SAP) around business processes: "
        "accounting, inventory, HR. Python, PostgreSQL and business understanding.",
        [
            ("ERP", 3), ("Odoo", 3), ("Python", 2), ("PostgreSQL", 2), ("SQL", 2),
            ("Business Analysis", 1), ("Database Design", 1), ("Git", 1),
            ("Communication", 1),
        ],
    ),
    (
        "IT Support Engineer", "مهندس دعم فني", "it",
        "Keep people and systems running: troubleshoot hardware, software and "
        "network issues, and manage users and access on Windows environments.",
        [
            ("Technical Support", 3), ("Problem Solving", 3), ("Networking", 2),
            ("Active Directory", 2), ("Communication", 2), ("English", 1),
            ("Linux", 1), ("Cybersecurity", 1),
        ],
    ),
]

MORE_JOBS = [
    (
        "Game Developer (Unity)", "مطور ألعاب (Unity)", "games",
        "Design and build games with Unity and C#: gameplay mechanics, physics, "
        "UI and publishing for mobile and PC.",
        [
            ("C#", 3), ("Unity", 3), ("Game Design", 2), ("OOP", 2),
            ("Problem Solving", 2), ("Git", 1), ("UI/UX Design", 1), ("Testing", 1),
        ],
    ),
    (
        "Network Engineer", "مهندس شبكات", "it",
        "Design, install and support company networks: routing, switching, "
        "firewalls and connectivity for branches and data centers.",
        [
            ("Networking", 3), ("Cisco (CCNA)", 3), ("Linux", 2),
            ("Windows Server", 2), ("Active Directory", 1), ("Cybersecurity", 1),
            ("Problem Solving", 1), ("Technical Support", 1),
        ],
    ),
    (
        "Penetration Tester", "مختبر اختراق", "security",
        "Test systems and applications for weaknesses before attackers find them: "
        "reconnaissance, exploitation and clear reporting.",
        [
            ("Penetration Testing", 3), ("Cybersecurity", 3), ("Networking", 2),
            ("Linux", 2), ("Python", 1), ("Bash", 1), ("Research", 1),
            ("Report Writing", 1),
        ],
    ),
    (
        "System Administrator", "مسؤول أنظمة", "it",
        "Run and secure company servers: Linux and Windows administration, "
        "user management, backups and automation with scripts.",
        [
            ("Linux", 3), ("Windows Server", 3), ("Active Directory", 2),
            ("Networking", 2), ("Bash", 2), ("Cybersecurity", 1),
            ("Problem Solving", 1),
        ],
    ),
    (
        "Blockchain Developer", "مطور بلوكتشين", "web3",
        "Build smart contracts and decentralized apps: Solidity on Ethereum, "
        "Web3 tooling and secure contract design.",
        [
            ("Blockchain", 3), ("Solidity", 3), ("JavaScript", 2), ("OOP", 2),
            ("Git", 2), ("REST APIs", 1), ("Data Structures", 1),
            ("Problem Solving", 1),
        ],
    ),
    (
        "iOS Developer", "مطور تطبيقات iOS", "mobile",
        "Build iPhone and iPad apps with Swift and SwiftUI: clean UI, REST API "
        "integration, push notifications and App Store publishing.",
        [
            ("Swift", 3), ("SwiftUI", 3), ("Mobile Development", 3), ("OOP", 2),
            ("Git", 2), ("Firebase", 1), ("REST APIs", 1), ("UI/UX Design", 1),
            ("Testing", 1),
        ],
    ),
    (
        "Product Manager", "مدير منتج", "business",
        "Own the product direction: understand users, prioritize features with "
        "the team, and follow delivery with Agile methods and data.",
        [
            ("Product Management", 3), ("Communication", 3), ("Agile/Scrum", 2),
            ("Business Analysis", 2), ("Project Management", 2), ("Data Analysis", 1),
            ("UI/UX Design", 1), ("English", 1),
        ],
    ),
    (
        "Graphic Designer", "مصمم جرافيك", "design",
        "Create visual identities, social media designs and marketing material "
        "with Photoshop and Illustrator, from concept to final artwork.",
        [
            ("Graphic Design", 3), ("Adobe Photoshop", 3), ("Adobe Illustrator", 2),
            ("UI/UX Design", 1), ("Communication", 1), ("Research", 1),
            ("Teamwork", 1),
        ],
    ),
    (
        "Motion Graphics Designer", "مصمم موشن جرافيك", "design",
        "Animate logos, ads and explainer videos: motion principles, After "
        "Effects, and editing short videos for social media.",
        [
            ("Motion Graphics", 3), ("Video Editing", 2), ("Graphic Design", 2),
            ("Communication", 1), ("Research", 1),
        ],
    ),
    (
        "Technical Writer", "كاتب تقني", "business",
        "Write clear documentation, user guides and API references for software "
        "products, working closely with engineers.",
        [
            ("Technical Writing", 3), ("English", 3), ("Report Writing", 2),
            ("Communication", 2), ("Research", 2),
        ],
    ),
]

JOBS = JOBS + NEW_JOBS + MORE_JOBS

# Free learning resources per skill: (skill name, title, url, kind)
RESOURCES = [
    # YouTube-only (Kazem's rule): non-YouTube entries were removed; curated
    # Arabic playlists and per-skill gaps live in youtube_resources.py.
    ("Python", "freeCodeCamp Python (YouTube)", "https://www.youtube.com/watch?v=rfscVS0vtbw", "video"),
    ("Database Design", "Database design course (CMU, YouTube)", "https://www.youtube.com/@CMUDatabaseGroup", "video"),
    ("Data Structures", "freeCodeCamp Data Structures (YouTube)", "https://www.youtube.com/watch?v=RBSGKlAvoiM", "video"),
]


# Links that have a paid tier or need a paywall/membership to finish; removed from existing databases.
PAID_URLS = [
    "https://realpython.com/python3-object-oriented-programming/",
    "https://neetcode.io/",
    "https://leetcode.com/",
    "https://hyperskill.org/",
    "https://tryhackme.com/",
    "https://academy.hackthebox.com/",
    "https://skillbuilder.aws/",
    "https://www.cloudskillsboost.google/",
    "https://www.toastmasters.org/resources",
    "https://www.iiba.org/",
    "https://www.mindtheproduct.com/",
    "https://www.facebook.com/business/learn",
    "https://helpx.adobe.com/photoshop/tutorials.html",
    "https://helpx.adobe.com/illustrator/tutorials.html",
    "https://helpx.adobe.com/after-effects/tutorials.html",
]


def seed_if_empty(db):
    """Ensure the taxonomy, jobs, catalog and resources exist.

    Idempotent: safe to run at every startup. Existing databases pick up new
    jobs/skills/resources added in later versions without a wipe, so the seed
    keeps working if the app moves to a persistent external database.
    """
    skill_id = {}
    for name, name_ar, category, aliases in SKILLS:
        db.execute(
            "INSERT OR IGNORE INTO skills (name, name_ar, category) VALUES (?, ?, ?)",
            (name, name_ar, category),
        )
        sid = db.execute("SELECT id FROM skills WHERE name = ?", (name,)).fetchone()["id"]
        skill_id[name] = sid
        for alias in set(aliases + [name]):
            db.execute(
                "INSERT OR IGNORE INTO skill_aliases (alias, skill_id) VALUES (?, ?)",
                (alias, sid),
            )

    for title, title_ar, category, desc, reqs in JOBS:
        row = db.execute("SELECT id FROM jobs WHERE title = ?", (title,)).fetchone()
        if row:
            jid = row["id"]
        else:
            cur = db.execute(
                "INSERT INTO jobs (title, title_ar, category, description) VALUES (?, ?, ?, ?)",
                (title, title_ar, category, desc),
            )
            jid = cur.lastrowid
        for skill_name, importance in reqs:
            db.execute(
                "INSERT OR IGNORE INTO job_skills (job_id, skill_id, importance) VALUES (?, ?, ?)",
                (jid, skill_id[skill_name], importance),
            )

    from .catalog_data import CATALOG

    if not db.execute("SELECT COUNT(*) AS c FROM course_catalog").fetchone()["c"]:
        for title, level, semester, desc in CATALOG:
            db.execute(
                "INSERT INTO course_catalog (title, level, semester, description) VALUES (?, ?, ?, ?)",
                (title, level, semester, desc),
            )

    # Coursera is only free for a trial period; drop any old rows that point to it.
    db.execute("DELETE FROM resources WHERE url LIKE '%coursera.org%'")
    for u in PAID_URLS:
        db.execute("DELETE FROM resources WHERE url = ?", (u,))

    for skill_name, title, url, kind in RESOURCES:
        sid = skill_id.get(skill_name)
        if not sid:
            continue
        exists = db.execute(
            "SELECT 1 FROM resources WHERE skill_id = ? AND url = ?", (sid, url)
        ).fetchone()
        if not exists:
            db.execute(
                "INSERT INTO resources (skill_id, title, url, kind) VALUES (?, ?, ?, ?)",
                (sid, title, url, kind),
            )

    from .seed_v2 import apply_v2

    apply_v2(db, skill_id)
    from .faculty_merge import apply_faculty_merge

    apply_faculty_merge(db)

    # Kazem's rule: every course inside the specializations is free and
    # YouTube-only. Deletes non-YouTube resources and fills the gaps.
    from .youtube_resources import apply_youtube_only

    apply_youtube_only(db)
    db.commit()
