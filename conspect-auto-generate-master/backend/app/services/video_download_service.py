"""Service for downloading videos from various sources."""

import os
import re
import tempfile
import subprocess
import logging
from typing import Optional, Tuple
from urllib.parse import urlparse
import httpx

logger = logging.getLogger(__name__)


class VideoDownloadService:
    """Service for downloading videos from various sources."""

    def __init__(self):
        """Initialize video download service."""
        self._yt_dlp_path = self._find_yt_dlp()

    def _find_yt_dlp(self) -> Optional[str]:
        """
        Find yt-dlp executable.

        Returns:
            Path to yt-dlp or None if not found
        """
        # Try to find yt-dlp in PATH
        try:
            result = subprocess.run(
                ["which", "yt-dlp"],
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout.strip()
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass

        # Try python module
        try:
            result = subprocess.run(
                ["python", "-m", "yt_dlp", "--version"],
                capture_output=True,
                text=True,
                check=True
            )
            return "python -m yt_dlp"
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass

        logger.warning("yt-dlp not found. YouTube downloads will not work.")
        return None

    def detect_source(self, url: str) -> str:
        """
        Detect video source from URL.

        Args:
            url: Video URL

        Returns:
            Source type: 'youtube', 'google_drive', 'yt_dlp', 'direct', 'unknown'
        """
        url_lower = url.lower()

        # YouTube patterns (explicit YouTube detection)
        youtube_patterns = [
            r'youtube\.com',
            r'youtu\.be',
            r'youtube-nocookie\.com'
        ]
        if any(re.search(pattern, url_lower) for pattern in youtube_patterns):
            return 'youtube'

        # Google Drive patterns
        if 'drive.google.com' in url_lower or 'docs.google.com' in url_lower:
            return 'google_drive'

        # Direct video file
        video_extensions = [
            '.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm',
            '.mp3', '.wav', '.m4a', '.ogg', '.flac', '.aac', '.wma'
        ]
        parsed = urlparse(url)
        path = parsed.path.lower()
        if any(path.endswith(ext) for ext in video_extensions):
            return 'direct'

        # Check if yt-dlp can handle this URL
        # yt-dlp supports 1000+ sites, so we try it for unknown URLs
        if self._yt_dlp_path:
            return 'yt_dlp'

        return 'unknown'

    def _download_with_yt_dlp(
        self,
        url: str,
        output_path: Optional[str] = None,
        source_name: str = "video"
    ) -> str:
        """
        Download video using yt-dlp (works for YouTube and 1000+ other sites).

        Args:
            url: Video URL
            output_path: Output file path (optional)
            source_name: Name of source for logging

        Returns:
            Path to downloaded video file

        Raises:
            RuntimeError: If download fails or yt-dlp not available
        """
        if not self._yt_dlp_path:
            raise RuntimeError(
                f"yt-dlp not installed. "
                f"Please install it to download {source_name} videos."
            )

        if output_path is None:
            output_file = tempfile.NamedTemporaryFile(
                delete=False,
                suffix='.mp4'
            )
            output_path = output_file.name
            output_file.close()

        try:
            # Build yt-dlp command
            if self._yt_dlp_path.startswith("python"):
                format_str = (
                    'bestvideo[ext=mp4]+bestaudio[ext=m4a]/'
                    'best[ext=mp4]/best'
                )
                cmd = self._yt_dlp_path.split() + [
                    url,
                    '-f', format_str,
                    '-o', output_path,
                    '--no-playlist',
                    '--merge-output-format', 'mp4'
                ]
            else:
                format_str = (
                    'bestvideo[ext=mp4]+bestaudio[ext=m4a]/'
                    'best[ext=mp4]/best'
                )
                cmd = [
                    self._yt_dlp_path,
                    url,
                    '-f', format_str,
                    '-o', output_path,
                    '--no-playlist',
                    '--merge-output-format', 'mp4'
                ]

            logger.info(f"Downloading {source_name} video: {url}")
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=3600  # 1 hour timeout
            )

            if result.returncode != 0:
                error_msg = result.stderr or result.stdout
                raise RuntimeError(
                    f"{source_name.capitalize()} download failed: {error_msg}"
                )

            # yt-dlp might add extension, check if file exists
            if os.path.exists(output_path):
                return output_path

            # Try to find the actual output file (yt-dlp might rename it)
            base_name = os.path.splitext(output_path)[0]
            for ext in ['.mp4', '.webm', '.mkv']:
                potential_path = base_name + ext
                if os.path.exists(potential_path):
                    return potential_path

            raise RuntimeError("Downloaded file not found")

        except subprocess.TimeoutExpired:
            raise RuntimeError(
                f"{source_name.capitalize()} download timeout"
            )
        except Exception as e:
            if os.path.exists(output_path):
                os.remove(output_path)
            raise RuntimeError(f"{source_name.capitalize()} download error: {str(e)}")

    def download_from_youtube(
        self,
        url: str,
        output_path: Optional[str] = None
    ) -> str:
        """
        Download video from YouTube using yt-dlp.

        Args:
            url: YouTube URL
            output_path: Output file path (optional)

        Returns:
            Path to downloaded video file

        Raises:
            RuntimeError: If download fails or yt-dlp not available
        """
        return self._download_with_yt_dlp(url, output_path, "YouTube")

    def download_from_google_drive(
        self,
        url: str,
        output_path: Optional[str] = None
    ) -> str:
        """
        Download video from Google Drive.

        Args:
            url: Google Drive URL
            output_path: Output file path (optional)

        Returns:
            Path to downloaded video file

        Raises:
            RuntimeError: If download fails
        """
        if output_path is None:
            output_file = tempfile.NamedTemporaryFile(
                delete=False,
                suffix='.mp4'
            )
            output_path = output_file.name
            output_file.close()

        try:
            # Extract file ID from Google Drive URL
            file_id = self._extract_google_drive_id(url)
            if not file_id:
                raise RuntimeError("Invalid Google Drive URL")

            # Download using direct link
            download_url = (
                f"https://drive.google.com/uc?export=download&id={file_id}"
            )

            logger.info(f"Downloading Google Drive file: {file_id}")

            with httpx.Client(timeout=300.0, follow_redirects=True) as client:
                response = client.get(download_url)
                response.raise_for_status()

                # Check if it's a virus scan warning page
                if "virus scan warning" in response.text.lower():
                    # Try to get the actual download link
                    confirm_link = re.search(
                        r'href="(/uc\?export=download[^"]+)"',
                        response.text
                    )
                    if confirm_link:
                        confirm_url = (
                            "https://drive.google.com" + confirm_link.group(1)
                        )
                        response = client.get(confirm_url)
                        response.raise_for_status()

                # Save file
                with open(output_path, 'wb') as f:
                    f.write(response.content)

            return output_path

        except Exception as e:
            if os.path.exists(output_path):
                os.remove(output_path)
            raise RuntimeError(f"Google Drive download error: {str(e)}")

    def _extract_google_drive_id(self, url: str) -> Optional[str]:
        """
        Extract file ID from Google Drive URL.

        Args:
            url: Google Drive URL

        Returns:
            File ID or None
        """
        patterns = [
            r'/file/d/([a-zA-Z0-9_-]+)',
            r'id=([a-zA-Z0-9_-]+)',
            r'/folders/([a-zA-Z0-9_-]+)'
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)

        return None

    def download_direct(
        self,
        url: str,
        output_path: Optional[str] = None
    ) -> str:
        """
        Download video from direct URL.

        Args:
            url: Direct video URL
            output_path: Output file path (optional)

        Returns:
            Path to downloaded video file

        Raises:
            RuntimeError: If download fails
        """
        if output_path is None:
            parsed = urlparse(url)
            ext = os.path.splitext(parsed.path)[1] or '.mp4'
            output_file = tempfile.NamedTemporaryFile(
                delete=False,
                suffix=ext
            )
            output_path = output_file.name
            output_file.close()

        try:
            logger.info(f"Downloading direct video: {url}")

            with httpx.Client(timeout=300.0, follow_redirects=True) as client:
                response = client.get(url)
                response.raise_for_status()

                # Check content type
                content_type = response.headers.get('content-type', '')
                if not any(
                    ct in content_type
                    for ct in ['video', 'audio', 'application/octet-stream']
                ):
                    raise RuntimeError(
                        f"URL does not point to a video/audio file. "
                        f"Content-Type: {content_type}"
                    )

                # Save file
                with open(output_path, 'wb') as f:
                    for chunk in response.iter_bytes(chunk_size=8192):
                        f.write(chunk)

            return output_path

        except Exception as e:
            if os.path.exists(output_path):
                os.remove(output_path)
            raise RuntimeError(f"Direct download error: {str(e)}")

    def download_video(
        self,
        url: str,
        output_path: Optional[str] = None
    ) -> Tuple[str, str]:
        """
        Download video from any supported source.

        yt-dlp supports 1000+ sites including:
        - YouTube, Vimeo, Dailymotion, Twitch
        - TikTok, Instagram, Facebook, Twitter
        - SoundCloud, Bandcamp
        - Many more (see https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)

        Args:
            url: Video URL
            output_path: Output file path (optional)

        Returns:
            Tuple of (file_path, source_type)

        Raises:
            RuntimeError: If download fails or source not supported
        """
        source = self.detect_source(url)

        if source == 'youtube':
            file_path = self.download_from_youtube(url, output_path)
            return file_path, 'youtube'
        elif source == 'google_drive':
            file_path = self.download_from_google_drive(url, output_path)
            return file_path, 'google_drive'
        elif source == 'direct':
            file_path = self.download_direct(url, output_path)
            return file_path, 'direct'
        elif source == 'yt_dlp':
            # Try yt-dlp for unknown URLs (supports 1000+ sites)
            file_path = self._download_with_yt_dlp(url, output_path, "video")
            return file_path, 'yt_dlp'
        else:
            raise RuntimeError(
                f"Unsupported video source. URL: {url}. "
                "Supported: YouTube, Google Drive, direct links, "
                "and 1000+ sites via yt-dlp "
                "(Vimeo, TikTok, Instagram, etc.)"
            )
