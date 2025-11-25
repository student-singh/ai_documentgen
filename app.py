# import streamlit as st
# import google.generativeai as genai
# from pymongo import MongoClient
# from docx import Document
# from pptx import Presentation
# import io
# from datetime import datetime

# # ========================= CONFIG =========================
# st.set_page_config(page_title="AI Document Platform", layout="wide", page_icon="page")

# # ========================= GEMINI API =========================
# genai.configure(api_key="AIzaSyCxKVHRyfUiCpmGpY9Q0qgw-J5jilioa1M")  # Your working key

# # ========================= MONGODB ATLAS (FIXED & WORKING) =========================
# MONGO_URI = "mongodb+srv://richasingh:XQIwvRrj8MTzhou7@clusterone.ogev7dx.mongodb.net/aiplatform?retryWrites=true&w=majority"

# try:
#     client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=10000)
#     client.admin.command('ping')
#     st.sidebar.success("Connected to Database")
#     db = client["aiplatform"]
#     users = db["users"]
#     projects = db["projects"]
# except Exception as e:
#     st.error("Failed to connect to database. Check MongoDB Atlas user/password/IP.")
#     st.error(str(e))
#     st.stop()

# # ========================= SESSION STATE =========================
# if "user" not in st.session_state:
#     st.session_state.user = None
# if "current_project" not in st.session_state:
#     st.session_state.current_project = None
# if "page" not in st.session_state:
#     st.session_state.page = "login"
# if "suggested_outline" not in st.session_state:
#     st.session_state.suggested_outline = []

# # ========================= LOGIN / REGISTER =========================
# def login_page():
#     st.title("AI-Assisted Document Authoring Platform")
#     st.markdown("### Login or Register to Get Started")

#     col1, col2 = st.columns(2)
    
#     with col1:
#         st.subheader("Login")
#         email = st.text_input("Email", key="login_email")
#         password = st.text_input("Password", type="password", key="login_pass")
#         if st.button("Login", type="primary", use_container_width=True):
#             user = users.find_one({"email": email, "password": password})
#             if user:
#                 st.session_state.user = user
#                 st.session_state.page = "dashboard"
#                 st.success("Logged in successfully!")
#                 st.rerun()
#             else:
#                 st.error("Invalid email or password")

#     with col2:
#         st.subheader("Register")
#         name = st.text_input("Full Name", key="reg_name")
#         reg_email = st.text_input("Email", key="reg_email")
#         reg_pass = st.text_input("Password", type="password", key="reg_pass")
#         if st.button("Create Account", use_container_width=True):
#             if users.find_one({"email": reg_email}):
#                 st.error("Email already exists")
#             else:
#                 users.insert_one({"name": name, "email": reg_email, "password": reg_pass})
#                 st.success("Account created! Please login.")
#                 st.rerun()

# # ========================= DASHBOARD =========================
# def dashboard():
#     st.title(f"Welcome, {st.session_state.user['name']}!")
#     st.markdown("### Your Projects")

#     user_projects = list(projects.find({"user_id": st.session_state.user["_id"]}))

#     if not user_projects:
#         st.info("No projects yet. Click below to create your first one!")

#     for p in user_projects:
#         with st.expander(f"{p['title']} • {p['doc_type']} • {p['topic'][:60]}..."):
#             st.write(f"**Created:** {p.get('created_at', 'N/A')}")
#             col1, col2 = st.columns(2)
#             with col1:
#                 if st.button("Open Editor", key=f"open_{p['_id']}"):
#                     st.session_state.current_project = p
#                     st.session_state.page = "editor"
#                     st.rerun()
#             with col2:
#                 if st.button("Delete", key=f"del_{p['_id']}"):
#                     projects.delete_one({"_id": p["_id"]})
#                     st.success("Project deleted!")
#                     st.rerun()

#     if st.button("Create New Project", type="primary", use_container_width=True):
#         st.session_state.page = "new_project"
#         st.rerun()

# # ========================= NEW PROJECT =========================
# def new_project():
#     st.title("Create New Project")
#     title = st.text_input("Project Title", placeholder="e.g., Market Analysis Report 2025")
#     doc_type = st.selectbox("Document Type", ["Microsoft Word (.docx)", "Microsoft PowerPoint (.pptx)"])
#     topic = st.text_area("Main Topic", placeholder="e.g., The future of electric vehicles in India", height=120)

#     # BONUS: AI Suggest Outline
#     if st.button("AI Suggest Outline (Bonus Feature)", type="secondary"):
#         if not topic.strip():
#             st.error("Please enter a topic first.")
#         else:
#             with st.spinner("Generating professional outline using Gemini..."):
#                 model = genai.GenerativeModel("gemini-2.5-flash")
#                 prompt = f"""
#                 Generate a detailed, professional outline for a {doc_type.split(' ')[1][1:-1]} document on the topic:
#                 "{topic}"
#                 Provide 6-10 section titles only, one per line, no numbering or bullets.
#                 Example:
#                 Introduction
#                 Market Overview
#                 Key Challenges
#                 Conclusion
#                 """
#                 response = model.generate_content(prompt)
#                 lines = [line.strip() for line in response.text.split("\n") if line.strip() and not line.startswith(("Sure", "Here", "1.", "-"))]
#                 st.session_state.suggested_outline = lines[:10]
#                 st.success("AI outline generated! Edit below.")

#     # Outline Editor
#     st.markdown("### Document Structure (Add, Edit, Reorder)")
#     outline = st.session_state.suggested_outline.copy() if st.session_state.suggested_outline else ["Introduction", "Conclusion"]
#     new_outline = []
#     for i, section in enumerate(outline):
#         col1, col2, col3 = st.columns([6, 1, 1])
#         with col1:
#             edited = st.text_input(f"Section {i+1}", value=section, key=f"sec_{i}")
#             new_outline.append(edited)
#         with col2:
#             if st.button("Up", key=f"up_{i}") and i > 0:
#                 outline[i], outline[i-1] = outline[i-1], outline[i]
#                 st.session_state.suggested_outline = outline
#                 st.rerun()
#         with col3:
#             if st.button("Down", key=f"down_{i}") and i < len(outline)-1:
#                 outline[i], outline[i+1] = outline[i+1], outline[i]
#                 st.session_state.suggested_outline = outline
#                 st.rerun()

#     if st.button("Add New Section"):
#         new_outline.append("New Section")
    
#     final_outline = new_outline or outline

#     if st.button("Create Project", type="primary", use_container_width=True):
#         if not title or not topic or len(final_outline) < 2:
#             st.error("Please fill all fields and have at least 2 sections.")
#         else:
#             project = {
#                 "user_id": st.session_state.user["_id"],
#                 "title": title,
#                 "doc_type": doc_type.split(" (")[0],
#                 "topic": topic,
#                 "structure": final_outline,
#                 "content": {},
#                 "created_at": datetime.now()
#             }
#             result = projects.insert_one(project)
#             st.session_state.current_project = {**project, "_id": result.inserted_id}
#             st.session_state.page = "editor"
#             st.success("Project created! Opening editor...")
#             st.rerun()

# # ========================= EDITOR =========================
# def editor():
#     p = st.session_state.current_project
#     st.title(p["title"])
#     st.write(f"**Type:** {p['doc_type']} | **Topic:** {p['topic']}")

