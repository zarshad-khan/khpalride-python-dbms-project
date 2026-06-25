-- ============================================================
-- KhpalRide - Complete Database Setup Script
-- Run this entire file in SSMS once, in order.
-- Target Server: SQL Server 2019+ / Express
-- ============================================================

-- ============================================================
-- SECTION 1: Create Database
-- ============================================================

USE master;
GO

IF EXISTS (SELECT name FROM sys.databases WHERE name = 'KhpalRideDB')
BEGIN
    ALTER DATABASE KhpalRideDB SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE KhpalRideDB;
END
GO

CREATE DATABASE KhpalRideDB;
GO

USE KhpalRideDB;
GO

-- ============================================================
-- SECTION 2: Create Tables
-- ============================================================

-- Users table (Passengers and Drivers share this table, role field differentiates)
CREATE TABLE Users (
    UserID        INT IDENTITY(1,1) PRIMARY KEY,
    Name          NVARCHAR(100)  NOT NULL,
    Email         NVARCHAR(150)  NOT NULL UNIQUE,
    PhoneNumber   NVARCHAR(20)   NOT NULL,
    PasswordHash  NVARCHAR(255)  NOT NULL,
    Role          NVARCHAR(20)   NOT NULL CHECK (Role IN ('Passenger', 'Driver')),
    WalletBalance DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
    CreatedAt     DATETIME       NOT NULL DEFAULT GETDATE()
);
GO

-- Locations (pickup/dropoff points)
CREATE TABLE Locations (
    LocationID   INT IDENTITY(1,1) PRIMARY KEY,
    LocationName NVARCHAR(150) NOT NULL,
    City         NVARCHAR(100) NOT NULL,
    Latitude     DECIMAL(9,6)  NULL,
    Longitude    DECIMAL(9,6)  NULL
);
GO

-- Rides offered by drivers
CREATE TABLE Rides (
    RideID            INT IDENTITY(1,1) PRIMARY KEY,
    DriverID          INT            NOT NULL REFERENCES Users(UserID),
    PickupLocationID  INT            NOT NULL REFERENCES Locations(LocationID),
    DropoffLocationID INT            NOT NULL REFERENCES Locations(LocationID),
    DepartureTime     DATETIME       NOT NULL,
    TotalSeats        INT            NOT NULL CHECK (TotalSeats BETWEEN 1 AND 8),
    AvailableSeats    INT            NOT NULL CHECK (AvailableSeats >= 0),
    FarePerSeat       DECIMAL(10,2)  NOT NULL CHECK (FarePerSeat > 0),
    Status            NVARCHAR(20)   NOT NULL DEFAULT 'Scheduled'
                      CHECK (Status IN ('Scheduled','Ongoing','Completed','Cancelled')),
    CreatedAt         DATETIME       NOT NULL DEFAULT GETDATE()
);
GO

-- Bookings made by passengers
CREATE TABLE Bookings (
    BookingID   INT IDENTITY(1,1) PRIMARY KEY,
    PassengerID INT            NOT NULL REFERENCES Users(UserID),
    RideID      INT            NOT NULL REFERENCES Rides(RideID),
    SeatsBooked INT            NOT NULL DEFAULT 1 CHECK (SeatsBooked >= 1),
    TotalFare   DECIMAL(10,2)  NOT NULL,
    Status      NVARCHAR(20)   NOT NULL DEFAULT 'Confirmed'
                CHECK (Status IN ('Confirmed','Cancelled','Completed')),
    BookedAt    DATETIME       NOT NULL DEFAULT GETDATE()
);
GO

-- Ratings submitted after trips
CREATE TABLE Ratings (
    RatingID  INT IDENTITY(1,1) PRIMARY KEY,
    RideID    INT          NOT NULL REFERENCES Rides(RideID),
    RaterID   INT          NOT NULL REFERENCES Users(UserID),
    RateeID   INT          NOT NULL REFERENCES Users(UserID),
    Rating    INT          NOT NULL CHECK (Rating BETWEEN 1 AND 5),
    Review    NVARCHAR(500) NULL,
    CreatedAt DATETIME     NOT NULL DEFAULT GETDATE()
);
GO

-- ============================================================
-- SECTION 3: Seed Sample Data
-- ============================================================

