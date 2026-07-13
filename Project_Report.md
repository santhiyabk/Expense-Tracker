# EXPENSE TRACKER: A PERSONAL FINANCE MANAGEMENT SYSTEM
## Academic Project Report & Documentation
### Submitted in partial fulfillment of the requirements for the degree of Bachelor of Technology in Computer Science & Engineering

---

## 📄 TITLE PAGE
* **Project Title:** Expense Tracker: A Personal Finance Management System
* **Academic Session:** 2025 - 2026
* **Department:** Department of Computer Science & Engineering
* **Author/Student:** Project Team (Final Year B.Tech)
* **Supervised By:** Department Project Guide & Coordinator

---

## 📜 CERTIFICATE OF APPROVAL
This is to certify that the project report entitled **"Expense Tracker: A Personal Finance Management System"** submitted by the final year project team in partial fulfillment of the requirements for the award of the degree of Bachelor of Technology in Computer Science & Engineering is a record of bonafide work carried out under our supervision and guidance.

*Date:* July 13, 2026  
*Place:* Engineering Campus  

____________________  
**Project Guide / Supervisor**  
Department of Computer Science & Engineering  

____________________  
**Head of Department (CSE)**  
Department of Computer Science & Engineering  

---

## 🤝 ACKNOWLEDGEMENT
We express our deepest gratitude to our project guide and supervisor for their valuable guidance, constant encouragement, and constructive feedback throughout the course of this project. Their inputs have been instrumental in refining our development workflow and software architecture.

We also thank the Head of the Department and all faculty members of the Computer Science & Engineering Department for providing us with the necessary computing resources, support, and facilities that enabled us to complete this project successfully.

Lastly, we thank our families and peers for their continuous moral support and help during the design, coding, testing, and debugging phases.

---

## 📝 ABSTRACT
With the rapid shift towards cashless transactions and digital commerce, managing personal finances has become increasingly complex. Individuals struggle to monitor their daily expenses, budget their monthly income, and identify unnecessary spending patterns. This project, **"Expense Tracker: A Personal Finance Management System"**, aims to solve these problems by providing an intuitive, web-based platform for personal wealth tracking.

Built on a robust technology stack of **Python Flask (Backend)**, **MySQL (Database)**, and **Bootstrap 5 (Frontend)**, the application provides a suite of modules including: Secure User Authentication, Income and Expense Logging, Custom Category Configuration, Monthly Budget Allocation with Warning Indicators, and Visual Analytics using **Chart.js**. The system features clean responsive views (with dark-mode compatibility), file uploading for transaction receipts, and dynamic document exporting (PDF and Excel). 

This report covers the entire software development lifecycle (SDLC) of the application, detailing requirement gathering, system architecture design, database schema, UML modeling, modular implementation, testing logs, and analytical results.

---

## 📑 TABLE OF CONTENTS
1. **Chapter 1: Introduction**
   - 1.1 Overview & Problem Statement
   - 1.2 Project Objectives
   - 1.3 Scope of the System
2. **Chapter 2: Literature Survey**
   - 2.1 Existing Personal Finance Tools
   - 2.2 Critical Evaluation of Current Solutions
   - 2.3 Proposed Solution Advantages
3. **Chapter 3: Requirement Analysis**
   - 3.1 Software Requirements Specification (SRS)
   - 3.2 Hardware Requirements
   - 3.3 Functional Requirements
   - 3.4 Non-Functional Requirements
4. **Chapter 4: System Design**
   - 4.1 System Architecture
   - 4.2 Modular Decomposition
   - 4.3 DFD Level 0 & Level 1
   - 4.4 UML Diagrams (Use Case, Activity, Sequence, Class, Deployment)
5. **Chapter 5: Database Design**
   - 5.1 ER Diagram
   - 5.2 Schema Specification & Table Definitions
   - 5.3 Normalization (1NF, 2NF, 3NF)
6. **Chapter 6: Implementation**
   - 6.1 Backend Logic Structure
   - 6.2 Frontend Designing & Styling
   - 6.3 Database Integration