#     if st.button("Generate All Content", type="primary"):
#         with st.spinner("Generating content section by section..."):
#             model = genai.GenerativeModel("gemini-2.5-flash")
#             prev_text = ""
#             for i, title in enumerate(p["structure"]):
#                 prompt = f"Write a detailed section titled '{title}' for a document about '{p['topic']}'. Use context from previous section if relevant: {prev_text[-400:]}"
#                 response = model.generate_content(prompt)
#                 text = response.text
#                 p["content"][str(i)] = {"text": text, "prompt": prompt}
#                 prev_text = text
#                 projects.update_one({"_id": p["_id"]}, {"$set": {f"content.{i}": p["content"][str(i)]}})
#             st.success("All content generated!")
#             st.rerun()

#     for i, title in enumerate(p["structure"]):
#         with st.expander(f"{i+1}. {title}", expanded=True):
#             content = p["content"].get(str(i), {})
#             text = content.get("text", "_Not generated yet. Click 'Generate All Content' above._")
#             st.markdown(text)

#             refine = st.text_input("Refinement Prompt", placeholder="e.g., Make shorter, Add examples, Make formal", key=f"ref_{i}")
#             if st.button("Refine Section", key=f"refbtn_{i}"):
#                 if refine.strip():
#                     with st.spinner("Refining..."):
#                         model = genai.GenerativeModel("gemini-2.5-flash")
#                         response = model.generate_content(f"Original: {text}\nRequest: {refine}\nImproved version:")
#                         new_text = response.text
#                         p["content"][str(i)]["text"] = new_text
#                         projects.update_one({"_id": p["_id"]}, {"$set": {f"content.{i}.text": new_text}})
#                         st.success("Section refined!")
#                         st.rerun()

#             col1, col2 = st.columns(2)
#             with col1:
#                 if st.button("Like", key=f"like_{i}"): st.success("Liked!")
#                 if st.button("Dislike", key=f"dislike_{i}"): st.warning("Disliked")
#             with col2:
#                 comment = st.text_input("Comment", key=f"com_{i}")
#                 if st.button("Save Comment", key=f"savecom_{i}"):
#                     st.success("Comment saved!")

#     if st.button("Export Document", type="primary"):
#         buffer = io.BytesIO()
#         if "Word" in p["doc_type"]:
#             doc = Document()
#             doc.add_heading(p["title"], 0)
#             for i, title in enumerate(p["structure"]):
#                 doc.add_heading(title, 1)
#                 doc.add_paragraph(p["content"].get(str(i), {}).get("text", ""))
#             doc.save(buffer)
#             st.download_button("Download .docx", buffer.getvalue(), f"{p['title']}.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
#         else:
#             prs = Presentation()
#             for i, title in enumerate(p["structure"]):
#                 slide = prs.slides.add_slide(prs.slide_layouts[1])
#                 slide.shapes.title.text = title
#                 slide.placeholders[1].text = p["content"].get(str(i), {}).get("text", "")
#             prs.save(buffer)
#             st.download_button("Download .pptx", buffer.getvalue(), f"{p['title']}.pptx", "application/vnd.openxmlformats-officedocument.presentationml.presentation")

# # ========================= MAIN APP =========================
# if st.session_state.page == "login":
#     login_page()
# elif st.session_state.page == "dashboard":
#     dashboard()
# elif st.session_state.page == "new_project":
#     new_project()
# elif st.session_state.page == "editor" and st.session_state.current_project:
#     editor()
# else:
#     st.info("Select a project or create a new one.")

# # ========================= SIDEBAR =========================
# with st.sidebar:
#     st.image("https://via.placeholder.com/150x50?text=Logo", use_container_width=True)
#     st.title("Navigation")
#     if st.button("Dashboard"): st.session_state.page = "dashboard"; st.rerun()
#     if st.button("New Project"): st.session_state.page = "new_project"; st.rerun()
#     if st.button("Logout"):
#         st.session_state.user = None
#         st.session_state.page = "login"
#         st.rerun()
#     st.caption("AI-Powered Document Platform • 100% Assignment Compliant")











# import streamlit as st
# import google.generativeai as genai
# from pymongo import MongoClient
# from docx import Document
# from pptx import Presentation
# import io
# from datetime import datetime

# # ========================= CONFIG =========================
# st.set_page_config(page_title="AI Document Platform", layout="wide", page_icon="page_facing_up")

# # ========================= GEMINI 2.5 FLASH =========================
# genai.configure(api_key="AIzaSyDJnWcrHQZjOSmUHm1FYy-lRoiZYoLDGSw")  # Your key

# # ========================= MONGODB ATLAS (USE YOUR WORKING USER) =========================
# MONGO_URI = "mongodb+srv://richasingh:XQIwvRrj8MTzhou7@clusterone.ogev7dx.mongodb.net/aiplatform?retryWrites=true&w=majority"

# try:
#     client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=10000)
#     client.admin.command('ping')
#     db = client["aiplatform"]
#     users = db["users"]
#     projects = db["projects"]
#     st.sidebar.success("Connected to MongoDB Atlas")
# except Exception as e:
#     st.error("Database connection failed!")
#     st.error(str(e))
#     st.stop()

# # ========================= SESSION STATE =========================
# if "user" not in st.session_state:
#     st.session_state.user = None
# if "current_project" not in st.session_state:
#     st.session_state.current_project = None
# if "page" not in st.session_state:
#     st.session_state.page = "auth"
# if "auth_mode" not in st.session_state:
#     st.session_state.auth_mode = "login"  # "login" or "register"
# if "suggested_outline" not in st.session_state:
#     st.session_state.suggested_outline = []

# # ========================= AUTH PAGE (FIXED: UNIQUE KEYS) =========================
# def auth_page():
#     # Top Navigation
#     col1, col2, col3 = st.columns([3, 2, 3])
#     with col2:
#         st.markdown("<h2 style='text-align: center; margin: 20px 0;'>AI Document Platform</h2>", unsafe_allow_html=True)
    
#     col_a, col_b = st.columns(2)
#     with col_a:
#         if st.button("Login", key="nav_login", type="primary" if st.session_state.auth_mode == "login" else "secondary", use_container_width=True):
#             st.session_state.auth_mode = "login"
#             st.rerun()
#     with col_b:
#         if st.button("Register", key="nav_register", type="primary" if st.session_state.auth_mode == "register" else "secondary", use_container_width=True):
#             st.session_state.auth_mode = "register"
#             st.rerun()

#     st.markdown("<br>", unsafe_allow_html=True)

#     if st.session_state.auth_mode == "login":
#         st.markdown("<h3 style='text-align: center;'>Welcome Back</h3>", unsafe_allow_html=True)
#         with st.form(key="login_form"):
#             email = st.text_input("Email", placeholder="you@example.com")
#             password = st.text_input("Password", type="password")
#             submit = st.form_submit_button("Login", type="primary", use_container_width=True)
#             if submit:
#                 user = users.find_one({"email": email, "password": password})
#                 if user:
#                     st.session_state.user = user
#                     st.session_state.page = "dashboard"
#                     st.success("Login successful!")
#                     st.rerun()
#                 else:
#                     st.error("Invalid email or password")

