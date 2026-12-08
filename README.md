# EkmonSpaceTraders

## About:

This is a client for the SpaceTraders API game. Documentation for the game can be found at https://spacetraders.io/ 

## Before you begin:

Use requirements.txt to ensure you have all the python packages you need.

This project saves data to a PostgreSQL database. PostgreSQL or PGAdmin should be installed on the machine running this python code, and pg_dump must be available in PATH in order to save backups. If pg_dump is not available in PATH, this program will try some other common locations, but may not be able to save historical data.


## Usage:

This repository stores information in a PostgreSQL database. A future commit will include instructions on creating the database schema. You will need to add your account token and email to the account table after creating the database. 
You can provide an existing token (or tokens) to the ID table. You can create new agents by running Reset_Procedure.py, making sure to modify it first to reflect your desired username and faction.

After each reset, old data is saved to the old_data folder. Make this folder before you run Reset_Procedure.py.
Also set your own information throughout __SECRETS.py.

After creating or adding your agent info, run Startup_Procedure.py to add information about every system and waypoint to the database. The startup procedure will also start making profitable trades with your command ship!

Once the startup procedure has completed, you can run main.py. Be sure to watch the console output, as sometimes it will inform you that the program needs to restart for the sake of running newly-purchased ships!

Alternatively, run looping_main.py in order to automatically handle server resets, archival of old data, new agent creation, and initiation of the main game loop.

## Known Issues:

Occasionally the code will exit with exit code (0xC0000005) or (0xC0000374). I have no idea why this happens, but I'm 
looking into it.

When pyodbc looses connection to the database, the program crashes and does not save any of the failed insert or update commands. 
If sell transactions fail to write to the database, this has a downstream effect of causing the agent to run out of credits.

looping_main.py currently fails to properly loop at the end of a (weekly) server reset. 
It does automatically check if the current agent information is valid, and resets invalid users on startup.