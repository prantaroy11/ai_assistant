import os

START_COMMAND="\033[90m"
END_COMMAND="\033[0m"

def log(text):
    if os.getenv("DEBUG") == "True":
        print(f" {START_COMMAND}{text}{END_COMMAND}")