-- Seed Locations (Islamabad / Rawalpindi)
INSERT INTO Locations (LocationName, City, Latitude, Longitude) VALUES
('Blue Area',            'Islamabad',  33.7215, 73.0433),
('F-7 Markaz',           'Islamabad',  33.7180, 73.0479),
('F-10 Markaz',          'Islamabad',  33.7060, 73.0222),
('G-9 Markaz',           'Islamabad',  33.6938, 73.0552),
('G-11 Markaz',          'Islamabad',  33.6840, 73.0185),
('H-8 Islamabad',        'Islamabad',  33.6750, 73.0630),
('Pakistan Secretariat', 'Islamabad',  33.7295, 73.0931),
('PIMS Hospital',        'Islamabad',  33.7139, 73.0648),
('Centaurus Mall',       'Islamabad',  33.7080, 73.0500),
('NUML University',      'Islamabad',  33.6760, 73.0560),
('Saddar Rawalpindi',    'Rawalpindi', 33.5973, 73.0479),
('Faizabad Interchange', 'Rawalpindi', 33.6800, 73.0670),
('Murree Road',          'Rawalpindi', 33.6100, 73.0600),
('Rawalpindi Railway Station', 'Rawalpindi', 33.5963, 73.0590),
('Committee Chowk',      'Rawalpindi', 33.5921, 73.0432),
('Bahria Town Phase 7',  'Rawalpindi', 33.5310, 73.1260),
('DHA Phase 2',          'Rawalpindi', 33.5650, 73.1090),
('Westridge',            'Rawalpindi', 33.6046, 73.0264),
('Chakklala Scheme 3',   'Rawalpindi', 33.6190, 73.0950),
('Airport Road Islamabad','Islamabad', 33.6138, 73.0990);
GO

-- Seed Sample Users (password stored as plain text for demo — register via app for real use)
INSERT INTO Users (Name, Email, PhoneNumber, PasswordHash, Role, WalletBalance) VALUES
('Ali Hassan',      'ali@example.com',     '0300-1234567', 'demo1234', 'Driver',    15000.00),
('Sara Ahmed',      'sara@example.com',    '0301-2345678', 'demo1234', 'Passenger',  8000.00),
('Usman Khan',      'usman@example.com',   '0302-3456789', 'demo1234', 'Driver',    12000.00),
('Fatima Malik',    'fatima@example.com',  '0303-4567890', 'demo1234', 'Passenger',  5000.00),
('Bilal Chaudhry',  'bilal@example.com',   '0304-5678901', 'demo1234', 'Driver',    20000.00),
('Ayesha Siddiqui', 'ayesha@example.com',  '0305-6789012', 'demo1234', 'Passenger',  6500.00);
GO

-- Seed Sample Rides (departure times set in the future from June 2026)
INSERT INTO Rides (DriverID, PickupLocationID, DropoffLocationID, DepartureTime, TotalSeats, AvailableSeats, FarePerSeat, Status) VALUES
(1,  1,  11, '2026-06-25 08:00', 4, 4, 350.00, 'Scheduled'),
(1,  2,  12, '2026-06-25 09:00', 3, 3, 300.00, 'Scheduled'),
(3,  11,  1, '2026-06-25 07:30', 4, 4, 350.00, 'Scheduled'),
(3,   4,  6, '2026-06-25 10:00', 2, 2, 250.00, 'Scheduled'),
(5,  14,  7, '2026-06-25 08:30', 4, 4, 400.00, 'Scheduled'),
(5,   9, 16, '2026-06-26 07:00', 3, 3, 500.00, 'Scheduled'),
(1,   3,  8, '2026-06-26 09:30', 4, 4, 320.00, 'Scheduled'),
(3,  20, 15, '2026-06-26 08:00', 2, 2, 280.00, 'Scheduled');
GO

-- ============================================================
-- SECTION 4: Views
-- ============================================================

-- View: Available rides feed
CREATE OR ALTER VIEW vw_AvailableRides AS
SELECT
    r.RideID,
    u.Name          AS DriverName,
    l1.LocationName AS PickupLocation,
    l2.LocationName AS DropoffLocation,
    r.DepartureTime,
    r.AvailableSeats,
    r.FarePerSeat,
    r.Status
FROM Rides r
JOIN Users     u  ON r.DriverID          = u.UserID
JOIN Locations l1 ON r.PickupLocationID  = l1.LocationID
JOIN Locations l2 ON r.DropoffLocationID = l2.LocationID
WHERE r.Status = 'Scheduled'
  AND r.AvailableSeats > 0
  AND r.DepartureTime > GETDATE();
GO

