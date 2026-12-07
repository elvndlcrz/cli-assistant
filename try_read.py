from tools import WORKSPACE

print("Looking in:", WORKSPACE.resolve())
print("Folder exists:", WORKSPACE.exists())
print("Files there:", list(WORKSPACE.glob("*")))