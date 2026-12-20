CREATE TABLE customer(customerid INTEGER PRIMARY KEY, name TEXT NOT NULL, age INTEGER NOT NULL CHECK(age BETWEEN 1 AND 100), age_group TEXT NOT NULL, country TEXT NOT NULL);
CREATE TABLE calendar(date TEXT PRIMARY KEY, month TEXT NOT NULL, quarter TEXT NOT NULL);
CREATE TABLE purchase(customerid INTEGER PRIMARY KEY REFERENCES customer(customerid), date TEXT NOT NULL REFERENCES calendar(date), cents INTEGER NOT NULL CHECK(cents BETWEEN 1 AND 500000), purchase_category TEXT NOT NULL);
CREATE VIEW analytics AS SELECT customerid,name,age,country,age_group,date,month,quarter,cents/100.0 AS purchaseamount,purchase_category FROM purchase JOIN customer USING(customerid) JOIN calendar USING(date);