-- View: Booking history with full details
CREATE OR ALTER VIEW vw_BookingDetails AS
SELECT
    b.BookingID,
    u_p.Name        AS PassengerName,
    u_d.Name        AS DriverName,
    l1.LocationName AS PickupLocation,
    l2.LocationName AS DropoffLocation,
    b.SeatsBooked,
    b.TotalFare,
    b.Status        AS BookingStatus,
    b.BookedAt,
    r.DepartureTime
FROM Bookings  b
JOIN Rides     r   ON b.RideID            = r.RideID
JOIN Users     u_p ON b.PassengerID       = u_p.UserID
JOIN Users     u_d ON r.DriverID          = u_d.UserID
JOIN Locations l1  ON r.PickupLocationID  = l1.LocationID
JOIN Locations l2  ON r.DropoffLocationID = l2.LocationID;
GO

-- View: Driver earnings summary
CREATE OR ALTER VIEW vw_DriverEarnings AS
SELECT
    r.DriverID,
    u.Name                                              AS DriverName,
    r.RideID,
    l1.LocationName                                     AS PickupLocation,
    l2.LocationName                                     AS DropoffLocation,
    r.DepartureTime,
    (r.TotalSeats - r.AvailableSeats)                   AS SeatsBooked,
    ((r.TotalSeats - r.AvailableSeats) * r.FarePerSeat) AS TotalEarnings,
    r.Status
FROM Rides r
JOIN Users     u  ON r.DriverID          = u.UserID
JOIN Locations l1 ON r.PickupLocationID  = l1.LocationID
JOIN Locations l2 ON r.DropoffLocationID = l2.LocationID;
GO

-- View: Average ratings per user
CREATE OR ALTER VIEW vw_UserRatings AS
SELECT
    u.UserID,
    u.Name,
    u.Role,
    COUNT(rat.RatingID)  AS TotalRatings,
    AVG(CAST(rat.Rating AS DECIMAL(3,2))) AS AverageRating
FROM Users u
LEFT JOIN Ratings rat ON u.UserID = rat.RateeID
GROUP BY u.UserID, u.Name, u.Role;
GO

-- ============================================================
-- SECTION 5: Stored Procedures
-- ============================================================

-- Procedure: Book a seat (full transactional booking)
CREATE OR ALTER PROCEDURE sp_BookSeat
    @RideID      INT,
    @PassengerID INT,
    @SeatsToBook INT = 1
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRANSACTION;
    BEGIN TRY
        DECLARE @DriverID       INT;
        DECLARE @FarePerSeat    DECIMAL(10,2);
        DECLARE @AvailableSeats INT;
        DECLARE @TotalFare      DECIMAL(10,2);
        DECLARE @PassBalance    DECIMAL(10,2);

        SELECT @DriverID = DriverID, @FarePerSeat = FarePerSeat, @AvailableSeats = AvailableSeats
        FROM Rides WHERE RideID = @RideID;

        IF @AvailableSeats < @SeatsToBook
        BEGIN
            ROLLBACK; PRINT 'Not enough seats.'; RETURN;
        END

        SET @TotalFare = @FarePerSeat * @SeatsToBook;

        SELECT @PassBalance = WalletBalance FROM Users WHERE UserID = @PassengerID;

        IF @PassBalance < @TotalFare
        BEGIN
            ROLLBACK; PRINT 'Insufficient balance.'; RETURN;
        END

        UPDATE Users SET WalletBalance = WalletBalance - @TotalFare WHERE UserID = @PassengerID;
        UPDATE Users SET WalletBalance = WalletBalance + @TotalFare WHERE UserID = @DriverID;
        UPDATE Rides SET AvailableSeats = AvailableSeats - @SeatsToBook WHERE RideID = @RideID;

        INSERT INTO Bookings (PassengerID, RideID, SeatsBooked, TotalFare, Status, BookedAt)
        VALUES (@PassengerID, @RideID, @SeatsToBook, @TotalFare, 'Confirmed', GETDATE());

        COMMIT;
        PRINT 'Booking confirmed successfully.';
    END TRY
    BEGIN CATCH
        ROLLBACK;
        PRINT 'Error: ' + ERROR_MESSAGE();
    END CATCH
END;
GO

-- Procedure: Offer a new ride
CREATE OR ALTER PROCEDURE sp_OfferRide
    @DriverID    INT,
    @PickupID    INT,
    @DropoffID   INT,
    @DepTime     DATETIME,
    @Seats       INT,
    @Fare        DECIMAL(10,2)
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO Rides (DriverID, PickupLocationID, DropoffLocationID,
                       DepartureTime, TotalSeats, AvailableSeats, FarePerSeat, Status)
    VALUES (@DriverID, @PickupID, @DropoffID, @DepTime, @Seats, @Seats, @Fare, 'Scheduled');
    PRINT 'Ride published.';
