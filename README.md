# "Perishables" management system

**Project ID:** P15  
**Course:** UE23CS341A  
**Academic Year:** 2025  
**Semester:** 5th Sem  
**Campus:** RR  
**Branch:** AIML  
**Section:** E  
**Team:** The Scrumbags

## 📋 Project Description

An app to manage optimally all perishables (like fresh fruits/vegetables) in retail stores.

This repository contains the source code and documentation for the "Perishables" management system project, developed as part of the UE23CS341A course at PES University.

## 🧑‍💻 Development Team (The Scrumbags)

- [@lakshanyaashree](https://github.com/lakshanyaashree) - Scrum Master
- [@bisenrose](https://github.com/bisenrose) - Developer Team
- [@ShivKum10](https://github.com/ShivKum10) - Developer Team
- [@Shreesha-Nallur](https://github.com/Shreesha-Nallur) - Developer Team

## 👨‍🏫 Teaching Assistant

- [@jash00007](https://github.com/jash00007)
- [@nh2seven](https://github.com/nh2seven)

## 👨‍⚖️ Faculty Supervisor

- [@prakasheeralli](https://github.com/prakasheeralli)


## 🚀 Getting Started

### Prerequisites
Flask==2.3.2
Flask-SQLAlchemy==3.0.5
PyMySQL==1.1.0
python-dotenv==1.0.0
cryptography==41.0.3
python == 3.10.11

### Installation
1. Clone the repository
   ```bash
   git clone https://github.com/pestechnology/PESU_RR_AIML_E_P15_Perishables_management_system_The-Scrumbags.git
   cd PESU_RR_AIML_E_P15_Perishables_management_system_The-Scrumbags
   ```

2. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application
   ```bash
   # python app.py
   ```

## 📁 Project Structure

```
PESU_RR_AIML_E_P15_Perishables_management_system_The-Scrumbags/
├── app.py                     # Main application entry
├── config.py                  # Environment and database configurations
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables
├── templates/                 # Frontend templates
│   ├── base.html
│   ├── login.html
│   ├── staff_dashboard.html
│   ├── manager_dashboard.html
│   └── corporate_dashboard.html
├── PMS_F_001.py                 
├── PMS_F_007.py                 
├── PMS_F_0011.py               
├── PMS_F_004.py                 
├── PMS_F_005.py
├── PMS_F_003.py               
├── PMS_F_006.py                 
├── PMS_F_008.py
├── PMS_F_010.py               
├── PMS_F_009.py                 
├── tests/                     # Unit and integration tests
├── .github/                   # CI/CD workflows and GitHub Actions
├── docs/                      # API, user, and developer documentation
└── README.md                  # Project overview (this file)

```

## 🛠️ Development Guidelines

### Branching Strategy
- `main`: Production-ready code
- `feature/*`: Development Feature branches
- `bugfix/*`: Bug fix branches


## 📚 Documentation

(https://lakshanyaashree.atlassian.net/wiki/x/XwAC)

## 🧪 Testing

```bash
# pytest tests/
npm test

# Run tests with coverage
pytest --cov=src tests/

# Lint and chekc formatting
flake8 src/ tests/
black --check src/ tests/
```

## 📄 License

This project is developed for educational purposes as part of the PES University UE23CS341A curriculum.

---

**Course:** UE23CS341A  
**Institution:** PES University  
**Academic Year:** 2025  
**Semester:** 5th Sem
