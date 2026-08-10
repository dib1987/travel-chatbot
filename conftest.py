"""
Makes the travel-chatbot backend importable from these test files.

Drop this whole folder's contents into the ROOT of your travel-chatbot repo
(sibling to backend/ and wiki/), so the path below resolves to backend/.
"""
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(PROJECT_ROOT, "backend")

sys.path.insert(0, BACKEND_DIR)
