CREATE TABLE IF NOT EXISTS daily_cases (
    date DATE,
    location VARCHAR(100),
    total_cases INT,
    new_cases INT,
    total_deaths INT,
    new_deaths INT,
    PRIMARY KEY (date, location)
);