7. **Chapter 7: Testing**
   - 7.1 Unit Testing
   - 7.2 Functional & Route Testing
   - 7.3 Integration Testing
   - 7.4 Test Cases & Execution Results
8. **Chapter 8: Results & Discussion**
   - 8.1 Module Screenshots Analysis
   - 8.2 Performance and Usability Review
9. **Chapter 9: Conclusion & Future Scope**
   - 9.1 Summary of Outcomes
   - 9.2 Limitations of the App
   - 9.3 Future Enhancements
10. **References**

---

## 🚪 CHAPTER 1: INTRODUCTION

### 1.1 Overview & Problem Statement
In today's fast-paced digital economy, individuals transact across multiple mediums (debit cards, credit cards, bank transfers, mobile UPI, cash, etc.). This fragmentation makes it difficult to answer a simple question: *"Where did my money go this month?"* Without a central registry, personal budgets fail, savings rates drop, and financial stress increases. 

Traditional bookkeeping on paper is cumbersome and lacks automatic data calculation, while manual Excel sheets are tedious to maintain on mobile devices. There is a clear need for a web-based, mobile-responsive, simple, and secure system that allows individuals to categorize transactions, establish budget limits, and check visual statistics of their net savings in real time.

### 1.2 Project Objectives
The main objectives of developing the Expense Tracker System are:
* **Centralization:** Provide a single dashboard to register all cash inflows (salaries, freelance income, investments) and outflows (food, transport, bills).
* **Budget Discipline:** Enable users to set strict monthly budgets per category and visualize progress with colored warning levels.
* **Security & Privacy:** Ensure all financial data is stored securely using password hashing (bcrypt) and session-based authentication.
* **Visual Insights:** Generate easy-to-understand charts showing spending distribution and monthly income vs expense trends.
* **Portability:** Allow users to download financial logs as formatted PDF reports or Excel sheets for external accounting.

### 1.3 Scope of the System
The system is built as a single-user-focused multi-user application. Each user registers a personal account, which isolates their financial logs from others. It is designed to run efficiently on standard servers and render perfectly on desktop monitors, tablets, and smartphone screens.

---

## 📚 CHAPTER 2: LITERATURE SURVEY

### 2.1 Existing Personal Finance Tools
We evaluated several existing options in the market:
1. **Commercial SaaS Apps (e.g., Mint, YNAB):** Highly automated but expensive, requiring monthly subscription fees, and often lock data within proprietary platforms.
2. **Spreadsheets (Excel, Google Sheets):** Free and flexible, but lack mobile responsiveness, require formula setup, and do not offer secure user authentication for multiple people.
3. **Paper ledgers:** Simple, but completely lack search, filter, calculations, and data visualization.

### 2.2 Critical Evaluation of Current Solutions
| Feature | Commercial SaaS | Spreadsheets | Paper Ledgers | Our Expense Tracker |
|---------|-----------------|--------------|---------------|---------------------|
| **Cost** | High Monthly Fee | Free / Low | Very Low | **100% Free & Open Source** |
| **Mobility** | Yes | Poor on Mobile | Physical Only | **Fully Responsive Web UI** |
| **Data Privacy**| Shared with Ads | Local/Cloud | Physical Only | **Private MySQL Database** |
| **Charts** | Automatic | Manual Setup | None | **Built-in Interactive Charts** |
| **Alerts** | Push Notifications| None | None | **Visual Budget Warning Meters** |

### 2.3 Proposed Solution Advantages
Our Expense Tracker addresses these gaps by offering a completely free, private, self-hosted or cloud-deployable platform. It does not sell user data, does not require banking integrations (ensuring absolute safety from security breaches), and offers responsive forms that take seconds to submit from a mobile phone.

---

## 📋 CHAPTER 3: REQUIREMENT ANALYSIS

