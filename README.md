##### \# ClearNest - Smart Complaint Tracker for Apartments

##### 

##### \*\*QuantNexs Technologies Internship Preliminary Assignment - Task 1: Full-Stack + AI\*\*

##### 

##### \## 1. Overview

##### 

##### \### Problem

##### Apartment complaints are often handled through WhatsApp groups, phone calls and paper registers. Complaints can be missed, tracking becomes difficult, and urgent safety issues may not receive timely attention.

##### 

##### \### Solution

##### ClearNest is a web-based complaint management platform where residents submit complaints and administrators manage, prioritize and resolve them.

##### 

##### Each complaint is:

##### 

##### \- \*\*Categorized using machine learning:\*\* TF-IDF and Logistic Regression predict one of six categories: Plumbing, Electrical, Security, Cleanliness, Lift or Other.

##### \- \*\*Checked for urgency:\*\* An independent rule engine detects potentially dangerous situations such as electrical sparks, burning smells, lift entrapment and security threats.

##### \- \*\*Prioritized:\*\* Critical, High, Medium or Low based on safety risk and complaint age.

##### \- \*\*Tracked:\*\* Open, In Progress and Resolved, with status history, resolution records, resident feedback and reopening requests.

##### \- \*\*Analyzed:\*\* Dashboard analytics include category counts, average resolution time, complaints pending for more than three days and building/floor breakdowns.

##### 

##### \## 2. Features

##### 

##### \### Mandatory features

##### 

##### \- Role-based authentication using bcrypt password hashing and JWT.

##### \- Resident dashboard and complaint submission.

##### \- Optional complaint photo upload.

##### \- Six-category machine-learning classification.

##### \- Independent rule-based urgency detection.

##### \- Complaint status workflow.

##### \- Admin dashboard with search, filters and complaint details.

##### \- Analytics dashboard.

##### \- At least 30 sample complaints.

##### \- Machine-learning evaluation.

##### \- Automated Pytest suite.

##### 

##### \### Additional implemented features

##### 

##### \- Complaint priority engine.

##### \- AI confidence percentage with a review note.

##### \- Recurring complaint detection.

##### \- Resolution records.

##### \- Resident feedback.

##### \- Complaint reopening requests with admin approval or rejection.

##### \- Activity timeline.

##### \- Building-wise analytics.

##### 

##### Optional categories such as Parking and Noise were not added. The six mandatory machine-learning categories remain unchanged.

##### 

##### \## 3. Technology Stack

##### 

##### | Component | Technology |

##### |---|---|

##### | Frontend | React 18, JavaScript, Vite, HTML, CSS |

##### | Backend | Python, FastAPI |

##### | Database | MySQL by default; SQLite through a database URL override |

##### | ORM | SQLAlchemy |

##### | Validation | Pydantic |

##### | Machine Learning | Scikit-learn, TF-IDF, Logistic Regression |

##### | Urgency Detection | Python rule-based engine |

##### | Authentication | bcrypt and JWT |

##### | Testing | Pytest and HTTPX |

##### | API Testing | Postman |

##### | Version Control | Git and GitHub |

##### 

##### \## 4. Project Structure

##### 

##### ```text

##### clearnest/

##### |

##### |-- backend/

##### |   |-- app/

##### |   |   |-- main.py

##### |   |   |-- config.py

##### |   |   |-- database.py

##### |   |   |-- models.py

##### |   |   |-- schemas.py

##### |   |   |-- security.py

##### |   |   |-- seed.py

##### |   |   |-- routes/

##### |   |   |-- services/

##### |   |-- migrations/

##### |   |-- requirements.txt

##### |

##### |-- frontend/

##### |   |-- src/

##### |   |-- public/

##### |   |-- package.json

##### |

##### |-- ml/

##### |   |-- build\_dataset.py

##### |   |-- train.py

##### |   |-- data/

##### |   |-- model/

##### |

##### |-- tests/

##### |-- docs/

##### |-- uploads/

##### |-- .env.example

##### |-- .gitignore

##### |-- alembic.ini

##### |-- README.md

##### ```

##### 

##### \## 5. How the Application Works

##### 

##### \### Application Architecture

##### 

##### ```text

##### Browser (React)

##### &#x20;     |

##### &#x20;     | HTTP / JSON

##### &#x20;     v

##### FastAPI Backend

##### &#x20;     |

##### &#x20;     |-- Authentication and authorization

##### &#x20;     |-- Complaint management

##### &#x20;     |-- ML classification service

##### &#x20;     |-- Urgency rule engine

