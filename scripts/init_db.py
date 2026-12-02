from trustds.services.application import Application

if __name__ == "__main__":
    app = Application()
    print("Initialized SQLite and artifact storage at", app.settings.storage_root)
    app.pool.shutdown()
