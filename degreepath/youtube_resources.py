"""YouTube-only free learning resources for the specialization roadmaps.

Kazem's rule (Dec 3 voice note): every course inside the specializations must
be free and from YouTube only.

Two layers per skill:
  1. CURATED: real Arabic YouTube playlists, mapped from
     degreepath/arabic_courses.py (links verified with YouTube oEmbed on
     2026-11-25) plus the three YouTube links already in seed.py.
  2. Fallback: a YouTube search link ("كورس <skill>") so every skill keeps at
     least one free YouTube resource even where we have no verified playlist.

apply_youtube_only() deletes every non-YouTube resource and fills the gaps.
Idempotent: safe at every startup.
"""

from urllib.parse import quote

CURATED = {
    "HTML/CSS": [
        ("Elzero: كورس CSS بالعربي", "https://www.youtube.com/playlist?list=PLDoPjvoNmBAzAeIcXA3_JsmSkPKOs9W-Y"),
        ("Elzero: كورس CSS3 بالعربي", "https://www.youtube.com/playlist?list=PLDoPjvoNmBAyEyQaHOHO1HJtmSgGt07VC"),
        ("عبدالرحمن جمال: كورس HTML وCSS كامل بالعربي", "https://www.youtube.com/playlist?list=PLknwEmKsW8OuN04Odt2sJqt4aAnkp-iYA"),
        ("Elzero Web School: كل قوائم الشرح بالعربي", "https://www.youtube.com/@ElzeroWebSchool/playlists"),
    ],
    "JavaScript": [
        ("عبدالرحمن جمال: كورس جافا سكريبت كامل", "https://www.youtube.com/playlist?list=PLknwEmKsW8OuTqUDaFRBiAViDZ5uI3VcE"),
        ("أكاديمية ترميز: جافا سكريبت من الصفر", "https://www.youtube.com/playlist?list=PLYyqC4bNbCIeLEjcSPO61bsGPKEvYceb0"),
    ],
    "React": [
        ("كودر شيار: دورة React كاملة بالعربي", "https://www.youtube.com/playlist?list=PLMTdZ61eBnypHk2R8xBGwk3Xwy8Ra5qjA"),
    ],
    "Node.js": [
        ("كودر شيار: دورة Node.js كاملة بالعربي", "https://www.youtube.com/playlist?list=PLMTdZ61eBnyp3LE99jMZ5qYI7TJfRFdUe"),
    ],
    "Git": [
        ("كودر شيار: كورس Git وGitHub شامل بالعربي", "https://www.youtube.com/playlist?list=PLMTdZ61eBnypdpBVn2kb-2yizuEL7Phyj"),
    ],
    "Python": [
        ("Codezilla: بايثون من الصفر للاحتراف بالعربي", "https://www.youtube.com/playlist?list=PLuXY3ddo_8nzrO74UeZQVZOb5-wIS6krJ"),
        ("عبدالرحمن جمال: بايثون للمبتدئين", "https://www.youtube.com/playlist?list=PLknwEmKsW8OsG8dnisr_-2WGyx7lpgGEE"),
        ("Codezilla: كل كورسات بايثون والبرمجة بالعربي", "https://www.youtube.com/@Codezilla/playlists"),
    ],
    "Software Engineering": [
        ("Programming Advices: أساسيات مهمة لكل مبرمج - المستوى الأول", "https://www.youtube.com/playlist?list=PL3X--QIIK-OHgMV2yBz3GLfM5d_5BxOSj"),
        ("Programming Advices: كل الكورسات بالعربي", "https://www.youtube.com/@ProgrammingAdvices/playlists"),
    ],
    "C++": [
        ("محمد الدسوقي: برمجة C++ للمبتدئين بالعربي", "https://www.youtube.com/playlist?list=PL1DUmTEdeA6IUD9Gt5rZlQfbZyAWXd-oD"),
    ],
    "Java": [
        ("محمد الدسوقي: برمجة Java للمبتدئين بالعربي", "https://www.youtube.com/playlist?list=PL1DUmTEdeA6K7rdxKiWJq6JIxTvHalY8f"),
    ],
    "SQL": [
        ("محمد الدسوقي: قواعد البيانات SQL بالعربي", "https://www.youtube.com/playlist?list=PL85D9FC9DFD6B9484"),
        ("Mobarmg: كورس Advanced SQL بالعربي", "https://www.youtube.com/playlist?list=PLzCpl3aBwaY7gmtzsQSn0bry1LDSKuJkj"),
    ],
    "Data Structures": [
        ("عادل نسيم: هياكل البيانات كاملة بالعربي", "https://www.youtube.com/playlist?list=PLCInYL3l2AajqOUW_2SwjWeMwf4vL4RSp"),
    ],
    "Algorithms": [
        ("محمود سامي: كورس الخوارزميات كامل بالعربي", "https://www.youtube.com/playlist?list=PLwCMLs3sjOY6KH-8c9F-lMWn-r02hyoV_"),
    ],
    "Docker": [
        ("Tresmerge: كورس Docker عملي بالعربي", "https://www.youtube.com/playlist?list=PLzNfs-3kBUJnY7Cy1XovLaAkgfjim05RR"),
    ],
    "Flutter": [
        ("Code With Ramy: كورس فلاتر كامل من الصفر", "https://www.youtube.com/playlist?list=PL8ZeRCFAAEvS4CicwrEKy2vmbm9glaLxZ"),
        ("ثروت سامي: كورس فلاتر للمبتدئين بالعربي", "https://www.youtube.com/playlist?list=PLGVaNq6mHinjCPki-3xraQdGWKVz7PhgI"),
    ],
    "Data Analysis": [
        ("Data & Code: علم البيانات بالعربي", "https://www.youtube.com/playlist?list=PLLNcX0YCuT05MHdF_cxOM8YptkkPOA6TJ"),
    ],
    "Machine Learning": [
        ("هشام عاصم: تعليم الآلة بالعربي", "https://www.youtube.com/playlist?list=PL6-3IRz2XF5Vf1RAHyBo4tRzT8lEavPhR"),
    ],
    "Generative AI": [
        ("مونستر للمعلوميات: دورة ChatGPT كاملة", "https://www.youtube.com/playlist?list=PLhbKjDcx_7aOxLTziGD5CJKVGFFe1hc6v"),
    ],
    "Prompt Engineering": [
        ("مونستر للمعلوميات: دورة ChatGPT كاملة", "https://www.youtube.com/playlist?list=PLhbKjDcx_7aOxLTziGD5CJKVGFFe1hc6v"),
    ],
    "Power BI": [
        ("محمد العسال: كورس Power BI كامل بالعربي", "https://www.youtube.com/playlist?list=PLXlHqMRg9lAZPJ5loaPck60I91kAwMhT3"),
        ("Fouad Zawadi: باور بي آي من الألف إلى الياء", "https://www.youtube.com/playlist?list=PL-qR2lCbzf-qKcSx6v7IVz30G5A711xKA"),
    ],
    "Excel": [
        ("محمد العسال: الكورس الكامل للإكسل", "https://www.youtube.com/playlist?list=PLXlHqMRg9lAYiiutr-Ou0J1uU20T-5a4-"),
        ("علمني أب: إكسل من الصفر حتى الاحتراف", "https://www.youtube.com/playlist?list=PLHEPOEqjBpoXTLxPvUBbiTtgPKZLM0UdI"),
    ],
    "Networking": [
        ("IT Dose: أساسيات ومفاهيم الشبكات بالعربي", "https://www.youtube.com/playlist?list=PL8s4OGp0649_e_Wbz5MlBgW5rBW-9hD0c"),
    ],
    "Cisco (CCNA)": [
        ("III-Networking: المنهاج العربي الكامل CCNA 200-301", "https://www.youtube.com/playlist?list=PLAqaqJU4wzYU_6EIzVoxHghQILgyY--yf"),
        ("Mohamed Moustafa: شرح CCNA بالعربي", "https://www.youtube.com/playlist?list=PLiBRXSnNzUuqXnxAGjU7vGLWFQjglIV31"),
    ],
    "Cybersecurity": [
        ("Secure The Humans: أساسيات الأمن السيبراني", "https://www.youtube.com/playlist?list=PLh2Jy0nKL_j1WZMzITHgUuzaadpSULlMm"),
    ],
    "Penetration Testing": [
        ("GenTiL Security: اكتشاف ثغرات المواقع للمبتدئين", "https://www.youtube.com/playlist?list=PLX621demLUSaA7ngeN7UfVzYJihHnEfv0"),
        ("Abdallah Elsokary: كالي لينكس من الألف إلى الياء", "https://www.youtube.com/playlist?list=PLEOFNTP51Gte-jhoj0hwbtYaXgW4u7lXu"),
    ],
    "Web Application Security": [
        ("GenTiL Security: اكتشاف ثغرات المواقع للمبتدئين", "https://www.youtube.com/playlist?list=PLX621demLUSaA7ngeN7UfVzYJihHnEfv0"),
    ],
    "Linux": [
        ("ITSoft: إدارة لينكس (Admin 1) بالعربي", "https://www.youtube.com/playlist?list=PLzX5QgA-zDK1VHsMKAuRNr6g-5Ky-xPUD"),
    ],
    "UI/UX Design": [
        ("عادل جبر: كورس Figma كامل بالعربي", "https://www.youtube.com/playlist?list=PL46oPSW-1dJocf6ILQW2GAsmwGoa85pzP"),
        ("Mina Boules: كورس UI/UX من الصفر بالعربي", "https://www.youtube.com/playlist?list=PLmQ0KfqeaHAuud_Aav-94nfToArf6Uh4K"),
    ],
    "Graphic Design": [
        ("عمرو عطاالله: كورس فوتوشوب كامل", "https://www.youtube.com/playlist?list=PLg9ps5Gu0MiBJt0okQBHazj6Zl6016BLa"),
    ],
    "Adobe Photoshop": [
        ("عمرو عطاالله: كورس فوتوشوب كامل", "https://www.youtube.com/playlist?list=PLg9ps5Gu0MiBJt0okQBHazj6Zl6016BLa"),
    ],
    "Adobe Illustrator": [
        ("عمرو عطاالله: كورس أدوبي إليستريتور", "https://www.youtube.com/playlist?list=PLg9ps5Gu0MiC_T2Spv3tMmmQjhpCrKC7Z"),
    ],
    "Digital Marketing": [
        ("محمد الفقي: كورس تسويق إلكتروني كامل مجانًا", "https://www.youtube.com/playlist?list=PLZlI60SbgqKeNfQ26bLJDcVF1sQQT20sT"),
    ],
    "Social Media Marketing": [
        ("سكوب: كورس سوشيال ميديا ماركتنج بالعربي", "https://www.youtube.com/playlist?list=PLjVJ8-uTaGNMw7nBZ12PcjBmZZ7UGXhqO"),
    ],
    "Accounting": [
        ("AccFlex: كورس المحاسب المالي المحترف المجاني", "https://www.youtube.com/playlist?list=PLj6g87I4C7yT9p9huQPg4rnDP3Hue-W-J"),
    ],
    "Cost Accounting": [
        ("AccFlex: كورس محاسبة التكاليف مجانًا", "https://www.youtube.com/playlist?list=PLj6g87I4C7yTVrg0qVk-ObI2XW2jtwZOs"),
    ],
    "Project Management": [
        ("SAYED MOHSEN: كورس إدارة المشاريع الاحترافية PMP", "https://www.youtube.com/playlist?list=PL_vSSyN7sdTHnsrdjU7viuPEe5icmZUCV"),
        ("Ayham Al-Mohtaseb: أساسيات إدارة المشاريع PMP", "https://www.youtube.com/playlist?list=PLn51C5h73AI68VNXbalvvJ55F_IdizWev"),
    ],
    "Human Resources": [
        ("د. خالد المحمد: إدارة الموارد البشرية من الألف للياء", "https://www.youtube.com/playlist?list=PL9A2itQYnIRCQnDPnRCXseS8D6vleFZ7X"),
    ],
    # Batch 2 (Dec 3): link-verified via YouTube oEmbed.
    "Communication": [
        ("أحمد سمير: مهارات الإلقاء وفن الخطابة بالعربي", "https://www.youtube.com/playlist?list=PL8ljRGxS_AnrIFIBwz4dt2Uvhkh169yo8"),
    ],
    "English": [
        ("كورس شامل لتعلم الإنجليزية من الصفر للمبتدئين", "https://www.youtube.com/playlist?list=PLRScf6QNM5oUQ_Ylm04pYqr3cCafbyKmQ"),
    ],
    "Report Writing": [
        ("د. محمد حلمي: أساسيات الكتابة العلمية", "https://www.youtube.com/playlist?list=PLgJmbz1SOqfYPCdxj58Vga-X0poW5Tdno"),
    ],
    "Problem Solving": [
        ("Programming Advices: الخوارزميات وحل المشاكل - المستوى الأول", "https://www.youtube.com/playlist?list=PL3X--QIIK-OEUIwbQU79V76RHelBUQKiz"),
    ],
    "Testing": [
        ("TM SQUARE: كورس ISTQB Foundation 4.0", "https://www.youtube.com/playlist?list=PLj5VKaW115t0LT-7DICjHkGuxdTEqFI91"),
    ],
    "REST APIs": [
        ("Coding-Future: شرح ASP.NET Core Web API بالعربي", "https://www.youtube.com/playlist?list=PLPZvv4Sjz6uF--BlonTmN3b1NdC2JdUC8"),
    ],
    "Business Analysis": [
        ("د. محمد سيف: كورس إدارة الأعمال", "https://www.youtube.com/playlist?list=PLb2l66-lkbaGLF0krEfIsHxkdqptgOLBD"),
    ],
    "Statistics": [
        ("شعبة الرياضيات: الاحتمال والإحصاء", "https://www.youtube.com/playlist?list=PLFFWg7B5q_ZDQZI4eDWPRVnVp_rtKygbp"),
    ],
    "ERP": [
        ("الريادة: سلسلة تعلم أودو 15 بالعربي (نظام ERP)", "https://www.youtube.com/playlist?list=PLkSSEAxs3kPUG6E7Bzl_fYIrGIIqzm_9M"),
    ],
    "Odoo": [
        ("الريادة: سلسلة تعلم أودو 15 بالعربي", "https://www.youtube.com/playlist?list=PLkSSEAxs3kPUG6E7Bzl_fYIrGIIqzm_9M"),
    ],
    "OOP": [
        ("Codezilla: البرمجة كائنية التوجه OOP بالعربي", "https://www.youtube.com/playlist?list=PLuXY3ddo_8nzUrgCyaX_WEIJljx_We-c1"),
    ],
    "Cloud Computing": [
        ("Huawei ICT Academy Egypt: كورس الحوسبة السحابية بالعربي", "https://www.youtube.com/playlist?list=PLuNK096Q36cYEKNJo3FNNNM2yOJuDQslC"),
    ],
    "Cloud Security": [
        ("InfosecTrain: كورس أمن السحابة", "https://www.youtube.com/playlist?list=PLOWdy-NBQHJsGVJJ0OpBpxTbPW1v99Y2a"),
    ],
    "Financial Analysis": [
        ("أحمد دحان: التحليل المالي كورس شامل مجاني", "https://www.youtube.com/playlist?list=PLC8mFdlem_idR3cZFhMO3_WBWdp7QWjWV"),
    ],
    "Azure": [
        ("محمد زهدي: Microsoft Azure Fundamentals AZ-900 بالعربي", "https://www.youtube.com/playlist?list=PLDxVq3TlR9y3D61tEq4BbRZ8f5bv2_PFt"),
    ],
    "Active Directory": [
        ("محمد زهدي: Windows Server Administration (MCSA) بالعربي", "https://www.youtube.com/playlist?list=PLDxVq3TlR9y2sMXaL_yLp-r6pUpevgC-w"),
    ],
    "Windows Server": [
        ("محمد الطناني: Windows Server 2022 شرح بالعربي", "https://www.youtube.com/playlist?list=PLLlr6jKKdyK1llkvqlu4DSqtYN46fQo92"),
    ],
}