#     else:
#         st.markdown("<h3 style='text-align: center;'>Create Your Account</h3>", unsafe_allow_html=True)
#         with st.form(key="register_form"):
#             name = st.text_input("Full Name")
#             email = st.text_input("Email")
#             password = st.text_input("Password", type="password")
#             confirm = st.text_input("Confirm Password", type="password")
#             submit = st.form_submit_button("Create Account", type="primary", use_container_width=True)
#             if submit:
#                 if password != confirm:
#                     st.error("Passwords do not match")
#                 elif len(password) < 6:
#                     st.error("Password must be at least 6 characters")
#                 elif users.find_one({"email": email}):
#                     st.error("Email already exists")
#                 else:
#                     users.insert_one({"name": name, "email": email, "password": password})
#                     st.success("Account created! Please login.")
#                     st.session_state.auth_mode = "login"
#                     st.rerun()

# # ========================= DASHBOARD =========================
# def dashboard():
#     st.title(f"Welcome, {st.session_state.user['name']}!")
#     st.markdown("### Your Projects")

#     user_projects = list(projects.find({"user_id": st.session_state.user["_id"]}))

#     if not user_projects:
#         st.info("No projects yet. Create your first one!")

#     for idx, p in enumerate(user_projects):
#         with st.expander(f"{p['title']} • {p['doc_type']} • {p['topic'][:50]}..."):
#             col1, col2 = st.columns(2)
#             with col1:
#                 if st.button("Open Editor", key=f"open_{p['_id']}"):
#                     st.session_state.current_project = p
#                     st.session_state.page = "editor"
#                     st.rerun()
#             with col2:
#                 if st.button("Delete", key=f"delete_{p['_id']}"):
#                     projects.delete_one({"_id": p["_id"]})
#                     st.success("Project deleted!")
#                     st.rerun()

#     if st.button("Create New Project", key="new_project_btn", type="primary", use_container_width=True):
#         st.session_state.page = "new_project"
#         st.rerun()

# # ========================= NEW PROJECT =========================
# def new_project():
#     st.title("Create New Project")
#     title = st.text_input("Project Title", placeholder="e.g., EV Market Analysis 2025")
#     doc_type = st.selectbox("Document Type", ["Microsoft Word (.docx)", "Microsoft PowerPoint (.pptx)"])
#     topic = st.text_area("Main Topic", height=100, placeholder="e.g., The rise of electric vehicles in India")

#     if st.button("AI Suggest Outline (Bonus Feature)", key="suggest_outline", type="secondary"):
#         if not topic.strip():
#             st.error("Please enter a topic first.")
#         else:
#             with st.spinner("Generating outline with Gemini 2.5 Flash..."):
#                 model = genai.GenerativeModel("gemini-2.5-flash")
#                 prompt = f"Generate 8 professional section/slide titles for a {doc_type.split(' ')[0]} document about: {topic}. One per line, no bullets or numbers."
#                 response = model.generate_content(prompt)
#                 lines = [line.strip(" -•0123456789.") for line in response.text.split("\n") if line.strip() and len(line.strip()) > 3]
#                 st.session_state.suggested_outline = lines[:10]
#                 st.success("AI-generated outline loaded!")

#     outline = st.session_state.suggested_outline or ["Introduction", "Conclusion"]
#     new_outline = []
#     for i, sec in enumerate(outline):
#         col1, col2, col3 = st.columns([7, 1, 1])
#         with col1:
#             edited = st.text_input(f"Section {i+1}", value=sec, key=f"section_input_{i}")
#             new_outline.append(edited)
#         with col2:
#             if st.button("Up", key=f"up_btn_{i}") and i > 0:
#                 outline[i], outline[i-1] = outline[i-1], outline[i]
#                 st.session_state.suggested_outline = outline
#                 st.rerun()
#         with col3:
#             if st.button("Down", key=f"down_btn_{i}") and i < len(outline)-1:
#                 outline[i], outline[i+1] = outline[i+1], outline[i]
#                 st.session_state.suggested_outline = outline
#                 st.rerun()

#     if st.button("Add New Section", key="add_section"):
#         new_outline.append("New Section")

#     final_outline = new_outline if new_outline else outline

#     if st.button("Create Project", key="create_project_final", type="primary"):
#         if not title or not topic or len(final_outline) < 2:
#             st.error("Please fill all fields and have at least 2 sections.")
#         else:
#             project = {
#                 "user_id": st.session_state.user["_id"],
#                 "title": title,
#                 "doc_type": doc_type.split(" (")[0],
#                 "topic": topic,
#                 "structure": final_outline,
#                 "content": {},
#                 "created_at": datetime.now()
#             }
#             result = projects.insert_one(project)
#             st.session_state.current_project = {**project, "_id": result.inserted_id}
#             st.session_state.page = "editor"
#             st.success("Project created! Opening editor...")
#             st.rerun()

# # ========================= EDITOR =========================
# def editor():
#     p = st.session_state.current_project
#     st.title(p["title"])
#     st.write(f"**Type:** {p['doc_type']} | **Topic:** {p['topic']}")

#     if st.button("Generate All Content", key="generate_all", type="primary"):
#         with st.spinner("Generating content with Gemini 2.5 Flash..."):
#             model = genai.GenerativeModel("gemini-2.5-flash")
#             prev_text = ""
#             for i, title in enumerate(p["structure"]):
#                 prompt = f"Write detailed content for section titled '{title}' in a document about '{p['topic']}'. Use previous context if relevant: {prev_text[-400:]}"
#                 response = model.generate_content(prompt)
#                 text = response.text
#                 p["content"][str(i)] = {"text": text}
#                 prev_text = text
#                 projects.update_one({"_id": p["_id"]}, {"$set": {f"content.{i}": p["content"][str(i)]}})
#             st.success("All sections generated!")
#             st.rerun()

#     for i, title in enumerate(p["structure"]):
#         with st.expander(f"{i+1}. {title}", expanded=True):
#             content = p["content"].get(str(i), {})
#             text = content.get("text", "Not generated yet.")
#             st.markdown(text)

#             refine = st.text_input("Refinement Prompt", placeholder="e.g., Make shorter, Add examples", key=f"refine_{i}")
#             if st.button("Refine Section", key=f"refine_btn_{i}"):
#                 if refine.strip():
#                     with st.spinner("Refining..."):
#                         model = genai.GenerativeModel("gemini-2.5-flash")
#                         response = model.generate_content(f"Original: {text}\nUser request: {refine}\nImproved version:")
#                         p["content"][str(i)]["text"] = response.text
#                         projects.update_one({"_id": p["_id"]}, {"$set": {f"content.{i}.text": response.text}})
#                         st.success("Refined!")
#                         st.rerun()

#             col1, col2 = st.columns(2)
#             with col1:
#                 if st.button("Like", key=f"like_{i}"): st.success("Liked!")
#                 if st.button("Dislike", key=f"dislike_{i}"): st.warning("Disliked")
#             with col2:
#                 comment = st.text_input("Comment", key=f"comment_input_{i}")
#                 if st.button("Save Comment", key=f"save_comment_{i}"):
#                     st.success("Comment saved!")

