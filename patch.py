import shutil, sys
from pathlib import Path

root = Path(sys.argv[1]) / "app/src/main"
shutil.copytree("pocket", root / "assets/pocket", dirs_exist_ok=True)
shutil.copy("Pocket.java", root / "java/com/termux/app/Pocket.java")
activity = root / "java/com/termux/app/TermuxActivity.java"
text = activity.read_text()
mark = "super.onCreate(savedInstanceState);"
assert mark in text, "Termux source changed"
activity.write_text(text.replace(mark, mark + "\n        Pocket.unpack(this);", 1))
