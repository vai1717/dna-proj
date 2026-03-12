# DHARMA-Net: Ramayana Database System
**Team 12 - Phase 4 Submission**

## Overview
DHARMA-Net is a relational database system designed to track the "Mini-World" of the Ramayana. It manages characters, kingdoms, celestial weapons (Astras), and the moral "Dharma Score" of individuals.

## File Structure
* `schema.sql`: Creates the database tables in 3NF (Strict strict implementation of Phase 3).
* `populate.sql`: Populates the database with valid Ramayana data (Rama, Ravana, etc.).
* `main_app.py`: Python CLI application for interacting with the database.

## Prerequisites
* MySQL Server running locally.
* Python 3.x installed.
* PyMySQL library (`pip install pymysql`).

## How to Run

1.  **Database Setup:**
    Open your terminal/command prompt and log in to MySQL to run the scripts:
    ```bash
    mysql -u root -p < schema.sql
    mysql -u root -p < populate.sql
    ```

2.  **Run Application:**
    Execute the Python script:
    ```bash
    python main_app.py
    ```
    *Enter your MySQL username and password when prompted.*

## Features (Functional Requirements)

### Retrieval Operations (Read)
1.  **Find Rakshasa Boons:** Selects all characters of the 'Rakshasa' race and displays their active boons.
2.  **List Character Astras:** Projects the names and capabilities of Astras wielded by a specific user (e.g., 'Rama').
3.  **Kingdom Dharma Stats:** Aggregates data to show the Average and Minimum Dharma Score for each Kingdom.
4.  **Threat Analysis Report:** Performs a complex JOIN across Characters, Astras, and Boons to profile an enemy.
5.  **Prophecy Tracker:** Lists active Boons/Curses for living characters to track narrative progression.

### Modification Operations (Write)
6.  **Add Battle Participant (INSERT):** Adds a character to a battle event after verifying the character exists (Integrity Check).
7.  **Heal Character (UPDATE):** Updates a character's status (e.g., healing Lakshmana) using transaction logic.
8.  **Delete Character (DELETE):** Removes a character (e.g., Ravana) and handles cascading references (Kingdom Rulership/Wielder records) automatically via Schema Constraints.