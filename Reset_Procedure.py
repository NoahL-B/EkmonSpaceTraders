import datetime as dt
import os
import pathlib
import shutil
import threading
import time
import subprocess

from __SHARED import get_cursor, postgres_server, postgres_username, postgres_password, postgres_db_name
from __SECRETS import UNAME
import api_requests.raw_api_requests as rar

cursor = get_cursor()


TARGET_UNAME = UNAME
STARTING_FACTION = "VOID"

# all_factions = ["COSMIC",   "VOID",     "GALACTIC", "QUANTUM",  "DOMINION",
#                "ASTRO",    "CORSAIRS", "OBSIDIAN", "AEGIS",    "UNITED",
#                "SOLITARY", "COBALT",   "OMEGA",    "ECHO",     "LORDS",
#                "CULT",     "ANCIENTS", "SHADOW",   "ETHEREAL"              ]


def get_weekly_folder():
    UTC_NOW = dt.datetime.now(dt.timezone.utc)

    folder_name = str(UTC_NOW.month) + "-"
    folder_name += str(UTC_NOW.day) + "-"
    folder_name += str(UTC_NOW.year) + "--"
    folder_name += str(UTC_NOW.hour) + "-"
    folder_name += str(UTC_NOW.minute) + "-"
    folder_name += str(UTC_NOW.second)
    return folder_name


def get_base_folder():
    return pathlib.Path.cwd()


def copy_old_data():
    base_path = get_base_folder()
    old_data_path = base_path.joinpath("old_data")
    weekly_folder_path = old_data_path.joinpath(get_weekly_folder())
    pathlib.Path.mkdir(weekly_folder_path)
    old_db_path = weekly_folder_path.joinpath("SpaceTradersDatabase.dump")
    # old_db = os.path.join(base_path, "SpaceTradersDatabase.accdb")
    # shutil.copy(old_db, weekly_folder_path)


    # try to find pg_dump in PATH
    pg_dump_exe = shutil.which("pg_dump")

    # try to find pg_dump in local appdata if pgAdmin is installed
    if pg_dump_exe is None:
        local_appdata_path = os.environ.get("LOCALAPPDATA")
        if local_appdata_path is not None:
            app_path = pathlib.Path(local_appdata_path)
            program_path = app_path.joinpath("Programs")
            pgadmin_path = None
            for subdir in program_path.iterdir():
                if "pgAdmin" in str(subdir):
                    pgadmin_path = subdir
            if pgadmin_path is not None:
                pg_dump_exe = pgadmin_path.joinpath("runtime/pg_dump.exe")
            if not pg_dump_exe.exists():
                pg_dump_exe = None
    # try to find pg_dump in /usr/bin? Can't test this one since I'm on Windows
    # to be implemented

    if pg_dump_exe is not None:
        subprocess_args = [pg_dump_exe, "--host=" + postgres_server, "-U", postgres_username, "-d", postgres_db_name,
                           "-f", str(old_db_path)]

        env = os.environ.copy()
        env["PGPASSWORD"] = postgres_password

        subprocess.run(subprocess_args, env=env)

    else:
        raise FileNotFoundError






def clear_db():
    for table_name in ["Transactions", "Markets", "Charts", "Shipyards", "JumpGates", "ShipAssignments", "ID", "Waypoint", "System"]:  # order matters in for Postgres
        cmd = "DELETE FROM {};".format(table_name) # noqa
        cursor.execute(cmd)


def new_secrets():

    cursor.execute("SELECT * FROM Account")
    account_info = cursor.fetchone()

    account_token = account_info[0]
    email = account_info[1]

    down_for_maintenance = True
    while down_for_maintenance:
        status = rar.get_status(None)
        if "error" in status.keys():
            if status["error"]["code"] == 503:
                time.sleep(15)
            else:
                print(status)
                print("Unexpected status error")
                return status
        else:
            down_for_maintenance = False

    response = rar.register_new_agent(account_token, STARTING_FACTION, TARGET_UNAME, email)
    if "data" not in response.keys():
        print("Failed to register new agent")
        return response
    token = response["data"]["token"]

    cmd = "INSERT INTO ID (UNAME, TOKEN) VALUES ('{}', '{}')".format(TARGET_UNAME, token) # noqa
    cursor.execute(cmd)

    return response


def main():
    copy_old_data()
    clear_db()
    return new_secrets()


if __name__ == '__main__':
    secrets = main()["data"]["token"]
    import SECRETS
    SECRETS.TOKEN = secrets
    import Startup_Procedure
    Startup_Procedure.fill_table_defaults()
    Startup_Procedure.stop_flag.set()
    all_threads = threading.enumerate()
    for t in all_threads:
        if SECRETS.UNAME in t.name:
            print(t)
            t.join()
    import main
    main.main()
