# %% [markdown]
# # Explore here
# 
# It's recommended to use this notebook for exploration purposes.

# %%
import os
from bs4 import BeautifulSoup
import requests
import time
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd



# %%
explore_url = "https://en.wikipedia.org/wiki/List_of_most-streamed_songs_on_Spotify"
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}

response = requests.get(explore_url, headers= headers)
if response.status_code == 200:
    print(f"The request was executed correctly. Status: {response.status_code}")
    with open("List_of_most-streamed_songs_on_Spotify.html", "wb") as dataset:
        dataset.write(response.content)
    soup = BeautifulSoup(response.text, "html.parser")
else:
    print(f"There might be a problem. Status Code: {response.status_code}")
print(response)



# %%
# How many tables are present in the URL
num_tables = pd.read_html(response.text)
print(f"There are {len(num_tables)} tables")

# %%
import io
from io import StringIO
# How many tables are present in the URL
data_file = io.StringIO(response.text)

tables = pd.read_html(data_file)
print(f"There are {len(tables)} tables")


print(tables) # Testing printing any random table with index
tables[4]

# %%
# Table title with heading h2
table_title_h2 = soup.find_all("div", class_ = "mw-heading mw-heading2")
for title in table_title_h2:
    print(title.h2.text)
 

# %%
# Table title with heading h3
table_title_h3 = soup.find_all("div", class_ = "mw-heading mw-heading3")
for title in table_title_h3:
    print(title.h3.text)

# %%
# Table title with heading h4
table_title_h4 = soup.find_all("div", class_ = "mw-heading mw-heading4")
for title in table_title_h4:
    print(title.h4.text)

# %%
search_term = input("Please insert a very popular song: ") # This will allow to populate a song from the wiki and to search for any table that contains that song
table_found = "No"
output_table = None
for i in range(len(tables)):
    df = tables[i]
    df_content_string = df.to_string() 
    if search_term.lower() in df_content_string.lower():
        print(f"YEAH, I have found the table in position {i}!")
        output_table = df
        table_found = "yes"
        print(output_table)
        break # Stop searching once found

if table_found == "No":
    print("Man, there is no table for that song or check if the name is correct!")

        

# %%
import re
import numpy as np
# I would like to work with the table that containg "All I want for Christmas is you"
# Saves a copy of the df table in position 4
table_copy = output_table.copy()
pattern = r'("[^"]*").*'
lst_fixed = []
for value in table_copy["Song[114]"]:
    clean_text = re.sub(pattern, r'\1', value)
    lst_fixed.append(clean_text)
serie = pd.Series(lst_fixed)
table_copy["Song[114]"] = serie
print(table_copy)


# %%
# Format the column with dates to format YYYY-MM-DD
table_copy["Release date"] = pd.to_datetime(table_copy["Release date"], yearfirst= True)
table_copy["Issue date"] = pd.to_datetime(table_copy["Issue date"], yearfirst= True)
print(table_copy)

# %%
# Store the data in SQL
import sqlite3
conn = sqlite3.connect("Spotify streaming records.db") # Connect to the database as it does not exist

try:
    table_copy.to_sql("number_one_songs", con= conn, if_exists= "replace", index= False)
    print(f"The table have been successfully connected to the database")
except:
    print(f"An error has occured while creating the databse")

# %%
# create the cursor object for database connection and perform actions/commands
cursor = conn.cursor()

cursor.execute("SELECT * FROM number_one_songs")
cursor_df = pd.read_sql("SELECT * FROM number_one_songs", conn)
conn.commit
conn.close
cursor_df


# %%
# Visual Analysis
import matplotlib.pyplot as plt
import seaborn as sns
# Top 10 songs with several weeks as number on
cursor_df = pd.read_sql('SELECT * FROM number_one_songs ORDER BY "Wks" desc LIMIT 10', conn)
plt.figure(figsize = (10, 5))
sns.barplot(data= cursor_df, x= "Wks.", y= "Song[114]", orient= 'h')

plt.title("List of number-one songs on Spotify")
plt.show()