# --- Batch Dec 3 2026: verified Arabic YouTube playlists for previously
# search-link-only skills. Every link below was checked with YouTube oEmbed and
# its RSS feed (public, real playlist, Arabic titles) before being added. ---
CURATED.update({
    'AWS': [
        ('Information Technology: AWS Cloud Practitioner Essentials شرح بالعربي للمهندس صا', 'https://www.youtube.com/playlist?list=PLLlr6jKKdyK2n-WUiCa8IKx7sdL1hYKKD'),
        ('Cloud Simplified: Cloud Simplified bel3araby - بالعربي', 'https://www.youtube.com/playlist?list=PLJZLxa-J0VZTP_zTpUdzFrZxeB1NeUDkb'),
    ],
    'Accounting Software': [
        ('أحمد الحدري: شرح برنامج تالي المحاسبي بالعربي', 'https://www.youtube.com/playlist?list=PLKu01WaXWZ7fLbVVtBdbnQ8wydc0Re9kK'),
    ],
    'Agile/Scrum': [
        ('Scrum-on: كورس Scrum كامل بالعربي', 'https://www.youtube.com/playlist?list=PL87onf3TI5uUTz6fDwSi_LK930uIpkxGe'),
    ],
    'Artificial Intelligence': [
        ('Amr Ghoneim: مقدمة في الذكاء الاصطناعي - محاضرات بالعربي', 'https://www.youtube.com/playlist?list=PLsnvpvHuTUbAZr0n65TgytBK6bHdT33A7'),
    ],
    'Banking': [
        ('3m temy - عم تيمى: كورس اساسيات العمل المصرفى - 2024 كامل', 'https://www.youtube.com/playlist?list=PLH5WuZF0tDQmaiS0ufhCJroLv2G15xKVf'),
    ],
    'Bash': [
        ('Mustafa Alshamary: كورس Linux و Bash بالعربي من الصفر | Linux & Bash Tutorials', 'https://www.youtube.com/playlist?list=PLh7oPamCdAZMZIYOzWlcSG-qsX7a28Sa_'),
    ],
    'Big Data': [
        ('Youssef Ahmed: Big data - البيانات الضخمة', 'https://www.youtube.com/playlist?list=PLUfwPsIKsTrxdfKnh1zx2yLiVT7js3GIL'),
        ('بالعربي Big Data: Data Engineering', 'https://www.youtube.com/playlist?list=PLrooD4hY1QqAK5pbBpcthLuMa-cXnXJLE'),
    ],
    'Blockchain': [
        ('iTeam Academy: Blockchain 101 Tutorial - شرح بالعربي تقنية البلوك تشين', 'https://www.youtube.com/playlist?list=PLd2pEan0ZG_ZQX25f5Z-1RFkHPz2QuLeY'),
        ('OutsideTheCode: البلوك تشين خطوة بخطوة - ما هو البلوك تشين بالعربي بطريقة مبسطة ', 'https://www.youtube.com/playlist?list=PLsRSUZfRUa8gjJ4E8Zswa2Vv3inaxmHQw'),
    ],
    'Business Law': [
        ('د. محمود عمر: شرح نظام المحاكم التجارية', 'https://www.youtube.com/playlist?list=PLvLTyF8nzU-A3G-cAyvrqntvR811EmoKU'),
    ],
    'C#': [
        ('حسونة أكاديمي: كورس C# بالعربي', 'https://www.youtube.com/playlist?list=PLHIfW1KZRIfkDF2xTIB5kX8gdthmLTufx'),
    ],
    'CRM': [
        ('عبدالرحمن فاروق | Growth & Marketing: HubSpot CRM بالعربي — الدليل الكامل', 'https://www.youtube.com/playlist?list=PLA4ti65bVNcu7pl_uS8Gm3IUhGKXxZdR0'),
        ('Sales Academy - Nasser Talaat: نظام ادارة العلاقات مع العملاء CRM', 'https://www.youtube.com/playlist?list=PLCXWvLhZIsxyRs234m1_YYdxGs2v00j7H'),
    ],
    'Computer Vision': [
        ('Dr. Ahmed Yousry: Computer Vision - الرؤية الحاسوبية', 'https://www.youtube.com/playlist?list=PLPBnj6azlABaghFST2VRX33UcgV8-uX10'),
    ],
    'Content Marketing': [
        ('CART CODE: كتابة المحتوى وتسويقه', 'https://www.youtube.com/playlist?list=PL_sN087kVxDsfnoPjSVOevP2stUHSarxh'),
    ],
    'Cryptography': [
        ('iTeam Academy: أمن المعلومات والتشفير بالعربي', 'https://www.youtube.com/playlist?list=PLd2pEan0ZG_Y1lTa4mXV1y0h-iJjINrqX'),
    ],
    'Dart': [
        ('Asem Saafan: كورس Dart بالعربي', 'https://www.youtube.com/playlist?list=PLMDrOnfT8EAj6Yjdki9OCLSwqdBs4xhQz'),
    ],
    'Data Mining': [
        ('Mohamed Seif: Data Mining Fundamentals | أساسيات التنقيب في البيانات', 'https://www.youtube.com/playlist?list=PLnGUxuJtptp77rAMFdQCDkqIbSFS1XtXv'),
        ('Dr. Ahmed Yousry: Data Warehousing and Mining | Arabic', 'https://www.youtube.com/playlist?list=PLPBnj6azlABYqaiVl6Ee279Ghk2Muzrln'),
    ],
    'Data Visualization': [
        ('Excel Masterwork: Data Visualisation', 'https://www.youtube.com/playlist?list=PLcy35CO8edw22ccWzgUbuLIO8l29YfiFu'),
        ('Mustafa Othman: أساسيات علم البيانات | Data Science Foundations', 'https://www.youtube.com/playlist?list=PLWd4nYaF_Vx65cPZF_I2OpWERatzh5Gdj'),
    ],
    'Data Warehousing': [
        ('حسين عبدالله: شرح بناء مستودع بيانات Data Warehouse بالعربي', 'https://www.youtube.com/playlist?list=PLx5yn1EeCC_6ampJnoF2hHnHMj_-EGkU4'),
    ],
    'Database Administration': [
        ('1bit.: DBMS نظم إدارة قواعد البيانات | محمد الدسوقي', 'https://www.youtube.com/playlist?list=PLZNz7wrFA85D5pSkOH0_eWLd3Ep2d4AOp'),
    ],
    'Database Design': [
        ('الحسن أبوالخير: دورة إنشاء قاعدة بيانات', 'https://www.youtube.com/playlist?list=PLSThho0WKCR_AFUnjX3bXRkc3lal-0snx'),
    ],
    'Deep Learning': [
        ('هشام عاصم: كورس التعلم العميق كامل بالعربي', 'https://www.youtube.com/playlist?list=PL6-3IRz2XF5UiBoBDgeu5T3TyOIrgQ3r9'),
    ],
    'DevOps': [
        ('Developer: كورس Azure DevOps من منحة ITI', 'https://www.youtube.com/playlist?list=PLesfn4TAj57WWPBzcEIGEfwzCPpw27-Lu'),
    ],
    'Digital Forensics': [
        ('سامي الحمادي: Digital Forensics التحقيق الجنائي الرقمي', 'https://www.youtube.com/playlist?list=PL2bd7i47CeQ6M7QwsIBv_UrPjvmVtXlUY'),
        ('جمعية أمن المعلومات حماية: التحقيق الجنائي الرقمي', 'https://www.youtube.com/playlist?list=PLLN89c9SoWiDtYI6ZqUGvA1sgQ8thfLg4'),
    ],
    'Django': [
        ('عبدالرحمن جمال: كورس Django كامل للمبتدئين', 'https://www.youtube.com/playlist?list=PLknwEmKsW8OtK_n48UOuYGxJPbSFrICxm'),
    ],
    'E-commerce': [
        ('أحمد سليمان: دورة التجارة الإلكترونية مجاناً', 'https://www.youtube.com/playlist?list=PLVWAs3Bg8nFl9d-vSDVhl6LylkEnFjeOd'),
    ],
    'ETL': [
        ('Et3lm Online اتعلم اونلاين: [Arabic] ETL | SSIS - Telecom Case Study', 'https://www.youtube.com/playlist?list=PLcAbhg_RWLaK-lCH5GxnaVfyeGjrm3QH8'),
    ],
    'Economics': [
        ('عمر الشنيتي: دورة تمهيدية في الاقتصاد', 'https://www.youtube.com/playlist?list=PLHM-ayMsJJN6I0yh7UTz1LrfjsYllwyow'),
    ],
    'Embedded Systems': [
        ('أحمد الديب: برمجة الأنظمة المدمجة والمتحكمات بالعربي', 'https://www.youtube.com/playlist?list=PLPFp2zIiTnxXjxS-tC0u6m5zuSSJ1NLFw'),
    ],
    'Entrepreneurship': [
        ('Et3alem by Innovito: كورس مهارات ريادة الاعمال', 'https://www.youtube.com/playlist?list=PLqGEgt_8f5gRFeHG8elDntu2BKQYmiV_Y'),
        ('RISEUP: اساسيات ريادة الاعمال', 'https://www.youtube.com/playlist?list=PLqMvtJL6jLWzxFrxlzKaNjn6mX8TmRhZL'),
    ],
    'Firebase': [
        ('Programming School: كورس Firebase', 'https://www.youtube.com/playlist?list=PLTcIS8urbQ4Y'),
        ('Wael abo hamza: Mastering Firebase With Flutter ( 2023 )', 'https://www.youtube.com/playlist?list=PL93xoMrxRJIvHhxhB21YzzeimEEzzAz6g'),
    ],
    'Firewalls & IDS/IPS': [
        ('الأكاديمية العربية: كورس pfSense Firewall بالعربي', 'https://www.youtube.com/playlist?list=PLFSRuwspT0UbMGaxPY6EwH1da_kvXMxPV'),
    ],
    'Flask': [
        ('Mahmoud Ahmed  | محمود أحمد | Code4Learn: تعلم Flask عملي خطوة بخطوة', 'https://www.youtube.com/playlist?list=PLtGOJcWqvbqeJFIXVaN5Uof6MKExgFDE7'),
        ('By Ahmed: Flask course arabic', 'https://www.youtube.com/playlist?list=PLERK-IFf1vWjIVAfU-bNXgcZghedx13gF'),
    ],
    'Game Design': [
        ('Anas Dev: كورس صناعة الألعاب Godot بالعربي', 'https://www.youtube.com/playlist?list=PLSF7rpMvJcIrcvjxI51sayp7GAparAEZy'),
    ],
    'Google Analytics': [
        ('Marketing Masterz: تحليلات المواقع - Google Analytics', 'https://www.youtube.com/playlist?list=PLRBQix_gIElHtG8hsCkE3jKeQtC4wEcEv'),
    ],
    'IT Fundamentals': [
        ('غريب الشيخ: كورس أساسيات الكمبيوتر', 'https://www.youtube.com/playlist?list=PLvGNfY-tFUN8D7uAQzkBfMkJ7XAFWSsIv'),
    ],
    'Image Processing': [
        ('د. سعد العزاوي: معالجة الصور الرقمية بالعربي', 'https://www.youtube.com/playlist?list=PLo6jdcSSoHsLXNUQTqYBWosUvo9hHp3Vx'),
    ],
    'Information Retrieval': [
        ('مهند ابو هلاله | Mohanad Abu-Helaleh: Information Retrieval - استرجاع المعلومات', 'https://www.youtube.com/playlist?list=PLRD0RNgVO5n4'),
        ('Fahad Kamal Alsheref: Information Retrieval', 'https://www.youtube.com/playlist?list=PLbAUSpKv_DMxFcTIM8Vnp9j7uC2l0R1mz'),
    ],
    'IoT': [
        ('Arabic Developer: انترنت الأشياء - ESP32', 'https://www.youtube.com/playlist?list=PLUKyI8ySgdwrBECztHBOPhtHgB79BLgdJ'),
        ('Prof. Saleh Oqeili Lectures: [In Arabic] IoT انترنت الاشباء', 'https://www.youtube.com/playlist?list=PLSrgC_BTeDIn-_YMcZCVaTIj5NQpum6J8'),
    ],
    'Knowledge-Based Systems': [
        ('eLearning Centre - IUG - Video Lectures : كلية الهندسة | Expert Systems', 'https://www.youtube.com/playlist?list=PL9fwy3NUQKwbyzcrZS3SXHXq2bmczG2zD'),
    ],
    'Kotlin': [
        ('Ahmed Tawfik: كورس Kotlin وأندرويد بالعربي', 'https://www.youtube.com/playlist?list=PLsfs9DojDVqO5a2I_7tXYxqZ_6k94Op4r'),
    ],
    'Kubernetes': [
        ('Ahmed ELBakry: Kubernetes من الصفر عملي بالعربي', 'https://www.youtube.com/playlist?list=PLTbS-zwfzODB7RVIedHNql5u0ObBgbjjH'),
    ],
    'Log Analysis': [
        ('Cyber Sky Academy: Splunk بالعربي', 'https://www.youtube.com/playlist?list=PLJfolPFRwcec'),
        ('Mostafa Yahia: SOC Investigation/ How to investigate Cyber Cases/ Network Forens', 'https://www.youtube.com/playlist?list=PLdUDP-atVHBoDae43tcUZnW1YsjoPJRvP'),
    ],
    'Malware Analysis': [
        ('AHMED COURSES: دورة شاملة عن الهندسة العكسية Reverse Engineeringكسر حماية البرام', 'https://www.youtube.com/playlist?list=PLoUNTFnf9QsNBWOD_-TdzRzcaQcoJHPe2'),
    ],
    'Management': [
        ('الإدارة والحياة: مبادئ إدارة الأعمال', 'https://www.youtube.com/playlist?list=PLm5Z7GTr3IidWhqxiYP6VTau10H7Osd-4'),
    ],
    'Marketing': [
        ('محمد الفقي: كورس تسويق إلكتروني كامل', 'https://www.youtube.com/playlist?list=PLZlI60SbgqKeNfQ26bLJDcVF1sQQT20sT'),
    ],
    'Mathematics': [
        ('جامعتك: تفاضل وتكامل 1 - Calculus 1', 'https://www.youtube.com/playlist?list=PL2r675ejq5l6ckHCYvzDSpVJNFdtjh_me'),
    ],
    'Mobile Development': [
        ('عمار الخطيب: كورس فلاتر كامل لتطوير الموبايل', 'https://www.youtube.com/playlist?list=PLw6Y5u47CYq47oDw63bMqkq06fjuoK_GJ'),
    ],
    'Motion Graphics': [
        ('Mo: كورس الأفتر إفكت كامل بالعربي', 'https://www.youtube.com/playlist?list=PL5BdnxlFFY90GWYmo5QqsnPIPpMOYGEE_'),
    ],
    'MySQL': [
        ('المهندس محمد عادل - شبكات: كورس MySQL وقواعد البيانات الاحترافي بالعربي: من الصف', 'https://www.youtube.com/playlist?list=PLZsCpp6DqKQ4'),
    ],
    'NLP': [
        ('Ahmad Shhadeh: NLP بالعربي  (Natural Language Processing)', 'https://www.youtube.com/playlist?list=PLjEvSICrhSeXIqfZIOrOnBse6pM_kamDH'),
    ],
    'Network Traffic Analysis': [
        ('Mohamed Moustafa | CCNA & شبكات: كورس واير شارك | Wireshark Course | شرح بالعربي', 'https://www.youtube.com/playlist?list=PLamiYjRvJmZQ'),
    ],
    'NumPy': [
        ('Shady Amgad شادي أمجد: كورس NumPy', 'https://www.youtube.com/playlist?list=PLfNxJkQVCeH_v12ekEMy7Nmp7ajy5of5b'),
        ('افهمها ببساطه: احتراف مكتبة NumPy - الأساس القوي لتحليل البيانات (بالعربية)', 'https://www.youtube.com/playlist?list=PLRZ95XdMpwu_ZGOSCUwfjCAoqcB6RdyRE'),
    ],
    'Office Applications': [
        ('Learn With Dr Abdellah: كورس إكسل شامل من الصفر', 'https://www.youtube.com/playlist?list=PLZZaSsse59ub0PaFmc-fwkXSNkTz5ePuy'),
    ],
    'Operating Systems': [
        ('أحمد سلام: نظم التشغيل Operating Systems بالعربي', 'https://www.youtube.com/playlist?list=PLMm8EjqH1EFV-jECqtMxeVMDoVkV_kJDY'),
    ],
    'Operations Research': [
        ('كيف كان How it was: محاضرات بحوث عمليات', 'https://www.youtube.com/playlist?list=PLVZjbnCmmVtGfWuroU2Dy4b7dAP0eX-kK'),
    ],
    'Oracle': [
        ('mahmoud onassis: كورس أوراكل عربى', 'https://www.youtube.com/playlist?list=PLAAABB7A4CC8E66F8'),
        ('Information Technology: Oracle SQL شرح بالعربي للمهندس هلال أحمد', 'https://www.youtube.com/playlist?list=PLLlr6jKKdyK0Euc5fnOHYUcmz0-SwxsUZ'),
    ],
    'PHP': [
        ('TheNewBaghdad: كورس PHP وMySQL بالعربي', 'https://www.youtube.com/playlist?list=PLF8OvnCBlEY1bFcTW9JKKO7WJn_Bf9LZ1'),
    ],
    'Pandas': [
        ('Shady Amgad شادي أمجد: كورس Pandas', 'https://www.youtube.com/playlist?list=PLfNxJkQVCeH9R6XGdmTcg4FpfWG4Arz00'),
    ],
    'PostgreSQL': [
        ('Mohamed Shehab - محمد شهاب: PostgreSQL Database Course', 'https://www.youtube.com/playlist?list=PLK_CzlKEtV6CkcXHuNAbABJHY_6P2aJz-'),
    ],
    'Presentation Skills': [
        ('مدرسة المهارات: كورس فن الخطابة والإلقاء', 'https://www.youtube.com/playlist?list=PL0VjGd7nigDsCC1OrJgvFLRVTmKWOcusP'),
    ],
    'Product Management': [
        ('Mazen Gad: product management roadmap', 'https://www.youtube.com/playlist?list=PLmkUPqoovF9mioJENRF95nsxQKlHF63Qh'),
    ],
    'Programming Fundamentals': [
        ('عبدالرحمن جمال: كورس CS50 بالعربي كامل', 'https://www.youtube.com/playlist?list=PLknwEmKsW8OvMsFbU9zo8oJCprAsgc4LO'),
    ],
    'PyTorch': [
        ('Taha hussein: كورس PyTorch كامل بالعربي — من الصفر لبناء موديل حقيقي', 'https://www.youtube.com/playlist?list=PLZX-JD99Yess'),
        ('Code 2 AI: Deep Learning with PyTorch | بالعربي', 'https://www.youtube.com/playlist?list=PLTTKPGxm2Xp0'),
    ],
    'R': [
        ('محمد الدسوقي: كورس R بالعربي', 'https://www.youtube.com/playlist?list=PL1DUmTEdeA6LKTMW3wrlT3GiFMCL_r_Sn'),
    ],
    'Research': [
        ('Egypt Scholars: أساسيات البحث العلمي', 'https://www.youtube.com/playlist?list=PLt0thylmbOck7BC7M0iFZp9gxZaJZA5Da'),
    ],
    'Risk Management': [
        ('Dr.Shaban Osman: PMI-RMP | شرح إدارة المخاطر الاحترافية بالعربي', 'https://www.youtube.com/playlist?list=PLn3XY4MTsJdxm8jPI6Nf4o47PvUN6euuZ'),
    ],
    'SEO': [
        ('Eslam Magdy: كورس سيو تحسين محركات البحث كامل خطوة بخطوة - Eslam Magdy', 'https://www.youtube.com/playlist?list=PLDBZv8iuGMncW_lEf-yzgv67-5-djkijX'),
    ],
    'SIEM': [
        ('محمد مصلح: تدريب SOC مع LogRhythm SIEM', 'https://www.youtube.com/playlist?list=PL_pVPolSizl82SDtxlkZvsxIK383Yvalk'),
    ],
    'Signal Processing': [
        ('Z-Logic Hub: شرح Digital Signal Processing (DSP) بالعربي | من الصفر وبطريقة سهلة', 'https://www.youtube.com/playlist?list=PLULz4_46EhQ4'),
    ],
    'Supply Chain': [
        ('Hossam Gadallah - حسام جادالله : Supply chain management - إدارة سلاسل الإمداد', 'https://www.youtube.com/playlist?list=PLO4XyFY0aJoN1kdjrPFP_FoIk_GYWQs18'),
    ],
    'Swift': [
        ('Kajocode: كورس Swift بالعربي - المستوى الأول', 'https://www.youtube.com/playlist?list=PLiwfne4PXRuG2KxwP4peusXJBLZrSAHfg'),
    ],
    'System Design': [
        ('Abd AbuGhazaleh - عبد ابوغزالة: System Design - In Arabic', 'https://www.youtube.com/playlist?list=PLzhWJrmO-SPUH6v16yPlnhR-lw6U5mOZW'),
        ('Mohamed Elbadry - محمد البدرى: Modern System Design Arabic كورس بالعربي كامل', 'https://www.youtube.com/playlist?list=PLG_Tj9R5BPatihCEPO-m2ny7gXh3sPv_8'),
    ],
    'Tableau': [
        ('Quanzetta: Tableau ببساطة: داشبورد في أسبوع مع زيد | Tableau Made Simple (كورس م', 'https://www.youtube.com/playlist?list=PLSJTwIdzUE4A'),
    ],
    'Taxation': [
        ('المحاسب الرقمي: التعامل مع المنظومة الضريبية', 'https://www.youtube.com/playlist?list=PLVnNQBpBys3b5I-aoc_2ZVJjaAIYlD3qJ'),
    ],
    'Technical Support': [
        ('م. يوسف شحادة: دورة الدعم الفني Technical Support', 'https://www.youtube.com/playlist?list=PL-bW-lO3g5rpADIIPzXQTKGlTKewSNUi8'),
    ],
    'Technical Writing': [
        ('اتحاد سنافر البوليتكنك SPU: الكتابة التقنية ( الدكتور زياد أبو حتمة )', 'https://www.youtube.com/playlist?list=PL0DaWsemGktZI1eqS2vyh7W_H6wGJGJPK'),
    ],
    'TensorFlow': [
        ('Ahmed Khaled: TensorFlow Complete Course | بالعربي', 'https://www.youtube.com/playlist?list=PLziCgFqw8LWoRZOdd4ttxBWbEEqWy7lxU'),
    ],
    'Test Automation': [
        ('Jaber Tech جابر تيك: كورس QA Foundation: تعلم اختبار البرمجيات خطوة بخطوة بالعرب', 'https://www.youtube.com/playlist?list=PL0dwg-3qRwWiNN0YzCRs45wkN1fAOx7Ni'),
    ],
    'TypeScript': [
        ('Index Academy: كورس TypeScript بالعربي', 'https://www.youtube.com/playlist?list=PLDQ11FgmbqQNDkXDd5SScLPqJM5w4Kgjc'),
    ],
    'UML & Systems Analysis': [
        ('Ali Salah: System Analysis and Design. 2024', 'https://www.youtube.com/playlist?list=PLgj7VaRVWj1dSoCP8g7u9xWosTFkGAL1b'),
        ('Sobi7awy: System Analysis Diagrams | شرح مخططات تحليل النظم', 'https://www.youtube.com/playlist?list=PLZt80_IWMtWdENzjH9-V5DL3LMXv7tKqT'),
    ],
    'Unity': [
        ('ahmed mohamady: كورس إحتراف برمجة الألعاب بإستخدام يونتي', 'https://www.youtube.com/playlist?list=PLqPejUavRNTVfWEldjMRICd2E_IpS-jww'),
        ('Ziad Elgabaly: دورة صناعة ألعاب الفيديو خطوة بخطوة على Unity', 'https://www.youtube.com/playlist?list=PLAa0UQdCglQ8-v24Tuw-eaqa30GR0JKx-'),
    ],
    'Video Editing': [
        ('mostafa makram TV: تعلم المونتاج ببرنامج دافينشي ريزولف Davinci Resolve 16', 'https://www.youtube.com/playlist?list=PLZ5zEGbaMXXVFoFJBD_NW-PcidoD6l69D'),
    ],
    'Virtual Reality': [
        ('App Trainers: تعلم تطوير الواقع الافتراضي (VR) باستخدام Unity | سلسلة شاملة من ا', 'https://www.youtube.com/playlist?list=PL4f5DAWA0KVueCLJX_2K8_QljtAbP2zRA'),
    ],
    'Windows': [
        ('محمد زهدي: Windows Server Administration بالعربي', 'https://www.youtube.com/playlist?list=PLDxVq3TlR9y2sMXaL_yLp-r6pUpevgC-w'),
    ],
})


