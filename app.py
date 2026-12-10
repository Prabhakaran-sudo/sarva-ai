from backend import create_app

app = create_app()

if __name__ == "__main__":
    # use_reloader=False: Qdrant local mode allows one process on the data folder.
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)
