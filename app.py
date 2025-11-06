from flask import Flask, jsonify, send_from_directory, request
from pathlib import Path
import os
import sys
import argparse
import socket
import logging

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

@app.route("/")
def serve_smoke_test():
    """
    Serve the smoke-test HTML file to verify UI rendering without static folders.
    """
    base_dir = Path(__file__).resolve().parent
    filename = "test_index.html"
    file_path = base_dir / filename
    if not file_path.is_file():
        logging.error(f"Smoke-test HTML file not found: {file_path}")
        return "Smoke-test HTML file not found.", 404
    return send_from_directory(base_dir, filename)


@app.route("/api/health")
def health_check():
    """
    Health check endpoint returning JSON status.
    """
    response = {"status": "ok"}
    return jsonify(response)


def find_free_port():
    """
    Find a free port on localhost by binding to port 0.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


def parse_args():
    """
    Parse command line arguments for host and port.
    """
    parser = argparse.ArgumentParser(description="Run the Flask backend server.")
    parser.add_argument(
        "--host",
        type=str,
        default="0.0.0.0",
        help="Host to listen on (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="Port to listen on (default: env PREVIEW_SERVER_PORT, PORT or random free port)"
    )
    args = parser.parse_args()
    return args


if __name__ == "__main__":
    args = parse_args()

    host = args.host

    # Determine port precedence: CLI arg > PREVIEW_SERVER_PORT > PORT > random free port
    port_env_vars = ["PREVIEW_SERVER_PORT", "PORT"]
    port = args.port
    if port is None:
        for env_var in port_env_vars:
            env_port = os.getenv(env_var)
            if env_port:
                try:
                    port = int(env_port)
                    break
                except ValueError:
                    logging.warning(f"Invalid port value in environment variable {env_var}: {env_port}")
        if port is None:
            port = find_free_port()

    logging.info(f"Starting Flask server on {host}:{port} (debug=False)")
    app.run(host=host, port=port, debug=False)