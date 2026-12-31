#create tables
#pull data from csv file
#splice it into data tables
#sql quirry to get things?, monthy spendings, budget things, etc. 

import os
import csv
import sqlite3
import customtkinter as tk
import tkinter
from customtkinter import filedialog
from pathlib import Path
from datetime import date
from datetime import datetime

path_db = Path(__file__).parent / "bank.db"



def ImportCSVFile():
    #opens db and cursor object at start of function
    db = sqlite3.connect(path_db)
    cursor = db.cursor()
    #gets a filepath from the user, cleans up quotes and spaces
     #filepath = input("drag and drop your file here, it should give a filepath, or copy paste the filepath here:").strip().strip('"').strip("'")
    filepath = filedialog.askopenfilename(title="Select a CSV file", filetypes=[("CSV", ".csv"), ("Sex File", ".sex")])
    #opens the file
    file = open(filepath)
    #gets the content of the file
    contents = csv.reader(file)
    #gets the rows it needs, not the ones it doenst
    for row in contents:
        #makes it so i convert all the dates from 01/01/2026
        iso_date = datetime.strptime(row[0], "%m/%d/%Y").date().isoformat()
        #sets rows to be variables for inserting them
        amount = row[1]
        name = row[3]
        #executes the sql to insert it all into the database
        cursor.execute(
            "INSERT OR IGNORE INTO bank_statements (date, amount, name) VALUES(?,?,?)",
            (iso_date, amount, name)
        )
        #or IGNORE to make it ignore warnings when it is a dup.
    
     

    #closes the file
    file.close()
    #Commit chagnes, then close db and cursor
    db.commit()
    cursor.close()
    db.close()



#pull an sql quiriey that returns the sum of all the expenses between 2 dates
def runningTotal(start_date, end_date=None):
    
    #if a end date is not provided, make it today
    if(end_date == None):
        end_date = date.today() 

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






#forces this path so it isnt place in app data, its placed in this folder with the stuff
path_db = Path(__file__).parent / "bank.db"

#if file doenst exist, create bank.db
db = sqlite3.connect(path_db)

cursor = db.cursor()



cursor.execute("""
CREATE TABLE IF NOT EXISTS bank_statements(
Id INTEGER PRIMARY KEY AUTOINCREMENT,
date TEXT NOT NULL,
amount INTEGER,
name TEXT,
UNIQUE (date, amount, name)
)

""")



#the UNIQUE line, prevents duplicates. However, if I buy something from the exact same spot, at the same day, same cost. it will get ignored. 
user_response = input("do you want to add data to the database? (yes/no)")
if user_response[0] == 'y':
    #add a file
    ImportCSVFile()
else:
    print("Not adding a file!")

#prompts the user for a date to run the running total function
input_date = input("Put a date you want to add all of your transactions, from the day you put to today (HAS TO BE IN YYYY-MM-DD FORMAT): ")
runningTotal(date.fromisoformat(input_date))






