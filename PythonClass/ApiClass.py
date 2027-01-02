
import csv
import datetime
import sqlite3
from pathlib import Path
import sys
import os
import webview



class Api:


    if getattr(sys, "frozen", False): #running as the exe
        data_dir = Path(os.getenv("APPDATA")) / "BudgetAppRoommates"
        data_dir.mkdir(parents=True, exist_ok=True)
        path_db = data_dir / "bank.db"


        
    else: #running from vsc
        path_db = Path(__file__).parent / "bank.db"

    def __init__(self):
        #check if bank.db exists, if not create it and the table

            #if file doenst exist, create bank.db
            
            #opens the database object and cursor object
            db = sqlite3.connect(self.path_db)
            cursor = db.cursor()


            #executes sql from the cursor
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS bank_statements(
            Id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            amount INTEGER,
            name TEXT,
            UNIQUE (date, amount, name)
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS budget(
                Id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                name TEXT NOT NULL,
                amount INTEGER)
                """)
            
            #commit changes, then close db and cursor
            db.commit()
            cursor.close()
            db.close()

        
    def ImportCSVFile(self, fileDate, fileAmount, fileName):
           

        count = 0 #keeps running total of things insterted on this file import
        #opens db and cursor object at start of function
        db = sqlite3.connect(self.path_db)
        cursor = db.cursor()
        #gets a filepath from the user, cleans up quotes and spaces
        #filepath = input("drag and drop your file here, it should give a filepath, or copy paste the filepath here:").strip().strip('"').strip("'")
        filepath = webview.windows[0].create_file_dialog(webview.FileDialog.OPEN, file_types=("CSV files (*.csv)", "Sex File (*.sex)"))
        
        #webview.windows returns a tuple, we so grab just the first one, handle if user cancels too
        if not filepath:
            return "No file selected"
        filepath = filepath[0].strip().strip('"').strip("'")
        #opens the file
        file = open(filepath)
        #gets the content of the file
        contents = csv.reader(file)
        #gets the rows it needs, not the ones it doenst
        for row in contents:

            try:
                #makes it so i convert all the dates from 01/01/2026
                #double datetime becuase its calling the datetime module and the datetime class within it, so its datetime.datetime
                iso_date = datetime.datetime.strptime(row[int(fileDate)-1], "%m/%d/%Y").date().isoformat()

            except (ValueError, IndexError):
                continue #go to next row if the date is not in the right format or if the column number is out of range

            #sets rows to be variables for inserting them
            amount = row[int(fileAmount)-1]
            name = row[int(fileName)-1]
            #executes the sql to insert it all into the database
            cursor.execute(
                "INSERT OR IGNORE INTO bank_statements (date, amount, name) VALUES(?,?,?)",
                (iso_date, amount, name)
            )
            #or IGNORE to make it ignore warnings when it is a dup.

            #keeps a running total of how many were inserted this instance
            count += cursor.rowcount

        #closes the file
        file.close()
        #Commit chagnes, then close db and cursor
        db.commit()

        cursor.close()
        db.close()
        #returns the number of rows that were inserted into the database, 0 if it worked but none inserted becuase overlap        
        return count

        #pull an sql quiriey that returns the sum of all the expenses between 2 dates
    def runningTotal(self, start_date, end_date=None):
        db = sqlite3.connect(self.path_db)
        cursor = db.cursor()
        #if a end date is not provided, make it today
        if(end_date == None):
            end_date = datetime.date.today() 

        #makes both of them the right format YYYY-MM-DD
        end_date = end_date.isoformat()
        start_date = start_date.isoformat()
        #sql to get all statements between the 2 dates, 

        #make sure i have the right amounts when i call the function 
        cursor.execute(
            "SELECT SUM(amount) FROM bank_statements WHERE date BETWEEN ? AND ?",
            (start_date, end_date)
        )
        rows = cursor.fetchone()
        #print(rows)
    
    def getLastEntries(self, start_date, end_date):
        db = sqlite3.connect(self.path_db)
        
        db.row_factory = sqlite3.Row #makes each row act like a dict
        
        cursor = db.cursor()

        #makes both of them the right format YYYY-MM-DD
        start_date = datetime.date.fromisoformat(str(start_date)).isoformat()

        #make sure i have the right amounts when i call the function 
        rows = db.execute(
            "SELECT * FROM bank_statements "
            "WHERE date BETWEEN ? AND ? ORDER BY date DESC",
            (start_date, end_date),
        ).fetchall()

        cursor.close()
        db.close()

        return [dict(r) for r in rows]

    def getMonthSummary(self, start_date, end_date):
        db = sqlite3.connect(self.path_db)
        try:
            row = db.execute(
                """SELECT
                    COALESCE(SUM(amount), 0),
                    COALESCE(SUM(CASE WHEN amount > 0 THEN amount END), 0),
                    COALESCE(SUM(CASE WHEN amount < 0 THEN amount END), 0),
                    COUNT(*)
                FROM bank_statements
                WHERE date BETWEEN ? AND ?""",
                (start_date, end_date),
            ).fetchone()
            return {"net": row[0], "income": row[1], "spending": row[2], "count": row[3]}
        finally:
            db.close()

    def getRecentTransactions(self, limit=6):
        db = sqlite3.connect(self.path_db)
        db.row_factory = sqlite3.Row
        try:
            rows = db.execute(
                "SELECT * FROM bank_statements ORDER BY date DESC, Id DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            db.close()

    def getTopSpending(self, start_date, end_date, limit=5):
        db = sqlite3.connect(self.path_db)
        try:
            rows = db.execute(
                """SELECT name, SUM(amount) AS total
                FROM bank_statements
                WHERE amount < 0 AND date BETWEEN ? AND ?
                GROUP BY name
                ORDER BY total ASC
                LIMIT ?""",
                (start_date, end_date, limit),
            ).fetchall()
            return [{"name": r[0], "total": r[1]} for r in rows]
        finally:
            db.close()

    def DeleteTransaction(self, transaction_id):
        conn = sqlite3.connect(self.path_db)
        with conn:  # commits the delete
            conn.execute("DELETE FROM bank_statements WHERE id = ?", (transaction_id,))
        conn.close()

    def addBudgetItem(self, item_type, name, amount):
        conn = sqlite3.connect(self.path_db)
        with conn:
            conn.execute(
                "INSERT INTO budget (type, name, amount) VALUES (?, ?, ?)",
                (item_type, name, amount),
            )
        conn.close()
    def getBudgetItems(self):
        conn = sqlite3.connect(self.path_db)
        conn.row_factory = sqlite3.Row
        try:
            rows = conn.execute("SELECT * FROM budget").fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()
    def deleteBudgetItem(self, item_id):
        conn = sqlite3.connect(self.path_db)
        with conn:
            conn.execute("DELETE FROM budget WHERE id = ?", (item_id,))
        conn.close()

    def testing(self):
        return "hello world, this is in python"