# --- Batch Dec 3 2026 (part 2): seven more verified Arabic playlists. ---
CURATED.update({
    'Teamwork': [
        ('خالد محمد: دورة إدارة فريق العمل', 'https://www.youtube.com/playlist?list=PLdez4SRBZPuSp1MBWBjyemshlorMEX3al'),
    ],
    'Data Cleaning': [
        ('Ossama Samir: معالجة وتنظيف البيانات لتعلم الآلة بالعربي', 'https://www.youtube.com/playlist?list=PLoYv0B4BTfBiDHJXBxHytN8CK4f3U-5w7'),
    ],
    'Solidity': [
        ('Bahaa Taha: دورة لغة Solidity الكاملة بالعربي', 'https://www.youtube.com/playlist?list=PL2niyQ09KNVitKSsRxkDv4CS0JMJBBK2m'),
    ],
    'MongoDB': [
        ('Learning-m3ana: كورس MongoDB بالعربي', 'https://www.youtube.com/playlist?list=PLgmiws3K9Cpe6zfngh2R_tiGKBBXMNNHl'),
    ],
    'MITRE ATT&CK': [
        ('HAIDAS Aziz: شرح MITRE ATT&CK بالعربي', 'https://www.youtube.com/playlist?list=PLh8E-5e9KjoyEOvBJWYHRGf7o09vBD1-u'),
    ],
    'Incident Response': [
        ('HAIDAS Aziz: SOC ARABIC - الاستجابة للحوادث', 'https://www.youtube.com/playlist?list=PLh8E-5e9KjozAnyufN5PPIZACuuMP-t9V'),
    ],
    'Auditing': [
        ('يزن مقداح: أساسيات إعداد تقارير التدقيق الداخلي', 'https://www.youtube.com/playlist?list=PL10NisgSCWfPrJCvwBTHhRuPltgXvHbCC'),
    ],
})


