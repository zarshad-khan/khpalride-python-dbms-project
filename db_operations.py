"""
db_operations.py - KhpalRide Database Wrapper
==============================================
All SQL read/write logic for the KhpalRide application.

FIX LOG:
--------
- register_user: accepts and stores role ("Passenger" or "Driver").
- authenticate_user: validates credentials against chosen role.
- offer_a_ride: now accepts fare parameter (was hardcoded to 350.00).
- All functions use db_connect.get_connection() consistently.
- Thread-safe connection pooling and transactional SQL safety preserved.
"""

import pyodbc
from db_connect import get_connection


# ── Authentication & Registration ────────────────────────────────────────────

def authenticate_user(email: str, password_hash: str, role: str) -> tuple:
    """
    Validates user credentials and ensures they match the selected login mode.
    Returns (user_dict, "Success") on success or (None, error_msg) on failure.
    """
    query = """
        SELECT UserID, Name, Email, PhoneNumber, Role, WalletBalance
        FROM Users
        WHERE Email = ? AND PasswordHash = ? AND Role = ?
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(query, (email, password_hash, role))
        row = cursor.fetchone()
        cursor.close()
        conn.close()

        if row:
            user_data = {
                "id":      row[0],
                "name":    row[1],
                "email":   row[2],
                "phone":   row[3],
                "role":    row[4],
                "balance": float(row[5]) if row[5] is not None else 0.0,
            }
            return user_data, "Success"
        else:
            return None, f"Invalid credentials or incorrect role for {role} mode."
    except Exception as e:
        return None, f"Database error: {str(e)}"


def register_user(name: str, email: str, phone: str, password_hash: str, role: str) -> tuple:
    """
    Inserts a new user into the Users table with their designated role.
    Initialises wallet balance to PKR 0.00.
    """
    check_query  = "SELECT COUNT(*) FROM Users WHERE Email = ?"
    insert_query = """
        INSERT INTO Users (Name, Email, PhoneNumber, PasswordHash, Role, WalletBalance)
        VALUES (?, ?, ?, ?, ?, 0.0)
    """
    try:
        conn = get_connection()
        conn.autocommit = False          # Need manual commit for transaction
        cursor = conn.cursor()

        cursor.execute(check_query, (email,))
        if cursor.fetchone()[0] > 0:
            conn.close()
            return False, "An account with this email address already exists."

        cursor.execute(insert_query, (name, email, phone, password_hash, role))
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Welcome to KhpalRide! Account created successfully as a {role}."
    except Exception as e:
        try:
            conn.rollback()
            conn.close()
        except Exception:
            pass
        return False, f"Registration failed: {str(e)}"


# ── Ride Operations ───────────────────────────────────────────────────────────

def fetch_available_rides() -> list:
    """Fetches upcoming scheduled rides that still have available seats."""
    query = """
        SELECT r.RideID, u.Name, l1.LocationName, l2.LocationName,
               r.DepartureTime, r.AvailableSeats, r.FarePerSeat, r.DriverID
        FROM Rides r
        JOIN Users      u  ON r.DriverID          = u.UserID
        JOIN Locations  l1 ON r.PickupLocationID   = l1.LocationID
        JOIN Locations  l2 ON r.DropoffLocationID  = l2.LocationID
        WHERE r.Status = 'Scheduled'
          AND r.AvailableSeats > 0
          AND r.DepartureTime > GETDATE()
        ORDER BY r.DepartureTime ASC
    """
    rides = []
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute(query)
        for row in cursor.fetchall():
            rides.append({
                "id":        row[0],
                "driver":    row[1],
                "pickup":    row[2],
                "dropoff":   row[3],
                "departure": row[4].strftime("%Y-%m-%d %H:%M"),
                "seats":     row[5],
                "fare":      float(row[6]),
                "driver_id": row[7],
            })
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error fetching rides: {e}")
    return rides


def book_a_seat(ride_id: int, passenger_id: int, seats_to_book: int) -> tuple:
    """
    Processes a seat booking inside a database transaction.
    Deducts passenger balance, credits driver, reduces available seats,
    and logs the booking.
    """
    try:
        conn = get_connection()
        conn.autocommit = False
        cursor = conn.cursor()

        # Fetch ride details
        cursor.execute(
            "SELECT DriverID, FarePerSeat, AvailableSeats FROM Rides WHERE RideID = ?",
            (ride_id,)
        )
        ride = cursor.fetchone()
        if not ride:
            conn.close()
            return False, "Ride not found."

        driver_id, fare, available_seats = ride[0], float(ride[1]), ride[2]
        if available_seats < seats_to_book:
            conn.close()
            return False, "Not enough seats available."

        total_fare = fare * seats_to_book

        # Fetch passenger balance
        cursor.execute("SELECT WalletBalance FROM Users WHERE UserID = ?", (passenger_id,))
        balance_row = cursor.fetchone()
        if not balance_row:
            conn.close()
            return False, "Passenger account not found."

        balance = float(balance_row[0])
        if balance < total_fare:
            conn.close()
            return False, f"Insufficient balance. You need PKR {total_fare:.2f}."

        # Transactional updates
        cursor.execute(
            "UPDATE Users SET WalletBalance = WalletBalance - ? WHERE UserID = ?",
            (total_fare, passenger_id)
        )
        cursor.execute(
            "UPDATE Users SET WalletBalance = WalletBalance + ? WHERE UserID = ?",
            (total_fare, driver_id)
        )
        cursor.execute(
            "UPDATE Rides SET AvailableSeats = AvailableSeats - ? WHERE RideID = ?",
            (seats_to_book, ride_id)
        )
        cursor.execute(
            """
            INSERT INTO Bookings (PassengerID, RideID, SeatsBooked, TotalFare, Status, BookedAt)
            VALUES (?, ?, ?, ?, 'Confirmed', GETDATE())
            """,
            (passenger_id, ride_id, seats_to_book, total_fare)
        )

        conn.commit()
        cursor.close()
        conn.close()
        return True, "Seat booked successfully! Your balance has been updated."

    except Exception as e:
        try:
            conn.rollback()
            conn.close()
        except Exception:
            pass
        return False, f"Transaction aborted: {str(e)}"


def offer_a_ride(driver_id: int, pickup_id: int, dropoff_id: int,
                 dep_time: str, seats: int, fare: float) -> tuple:
    """
    Inserts a new ride offered by a driver.
    FIX: now accepts fare parameter instead of hardcoding 350.00.
    """
    query = """
        INSERT INTO Rides
            (DriverID, PickupLocationID, DropoffLocationID,
             DepartureTime, TotalSeats, AvailableSeats, FarePerSeat, Status)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'Scheduled')
    """
    try:
        conn = get_connection()
        conn.autocommit = False
        cursor = conn.cursor()
        cursor.execute(query, (driver_id, pickup_id, dropoff_id, dep_time, seats, seats, fare))
        conn.commit()
        cursor.close()
        conn.close()
        return True, "Your ride offer has been published to the feed."
    except Exception as e:
        try:
            conn.rollback()
            conn.close()
        except Exception:
            pass
        return False, f"Failed to publish ride: {str(e)}"


def fetch_locations() -> list:
    """Fetches predefined locations from KhpalRideDB."""
    locs = []
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT LocationID, LocationName, City FROM Locations ORDER BY LocationName")
        for row in cursor.fetchall():
            locs.append({"id": row[0], "name": row[1], "city": row[2]})
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error fetching locations: {e}")
    return locs


def fetch_passenger_bookings(passenger_id: int) -> list:
    """Fetches all bookings belonging to a single passenger."""
    query = """
        SELECT b.BookingID, l1.LocationName, l2.LocationName,
               u.Name, b.SeatsBooked, b.TotalFare, b.Status, b.BookedAt
        FROM Bookings b
        JOIN Rides     r  ON b.RideID            = r.RideID
        JOIN Users     u  ON r.DriverID           = u.UserID
        JOIN Locations l1 ON r.PickupLocationID   = l1.LocationID
        JOIN Locations l2 ON r.DropoffLocationID  = l2.LocationID
        WHERE b.PassengerID = ?
        ORDER BY b.BookedAt DESC
    """
    bookings = []
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute(query, (passenger_id,))
        for row in cursor.fetchall():
            bookings.append({
                "booking_id": row[0],
                "pickup":     row[1],
                "dropoff":    row[2],
                "driver":     row[3],
                "seats":      row[4],
                "fare":       float(row[5]),
                "status":     row[6],
                "booked_at":  row[7].strftime("%Y-%m-%d %H:%M"),
            })
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error fetching bookings: {e}")
    return bookings


def fetch_driver_rides(driver_id: int) -> list:
    """Fetches ride logs posted by a driver along with earnings calculations."""
    query = """
        SELECT r.RideID, l1.LocationName, l2.LocationName, r.DepartureTime,
               (r.TotalSeats - r.AvailableSeats)                        AS SeatsBooked,
               ((r.TotalSeats - r.AvailableSeats) * r.FarePerSeat)      AS Earnings,
               r.Status
        FROM Rides r
        JOIN Locations l1 ON r.PickupLocationID  = l1.LocationID
        JOIN Locations l2 ON r.DropoffLocationID = l2.LocationID
        WHERE r.DriverID = ?
        ORDER BY r.DepartureTime DESC
    """
    rides = []
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute(query, (driver_id,))
        for row in cursor.fetchall():
            rides.append({
                "ride_id":      row[0],
                "pickup":       row[1],
                "dropoff":      row[2],
                "departure":    row[3].strftime("%Y-%m-%d %H:%M"),
                "seats_booked": row[4],
                "earnings":     float(row[5]),
                "status":       row[6],
            })
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error fetching driver rides: {e}")
    return rides


def submit_rating(ride_id: int, rater_id: int, ratee_id: int,
                  rating: int, review: str) -> tuple:
    """Inserts a trip rating into KhpalRideDB."""
    query = """
        INSERT INTO Ratings (RideID, RaterID, RateeID, Rating, Review, CreatedAt)
        VALUES (?, ?, ?, ?, ?, GETDATE())
    """
    try:
        conn = get_connection()
        conn.autocommit = False
        cursor = conn.cursor()
        cursor.execute(query, (ride_id, rater_id, ratee_id, rating, review))
        conn.commit()
        cursor.close()
        conn.close()
        return True, "Thank you for your rating feedback!"
    except Exception as e:
        try:
            conn.rollback()
            conn.close()
        except Exception:
            pass
        return False, f"Failed to submit rating: {str(e)}"