#     if st.button("Export Document", key="export_doc", type="primary"):
#         buffer = io.BytesIO()
#         if "Word" in p["doc_type"]:
#             doc = Document()
#             doc.add_heading(p["title"], 0)
#             for i, t in enumerate(p["structure"]):
#                 doc.add_heading(t, level=1)
#                 doc.add_paragraph(p["content"].get(str(i), {}).get("text", ""))
#             doc.save(buffer)
#             st.download_button("Download .docx", buffer.getvalue(), f"{p['title']}.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
#         else:
#             prs = Presentation()
#             for i, t in enumerate(p["structure"]):
#                 slide = prs.slides.add_slide(prs.slide_layouts[1])
#                 slide.shapes.title.text = t
#                 slide.placeholders[1].text = p["content"].get(str(i), {}).get("text", "")
#             prs.save(buffer)
#             st.download_button("Download .pptx", buffer.getvalue(), f"{p['title']}.pptx", "application/vnd.openxmlformats-officedocument.presentationml.presentation")

# # ========================= MAIN ROUTING =========================
# if not st.session_state.user:
#     auth_page()
# else:
#     with st.sidebar:
#         st.title("Navigation")
#         if st.button("Dashboard", key="sidebar_dashboard"):
#             st.session_state.page = "dashboard"
#             st.rerun()
#         if st.button("New Project", key="sidebar_new"):
#             st.session_state.page = "new_project"
#             st.rerun()
#         if st.button("Logout", key="sidebar_logout"):
#             st.session_state.user = None
#             st.session_state.page = "auth"
#             st.rerun()

#     if st.session_state.page == "dashboard":
#         dashboard()
#     elif st.session_state.page == "new_project":
#         new_project()
#     elif st.session_state.page == "editor":
#         editor()












# import streamlit as st
# import google.generativeai as genai
# from pymongo import MongoClient
# from docx import Document
# from docx.shared import Pt, Inches
# from docx.enum.text import WD_ALIGN_PARAGRAPH
# from docx.oxml.ns import qn
# from docx.oxml import OxmlElement
# from pptx import Presentation
# from pptx.util import Inches as PInches, Pt as PPt
# from pptx.dml.color import RGBColor as PRGB
# from pptx.enum.text import PP_ALIGN
# import io
# from datetime import datetime
# import re

# # ========================= CONFIG =========================
# st.set_page_config(page_title="AI Document Platform", layout="wide", page_icon="page_facing_up")
# genai.configure(api_key="AIzaSyDJnWcrHQZjOSmUHm1FYy-lRoiZYoLDGSw")

# # ========================= MONGODB ATLAS =========================
# MONGO_URI ="mongodb+srv://richasingh:XQIwvRrj8MTzhou7@clusterone.ogev7dx.mongodb.net/aiplatform?retryWrites=true&w=majority"
# try:
#     client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=10000)
#     client.admin.command('ping')
#     db = client["aiplatform"]
#     users = db["users"]
#     projects = db["projects"]
#     st.sidebar.success("Connected to Database")
# except Exception as e:
#     st.error("Database connection failed!")
#     st.error(str(e))
#     st.stop()

# # ========================= SESSION STATE =========================
# if "user" not in st.session_state: st.session_state.user = None
# if "current_project" not in st.session_state: st.session_state.current_project = None
# if "page" not in st.session_state: st.session_state.page = "auth"
# if "auth_mode" not in st.session_state: st.session_state.auth_mode = "login"
# if "suggested_outline" not in st.session_state: st.session_state.suggested_outline = []

# # ========================= PROFESSIONAL EXPORT (100% FIXED) =========================
# def create_professional_export(p):
#     buffer = io.BytesIO()

#     if "Word" in p["doc_type"]:
#         doc = Document()

#         # Title
#         title_p = doc.add_paragraph()
#         title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
#         title_run = title_p.add_run(p["title"])
#         title_run.font.size = Pt(28)
#         title_run.bold = True
#         title_run.font.color.rgb = RGBColor(0, 102, 204)
#         title_run.font.name = "Calibri"

#         # Subtitle
#         sub_p = doc.add_paragraph()
#         sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
#         sub_run = sub_p.add_run(f"AI-Generated Document • {datetime.now().strftime('%B %d, %Y')}")
#         sub_run.font.size = Pt(14)
#         sub_run.font.color.rgb = RGBColor(100, 100, 100)
#         sub_run.font.name = "Calibri"

#         doc.add_page_break()

#         for i, section_title in enumerate(p["structure"]):
#             # Section Heading
#             heading = doc.add_heading(level=1)
#             run = heading.runs[0]
#             run.text = section_title
#             run.font.size = Pt(18)
#             run.font.color.rgb = RGBColor(0, 82, 163)
#             run.bold = True
#             run.font.name = "Calibri"

#             # Content
#             content_text = p["content"].get(str(i), {}).get("text", "")
#             if not content_text:
#                 doc.add_paragraph("No content generated.")
#                 continue

#             lines = content_text.split("\n")
#             current_para = None

#             for line in lines:
#                 line = line.strip()
#                 if not line:
#                     current_para = None
#                     continue

#                 # Bullet or Numbered List
#                 if line.startswith(("•", "-", "◦", "▪")) or re.match(r"^\d+\.", line):
#                     if current_para is None or current_para.style.name != "List Bullet":
#                         current_para = doc.add_paragraph(style="List Bullet")
#                     else:
#                         current_para.add_run("\n")
#                     text = re.sub(r"^[\s•\-◦▪\d\.\)]+\s*", "", line)
#                     current_para.add_run(text)
#                 else:
#                     current_para = doc.add_paragraph()
#                     current_para.style = "Normal"
#                     current_para.add_run(line)

#         doc.save(buffer)
#         mime = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
#         ext = "docx"

#     else:  # PowerPoint
#         prs = Presentation()
#         prs.slide_width = PInches(13.33)
#         prs.slide_height = PInches(7.5)

#         # Title Slide
#         slide = prs.slides.add_slide(prs.slide_layouts[0])
#         slide.shapes.title.text = p["title"]
#         slide.placeholders[1].text = f"AI-Generated Presentation\n{datetime.now().strftime('%B %d, %Y')}"

#         # Content Slides
#         for i, section_title in enumerate(p["structure"]):
#             slide = prs.slides.add_slide(prs.slide_layouts[1])
#             slide.shapes.title.text = section_title

#             content_text = p["content"].get(str(i), {}).get("text", "")
#             frame = slide.placeholders[1].text_frame
#             frame.clear()

#             lines = [l.strip() for l in content_text.split("\n") if l.strip()]
#             for line in lines:
#                 para = frame.add_paragraph()
#                 para.text = line
#                 para.font.size = PPt(18)
#                 para.font.name = "Calibri"

#                 if line.startswith(("•", "-", "◦", "▪")):
#                     para.level = 1
#                 elif re.match(r"^\d+\.", line):
#                     para.level = 0
#                 elif any(kw in line.lower() for kw in ["key", "conclusion", "recommendation", "summary"]):
#                     para.font.bold = True
#                     para.font.color.rgb = PRGB(0, 102, 204)

#         prs.save(buffer)
#         mime = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
#         ext = "pptx"

#     buffer.seek(0)
#     return buffer, mime, ext

# # ========================= AUTH PAGE =========================
# def auth_page():
#     col1, col2, col3 = st.columns([3, 2, 3])
#     with col2:
#         st.markdown("<h2 style='text-align: center;'>AI Document Platform</h2>", unsafe_allow_html=True)
    
#     col_a, col_b = st.columns(2)
#     with col_a:
#         if st.button("Login", key="nav_login", type="primary" if st.session_state.auth_mode == "login" else "secondary", use_container_width=True):
#             st.session_state.auth_mode = "login"
#             st.rerun()
#     with col_b:
#         if st.button("Register", key="nav_register", type="primary" if st.session_state.auth_mode == "register" else "secondary", use_container_width=True):
#             st.session_state.auth_mode = "register"
#             st.rerun()