### 3.1 Software Requirements Specification (SRS)
* **Operating System:** Windows 10/11, macOS, or Linux (Ubuntu/Debian)
* **Backend Framework:** Python 3.10+ with Flask 3.0.0
* **Database Management System:** MySQL Server 8.0+
* **Session Handler:** Flask-Session (filesystem-based stores)
* **Frontend Libraries:** Bootstrap 5.3.0, Font Awesome 6.5.0, Chart.js 4.4.0
* **Exporting Tools:** ReportLab (for PDF compilation), Openpyxl (for Excel worksheets)

### 3.2 Hardware Requirements
* **Processor:** Dual Core Intel i3 / AMD Ryzen 3 or higher
* **RAM:** 4GB minimum (8GB recommended for concurrent DB pools)
* **Disk Space:** 500MB free (excludes user receipt image uploads size)
* **Network:** Internet connection for loading CDNs (Bootstrap, Font Awesome, Charts)

### 3.3 Functional Requirements
The system must support:
* **FR-1 User Account Management:** Registration, login, password changes, and account deletion.
* **FR-2 Income Logging:** Add, edit, delete, search, and category classification of income records.
* **FR-3 Expense Tracking:** Add, edit, delete, and payment mode specification of expense records with receipt image attachments.
* **FR-4 Category Setup:** Custom creation of icons and color markers for labels.
* **FR-5 Budget Control:** Setting monthly thresholds per category with warning progress bars.
* **FR-6 Financial Analytics:** Generating monthly trend charts, category ratios, and downloadable files.

### 3.4 Non-Functional Requirements
* **Security:** All passwords hashed. Route protection via login decorators.
* **Performance:** All main pages must load in less than 1.5 seconds.
* **Usability:** Beautiful design using a blue and white palette with a responsive sidebar navigation.
* **Reliability:** Graceful error handling (404, 500 pages) and transaction rollbacks on DB query failure.

---

## 📐 CHAPTER 4: SYSTEM DESIGN

### 4.1 System Architecture
The application follows a clean 3-Tier MVC Architecture:
1. **Presentation Layer (View):** HTML Jinja2 templates styled with Bootstrap 5, displaying stats and feeding form submissions.
2. **Application Layer (Controller & Route):** Flask blueprint controllers executing security checks, data validations, and calling database mapping models.
3. **Data Layer (Model):** Custom python model classes using connection pooling to perform safe queries on the MySQL database.

```
+-------------------------------------------------------------+
|                     Presentation Layer                      |
|           Bootstrap 5 + Jinja2 HTML + Chart.js              |
+-------------------------------------------------------------+
                              |
                     JSON / HTTP Requests
                              v
+-------------------------------------------------------------+
|                     Application Layer                       |
|           Python Flask Blueprints & Controllers             |
+-------------------------------------------------------------+
                              |
                       PyMySQL / DB Pool
                              v
+-------------------------------------------------------------+
|                         Data Layer                          |
|             MySQL 8.0 Database (6 Tables)                   |
+-------------------------------------------------------------+
```

### 4.2 DFD Level 0 & Level 1

#### DFD Level 0 (Context Diagram)
```
          +------------------+
          |                  | ---[ Login Credentials ]---> +-------------------+
          |                  | <---[ Auth Status / Token ]- |                   |
          |                  |                              |  Expense Tracker  |
          |   Active User    | ---[ Inflow/Outflow logs ]-> |   System Engine   |
          |                  | <---[ Dashboards / PDFs ]--- |                   |
          |                  |                              +-------------------+
          +------------------+                                        ^
                                                                      |
                                                                      v
                                                            +-------------------+
                                                            | MySQL Data Store  |
                                                            +-------------------+
```

#### DFD Level 1 (Modular Detail)
```
                     +---------------------------------------+
                     |         1.0 Authentication            |
                     +---------------------------------------+
                                   |         |
                                   v         v
+-----------------+  +------------------+  +------------------+
| 2.0 Income Log  |  | 3.0 Expense Log  |  | 4.0 Budget check |
+-----------------+  +------------------+  +------------------+
        |                    |                      |
        v                    v                      v
  +-------------------------------------------------------+
  |              5.0 MySQL Transaction Router             |
  +-------------------------------------------------------+
```

