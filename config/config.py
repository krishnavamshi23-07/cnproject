# Configuration loader for Federated Learning Campus IDS
import json
import os

CONFIG_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")

def load_config():
    """Loads the main configuration JSON dictionary."""
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)

CONFIG = load_config()

# Shortcut exports
FEATURES = CONFIG["dataset"]["features"]
CLASSES = CONFIG["dataset"]["classes"]
SUBNETS = CONFIG["subnets"]
FL_PARAMS = CONFIG["federated"]
DB_PATH = os.path.join(os.path.dirname(CONFIG_DIR), CONFIG["database"]["sqlite_path"])