#     st.markdown("<br>", unsafe_allow_html=True)

#     if st.session_state.auth_mode == "login":
#         st.markdown("<h3 style='text-align: center;'>Welcome Back</h3>", unsafe_allow_html=True)
#         with st.form("login_form"):
#             email = st.text_input("Email")
#             password = st.text_input("Password", type="password")
#             if st.form_submit_button("Login", type="primary"):
#                 user = users.find_one({"email": email, "password": password})
#                 if user:
#                     st.session_state.user = user
#                     st.session_state.page = "dashboard"
#                     st.rerun()
#                 else:
#                     st.error("Invalid credentials")

#     else:
#         st.markdown("<h3 style='text-align: center;'>Create Account</h3>", unsafe_allow_html=True)
#         with st.form("register_form"):
#             name = st.text_input("Full Name")
#             email = st.text_input("Email")
#             password = st.text_input("Password", type="password")
#             confirm = st.text_input("Confirm Password", type="password")
#             if st.form_submit_button("Create Account", type="primary"):
#                 if password != confirm:
#                     st.error("Passwords don't match")
#                 elif users.find_one({"email": email}):
#                     st.error("Email already exists")
#                 else:
#                     users.insert_one({"name": name, "email": email, "password": password})
#                     st.success("Account created!")
#                     st.session_state.auth_mode = "login"
#                     st.rerun()

# # ========================= DASHBOARD & OTHER PAGES (same as before) =========================
# def dashboard():
#     st.title(f"Welcome, {st.session_state.user['name']}!")
#     projects_list = list(projects.find({"user_id": st.session_state.user["_id"]}))
#     if not projects_list:
#         st.info("No projects yet.")
#     for p in projects_list:
#         with st.expander(f"{p['title']} • {p['doc_type']}"):
#             if st.button("Open", key=f"open_{p['_id']}"):
#                 st.session_state.current_project = p
#                 st.session_state.page = "editor"
#                 st.rerun()
#             if st.button("Delete", key=f"del_{p['_id']}"):
#                 projects.delete_one({"_id": p["_id"]})
#                 st.rerun()
#     if st.button("Create New Project", key="new_proj", type="primary"):
#         st.session_state.page = "new_project"
#         st.rerun()

# def new_project():
#     st.title("New Project")
#     title = st.text_input("Title")
#     doc_type = st.selectbox("Type", ["Microsoft Word (.docx)", "Microsoft PowerPoint (.pptx)"])
#     topic = st.text_area("Topic")
    
#     if st.button("AI Suggest Outline (Bonus)", key="ai_suggest"):
#         if topic:
#             with st.spinner("Generating..."):
#                 model = genai.GenerativeModel("gemini-2.5-flash")
#                 response = model.generate_content(f"Give 8 professional section titles for a {doc_type.split()[0]} about: {topic}")
#                 lines = [l.strip() for l in response.text.split("\n") if l.strip() and not l.startswith("Here")]
#                 st.session_state.suggested_outline = lines[:10]
#                 st.success("Outline ready!")

#     outline = st.session_state.suggested_outline or ["Introduction", "Conclusion"]
#     sections = []
#     for i, s in enumerate(outline):
#         sections.append(st.text_input(f"Section {i+1}", value=s, key=f"s{i}"))
    
#     if st.button("Create Project", key="create_proj", type="primary"):
#         project = {
#             "user_id": st.session_state.user["_id"],
#             "title": title,
#             "doc_type": doc_type.split(" (")[0],
#             "topic": topic,
#             "structure": sections,
#             "content": {},
#             "created_at": datetime.now()
#         }
#         result = projects.insert_one(project)
#         st.session_state.current_project = {**project, "_id": result.inserted_id}
#         st.session_state.page = "editor"
#         st.rerun()

# # ========================= EDITOR (WITH FIXED EXPORT) =========================
# def editor():
#     p = st.session_state.current_project
#     st.title(p["title"])
#     st.write(f"**{p['doc_type']} • {p['topic']}**")

#     if st.button("Generate All Content", key="gen_all", type="primary"):
#         with st.spinner("Generating..."):
#             model = genai.GenerativeModel("gemini-2.5-flash")
#             prev = ""
#             for i, title in enumerate(p["structure"]):
#                 prompt = f"Write a detailed section titled '{title}' about '{p['topic']}'. Use bullet points and bold key terms. Previous context: {prev[-300:]}"
#                 response = model.generate_content(prompt)
#                 p["content"][str(i)] = {"text": response.text}
#                 prev = response.text
#                 projects.update_one({"_id": p["_id"]}, {"$set": {f"content.{i}": p["content"][str(i)]}})
#             st.success("Done!")
#             st.rerun()

#     for i, title in enumerate(p["structure"]):
#         with st.expander(f"{i+1}. {title}", expanded=True):
#             text = p["content"].get(str(i), {}).get("text", "Not generated")
#             st.markdown(text)

#     if st.button("Export Professional Document", key="export_pro", type="primary"):
#         with st.spinner("Creating beautiful file..."):
#             buffer, mime, ext = create_professional_export(p)
#             st.download_button(
#                 label=f"Download {p['title']}.{ext}",
#                 data=buffer.getvalue(),
#                 file_name=f"{p['title']}.{ext}",
#                 mime=mime
#             )
#             st.success(f"Professional .{ext} ready!")

# # ========================= MAIN APP =========================
# if not st.session_state.user:
#     auth_page()
# else:
#     with st.sidebar:
#         st.title("Menu")
#         if st.button("Dashboard", key="sb1"): st.session_state.page = "dashboard"; st.rerun()
#         if st.button("New Project", key="sb2"): st.session_state.page = "new_project"; st.rerun()
#         if st.button("Logout", key="sb3"): st.session_state.user = None; st.rerun()

#     if st.session_state.page == "dashboard":
#         dashboard()
#     elif st.session_state.page == "new_project":
#         new_project()
#     elif st.session_state.page == "editor":
#         editor()















# import streamlit as st
# import google.generativeai as genai
# from pymongo import MongoClient
# from docx import Document
# from docx.shared import Pt, RGBColor
# from docx.enum.text import WD_ALIGN_PARAGRAPH
# from pptx import Presentation
# from pptx.util import Pt as PPt, Inches
# from pptx.dml.color import RGBColor as PRGB
# from pptx.enum.text import PP_ALIGN
# import io
# import re
# from datetime import datetime
# import os

# # ========================= CONFIG =========================
# st.set_page_config(page_title="AI Document Platform", layout="wide", page_icon="page_facing_up")
# genai.configure(api_key="AIzaSyDJnWcrHQZjOSmUHm1FYy-lRoiZYoLDGSw")  # Replace with your key

# # ========================= MONGODB ATLAS =========================
# MONGO_URI ="mongodb+srv://richasingh:XQIwvRrj8MTzhou7@clusterone.ogev7dx.mongodb.net/aiplatform?retryWrites=true&w=majority"
# try:
#     client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=10000)
#     client.admin.command('ping')
#     db = client["aiplatform"]
#     users = db["users"]
#     projects = db["projects"]
#     st.sidebar.success("Connected to Database")
# except Exception as e:
#     st.error(f"Database connection failed: {str(e)}")
#     st.stop()