END;
GO

-- Procedure: Submit a rating
CREATE OR ALTER PROCEDURE sp_SubmitRating
    @RideID   INT,
    @RaterID  INT,
    @RateeID  INT,
    @Rating   INT,
    @Review   NVARCHAR(500) = NULL
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO Ratings (RideID, RaterID, RateeID, Rating, Review, CreatedAt)
    VALUES (@RideID, @RaterID, @RateeID, @Rating, @Review, GETDATE());
    PRINT 'Rating submitted.';
END;
GO

-- ============================================================
-- SECTION 6: Triggers
-- ============================================================

-- Trigger: Auto-complete ride when all seats are booked
CREATE OR ALTER TRIGGER trg_AutoCompleteRide
ON Rides
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE Rides
    SET Status = 'Completed'
    FROM Rides r
    JOIN inserted i ON r.RideID = i.RideID
    WHERE r.AvailableSeats = 0
      AND r.Status = 'Scheduled';
END;
GO

-- Trigger: Prevent double-booking same ride
CREATE OR ALTER TRIGGER trg_PreventDuplicateBooking
ON Bookings
INSTEAD OF INSERT
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (
        SELECT 1 FROM Bookings b
        JOIN inserted i ON b.RideID = i.RideID AND b.PassengerID = i.PassengerID
        WHERE b.Status = 'Confirmed'
    )
    BEGIN
        RAISERROR('You already have a confirmed booking for this ride.', 16, 1);
        RETURN;
    END
    INSERT INTO Bookings (PassengerID, RideID, SeatsBooked, TotalFare, Status, BookedAt)
    SELECT PassengerID, RideID, SeatsBooked, TotalFare, Status, BookedAt FROM inserted;
END;
GO

-- ============================================================
-- SECTION 7: Cursor — Top Rated Drivers Report
-- ============================================================

DECLARE @DriverName   NVARCHAR(100);
DECLARE @AvgRating    DECIMAL(4,2);
DECLARE @TotalRatings INT;

PRINT '========================================';
PRINT ' KhpalRide — Top Rated Drivers Report';
PRINT '========================================';

DECLARE driver_cursor CURSOR FOR
    SELECT u.Name, AVG(CAST(r.Rating AS DECIMAL(4,2))), COUNT(r.RatingID)
    FROM Users u
    JOIN Ratings r ON u.UserID = r.RateeID
    WHERE u.Role = 'Driver'
    GROUP BY u.UserID, u.Name
    HAVING COUNT(r.RatingID) > 0
    ORDER BY AVG(CAST(r.Rating AS DECIMAL(4,2))) DESC;

OPEN driver_cursor;
FETCH NEXT FROM driver_cursor INTO @DriverName, @AvgRating, @TotalRatings;

WHILE @@FETCH_STATUS = 0
BEGIN
    PRINT 'Driver: ' + @DriverName +
          ' | Avg Rating: ' + CAST(@AvgRating AS NVARCHAR) +
          ' | Total Reviews: ' + CAST(@TotalRatings AS NVARCHAR);
    FETCH NEXT FROM driver_cursor INTO @DriverName, @AvgRating, @TotalRatings;
END

CLOSE driver_cursor;
DEALLOCATE driver_cursor;
GO

-- ============================================================
-- SECTION 8: Verification Queries (run to confirm setup)
-- ============================================================

-- Verify tables created
SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE';

-- Verify locations seeded
SELECT LocationID, LocationName, City FROM Locations ORDER BY LocationName;

-- Verify sample users
SELECT UserID, Name, Email, Role, WalletBalance FROM Users;

-- Verify sample rides
SELECT r.RideID, u.Name AS Driver, l1.LocationName AS Pickup,
       l2.LocationName AS Dropoff, r.DepartureTime, r.AvailableSeats,
       r.FarePerSeat, r.Status
FROM Rides r
JOIN Users u ON r.DriverID = u.UserID
JOIN Locations l1 ON r.PickupLocationID = l1.LocationID
JOIN Locations l2 ON r.DropoffLocationID = l2.LocationID;

-- Verify views
SELECT TOP 5 * FROM vw_AvailableRides;
SELECT TOP 5 * FROM vw_DriverEarnings;
GO

PRINT 'KhpalRideDB setup complete. All tables, views, procedures, and triggers are ready.';
GO
