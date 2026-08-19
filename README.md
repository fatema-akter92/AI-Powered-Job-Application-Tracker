# 💼 AI-Powered Job Application Tracker

---

## Key Features

### 1. 🔒 User Authentication & Account Management
- User Registration (`/register/`), Login (`/login/`), and Logout (`/logout/`).
- Strict user-level data isolation: each user securely manages their own job applications and interview schedules.

### 2. 📝 Job Application Management (Full CRUD)
- **Create, Read, Update, Delete** job applications.
- Key fields: Job Title, Company Name, Job Description, Location, Salary Range, Job URL, Application Date, Pipeline Status, Personal Notes, Category, and Tags.
- Visual Status Pipeline: `Wishlist` ➔ `Applied` ➔ `Screening` ➔ `Interview` ➔ `Selected` / `Rejected`.

### 3. 🔍 Search & Multi-Filter Engine
- Instant search across job titles, company names, and descriptions.
- Filter by pipeline status, job categories, and locations.
- Support for custom tags (e.g. `Remote`, `Referral`, `High Priority`).

### 4. 📅 Interview Management
- Schedule upcoming interviews (Behavioral, Technical, HR Screening, System Design, Final Round).
- Track interview date & time, video meeting links (Zoom/Google Meet), and preparation notes.
- Automatic integration with the main dashboard.

### 5. 🤖 AI Job Description Analyzer & Insights
- **Automatic NLP & LLM Analysis**: Generates structured insights from job descriptions.
  - **Executive Job Summary**
  - **Key Required Skills & Competencies**
  - **Required Experience Level**
  - **Extracted Tech Stack & Important Technologies**
  - **Customized Interview Preparation Suggestions**
  - **AI Match Score (0–100%)**
  - **AI-Generated Practice Interview Questions**
- Seamless integration with **Google Gemini API** / **OpenAI API** via `.env`, featuring an intelligent fallback NLP analyzer out-of-the-box!

### 6. 📊 Interactive Dashboard
- Metric cards showing total application metrics.
- Status percentage breakdown widgets.
- Quick-access table for recent job applications.
- Upcoming interview alert calendar cards.

---


     
   *This creates a default demo account (`username: demo`, `password: demo1234`) with sample job applications, interviews, and AI analysis.*

6. **Run the development server**:
   ```bash
   python manage.py runserver
   ```

7. **Access the Web App**:
   Open your browser and navigate to: `http://127.0.0.1:8000/`

---



# Optional: Add Google Gemini or OpenAI API Key for external AI models
GEMINI_API_KEY=your_gemini_api_key
OPENAI_API_KEY=your_openai_api_key
```