##### &#x20;     |-- Priority calculation

##### &#x20;     |-- Analytics

##### &#x20;     |

##### &#x20;     v

##### SQLAlchemy

##### &#x20;     |

##### &#x20;     v

##### MySQL (default) / SQLite (override)

##### ```

##### 

##### \### Authentication

##### 

##### \- Residents use pre-assigned accounts and activate their accounts through the resident activation process before logging in.

##### \- Login is handled through `POST /api/auth/login`.

##### \- The backend verifies the password hash and returns a JWT.

##### \- Authenticated requests use `Authorization: Bearer <token>`.

##### \- `GET /api/auth/me` returns the currently authenticated user.

##### \- Public self-registration is not provided by the current authentication implementation.

##### 

##### \### Complaint Submission

##### 

##### The resident submits complaint text and an optional photo. The backend validates the request, stores the uploaded image using a generated filename, predicts the category, checks urgency rules and saves the complaint with an initial Open status.

##### 

##### \### Status Management

##### 

##### Administrators manage complaints through the following workflow:

##### 

##### `Open -> In Progress -> Resolved`

##### 

##### Status changes are recorded in the complaint timeline. Resolution information is stored when a complaint is resolved.

##### 

##### \### Analytics

##### 

##### The analytics API retrieves information from the database rather than relying on hardcoded dashboard figures.

##### 

##### \### Machine-Learning Classification

##### 

##### The model is trained using `ml/train.py`. The backend loads the saved classifier from:

##### 

##### `ml/model/classifier.joblib`

##### 

##### \### Urgency Detection

##### 

##### Urgency detection operates independently of the predicted complaint category.

##### 

##### The rules detect situations such as:

##### 

##### \- Water near electrical equipment.

##### \- Sparks, smoke or burning smells.

##### \- Electric shocks and exposed wires.

##### \- Lift entrapment.

##### \- Gas leaks.

##### \- Security threats.

##### \- Structural danger.

##### \- Sewage flooding and medical emergencies.

##### 

##### The rules are implemented in:

##### 

##### `backend/app/services/urgency.py`

##### 

##### \### Priority Calculation

##### 

##### The priority engine considers safety risk and complaint age. Safety risk receives the highest weight, with additional points for complaints that remain open.

##### 

##### \### Low-Confidence Predictions

##### 

##### When the classifier's top probability is below `0.35`, the complaint is categorized as Other and marked for review.

##### 

##### AI confidence indicates the model's confidence in its prediction; it is not a guarantee of correctness.

##### 

##### \## 6. Installation and Setup (Windows / PowerShell)

##### 

##### \### Prerequisites

##### 

##### \- Python 3.11 or later.

##### \- Node.js 18 or later.

##### \- MySQL 8 for the default database configuration.

##### \- Git.

##### 

##### \### 6.1 Configure the Environment

##### 

##### Open PowerShell in the ClearNest project root directory.

##### 

##### Copy the example environment file:

##### 

##### ```powershell

##### Copy-Item .env.example backend\\.env

##### ```

##### 

##### Open `backend\\.env` and configure:

##### 

##### \- Database credentials.

##### \- `SECRET\_KEY`.

##### \- `SEED\_ADMIN\_PASSWORD`.

##### \- `SEED\_RESIDENT\_PASSWORD`.

##### 

##### Generate a secret key using:

##### 

##### ```powershell

##### python -c "import secrets; print(secrets.token\_hex(32))"

##### ```

##### 

##### Copy the generated value into `SECRET\_KEY` in `backend/.env`.

##### 

##### \*\*Important:\*\* Never commit `backend/.env` or real passwords to GitHub.

##### 

##### \### 6.2 Configure MySQL

##### 

##### Create the database and database user using the supplied SQL setup instructions:

##### 

##### `docs/mysql\_setup.sql`

##### 

##### Configure the corresponding database credentials in `backend/.env`.

##### 

##### The default application configuration uses MySQL through PyMySQL.

##### 

##### SQLite is also supported by setting the optional `DATABASE\_URL` environment variable to a SQLite connection string. The automated tests use a temporary SQLite database.

##### 

##### \### 6.3 Install Backend Dependencies

##### 

##### From the project root:

##### 

##### ```powershell

##### python -m venv .venv

##### .\\.venv\\Scripts\\Activate.ps1

##### cd backend

##### pip install -r requirements.txt

##### ```

##### 

##### \### 6.4 Create Demo Accounts

##### 

##### Run this command from the `backend` directory:

##### 

##### ```powershell

##### python -m app.seed

##### ```

##### 

