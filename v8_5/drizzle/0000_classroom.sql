CREATE TABLE IF NOT EXISTS owner (singleton INTEGER PRIMARY KEY CHECK(singleton=1), uid TEXT NOT NULL);
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS classes (id TEXT PRIMARY KEY, owner TEXT NOT NULL, title TEXT NOT NULL, code TEXT NOT NULL UNIQUE, created TEXT NOT NULL);
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS members (class_id TEXT NOT NULL REFERENCES classes(id), uid TEXT NOT NULL, alias TEXT NOT NULL, PRIMARY KEY(class_id,uid));
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS assignments (id TEXT PRIMARY KEY,class_id TEXT NOT NULL REFERENCES classes(id),title TEXT NOT NULL,prompt TEXT NOT NULL,lang TEXT NOT NULL,expected TEXT NOT NULL,starter TEXT NOT NULL,created TEXT NOT NULL);
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS submissions (id TEXT PRIMARY KEY,assignment_id TEXT NOT NULL REFERENCES assignments(id),uid TEXT NOT NULL,source TEXT NOT NULL,evidence TEXT NOT NULL,created TEXT NOT NULL,score REAL,feedback TEXT,reviewed TEXT);
--> statement-breakpoint
CREATE INDEX IF NOT EXISTS submission_assignment_uid ON submissions(assignment_id,uid);
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS audit (id TEXT PRIMARY KEY,actor TEXT NOT NULL,action TEXT NOT NULL,target TEXT NOT NULL,created TEXT NOT NULL);
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS ai_quota (uid TEXT NOT NULL, day TEXT NOT NULL, count INTEGER NOT NULL, PRIMARY KEY(uid,day));
