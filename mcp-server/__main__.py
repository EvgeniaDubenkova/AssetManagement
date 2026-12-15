import sys
import os

mcp_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, mcp_dir)

from server import main
main()