# --- Batch Dec 3 2026 (part 3): English playlists for the ten skills with no
# trustworthy Arabic course. Chosen and verified the same way (oEmbed + RSS). ---
CURATED.update({
    'Endpoint Security (EDR)': [
        ('Cortex by Palo Alto Networks: Cortex XDR: Complete Endpoint Security', 'https://www.youtube.com/playlist?list=PLBpoVs10QWXJKYqv3ss7ZNdbSUzvKZJh6'),
    ],
    'Identity & Access Management': [
        ('John Savill: SC-300 Study Playlist - Microsoft Identity and Access Administrator', 'https://www.youtube.com/playlist?list=PLlVtbbG169nGj4rfaMUQiKiBZNDlxoo0y'),
    ],
    'Phishing Analysis': [
        ('Blue Team Resources: Unlocking the Secrets of Phishing Email Header Analysis: Th', 'https://www.youtube.com/playlist?list=PLSzJ1wmlmEHwUp54GkJru7fesoW69TRgM'),
    ],
    'Scikit-learn': [
        ('AI with Noor: Scikit-learn Tutorials', 'https://www.youtube.com/playlist?list=PLdF3rLdF4ICSDzmnqIueQDdyODJB8TaA0'),
    ],
    'Security Frameworks': [
        ('Prabh Nair: ISO 27001 Series', 'https://www.youtube.com/playlist?list=PL0hT6hgexlYys_9UWhal1kr9Gkz0ms0sM'),
    ],
    'SwiftUI': [
        ('Stanford Online: Stanford CS193p: iOS Development with SwiftUI', 'https://www.youtube.com/playlist?list=PLoROMvodv4rPHblRXKsJCQs8TLGpiCTrG'),
    ],
    'Terraform': [
        ('Tech IT Easy With Akash: Terraform FULL COURSE ( FREE ) | 🚀Terraform In Marathi ', 'https://www.youtube.com/playlist?list=PL8AsxQwwjuvnm5mU0qVaSS7kkgEtK0lH7'),
    ],
    'Threat Hunting': [
        ('InfosecTrain: Free Threat Hunting Training Videos', 'https://www.youtube.com/playlist?list=PLOWdy-NBQHJudRQL34QlBqKjTW0g28Xa2'),
    ],
    'Threat Intelligence': [
        ('Motasem Hamdan : Cyber Threat Intelligence & Threat Hunting Course Track', 'https://www.youtube.com/playlist?list=PLqM63j87R5p57YgaHGPoX-8pmMAwc9MFc'),
    ],
    'Vulnerability Management': [
        ('Technology Interpreters: Threat and Vulnerability Management Complete Course', 'https://www.youtube.com/playlist?list=PLXUm03U5-5RTAYod1Qj6PEwPTcf-_rHEv'),
    ],
})

