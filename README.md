# Dynamic Wumpus World Logic Agent (Web-Based)

## Overview

This project implements a Knowledge-Based Agent in the Wumpus World environment. The agent navigates a grid by perceiving its surroundings and using Propositional Logic with Resolution Refutation to determine safe moves.

The system demonstrates:

* Knowledge representation
* CNF conversion
* Logical inference using resolution
* Decision-making under uncertainty

---

## Features

### Environment

* Dynamic grid size (user-defined)
* Random placement of pits and Wumpus
* Percepts:

  * Breeze (adjacent to pit)
  * Stench (adjacent to Wumpus)

---

### Agent

* Maintains a Propositional Logic Knowledge Base
* Uses CNF conversion and Resolution Refutation
* Performs:

  * TELL (update KB with percepts)
  * ASK (infer safe cells before moving)

---

### Web Interface

* Grid visualization:

  * Safe cells
  * Unknown cells
  * Hazard cells
* Agent movement display
* Percepts display
* Inference step counter

---

## Project Structure

```
wumpus-agent/
│
├── backend/
│   ├── app.py
│   ├── agent.py
│   ├── wumpus_env.py
│   ├── kb.py
│   ├── cnf.py
│   ├── resolution.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── app.js
│
├── report/
│   └── report.pdf
│
├── requirements.txt
└── README.md
```

---

## Installation and Setup

### Clone Repository

```bash
git clone https://github.com/your-username/wumpus-agent.git
cd wumpus-agent
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Backend

```bash
cd backend
python app.py
```

Server runs at:

```
http://localhost:5000
```

### Run Frontend

Open `frontend/index.html`
or run:

```bash
cd frontend
python -m http.server 3000
```

Then open:

```
http://localhost:3000
```

---

## Deployment

Frontend:

```
https://your-project.vercel.app
```

Backend:

```
https://your-backend.onrender.com
```

---

## Workflow

1. Agent starts at initial position
2. Receives percepts
3. Updates Knowledge Base
4. Uses resolution to infer safe cells
5. Moves to a safe cell
6. Repeats

---

## Technologies Used

* Python (Flask)
* JavaScript
* HTML/CSS
* Propositional Logic
* Resolution Algorithm

---

## Deliverables

* GitHub repository
* Live application
* PDF report
* Demo (if required)

---

## Author

Mehreen Fatima
23F-0611