##### The seed script creates database tables if they do not exist and creates the following demo accounts if they are missing:

##### 

##### \- One administrator account.

##### \- Two demo resident accounts.

##### 

##### Passwords are read from environment variables and are not hardcoded.

##### 

##### The seed script does not create the separately pre-assigned resident population. Resident activation accounts must be provisioned through the application's resident account setup process.

##### 

##### \### 6.5 Train the Machine-Learning Model

##### 

##### Open a new PowerShell terminal in the ClearNest project root.

##### 

##### Run:

##### 

##### ```powershell

##### cd ml

##### python build\_dataset.py

##### python train.py

##### ```

##### 

##### The training process generates the classifier and evaluation outputs under `ml/model/`.

##### 

##### The project includes training and test datasets.

##### 

##### \### 6.6 Run the Backend

##### 

##### Open another PowerShell terminal in the ClearNest project root.

##### 

##### Activate the virtual environment and start the backend:

##### 

##### ```powershell

##### .\\.venv\\Scripts\\Activate.ps1

##### cd backend

##### uvicorn app.main:app --reload --port 8000

##### ```

##### 

##### API documentation:

##### 

##### `http://127.0.0.1:8000/docs`

##### 

##### Health endpoint:

##### 

##### `http://127.0.0.1:8000/api/health`

##### 

##### The application creates missing database tables during startup using SQLAlchemy's `Base.metadata.create\_all()`.

##### 

##### Automatic table creation does not replace a complete database migration workflow.

##### 

##### \### 6.7 Run the Frontend

##### 

##### Open a separate PowerShell terminal in the ClearNest project root.

##### 

##### Run:

##### 

##### ```powershell

##### cd frontend

##### npm install

##### npm run dev

##### ```

##### 

##### Open the application:

##### 

##### `http://localhost:5173`

##### 

##### \## 7. Demo Accounts

##### 

##### The seed script uses passwords configured in `backend/.env`.

##### 

##### | Role | Email | Password |

##### |---|---|---|

##### | Admin | Value of `SEED\_ADMIN\_EMAIL` (default: `admin@clearnest.local`) | `SEED\_ADMIN\_PASSWORD` |

##### | Resident | `resident@clearnest.local` | `SEED\_RESIDENT\_PASSWORD` |

##### | Resident | `resident2@clearnest.local` | `SEED\_RESIDENT\_PASSWORD` |

##### 

##### These are demonstration accounts. Do not use demo credentials in a real deployment.

##### 

##### Pre-assigned resident activation accounts are separate from the two seeded demo resident accounts.

##### 

##### \## 8. Automated Testing

##### 

##### Run the tests from the project root with the backend virtual environment activated:

##### 

##### ```powershell

##### python -m pytest tests -v

##### ```

##### 

##### \### Verified Test Result

##### 

##### \*\*40 passed, 5 warnings\*\*

##### 

##### The automated tests cover:

##### 

##### \- Authentication and password hashing.

##### \- Role permissions.

##### \- Input validation.

##### \- Photo upload validation.

##### \- Complaint submission and classification.

##### \- All six complaint categories.

##### \- Urgency detection.

##### \- Priority levels.

##### \- Status workflow and invalid transitions.

##### \- Resolution records.

##### \- Resident feedback.

##### \- Complaint reopening.

##### \- Search and filtering.

##### \- Analytics.

##### \- Recurring complaint detection.

##### \- Building analytics.

##### 

##### Tests use a temporary SQLite database and temporary upload directory, keeping test data separate from the main database.

##### 

##### \## 9. Machine-Learning Evaluation

##### 

##### The classifier was evaluated on a separate test dataset.

##### 

##### \### Overall Evaluation

##### 

##### | Evaluation | Result |

##### |---|---:|

##### | Training samples | 240 |

##### | Test samples | 36 |

##### | Accuracy | 88.89% |

##### | Macro precision | 0.91 |

##### | Macro recall | 0.89 |

##### | Macro F1-score | 0.88 |

##### 

##### \### Per-Category Results

##### 

##### | Category | Precision | Recall | F1-score |

##### |---|---:|---:|---:|

##### | Plumbing | 0.86 | 1.00 | 0.92 |

##### | Electrical | 1.00 | 1.00 | 1.00 |

##### | Security | 0.83 | 0.83 | 0.83 |

##### | Cleanliness | 0.75 | 1.00 | 0.86 |

##### | Lift | 1.00 | 1.00 | 1.00 |

##### | Other | 1.00 | 0.50 | 0.67 |

##### 

##### The evaluation results are saved in:

##### 

##### \- `ml/model/metrics.json`

##### \- `ml/model/confusion\_matrix.csv`

##### 

##### \### Confusion Matrix

##### 

##### Rows represent actual categories and columns represent predicted categories.

##### 

##### Category order: Plumbing, Electrical, Security, Cleanliness, Lift, Other.

##### 

##### ```text

##### Plumbing     \[6 0 0 0 0 0]

##### Electrical   \[0 6 0 0 0 0]

##### Security     \[1 0 5 0 0 0]

##### Cleanliness  \[0 0 0 6 0 0]

##### Lift         \[0 0 0 0 6 0]

##### Other        \[0 0 1 2 0 3]

##### ```

##### 

##### \### Evaluation Observation

##### 

##### The Other category has lower recall because some catch-all complaints were predicted as Security or Cleanliness.

##### 

##### Three of the six Other test samples were correctly classified. The remaining three were predicted as Security (one) and Cleanliness (two).

##### 

##### This is an identified model limitation, not a result that should be hidden or artificially improved.

##### 

##### The dataset is relatively small, so these evaluation results should not be interpreted as a guarantee of real-world classification performance.

##### 

##### \## 10. API Summary

##### 

##### Interactive API documentation is available at:

##### 

##### `http://127.0.0.1:8000/docs`

##### 

##### | Method | Endpoint | Purpose |

##### |---|---|---|

##### | POST | `/api/auth/activate` | Activate a pre-assigned resident account |

##### | POST | `/api/auth/login` | Authenticate and obtain a JWT |

##### | GET | `/api/auth/me` | Retrieve the current authenticated user |

##### | POST | `/api/complaints` | Submit a complaint |

##### | GET | `/api/complaints/mine` | Retrieve resident complaints |

##### | GET | `/api/complaints/{id}` | Retrieve complaint details |

##### | GET | `/api/complaints` | Admin complaint search and filtering |

##### | PATCH | `/api/complaints/{id}/status` | Update complaint status |

##### | POST | `/api/complaints/{id}/feedback` | Submit resident feedback |

##### | POST | `/api/complaints/{id}/reopen` | Request complaint reopening |

##### | PATCH | `/api/complaints/{id}/reopen-decision` | Admin reopening decision |

##### | GET | `/api/analytics` | Retrieve dashboard analytics |

##### | GET | `/api/health` | Backend health check |

##### 

##### A Postman collection is available in the `docs/` directory.

##### 

##### \## 11. Limitations

##### 

##### \- The ML dataset is relatively small, containing 240 training samples and 36 test samples.

##### \- The Other category has lower recall than the other categories.

##### \- Urgency detection relies on keyword rules and may miss unusual wording or incorrectly flag negations.

##### \- Recurring complaint detection uses simple word overlap rather than semantic similarity.

##### \- The application does not currently provide email or SMS notifications.

##### \- Uploaded complaint photos are stored locally.

##### \- JWT tokens are stored in browser local storage, which is not the preferred approach for a hardened production application.

##### \- The application does not include rate limiting or an administrator user-management screen.

##### \- MySQL is the default database configuration. Automated tests were run using a temporary SQLite database; MySQL deployment should be verified in the target environment.

##### \- Database schema changes should be handled with migrations. Automatic table creation does not replace a complete migration workflow.

##### \- The frontend production build completed successfully, and the application was manually tested. Visual appearance may vary across devices and screen sizes.

##### 

##### \## 12. Future Enhancements

##### 

##### \- Expand the labelled complaint dataset.

##### \- Improve classification through additional training and evaluation.

##### \- Use sentence embeddings for recurring complaint detection.

##### \- Add optional supplementary complaint tags.

##### \- Add email and SMS notifications.

##### \- Improve authentication with refresh tokens and secure HTTP-only cookies.

##### \- Add technician assignment and SLA tracking.

##### \- Support cloud image storage.

##### \- Improve database migration management.

##### 

##### \## 13. Submission Documents

##### 

##### The following supporting documents are available in the `docs/` directory:

##### 

##### \- `docs/DEMO\_VIDEO\_SCRIPT.md` - Demo video script.

##### \- `docs/REFLECTION\_NOTE.md` - Reflection note.

##### \- `docs/GITHUB\_SUBMISSION.md` - Git/GitHub submission instructions and pre-submission checklist.

##### 

##### \---

##### 

##### \*\*ClearNest - Smart Complaint Tracker for Apartments\*\*

##### 

##### Developed as part of the QuantNexs Technologies internship preliminary assignment.

##### 