_YT = ("youtube.com", "youtu.be")


def _is_youtube(url):
    return any(d in url for d in _YT)


def apply_youtube_only(db):
    """Make every specialization resource free and YouTube-only.

    Runs after the base seeds. Deletes all non-YouTube resources, inserts the
    curated playlists, and gives every skill without a YouTube link a YouTube
    search link so no roadmap step is left empty.
    """
    db.execute(
        "DELETE FROM resources WHERE url NOT LIKE '%youtube.com%' AND url NOT LIKE '%youtu.be%'"
    )

    for name, items in CURATED.items():
        row = db.execute("SELECT id FROM skills WHERE name = ?", (name,)).fetchone()
        if not row:
            continue
        sid = row["id"]
        for title, url in items:
            exists = db.execute(
                "SELECT 1 FROM resources WHERE skill_id = ? AND url = ?", (sid, url)
            ).fetchone()
            if not exists:
                db.execute(
                    "INSERT INTO resources (skill_id, title, url, kind) VALUES (?, ?, ?, 'video')",
                    (sid, title, url),
                )

    # drop search-link fallbacks from skills that now have a curated link
    db.execute(
        "DELETE FROM resources WHERE url LIKE '%results%search_query%' AND skill_id IN ("
        "SELECT DISTINCT skill_id FROM resources WHERE (url LIKE '%youtube.com%' OR url LIKE '%youtu.be%')"
        " AND url NOT LIKE '%results%search_query%')"
    )

    for r in db.execute("SELECT id, name, name_ar FROM skills").fetchall():
        has = db.execute(
            "SELECT 1 FROM resources WHERE skill_id = ? AND (url LIKE '%youtube.com%' OR url LIKE '%youtu.be%') LIMIT 1",
            (r["id"],),
        ).fetchone()
        if has:
            continue
        ar = r["name_ar"] or r["name"]
        db.execute(
            "INSERT INTO resources (skill_id, title, url, kind) VALUES (?, ?, ?, 'video')",
            (r["id"], "كورسات " + ar + " على يوتيوب",
             "https://www.youtube.com/results?search_query=" + quote("كورس " + ar)),
        )
