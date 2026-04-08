import cantools

def load_dbc(file_path):
    try:
        db = cantools.database.load_file(file_path)
        return db, "✅ Loaded successfully"
    except Exception as e:
        try:
            db = cantools.database.load_file(file_path, strict=False)
            return db, f"⚠️ Loaded with relaxed parsing\n{e}"
        except Exception as e2:
            return None, f"❌ Failed to load DBC\n{e2}"