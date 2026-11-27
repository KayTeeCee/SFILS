# Documentation

## Steps to replicate this setup.
1. Install MongoDB Community Server and Compass. MongoDB should be running at "localhost:27017". You can use Compass to connect to this address to see if it's running.
2. Install Python and the MongoDB driver with "pip install pymongo".
3. Download and convert the dataset into a CSV UTF-8.
4. Load the data by running "import_data.py" in your Python application and entering the CSV file path. 
5. Launch the app with "python main.py". You can also run the example queries with "python queries.py".

## File information
import_data.py - Imports the CSV data into the MongoDB database. Splits the original CSV into four collections of patrons, patron_activity, libraries, and patron_types for efficiency.
It also cleans the data and creates indexes for faster access.

main.py - Basic user interface that connects to our database to view library stats and update notification preferences. 

queries.py - Runs queries that output the full stats by age range as well as total checkouts by patron type in descending order.

## Performance
When importing the data, it took on average 8.21 seconds. The age range query took on average 1.72 seconds.
