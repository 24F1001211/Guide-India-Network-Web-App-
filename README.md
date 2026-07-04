# IndiaGuide 🇮🇳

IndiaGuide is a Flask-based web application designed to connect travelers with certified local guides across India. Discover hidden gems, authentic flavors, and untold stories with tailored experiences for every type of traveler.

## Features
- **User Authentication:** Secure sign up and login for both travelers and guides.
- **Guide Directory:** Search and browse verified local guides by location and specialty.
- **Booking System:** Easily book tailored experiences and select dates/times.
- **Chat & Messaging:** Direct messaging between travelers and guides to coordinate trips.
- **Reviews & Ratings:** Leave feedback and ratings after completing an experience.
- **Admin & Guide Dashboards:** Dedicated views to manage tours, requests, schedules, and revenue.

## Tech Stack
- **Backend:** Python / Flask
- **Database:** SQLite
- **Frontend:** HTML, Tailwind CSS (via CDN)

## Getting Started

### Prerequisites
- Python 3.x installed on your machine.

### Installation

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd SEPM
   ```

2. **Install the dependencies:**
   Make sure you have Flask installed:
   ```bash
   pip install flask
   ```

3. **Run the Application:**
   ```bash
   python app.py
   ```

4. **Access the platform:**
   Open your browser and navigate to `http://127.0.0.1:5000`.

## Seed Data
The database (`database.db`) automatically seeds with initial guides when run for the first time.

## Project Structure
- `app.py`: Main application handling routes, authentication, and database logic.
- `/templates`: HTML templates for the frontend pages.
- `/static`: Static assets such as images.
- `database.db`: SQLite database file (automatically created if not present).
