# Smart Product Backlog

A modern web application featuring a **Next.js** frontend and a **FastAPI** backend designed for managing product backlogs intelligently.

---

## 🛠️ Technology Stack

| Architecture Layer | Technology | Key Tools / Frameworks |
| :--- | :--- | :--- |
| **Backend API** | Python 3.12+ | [FastAPI](https://fastapi.tiangolo.com/), [`uv`](https://docs.astral.sh/uv/) (Package & Project Manager) |
| **Frontend Web** | TypeScript / React 19 | [Next.js](https://nextjs.org/) (App Router), Tailwind CSS, `npm` |
| **Database** | SQL / Relational | `database/` directory |

---

## 📋 Prerequisites

Ensure you have the following installed on your machine:

- **Node.js**: v18.0.0 or higher
- **npm**: v9.0.0 or higher
- **Python**: v3.12 or higher
- **uv**: Fast Python package manager (`pip install uv` or `brew install uv`)

---

## 🚀 Getting Started (How to Run)

### 1. Backend API (`api/`)

Navigate to the `api` folder and start the FastAPI server:

```bash
cd api

# Install environment dependencies if not already done
uv sync

# Run the development server
uv run fastapi dev src/main.py
```

> **Note:** By default, FastAPI runs on `http://127.0.0.1:8000`. Interactive API docs are available at `http://127.0.0.1:8000/docs`.

### 2. Frontend Web (`web/`)

In a separate terminal, navigate to the `web` folder and start the Next.js development server:

```bash
cd web

# Install node modules if not already done
npm install

# Run the development server
npm run dev
```

> **Note:** Next.js application will be running at `http://localhost:3000`.

---

## 📦 Installing Dependencies & Libraries

### Backend API (`api/` using `uv`)

- **Install existing dependencies from `pyproject.toml` / `uv.lock`:**
  ```bash
  cd api
  uv sync
  ```

- **Add a new library / dependency:**
  ```bash
  uv add <package-name>
  # Example:
  uv add "fastapi[standard]"
  uv add pydantic
  ```

- **Add a development dependency:**
  ```bash
  uv add --dev <package-name>
  # Example:
  uv add --dev pytest
  ```

- **Remove a library:**
  ```bash
  uv remove <package-name>
  ```

### Frontend Web (`web/` using `npm`)

- **Install existing dependencies from `package.json`:**
  ```bash
  cd web
  npm install
  ```

- **Add a new library / dependency:**
  ```bash
  npm install <package-name>
  # Example:
  npm install axios lucide-react
  ```

- **Add a development dependency:**
  ```bash
  npm install -D <package-name>
  # Example:
  npm install -D prettier
  ```

- **Remove a library:**
  ```bash
  npm uninstall <package-name>
  ```

---

## 🔄 Updating Dependencies & Libraries

### Backend API (`api/`)

- **Update all packages to their latest compatible versions:**
  ```bash
  cd api
  uv lock --upgrade
  uv sync
  ```

- **Update a specific package to the latest version:**
  ```bash
  uv lock --upgrade-package <package-name>
  # Or force update via add:
  uv add <package-name>@latest
  ```

### Frontend Web (`web/`)

- **Update installed dependencies:**
  ```bash
  cd web
  npm update
  ```

- **Update a specific library to latest:**
  ```bash
  npm install <package-name>@latest
  ```

---

## 📁 Project Structure

```text
smart-product-backlog/
├── api/              # FastAPI Backend (Python, uv)
│   ├── pyproject.toml # Python dependencies and configuration
│   └── uv.lock        # Locked Python dependency tree
├── web/              # Next.js Frontend (React, TypeScript, Tailwind)
│   ├── app/           # App Router pages and layouts
│   ├── package.json   # Node.js dependencies and scripts
│   └── next.config.ts # Next.js configuration
├── database/         # Database migrations and scripts
└── README.md         # Main project documentation
```