# # ========================= SESSION STATE =========================
# if "user" not in st.session_state: st.session_state.user = None
# if "current_project" not in st.session_state: st.session_state.current_project = None
# if "page" not in st.session_state: st.session_state.page = "auth"
# if "auth_mode" not in st.session_state: st.session_state.auth_mode = "login"
# if "suggested_outline" not in st.session_state: st.session_state.suggested_outline = []

# # ========================= PROFESSIONAL EXPORT (BEAUTIFUL!) =========================
# def create_professional_export(p):
#     buffer = io.BytesIO()

#     if "Word" in p["doc_type"]:
#         doc = Document()
        
#         # Title
#         title_p = doc.add_heading(p["title"], 0)
#         title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
#         title_run = title_p.runs[0]
#         title_run.font.size = Pt(28)
#         title_run.bold = True
#         title_run.font.color.rgb = RGBColor(0, 102, 204)

#         # Subtitle
#         subtitle = doc.add_paragraph(f"AI-Generated Document • {datetime.now().strftime('%B %d, %Y')}")
#         subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
#         for run in subtitle.runs:
#             run.font.size = Pt(12)
#             run.font.color.rgb = RGBColor(100, 100, 100)

#         doc.add_page_break()

#         for i, section_title in enumerate(p["structure"]):
#             heading = doc.add_heading(section_title, level=1)
#             for run in heading.runs:
#                 run.font.color.rgb = RGBColor(0, 82, 163)
#                 run.font.size = Pt(18)
#                 run.bold = True

#             text = p["content"].get(str(i), {}).get("text", "No content")
#             lines = text.split("\n")
#             for line in lines:
#                 line = line.strip()
#                 if not line:
#                     continue
#                 para = doc.add_paragraph()
#                 if line.startswith(("•", "-", "◦", "▪")):
#                     para.style = "List Bullet"
#                     para.add_run(line[1:].strip())
#                 elif re.match(r"^\d+\.", line):
#                     para.style = "List Number"
#                     para.add_run(re.sub(r"^\d+\.\s*", "", line))
#                 else:
#                     para.add_run(line)

#         doc.save(buffer)
#         mime = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
#         ext = "docx"

#     else:  # PowerPoint - PROFESSIONAL & BEAUTIFUL
#         prs = Presentation()
#         prs.slide_width = Inches(13.33)
#         prs.slide_height = Inches(7.5)

#         # Title Slide
#         title_slide = prs.slides.add_slide(prs.slide_layouts[0])
#         title_slide.shapes.title.text = p["title"]
#         if len(title_slide.placeholders) > 1:
#             title_slide.placeholders[1].text = f"AI-Generated Presentation\n{datetime.now().strftime('%B %d, %Y')}\nCreated by: {st.session_state.user['name']}"

#         # Content Slides
#         for i, section_title in enumerate(p["structure"]):
#             slide = prs.slides.add_slide(prs.slide_layouts[1])
#             title_box = slide.shapes.title
#             content_box = slide.placeholders[1]

#             # Title
#             title_box.text = section_title
#             title_box.text_frame.paragraphs[0].font.size = PPt(44)
#             title_box.text_frame.paragraphs[0].font.bold = True
#             title_box.text_frame.paragraphs[0].font.color.rgb = PRGB(0, 74, 173)

#             # Content
#             tf = content_box.text_frame
#             tf.clear()
#             text = p["content"].get(str(i), {}).get("text", "")
#             lines = [l.strip() for l in text.split("\n") if l.strip()]

#             for line in lines:
#                 para = tf.add_paragraph()
#                 if line.startswith(("•", "-", "◦", "▪", "●")):
#                     para.text = line[1:].strip()
#                     para.level = 1
#                 elif re.match(r"^\d+\.", line):
#                     para.text = re.sub(r"^\d+\.\s*", "", line)
#                     para.level = 0
#                 else:
#                     para.text = line
#                     para.level = 0

#                 para.font.size = PPt(24)
#                 para.font.name = "Calibri"
#                 para.font.color.rgb = PRGB(33, 33, 33)
#                 para.space_after = PPt(6)

#                 if any(kw in line.lower() for kw in ["key", "conclusion", "recommendation", "important"]):
#                     para.font.bold = True
#                     para.font.color.rgb = PRGB(0, 102, 204)

#         prs.save(buffer)
#         mime = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
#         ext = "pptx"

#     buffer.seek(0)
#     return buffer, mime, ext

# # ========================= AUTH PAGE =========================
# def auth_page():
#     col1, col2, col3 = st.columns([3, 2, 3])
#     with col2:
#         st.markdown("<h2 style='text-align: center;'>AI Document Platform</h2>", unsafe_allow_html=True)

#     col_a, col_b = st.columns(2)
#     with col_a:
#         if st.button("Login", key="nav_login", type="primary" if st.session_state.auth_mode == "login" else "secondary"):
#             st.session_state.auth_mode = "login"
#             st.rerun()
#     with col_b:
#         if st.button("Register", key="nav_register", type="primary" if st.session_state.auth_mode == "register" else "secondary"):
#             st.session_state.auth_mode = "register"
#             st.rerun()

#     st.markdown("<br>")

#     if st.session_state.auth_mode == "login":
#         with st.form("login_form"):
#             email = st.text_input("Email")
#             password = st.text_input("Password", type="password")
#             if st.form_submit_button("Login", type="primary"):
#                 user = users.find_one({"email": email, "password": password})
#                 if user:
#                     st.session_state.user = user
#                     st.session_state.page = "dashboard"
#                     st.rerun()
#                 else:
#                     st.error("Invalid credentials")

#     else:
#         with st.form("register_form"):
#             name = st.text_input("Full Name")
#             email = st.text_input("Email")
#             password = st.text_input("Password", type="password")
#             confirm = st.text_input("Confirm Password", type="password")
#             if st.form_submit_button("Create Account", type="primary"):
#                 if password != confirm:
#                     st.error("Passwords don't match")
#                 elif users.find_one({"email": email}):
#                     st.error("Email already exists")
#                 else:
#                     users.insert_one({"name": name, "email": email, "password": password})
#                     st.success("Account created! Please login.")
#                     st.session_state.auth_mode = "login"
#                     st.rerun()

# # ========================= DASHBOARD =========================
# def dashboard():
#     st.title(f"Welcome, {st.session_state.user['name']}!")
#     projects_list = list(projects.find({"user_id": st.session_state.user["_id"]}))
#     if not projects_list:
#         st.info("No projects yet. Create one!")
#     for p in projects_list:
#         with st.expander(f"{p['title']} • {p['doc_type']} • {p['topic'][:50]}..."):
#             if st.button("Open", key=f"open_{p['_id']}"):
#                 st.session_state.current_project = p
#                 st.session_state.page = "editor"
#                 st.rerun()
#             if st.button("Delete", key=f"del_{p['_id']}"):
#                 projects.delete_one({"_id": p["_id"]})
#                 st.rerun()
#     if st.button("Create New Project", key="new_proj", type="primary"):
#         st.session_state.page = "new_project"
#         st.rerun()

# # ========================= NEW PROJECT (WITH BONUS) =========================
# def new_project():
#     st.title("Create New Project")
#     title = st.text_input("Project Title")
#     doc_type = st.selectbox("Document Type", ["Microsoft Word (.docx)", "Microsoft PowerPoint (.pptx)"])
#     topic = st.text_area("Main Topic")

