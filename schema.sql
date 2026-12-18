CREATE TABLE holidays(day TEXT PRIMARY KEY, label TEXT NOT NULL);
INSERT INTO holidays VALUES ('2027-01-01','New Year closure'), ('2027-12-24','Winter closure');

CREATE TABLE coverage(
    site TEXT NOT NULL, topic TEXT NOT NULL,
    slot INTEGER NOT NULL CHECK(slot IN (0,1)), team TEXT NOT NULL,
    PRIMARY KEY(site,topic,slot)
);
-- 1 = odd months, 0 = even months. Grove / Access / even is intentionally missing.
INSERT INTO coverage VALUES
('Harbor','Network',1,'Beacon team'), ('Harbor','Network',0,'Summit team'),
('Harbor','Access',1,'Linden team'), ('Harbor','Access',0,'Elm team'),
('Grove','Network',1,'Delta team'), ('Grove','Network',0,'Cove team'),
('Grove','Access',1,'Atlas team');

CREATE TABLE log(id INTEGER PRIMARY KEY, stamp TEXT, site TEXT, topic TEXT, impact TEXT, target TEXT);

CREATE TABLE clinics(name TEXT PRIMARY KEY, address TEXT, phone TEXT);
INSERT INTO clinics VALUES ('Harbor','10 Sample Lane','202-555-0101'),('Grove','20 Example Way','202-555-0102');
CREATE TABLE shifts(clinic TEXT, start TEXT, stop TEXT, priority INTEGER, provider TEXT, phone TEXT,
 PRIMARY KEY(clinic,start,priority), CHECK(start < stop));
INSERT INTO shifts VALUES
 ('Harbor','2027-01-01 00:00','2027-01-11 08:00',1,'Dr. Vale','202-555-0111'),
 ('Harbor','2027-01-11 08:00','2028-01-01 00:00',1,'Dr. Reed','202-555-0112'),
 ('Harbor','2027-01-01 00:00','2028-01-01 00:00',2,'Dr. Lake','202-555-0113'),
 ('Grove','2027-01-01 00:00','2027-02-01 00:00',1,'Dr. Bay','202-555-0114');
CREATE TABLE messages(id INTEGER PRIMARY KEY, summary TEXT);
