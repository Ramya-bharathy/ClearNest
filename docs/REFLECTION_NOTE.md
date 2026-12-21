# ClearNest – Reflection Note

**Name:** K. Ramya Bharathy  
**Date:** 21 December 2026

## What I built

I developed ClearNest, a smart apartment complaint management application using React, FastAPI, Python, and SQLAlchemy. Residents can submit and track complaints, while administrators can manage complaints, monitor priorities, and view analytics. The application uses machine learning for complaint categorization and a separate rule-based system for urgency detection.

## What worked well

- The TF-IDF and Logistic Regression classifier achieved **88.89% accuracy** on the independent test set.
- The classifier supports six categories: Plumbing, Electrical, Security, Cleanliness, Lift, and Other.
- Separating urgency detection from category prediction helps identify potentially urgent complaints independently.
- JWT-based authentication and role-based access distinguish Resident and Admin permissions.
- The complaint workflow (Open → In Progress → Resolved), dashboard analytics, and resident complaint tracking worked during testing.
- Tested with 30 sample complaints. The backend automated test suite completed with **40 tests passed**.
- The frontend production build completed successfully.

## What did not work / was difficult

- The Other category achieved only **0.50 recall**, showing that some complaints were incorrectly classified.
- Integrating the React frontend, FastAPI backend, database, authentication, and ML model required careful testing and debugging.
- Configuring the development environment and managing resident activation and login workflows on Windows took additional effort.
- The urgency system uses predefined rules and may not understand every complaint's context.

## What I learned

- How data flows between a React frontend, FastAPI backend, and relational database.
- How JWT authentication and role-based access control protect application features.
- How TF-IDF converts text into numerical features and how Logistic Regression performs text classification.
- How to evaluate a machine learning model using accuracy, precision, recall, F1-score, and a confusion matrix.
- The importance of automated testing, debugging, Git, and GitHub in software development.

## Limitations I am aware of

- The training dataset is relatively small, with 240 training samples and 36 independent test samples.
- The Other category needs more representative training examples.
- Urgency detection is keyword/rule-based and may produce false positives or miss unusual descriptions.
- The application does not currently include real-time notifications or automatic technician assignment.
- Further production testing with MySQL and deployment is required.

## What I would improve with more time

1. Collect more real-world labelled complaints and use cross-validation to improve model reliability.
2. Improve classification performance, particularly for the Other category.
3. Implement semantic similarity for better recurring complaint detection.
4. Add notifications for urgent complaints and status changes.
5. Introduce technician assignment and improve deployment and database security.

## AI assistance disclosure

I used AI assistance during development for guidance, debugging, code suggestions, documentation, and test preparation. I reviewed and tested the implemented features, made changes during development, and validated the application through manual testing and automated tests. I understand that I am responsible for explaining the implementation, its results, and its limitations.
## AI assistance disclosure
_State honestly which parts were generated with AI assistance and what you reviewed, tested and changed yourself._