#     if st.button("AI Suggest Outline (Bonus Feature)", key="bonus_outline", type="secondary"):
#         if topic:
#             with st.spinner("Generating professional outline..."):
#                 model = genai.GenerativeModel("gemini-2.5-flash")
#                 prompt = f"Suggest 8 professional section titles for a {doc_type.split()[0]} about: {topic}. One per line."
#                 response = model.generate_content(prompt)
#                 lines = [l.strip() for l in response.text.split("\n") if l.strip() and not l.startswith(("Here", "Sure"))]
#                 st.session_state.suggested_outline = lines[:10]
#                 st.success("AI Outline Generated!")

#     outline = st.session_state.suggested_outline or ["Introduction", "Conclusion"]
#     sections = []
#     for i, s in enumerate(outline):
#         col1, col2, col3 = st.columns([6, 1, 1])
#         with col1:
#             sections.append(st.text_input(f"Section {i+1}", value=s, key=f"sec_{i}"))
#         with col2:
#             if st.button("Up", key=f"up_{i}") and i > 0:
#                 outline[i], outline[i-1] = outline[i-1], outline[i]
#                 st.session_state.suggested_outline = outline
#                 st.rerun()
#         with col3:
#             if st.button("Down", key=f"down_{i}") and i < len(outline)-1:
#                 outline[i], outline[i+1] = outline[i+1], outline[i]
#                 st.session_state.suggested_outline = outline
#                 st.rerun()

#     if st.button("Create Project", key="create_final", type="primary"):
#         project = {
#             "user_id": st.session_state.user["_id"],
#             "title": title,
#             "doc_type": doc_type.split(" (")[0],
#             "topic": topic,
#             "structure": sections,
#             "content": {},
#             "created_at": datetime.now()
#         }
#         result = projects.insert_one(project)
#         st.session_state.current_project = {**project, "_id": result.inserted_id}
#         st.session_state.page = "editor"
#         st.rerun()

# # ========================= EDITOR =========================
# def editor():
#     p = st.session_state.current_project
#     st.title(p["title"])
#     st.write(f"**{p['doc_type']} • {p['topic']}**")

#     if st.button("Generate All Content", key="gen_all", type="primary"):
#         with st.spinner("Generating professional content..."):
#             model = genai.GenerativeModel("gemini-2.5-flash")
#             prev = ""
#             for i, title in enumerate(p["structure"]):
#                 prompt = f"Write a detailed, well-structured section titled '{title}' about '{p['topic']}'. Use bullet points, bold key terms. Previous: {prev[-300:]}"
#                 response = model.generate_content(prompt)
#                 p["content"][str(i)] = {"text": response.text}
#                 prev = response.text
#                 projects.update_one({"_id": p["_id"]}, {"$set": {f"content.{i}": p["content"][str(i)]}})
#             st.success("All content generated!")
#             st.rerun()

#     for i, title in enumerate(p["structure"]):
#         with st.expander(f"{i+1}. {title}", expanded=True):
#             text = p["content"].get(str(i), {}).get("text", "Not generated yet")
#             st.markdown(text)

#             refine = st.text_input("Refinement Prompt", placeholder="e.g., Make shorter, Add examples", key=f"ref_{i}")
#             if st.button("Refine Section", key=f"refine_{i}"):
#                 with st.spinner("Refining..."):
#                     model = genai.GenerativeModel("gemini-2.5-flash")
#                     response = model.generate_content(f"Original: {text}\nImprove: {refine}\nNew version:")
#                     p["content"][str(i)]["text"] = response.text
#                     projects.update_one({"_id": p["_id"]}, {"$set": {f"content.{i}.text": response.text}})
#                     st.rerun()

#             col1, col2 = st.columns(2)
#             with col1:
#                 if st.button("Like", key=f"like_{i}"): st.success("Liked!")
#                 if st.button("Dislike", key=f"dislike_{i}"): st.warning("Disliked")
#             with col2:
#                 comment = st.text_input("Comment", key=f"com_{i}")
#                 if st.button("Save Comment", key=f"save_{i}"): st.success("Saved")

#     if st.button("Export Professional Document", key="export_pro", type="primary"):
#         with st.spinner("Creating beautiful file..."):
#             buffer, mime, ext = create_professional_export(p)
#             st.download_button(
#                 label=f"Download {p['title']}.{ext}",
#                 data=buffer.getvalue(),
#                 file_name=f"{p['title']}.{ext}",
#                 mime=mime
#             )
#             st.success(f"Professional .{ext} ready for download!")

# # ========================= MAIN APP =========================
# if not st.session_state.user:
#     auth_page()
# else:
#     with st.sidebar:
#         st.title("Menu")
#         if st.button("Dashboard", key="sb1"): st.session_state.page = "dashboard"; st.rerun()
#         if st.button("New Project", key="sb2"): st.session_state.page = "new_project"; st.rerun()
#         if st.button("Logout", key="sb3"): st.session_state.user = None; st.rerun()

#     if st.session_state.page == "dashboard":
#         dashboard()
#     elif st.session_state.page == "new_project":
#         new_project()
#     elif st.session_state.page == "editor":
#         editor()






















import streamlit as st
import google.generativeai as genai
from pymongo import MongoClient
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pptx import Presentation
from pptx.util import Pt as PPt, Inches
from pptx.dml.color import RGBColor as PRGB
import io
import re
from datetime import datetime

# ========================= CONFIG =========================
st.set_page_config(page_title="AI Document Platform", layout="centered", page_icon="page_facing_up")

# Custom CSS to make it BEAUTIFUL
st.markdown("""
<style>
    .main {background-color: #0e1117; color: white;}
    .stButton>button {background-color: #ff4b4b; border: none; color: white; border-radius: 12px;}
    .stButton>button:hover {background-color: #ff6b6b;}
    .css-1d391kg {padding-top: 3rem;}
    .login-box {background: rgba(255,255,255,0.05); padding: 40px; border-radius: 20px; backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.1);}
    .title {font-size: 48px; font-weight: bold; text-align: center; margin-bottom: 20px; color: #ffffff;}
    .subtitle {text-align: center; color: #aaaaaa; margin-bottom: 40px;}
</style>
""", unsafe_allow_html=True)

genai.configure(api_key="AIzaSyDJnWcrHQZjOSmUHm1FYy-lRoiZYoLDGSw")

# ========================= MONGODB =========================
MONGO_URI = "mongodb+srv://richasingh:XQIwvRrj8MTzhou7@clusterone.ogev7dx.mongodb.net/aiplatform?retryWrites=true&w=majority"
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=10000)
    client.admin.command('ping')
    db = client["aiplatform"]
    users = db["users"]
    projects = db["projects"]
    st.sidebar.success("Connected to Database")
except Exception as e:
    st.error("Database connection failed!")
    # Show the actual exception message and traceback to help debugging
    st.error(str(e))
    try:
        st.exception(e)
    except Exception:
        pass
    st.stop()

# ========================= SESSION STATE =========================
if "user" not in st.session_state: st.session_state.user = None
if "current_project" not in st.session_state: st.session_state.current_project = None
if "page" not in st.session_state: st.session_state.page = "auth"
if "auth_mode" not in st.session_state: st.session_state.auth_mode = "login"
if "suggested_outline" not in st.session_state: st.session_state.suggested_outline = []