---

## 🗄️ CHAPTER 5: DATABASE DESIGN

### 5.1 ER Diagram Relationships
* A `USER` has one `SETTINGS` profile. (1:1)
* A `USER` creates multiple `CATEGORIES`. (1:N)
* A `USER` records multiple `INCOME` logs. (1:N)
* A `USER` records multiple `EXPENSES`. (1:N)
* A `USER` establishes multiple `BUDGETS`. (1:N)
* A `CATEGORY` classifies multiple `INCOME` or `EXPENSES`. (1:N)

### 5.2 Table Schemas

#### users table
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| **user_id** | INT Unsigned | PK, Auto Increment | Unique user identifier |
| **full_name** | VARCHAR(120) | NOT NULL | User's full name |
| **email** | VARCHAR(254) | NOT NULL, UNIQUE | User's email login |
| **password_hash**| VARCHAR(255) | NOT NULL | Hashed secure password |
| **phone** | VARCHAR(20) | NULL | Optional phone |
| **profile_photo**| VARCHAR(255) | NULL | Path to avatar image |
| **currency** | CHAR(3) | DEFAULT 'USD' | Preferred base currency |

---

## 🧪 CHAPTER 7: TESTING

### 7.1 Testing Strategy
We implemented standard testing methodologies:
* **Unit Testing:** Verified core validation functions (email strings, amount floats, YYYY-MM-DD date inputs) and currency helper calculations.
* **Integration Testing:** Tested the Flask routing engine to ensure unauthenticated visits are successfully redirected to `/auth/login` and forms return validation indicators.
* **System Testing:** Manually simulated flows of registering a user, loading seed categories, adding a budget limit, logging an expense, checking dashboard charts, and downloading the PDF report.

### 7.2 Test Cases & Execution Results

| Test Case ID | Module | Scenario / Input | Expected Result | Actual Result | Status |
|--------------|--------|------------------|-----------------|---------------|--------|
| **TC-01** | Auth | Empty register form | Show error alerts | Showed validation alerts| **PASS** |
| **TC-02** | Auth | Weak password ("123") | Block registration | Blocked, prompt strength| **PASS** |
| **TC-03** | Income | Positive float "$4500"| Save successfully | Added to database | **PASS** |
| **TC-04** | Income | Negative amount "-$10" | Show validation toast | Rejected with warning | **PASS** |
| **TC-05** | Budget | Spent exceeds limit | Dashboard shows alert | Red warning meter active | **PASS** |
| **TC-06** | Reports| Download PDF trigger | Compile PDF file | PDF downloaded locally | **PASS** |

---

## 🚪 CHAPTER 9: CONCLUSION & FUTURE SCOPE

### 9.1 Summary of Outcomes
The Expense Tracker project was successfully built and tested. The core database tables correctly map users, categories, inflows, outflows, budgets, and application settings. The frontend uses Bootstrap 5 components and a blue-and-white theme, making it simple to log expenses, check budget metrics, and export data.

### 9.2 Limitations
* Does not automatically scrape emails or bank transactions (requires manual data logging).
* Local file storage is used for uploads (could be moved to cloud stores on high-scale deployments).

### 9.3 Future Enhancements
* **OCR Receipt Scanner:** Use machine learning APIs to parse receipt photos and automatically extract amounts and store names.
* **Shared Accounts:** Create group categories for families or roommates to split expenses.
* **Recurring Logs:** Automatically log monthly salaries or bills on a cron-like scheduler.

---

## 📚 REFERENCES
1. Grinberg, M. (2018). *Flask Web Development: Developing Web Applications with Python*. O'Reilly Media.
2. Duckett, J. (2014). *JavaScript and JQuery: Interactive Front-End Web Development*. Wiley.
3. Elmasri, R., & Navathe, S. B. (2015). *Fundamentals of Database Systems*. Pearson.
