import os
import sys
from pathlib import Path

os.environ["MOCK_MODE"] = "true"
os.environ["DATABASE_URL"] = "sqlite:///./test_swarm.db"

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