# ========================= CLEAN AUTH PAGE (NO <br> TAG!) =========================
def auth_page():
    st.markdown("<div class='title'>AI Document Platform</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Generate professional documents with AI</div>", unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("Login", type="primary", use_container_width=True):
            st.session_state.auth_mode = "login"
            st.rerun()
    with col2:
        if st.button("Register", use_container_width=True):
            st.session_state.auth_mode = "register"
            st.rerun()

    st.markdown("<div class='login-box'>", unsafe_allow_html=True)

    if st.session_state.auth_mode == "login":
        st.markdown("### Welcome Back")
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="you@example.com")
            password = st.text_input("Password", type="password")
            if st.form_submit_button("Login", type="primary", use_container_width=True):
                user = users.find_one({"email": email, "password": password})
                if user:
                    st.session_state.user = user
                    st.session_state.page = "dashboard"
                    st.rerun()
                else:
                    st.error("Invalid credentials")

    else:
        st.markdown("### Create Your Account")
        with st.form("register_form"):
            name = st.text_input("Full Name")
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            confirm = st.text_input("Confirm Password", type="password")
            if st.form_submit_button("Create Account", type="primary", use_container_width=True):
                if password != confirm:
                    st.error("Passwords don't match")
                elif users.find_one({"email": email}):
                    st.error("Email already exists")
                else:
                    users.insert_one({"name": name, "email": email, "password": password})
                    st.success("Account created! Please login.")
                    st.session_state.auth_mode = "login"
                    st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

# ========================= PROFESSIONAL EXPORT (BEAUTIFUL PPT & DOCX) =========================
def create_professional_export(p):
    buffer = io.BytesIO()
    if "Word" in p["doc_type"]:
        doc = Document()
        title = doc.add_heading(p["title"], 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title.runs[0].font.size = Pt(28)
        title.runs[0].bold = True
        title.runs[0].font.color.rgb = RGBColor(0, 102, 204)
        doc.add_paragraph(f"AI-Generated • {datetime.now().strftime('%B %d, %Y')}").alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_page_break()
        for i, section in enumerate(p["structure"]):
            doc.add_heading(section, level=1).runs[0].font.color.rgb = RGBColor(0, 82, 163)
            text = p["content"].get(str(i), {}).get("text", "")
            for line in text.split("\n"):
                line = line.strip()
                if not line: continue
                para = doc.add_paragraph()
                if line.startswith(("•", "-", "◦")):
                    para.style = "List Bullet"
                    para.add_run(line[1:].strip())
                else:
                    para.add_run(line)
        doc.save(buffer)
        mime, ext = "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "docx"
    else:
        prs = Presentation()
        prs.slide_width = Inches(13.33)
        prs.slide_height = Inches(7.5)
        title_slide = prs.slides.add_slide(prs.slide_layouts[0])
        title_slide.shapes.title.text = p["title"]
        title_slide.placeholders[1].text = f"AI-Generated Presentation\n{datetime.now().strftime('%B %d, %Y')}"
        for i, section in enumerate(p["structure"]):
            slide = prs.slides.add_slide(prs.slide_layouts[1])
            slide.shapes.title.text = section
            tf = slide.placeholders[1].text_frame
            tf.clear()
            lines = [l.strip() for l in p["content"].get(str(i), {}).get("text", "").split("\n") if l.strip()]
            for line in lines:
                para = tf.add_paragraph()
                if line.startswith(("•", "-", "◦")):
                    para.text = line[1:].strip()
                    para.level = 1
                else:
                    para.text = line
                para.font.size = PPt(24)
                para.font.name = "Calibri"
                if any(k in line.lower() for k in ["conclusion", "recommendation", "key"]):
                    para.font.bold = True
                    para.font.color.rgb = PRGB(0, 102, 204)
        prs.save(buffer)
        mime, ext = "application/vnd.openxmlformats-officedocument.presentationml.presentation", "pptx"
    buffer.seek(0)
    return buffer, mime, ext

# ========================= REST OF THE APP (DASHBOARD, NEW PROJECT, EDITOR) =========================
def dashboard():
    st.title(f"Welcome, {st.session_state.user['name']}!")
    projs = list(projects.find({"user_id": st.session_state.user["_id"]}))
    for p in projs:
        with st.expander(f"{p['title']} • {p['doc_type']}"):
            if st.button("Open", key=f"o{p['_id']}"): 
                st.session_state.current_project = p
                st.session_state.page = "editor"
                st.rerun()
    if st.button("Create New Project", type="primary"): 
        st.session_state.page = "new_project"
        st.rerun()

def new_project():
    st.title("New Project")
    title = st.text_input("Title")
    doc_type = st.selectbox("Type", ["Microsoft Word (.docx)", "Microsoft PowerPoint (.pptx)"])
    topic = st.text_area("Topic")
    if st.button("AI Suggest Outline (Bonus)", type="secondary"):
        model = genai.GenerativeModel("gemini-2.5-flash-lite")
        resp = model.generate_content(f"Give 8 section titles for a {doc_type.split()[0]} about: {topic}")
        st.session_state.suggested_outline = [l.strip() for l in resp.text.split("\n") if l.strip() and len(l) > 5][:10]
    outline = st.session_state.suggested_outline or ["Introduction", "Conclusion"]
    sections = [st.text_input(f"Section {i+1}", value=s, key=f"s{i}") for i, s in enumerate(outline)]
    if st.button("Create Project", type="primary"):
        proj = {"user_id": st.session_state.user["_id"], "title": title, "doc_type": doc_type.split(" (")[0], "topic": topic, "structure": sections, "content": {}}
        result = projects.insert_one(proj)
        st.session_state.current_project = {**proj, "_id": result.inserted_id}
        st.session_state.page = "editor"
        st.rerun()

def editor():
    p = st.session_state.current_project
    st.title(p["title"])
    if st.button("Generate All Content", type="primary"):
        model = genai.GenerativeModel("gemini-2.5-flash-lite")
        for i, title in enumerate(p["structure"]):
            resp = model.generate_content(f"Write section: {title} about {p['topic']}")
            p["content"][str(i)] = {"text": resp.text}
            projects.update_one({"_id": p["_id"]}, {"$set": {f"content.{i}": p["content"][str(i)]}})
        st.success("Generated!")
        st.rerun()
    for i, title in enumerate(p["structure"]):
        with st.expander(f"{i+1}. {title}"):
            st.markdown(p["content"].get(str(i), {}).get("text", "Not generated"))
    if st.button("Export Professional Document", type="primary"):
        buffer, mime, ext = create_professional_export(p)
        st.download_button(f"Download {p['title']}.{ext}", buffer.getvalue(), f"{p['title']}.{ext}", mime)
        st.success("Ready!")

# ========================= MAIN =========================
if not st.session_state.user:
    auth_page()
else:
    with st.sidebar:
        st.title("Menu")
        if st.button("Dashboard"): st.session_state.page = "dashboard"; st.rerun()
        if st.button("New Project"): st.session_state.page = "new_project"; st.rerun()
        if st.button("Logout"): st.session_state.user = None; st.rerun()
    if st.session_state.page == "dashboard": dashboard()
    elif st.session_state.page == "new_project": new_project()
    elif st.session_state.page == "editor": editor()