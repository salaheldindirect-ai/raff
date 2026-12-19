"""Background media worker using yt-dlp + faster-whisper (with ffmpeg PCM decode)."""

from __future__ import annotations

import importlib.util
import logging
import random
import subprocess
import threading
from pathlib import Path
from typing import Any

from backend.categorizer import classify_item, extract_entities_for_item
from backend.config import MEDIA_DIR, ensure_dirs, load_settings
from backend.database import get_connection, upsert_entities, utc_now

logger = logging.getLogger("raff.pipeline")

_MEDIA_MODULES = ("yt_dlp", "faster_whisper", "imageio_ffmpeg", "numpy")


def media_deps_available() -> tuple[bool, str]:
    """Check whether optional heavy media/ML packages are installed without importing them."""
    missing = [m for m in _MEDIA_MODULES if importlib.util.find_spec(m) is None]
    if missing:
        return (
            False,
            f"Missing optional media dependencies: {', '.join(missing)}. "
            "Install them with: pip install -r requirements-media.txt",
        )
    return True, ""


class MediaPipelineWorker:
    """Thread-safe background worker polling pipeline_jobs for offline video + transcription."""

    def __init__(self) -> None:
        self._stop_event = threading.Event()
        self._wake_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._whisper_model: Any = None
        self._whisper_model_name: str | None = None

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run_loop, name="raff-worker", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        self._wake_event.set()

    def wake(self) -> None:
        self._wake_event.set()

    def _get_whisper(self, model_name: str) -> Any:
        from faster_whisper import WhisperModel

        if self._whisper_model is None or self._whisper_model_name != model_name:
            self._whisper_model = WhisperModel(model_name, device="cpu", compute_type="int8")
            self._whisper_model_name = model_name
        return self._whisper_model

    @staticmethod
    def _decode_audio_pcm(media_path: Path, ffmpeg_exe: str, sample_rate: int = 16000) -> Any:
        import numpy as np

        cmd = [
            ffmpeg_exe,
            "-nostdin",
            "-threads",
            "0",
            "-i",
            str(media_path),
            "-f",
            "f32le",
            "-ac",
            "1",
            "-acodec",
            "pcm_f32le",
            "-ar",
            str(sample_rate),
            "pipe:1",
        ]
        proc = subprocess.run(cmd, capture_output=True, check=False)
        if proc.returncode != 0:
            return np.array([], dtype=np.float32)
        return np.frombuffer(proc.stdout, dtype=np.float32)

    def _process_job(self, job: dict[str, Any]) -> None:
        ensure_dirs()
        ok, err_hint = media_deps_available()
        if not ok:
            conn = get_connection()
            try:
                conn.execute(
                    "UPDATE pipeline_jobs SET status='failed', error=?, updated_at=? WHERE id=?",
                    (err_hint, utc_now(), job["id"]),
                )
                conn.execute(
                    "UPDATE items SET media_status='error', updated_at=? WHERE id=?",
                    (utc_now(), int(job["item_id"])),
                )
                conn.commit()
            finally:
                conn.close()
            return

        import imageio_ffmpeg
        import yt_dlp

        settings = load_settings()
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        item_id = int(job["item_id"])
        action = job["action"]
        download_video = action in ("download_video", "transcribe_and_download")

        conn = get_connection()
        try:
            item_row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
            if not item_row:
                conn.execute(
                    "UPDATE pipeline_jobs SET status='failed', error='Item not found', updated_at=? WHERE id=?",
                    (utc_now(), job["id"]),
                )
                conn.commit()
                return
            item = dict(item_row)
            url = item["url"]
            if url.startswith("music://"):
                conn.execute(
                    "UPDATE pipeline_jobs SET status='done', updated_at=? WHERE id=?",
                    (utc_now(), job["id"]),
                )
                conn.commit()
                return

            conn.execute(
                "UPDATE pipeline_jobs SET status='running', updated_at=? WHERE id=?",
                (utc_now(), job["id"]),
            )
            conn.execute(
                "UPDATE items SET media_status='downloading', updated_at=? WHERE id=?",
                (utc_now(), item_id),
            )
            conn.commit()

            stem = f"item_{item_id}"
            temp_audio_dir = MEDIA_DIR / "_tmp"
            temp_audio_dir.mkdir(parents=True, exist_ok=True)
            out_dir = MEDIA_DIR if download_video else temp_audio_dir
            out_tmpl = str(out_dir / f"{stem}.%(ext)s")

            ydl_opts: dict[str, Any] = {
                "quiet": True,
                "no_warnings": True,
                "ffmpeg_location": ffmpeg_exe,
                "format": (
                    "best[ext=mp4][height<=720]/bestvideo[ext=mp4][height<=720]+bestaudio[ext=m4a]/best"
                    if download_video
                    else "bestaudio/best"
                ),
                "outtmpl": out_tmpl,
                "noplaylist": True,
                "retries": 1,
                "socket_timeout": 30,
            }
            if download_video:
                ydl_opts["merge_output_format"] = "mp4"

            downloaded_path: Path | None = None
            info: dict[str, Any] = {}
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True) or {}
                candidates = [
                    p
                    for p in out_dir.glob(f"{stem}.*")
                    if not p.name.endswith(".part") and not p.name.endswith(".ytdl")
                ]
                if candidates:
                    candidates.sort(key=lambda p: p.stat().st_size, reverse=True)
                    downloaded_path = candidates[0]

            transcript_text = item.get("transcript") or ""
            transcript_lang = item.get("transcript_language") or ""
            if downloaded_path and downloaded_path.exists() and not transcript_text:
                audio_pcm = self._decode_audio_pcm(downloaded_path, ffmpeg_exe)
                if audio_pcm.size > 0:
                    model = self._get_whisper(settings.get("whisper_model", "small"))
                    segs, w_info = model.transcribe(
                        audio_pcm,
                        beam_size=5,
                        vad_filter=True,
                        vad_parameters={"min_silence_duration_ms": 500},
                        condition_on_previous_text=False,
                    )
                    transcript_text = " ".join(s.text.strip() for s in segs if s.text.strip()).strip()
                    transcript_lang = w_info.language or ""

            # Clean up temp audio if video download was not requested
            if not download_video and downloaded_path and downloaded_path.exists():
                try:
                    downloaded_path.unlink()
                except OSError:
                    pass
                local_media_rel = item.get("local_media_path") or ""
            else:
                local_media_rel = downloaded_path.name if downloaded_path and downloaded_path.exists() else ""

            caption = (info.get("description") or item.get("caption") or "").strip()
            title = (info.get("title") or item.get("title") or "").strip()
            duration = info.get("duration") or item.get("duration_seconds")
            owner_name = item.get("owner_name") or info.get("uploader") or ""

            merged = {
                **item,
                "title": title,
                "caption": caption,
                "transcript": transcript_text,
                "transcript_language": transcript_lang,
                "duration_seconds": duration,
                "owner_name": owner_name,
            }
            category = classify_item(merged)
            media_status = "ready" if local_media_rel else "transcribed"

            conn.execute(
                """
                UPDATE items
                SET title=?, caption=?, transcript=?, transcript_language=?,
                    duration_seconds=?, owner_name=?, category=?,
                    local_media_path=?, media_status=?, status='ok', updated_at=?
                WHERE id=?
                """,
                (
                    title,
                    caption,
                    transcript_text,
                    transcript_lang,
                    duration,
                    owner_name,
                    category,
                    local_media_rel,
                    media_status,
                    utc_now(),
                    item_id,
                ),
            )
            entities = extract_entities_for_item(merged)
            if entities:
                upsert_entities(conn, item_id, entities)

            conn.execute(
                "UPDATE pipeline_jobs SET status='done', error='', updated_at=? WHERE id=?",
                (utc_now(), job["id"]),
            )
            conn.commit()
        except Exception as exc:
            err_msg = str(exc)
            low = err_msg.lower()
            is_rate_limit = any(
                k in low for k in ("429", "rate-limit", "rate limit", "too many requests", "checkpoint_required")
            )
            conn.execute(
                "UPDATE pipeline_jobs SET status='failed', error=?, updated_at=? WHERE id=?",
                (err_msg[:600], utc_now(), job["id"]),
            )
            conn.execute(
                "UPDATE items SET media_status='error', updated_at=? WHERE id=?",
                (utc_now(), item_id),
            )
            conn.commit()
            if is_rate_limit:
                logger.warning("Rate limit detected; pausing pipeline worker for 60s.")
                self._stop_event.wait(60.0)
        finally:
            conn.close()

    def _run_loop(self) -> None:
        while not self._stop_event.is_set():
            conn = get_connection()
            try:
                row = conn.execute(
                    "SELECT * FROM pipeline_jobs WHERE status='queued' ORDER BY id ASC LIMIT 1"
                ).fetchone()
            finally:
                conn.close()

            if row:
                self._process_job(dict(row))
                settings = load_settings()
                delay = random.uniform(
                    float(settings.get("rate_limit_delay_min", 5.0)),
                    float(settings.get("rate_limit_delay_max", 10.0)),
                )
                self._stop_event.wait(delay)
            else:
                self._wake_event.clear()
                self._wake_event.wait(timeout=3.0)


pipeline_worker = MediaPipelineWorker()
