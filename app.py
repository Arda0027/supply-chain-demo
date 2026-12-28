from flask import Flask

app = Flask(__name__)


@app.route("/")
def index():
    return "Guvenli CI/CD hatti aktif."


if __name__ == "__main__":
    app.run(debug=False)

import subprocess
subprocess.call('echo test', shell=True)
