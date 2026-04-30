import json
import os
import subprocess
import time
import uuid

import boto3
import redis
import requests
from dotenv import load_dotenv


load_dotenv()

REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))
QUEUE_KEY = os.getenv("REDIS_QUEUE_KEY")

SPRING_BASE_URL = os.getenv("SPRING_BASE_URL")

TMP_DIR = os.getenv("TMP_DIR", "/tmp/bandi-worker")
S3_BUCKET = os.getenv("S3_BUCKET")
S3_REGION = os.getenv("AWS_DEFAULT_REGION") or os.getenv("S3_REGION")
S3_OUTPUT_KEY_PREFIX = os.getenv("S3_OUTPUT_KEY_PREFIX", "bandi/uploads/audio").strip("/")
YTDLP_BIN = os.getenv("YTDLP_BIN", "yt-dlp")

MAX_DURATION = 600
MAX_FILESIZE = 50 * 1024 * 1024
MIN_INTERVAL = 3

YTDLP_BASE_COMMAND = [
    YTDLP_BIN,
    "--cookies-from-browser",
    "firefox",
    "--js-runtimes",
    "node",
    "--remote-components",
    "ejs:github",
    "--no-playlist",
]

last_request_time = 0

os.makedirs(TMP_DIR, exist_ok=True)

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    decode_responses=True,
)

s3_client = boto3.client("s3")


def rate_limited():
    global last_request_time

    now = time.time()
    wait = MIN_INTERVAL - (now - last_request_time)
    if wait > 0:
        time.sleep(wait)

    last_request_time = time.time()


def run_ytdlp(args, *, capture_output=False):
    rate_limited()

    result = subprocess.run(
        [*YTDLP_BASE_COMMAND, *args],
        capture_output=capture_output,
        text=True,
    )

    if result.returncode != 0:
        stderr = (result.stderr or "").strip()
        stdout = (result.stdout or "").strip()
        detail = stderr or stdout or f"exit code {result.returncode}"
        raise RuntimeError(f"yt-dlp failed: {detail}")

    return result


def get_job(job_id):
    response = requests.get(f"{SPRING_BASE_URL}/api/v1/jobs/{job_id}")
    response.raise_for_status()
    return response.json()


def update_job(job_id, status, s3_url=None, error=None):
    payload = {
        "status": status,
        "s3Url": s3_url,
        "errorMessage": error,
    }

    response = requests.patch(
        f"{SPRING_BASE_URL}/api/v1/jobs/{job_id}/status",
        json=payload,
    )
    response.raise_for_status()


def get_video_info(url):
    result = run_ytdlp(["--dump-json", "-f", "bestaudio", url], capture_output=True)
    return json.loads(result.stdout)


def validate_video(info):
    duration = info.get("duration")
    filesize = info.get("filesize") or info.get("filesize_approx")

    if duration and duration > MAX_DURATION:
        return False, f"Video is too long: {duration} seconds"

    if filesize and filesize > MAX_FILESIZE:
        return False, f"File is too large: {filesize} bytes"

    return True, None


def download_audio(url, file_path):
    run_ytdlp([
        "-f",
        "bestaudio",
        "-x",
        "--audio-format",
        "mp3",
        "-o",
        file_path,
        url,
    ])


def process_job(job_id):
    file_path = None

    try:
        print(f"[START] job_id={job_id}")

        job = get_job(job_id)
        url = job["url"]

        info = get_video_info(url)
        valid, error = validate_video(info)
        if not valid:
            update_job(job_id, "FAILED", error=error)
            return

        update_job(job_id, "DOWNLOADING")

        file_id = str(uuid.uuid4())
        file_path = os.path.join(TMP_DIR, f"{file_id}.mp3")

        download_audio(url, file_path)

        update_job(job_id, "PROCESSING")

        key = f"{S3_OUTPUT_KEY_PREFIX}/{file_id}.mp3"
        s3_client.upload_file(
            file_path,
            S3_BUCKET,
            key,
            ExtraArgs={"ContentType": "audio/mpeg"},
        )

        if S3_REGION:
            s3_url = f"https://{S3_BUCKET}.s3.{S3_REGION}.amazonaws.com/{key}"
        else:
            s3_url = f"https://{S3_BUCKET}.s3.amazonaws.com/{key}"
        update_job(job_id, "DONE", s3_url=s3_url)

        print(f"[DONE] job_id={job_id}")

    except Exception as exception:
        print(f"[ERROR] job_id={job_id} error={exception}")

        try:
            update_job(job_id, "FAILED", error=str(exception))
        except Exception:
            pass

    finally:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)


def worker():
    print("Worker started...")

    while True:
        _, job_id = redis_client.blpop(QUEUE_KEY, timeout=0)
        process_job(job_id)


if __name__ == "__main__":
    worker()
