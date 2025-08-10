# 🚗 Parking Management System

A web-based Parking Management System built using **Flask**, **SQLite**, and **SQLAlchemy**. The system allows admins to manage parking lots and users to book and release parking spots. Visual summaries such as occupancy and revenue charts are also included for easy tracking.

---

## 🗂 Project Organization

- `app.py`: Contains all the route handlers and core logic. This acts as both the controller and router in the application.
- `models.py`: Holds SQLAlchemy models (`User`, `ParkingLot`, `ParkingSpot`, `ParkingHistory`) that define the structure of the database.
- `templates/`: Contains HTML files rendered using Jinja2. These include:
  - `login.html`, `register.html` for user login/registration.
  - `ahome.html`, `ausers.html`, `asearch.html`, `asummary.html`, `edit.html`, `new.html`, `view.html` for admin pages.
  - `uhome.html`, `usummary.html`, `book.html`, `release.html` for user interaction.
- `static/charts/`: Stores Matplotlib-generated chart images such as bar charts and pie charts.
- `parking.db`: SQLite database file (automatically generated).

- also can be seen in structure.txt for full tree like structure.

---

## ✅ Features Implemented

### 👨‍💼 Admin Functionalities
- **Login with predefined credentials** (`admin` / `1234`).
- **Add new parking lots** with location, address, pincode, price, and number of spots.
- **Edit existing lots** and dynamically adjust number of spots.
- **Delete parking lots** and their associated spots.
- **Manage users** by viewing all registered users.
- **Search parking lots** by location, address, or pincode.
- **View analytics** through charts:
  - Pie chart: Occupied vs Available spots.
  - Bar chart: Revenue generated per parking lot.

### 👤 User Functionalities
- **Register with email, password, pincode, and address**.
- **Login using credentials**.
- **View all available parking lots** and see count of available spots.
- **Book an available spot** by selecting from available ones (first available is auto-selected).
- **Release a booked spot**, calculate parking duration, and store history.
- **View parking history** with a chart showing duration per booking.

---

## 📊 Chart Generation

- Charts are created using `Matplotlib` and saved in the `static/charts/` directory.
- **Admin Summary**:
  - Pie chart showing current availability and occupancy of all spots.
  - Bar chart showing revenue for each parking lot.
- **User Summary**:
  - Bar chart showing the total duration (in hours) for each booking made by the user.

---

## ⚙️ Technologies Used

- Python 3.x
- Flask (for web framework and routing)
- SQLAlchemy (for ORM/database interaction)
- SQLite (as the database)
- Jinja2 (template rendering)
- HTML/CSS (UI)
- Matplotlib (for chart generation)

---

## 🔐 Admin Credentials

- username=admin
- password=1234


---

## 📌 Notes

- All chart images are generated on-demand and saved in the `static/charts/` directory.
- When reducing the number of spots in a lot, only **available** spots will be removed.
- Admin functionalities are protected by a session check.
- A user can book only **available** spots, and release will log the history and clear the spot.

---

## ER Diagram 

+-------------+        +----------------+        +----------------+
|   User      |        |  ParkingLot    |        | ParkingHistory |
+-------------+        +----------------+        +----------------+
| id (PK)     |◄────┐  | id (PK)        |◄────┐  | id (PK)        |
| email       |     └──| location       |     └──| user_id (FK)   |
| password    |        | address        |        | parking_lot_id |
| pincode     |        | pincode        |        | spot_id        |
| address     |        | price          |        | vehical_no     |
+-------------+        | spots          |        | parked_in_time |
                        +----------------+        | parked_out_time|
                                                 +----------------+

                             ▲
                             │
                             │
                    +----------------+
                    | ParkingSpot    |
                    +----------------+
                    | id (PK)        |
                    | parking_lot_id |
                    | spot_number    |
                    | status         |
                    | user_id (FK)   |
                    | vehical_no     |
                    | parked_in_time |
                    | parked_out_time|
                    +----------------+
